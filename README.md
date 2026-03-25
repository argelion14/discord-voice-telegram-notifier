# 🎙️ Discord Voice → Telegram Notifier

A robust, production-ready Discord bot that sends real-time Telegram
notifications when users join, leave, or switch voice channels.

------------------------------------------------------------------------

## 🧠 Architecture

    Discord Voice Event
            ↓
     Discord Bot (discord.py)
            ↓
     Telegram Bot API
            ↓
     Your Telegram Group

------------------------------------------------------------------------

## 🚀 Features

-   🟢 Detects when a user **joins** a voice channel\
-   🔴 Detects when a user **leaves** a voice channel\
-   🔀 Detects when a user **switches** channels\
-   🎯 Optional filtering by **server** or **user**\
-   🧱 Built-in **environment validation (fail-fast)**\
-   🔒 Safe handling of tokens (no hardcoding)\
-   ⚡ Lightweight async implementation (`aiohttp`)\
-   ☁️ Ready for **Railway deployment (worker mode)**

------------------------------------------------------------------------

## 📦 Requirements

-   Python 3.10+
-   Discord bot token
-   Telegram bot token
-   Telegram group chat ID

------------------------------------------------------------------------

## ⚙️ Setup (Local Development)

### 1. Clone the repository

``` bash
git clone https://github.com/your-username/discord-voice-telegram-notifier.git
cd discord-voice-telegram-notifier
```

------------------------------------------------------------------------

### 2. Install dependencies

``` bash
pip install -r requirements.txt
```

------------------------------------------------------------------------

### 3. Configure environment variables

``` bash
cp .env.example .env
```

Edit `.env`:

``` env
DISCORD_TOKEN=your_discord_bot_token
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
TELEGRAM_CHAT_ID=-1001234567890
```

------------------------------------------------------------------------

### 4. Run the bot

``` bash
python discord_telegram_bot.py
```

------------------------------------------------------------------------

## 🔐 Environment Validation

The bot validates variables at startup and will stop if something is
wrong.

------------------------------------------------------------------------

## 🐳 Docker

``` dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY discord_telegram_bot.py .

CMD ["python", "discord_telegram_bot.py"]
```

------------------------------------------------------------------------

## ☁️ Deployment (Railway)

1.  Deploy from GitHub
2.  Add variables:

```{=html}
<!-- -->
```
    DISCORD_TOKEN=your_token
    TELEGRAM_BOT_TOKEN=your_token
    TELEGRAM_CHAT_ID=your_chat_id

------------------------------------------------------------------------

## 📩 Notifications

-   Join
-   Leave
-   Switch channels

------------------------------------------------------------------------

## 📄 License

MIT
