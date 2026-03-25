import discord
import aiohttp
import os
import sys
from dotenv import load_dotenv

load_dotenv()

# ─────────────────────────────────────────
# CONFIGURACIÓN
# ─────────────────────────────────────────
DISCORD_TOKEN       = os.getenv("DISCORD_TOKEN")
TELEGRAM_BOT_TOKEN  = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID    = os.getenv("TELEGRAM_CHAT_ID")

TARGET_GUILD_ID  = None
TARGET_USER_ID   = None
# ─────────────────────────────────────────


# ─────────────────────────────────────────
# VALIDACIÓN DE VARIABLES (CRÍTICO)
# ─────────────────────────────────────────
def validate_env():
    errors = []

    if not DISCORD_TOKEN:
        errors.append("❌ DISCORD_TOKEN no está definido")

    if not TELEGRAM_BOT_TOKEN:
        errors.append("❌ TELEGRAM_BOT_TOKEN no está definido")

    if not TELEGRAM_CHAT_ID:
        errors.append("❌ TELEGRAM_CHAT_ID no está definido")

    # Validación básica de formato
    if DISCORD_TOKEN and len(DISCORD_TOKEN) < 50:
        errors.append("❌ DISCORD_TOKEN parece inválido (demasiado corto)")

    if TELEGRAM_BOT_TOKEN and ":" not in TELEGRAM_BOT_TOKEN:
        errors.append("❌ TELEGRAM_BOT_TOKEN no tiene formato válido")

    if TELEGRAM_CHAT_ID and not TELEGRAM_CHAT_ID.lstrip("-").isdigit():
        errors.append("❌ TELEGRAM_CHAT_ID no es numérico")

    if errors:
        print("\n".join(errors))
        print("\n🚨 Configuración inválida. El bot no se iniciará.")
        sys.exit(1)


validate_env()


# ─────────────────────────────────────────
# CONFIGURACIÓN DISCORD
# ─────────────────────────────────────────
intents = discord.Intents.default()
intents.voice_states = True
intents.members = True

client = discord.Client(intents=intents)


# ─────────────────────────────────────────
# TELEGRAM
# ─────────────────────────────────────────
async def send_telegram_message(text: str):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text,
        "parse_mode": "HTML",
    }

    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(url, json=payload) as resp:
                if resp.status != 200:
                    error_text = await resp.text()
                    print(f"[ERROR] Telegram {resp.status}: {error_text}")
                else:
                    print(f"[OK] Telegram enviado")
    except Exception as e:
        print(f"[EXCEPTION] Error enviando a Telegram: {e}")


# ─────────────────────────────────────────
# EVENTOS DISCORD
# ─────────────────────────────────────────
@client.event
async def on_ready():
    print(f"✅ Bot conectado como {client.user}")


@client.event
async def on_error(event, *args, **kwargs):
    print(f"[ERROR] Evento {event} falló", file=sys.stderr)


@client.event
async def on_voice_state_update(member, before, after):
    try:
        if TARGET_GUILD_ID and member.guild.id != TARGET_GUILD_ID:
            return

        if TARGET_USER_ID and member.id != TARGET_USER_ID:
            return

        if member.bot:
            return

        guild_name = member.guild.name
        user_name = member.display_name

        if before.channel is None and after.channel is not None:
            mensaje = (
                f"🎙️ <b>{user_name}</b> se ha conectado\n"
                f"📢 Canal: <b>{after.channel.name}</b>\n"
                f"🏠 {guild_name}"
            )
            await send_telegram_message(mensaje)

        elif before.channel is not None and after.channel is None:
            mensaje = (
                f"🔇 <b>{user_name}</b> se ha desconectado\n"
                f"📢 Canal: <b>{before.channel.name}</b>\n"
                f"🏠 {guild_name}"
            )
            await send_telegram_message(mensaje)

        elif before.channel and after.channel and before.channel != after.channel:
            mensaje = (
                f"🔀 <b>{user_name}</b> cambió de canal\n"
                f"📢 {before.channel.name} → {after.channel.name}\n"
                f"🏠 {guild_name}"
            )
            await send_telegram_message(mensaje)

    except Exception as e:
        print(f"[EXCEPTION] Error en voice_state: {e}")


# ─────────────────────────────────────────
# ARRANQUE SEGURO
# ─────────────────────────────────────────
try:
    print("🚀 Iniciando bot...")
    client.run(DISCORD_TOKEN)
except discord.errors.LoginFailure:
    print("❌ Token de Discord inválido (LoginFailure)")
    sys.exit(1)
except Exception as e:
    print(f"❌ Error crítico al iniciar: {e}")
    sys.exit(1)