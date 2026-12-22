import asyncio
import os
import time

import aiohttp
import discord

from .config import SLOT, local_time


def notification(c, member, old, new):
    if old == new or (old and new and old.id == new.id):
        return
    event = "move" if old and new else "join" if new else "leave"
    if not c[event] or (member.bot and c["ignore_bots"]) or str(member.id) in c["users"]:
        return
    if str(member.guild.id) in c.get("ignored_guilds", []):
        return
    if c["guilds"] and str(member.guild.id) not in c["guilds"]:
        return
    ids = {str(channel.id) for channel in (old, new) if channel}
    if ids.intersection(c["excluded"]) or (c["channels"] and not ids.intersection(c["channels"])):
        return
    values = {
        "user": member.display_name, "guild": member.guild.name,
        "channel": (new or old).name, "from_channel": old.name if old else "",
        "to_channel": new.name if new else "", "time": local_time(c),
    }
    return event, SLOT.sub(lambda m: values[m[1]], c["text_" + event])


class VoiceBot:
    def __init__(self, db, telegram):
        self.db = db
        self.telegram = telegram
        self.client = self.task = None
        self.error = ""
        self.last = {}
        self.lock = asyncio.Lock()

    @property
    def connected(self):
        client = self.client
        return bool(client and client.ws and client.ws.open and client.is_ready()
                    and not client.is_closed())

    async def on_voice_state_update(self, member, before, after):
        config = self.db.config
        result = notification(config, member, before.channel, after.channel)
        if not result:
            return
        now = time.monotonic()
        # Separate event types so a quick departure still generates a notice.
        key = (member.guild.id, member.id, result[0])
        if now - self.last.get(key, float("-inf")) < config["cooldown"]:
            return
        if len(self.last) >= 5000:
            self.last = {k: v for k, v in self.last.items() if now - v < config["cooldown"]}
            if len(self.last) >= 5000:
                self.last.pop(next(iter(self.last)))
        self.last[key] = now
        self.telegram.enqueue(*result, member.display_name)

    async def restart(self, stop=False):
        async with self.lock:
            if self.task:
                self.task.cancel()
                await asyncio.gather(self.task, return_exceptions=True)
            self.client = self.task = None
            self.error = ""
            token = self.db.config["discord_token"]
            if token and not stop and os.getenv("SMOKE_TEST") != "1":
                self.task = asyncio.create_task(self.run(token))

    def operation(self, level, message):
        if hasattr(self.db, "log"):
            self.db.log(level, message)

    async def run(self, token):
        intents = discord.Intents.none()
        intents.guilds = intents.voice_states = intents.members = True
        while True:
            try:
                async with discord.Client(intents=intents) as client:
                    self.client = client
                    client.event(self.on_voice_state_update)

                    @client.event
                    async def on_ready():
                        self.error = ""
                        self.operation("INFO", "Discord conectado")

                    await client.start(token, reconnect=True)
            except discord.LoginFailure:
                self.error = "Discord rechazó el token."
                self.operation("ERROR", self.error)
                return
            except discord.PrivilegedIntentsRequired:
                self.operation("ERROR", "Falta el permiso de miembros de Discord")
                self.error = "Activa Server Members Intent en Discord y vuelve a guardar la configuración."
                return
            except (discord.DiscordException, aiohttp.ClientError, OSError):
                self.error = "Conexión interrumpida. Reintentando en 15 s."
            finally:
                self.client = None
            await asyncio.sleep(15)
