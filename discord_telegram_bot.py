import discord
import aiohttp
import os
from dotenv import load_dotenv

load_dotenv()

# ─────────────────────────────────────────
# CONFIGURACIÓN — rellena estos valores
# ─────────────────────────────────────────
DISCORD_TOKEN       = os.getenv("DISCORD_TOKEN")       # Token de tu bot de Discord
TELEGRAM_BOT_TOKEN  = os.getenv("TELEGRAM_BOT_TOKEN")  # Token de tu bot de Telegram
TELEGRAM_CHAT_ID    = os.getenv("TELEGRAM_CHAT_ID")    # Chat ID de tu grupo de Telegram

# (Opcional) Filtra por servidor o usuario específico
# Deja en None para que aplique a cualquier servidor/usuario
TARGET_GUILD_ID  = None   # Ej: 123456789012345678
TARGET_USER_ID   = None   # Ej: 987654321098765432
# ─────────────────────────────────────────

intents = discord.Intents.default()
intents.voice_states = True
intents.members = True

client = discord.Client(intents=intents)


async def send_telegram_message(text: str):
    """Envía un mensaje al grupo de Telegram."""
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text,
        "parse_mode": "HTML",
    }
    async with aiohttp.ClientSession() as session:
        async with session.post(url, json=payload) as resp:
            if resp.status != 200:
                print(f"[ERROR] Telegram respondió con: {resp.status} — {await resp.text()}")
            else:
                print(f"[OK] Mensaje enviado a Telegram: {text}")


@client.event
async def on_ready():
    print(f"✅ Bot conectado como {client.user}")


@client.event
async def on_voice_state_update(member: discord.Member, before: discord.VoiceState, after: discord.VoiceState):
    # Filtrar por servidor si se especificó
    if TARGET_GUILD_ID and member.guild.id != TARGET_GUILD_ID:
        return

    # Filtrar por usuario si se especificó
    if TARGET_USER_ID and member.id != TARGET_USER_ID:
        return

    # Ignorar bots
    if member.bot:
        return

    guild_name   = member.guild.name
    user_name    = member.display_name

    # ── Se une a un canal de voz ──────────────────────────────────────
    if before.channel is None and after.channel is not None:
        channel_name = after.channel.name
        mensaje = (
            f"🎙️ <b>{user_name}</b> se ha conectado al canal de voz\n"
            f"📢 Canal: <b>{channel_name}</b>\n"
            f"🏠 Servidor: {guild_name}"
        )
        await send_telegram_message(mensaje)

    # ── Se desconecta de un canal de voz ─────────────────────────────
    elif before.channel is not None and after.channel is None:
        channel_name = before.channel.name
        mensaje = (
            f"🔇 <b>{user_name}</b> se ha desconectado del canal de voz\n"
            f"📢 Canal: <b>{channel_name}</b>\n"
            f"🏠 Servidor: {guild_name}"
        )
        await send_telegram_message(mensaje)

    # ── Cambia de canal de voz ────────────────────────────────────────
    elif before.channel is not None and after.channel is not None and before.channel != after.channel:
        mensaje = (
            f"🔀 <b>{user_name}</b> ha cambiado de canal de voz\n"
            f"📢 Antes: <b>{before.channel.name}</b> → Ahora: <b>{after.channel.name}</b>\n"
            f"🏠 Servidor: {guild_name}"
        )
        await send_telegram_message(mensaje)


client.run(DISCORD_TOKEN)