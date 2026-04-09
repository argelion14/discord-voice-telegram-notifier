---
layout: default
title: Installation
lang: en
---

# ⚙️ Installation Guide

## Prerequisites

| Requirement | Minimum Version | Where to Get |
|-------------|--------|--------------|
| Python | 3.10+ | [python.org](https://www.python.org) |
| pip | 21+ | Included with Python |
| Git | 2.0+ | [git-scm.com](https://git-scm.com) |
| Docker (optional) | 20.10+ | [docker.com](https://www.docker.com) |

## Option 1: Local Installation

### Step 1: Clone the Repository

```bash
git clone https://github.com/argelion14/discord-voice-telegram-notifier.git
cd discord-voice-telegram-notifier
```

### Step 2: Create Virtual Environment (Recommended)

```bash
# On Windows
python -m venv venv
venv\Scripts\activate

# On macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

Dependencies include:
- `discord.py==2.3.2` - Discord bot framework
- `python-dotenv==1.0.1` - Environment variable handling
- `aiohttp==3.13.3` - Asynchronous HTTP client

### Step 4: Configure Environment Variables

```bash
# Copy the example file
cp .env.example .env

# On Windows:
copy .env.example .env
```

Edit the `.env` file with your credentials (see [Configuration](/discord-voice-telegram-notifier/en/configuration.html)):

```env
DISCORD_BOT_TOKEN=your_discord_token_here
TELEGRAM_BOT_TOKEN=your_telegram_token_here
TELEGRAM_CHAT_ID=your_chat_id_here
```

### Step 5: Run the Bot

```bash
python discord_telegram_bot.py
```

You should see in the console:
```
Starting bot...
Bot connected and ready to send notifications
```

## Option 2: Docker Installation

### Requirements
- Docker installed and running
- `docker-compose` (included with Docker Desktop)

### Step 1: Prepare files

```bash
git clone https://github.com/argelion14/discord-voice-telegram-notifier.git
cd discord-voice-telegram-notifier
```

### Step 2: Create `.env` file

```bash
# Copy and then edit
copy .env.example .env
```

### Step 3: Run with docker-compose

```bash
docker-compose up -d
```

To view logs:
```bash
docker-compose logs -f
```

To stop the bot:
```bash
docker-compose down
```

## Verify Installation

After starting the bot, you should see messages like:

```
[2024-01-15 10:30:45] INFO: Bot connected as @MyBot#1234
[2024-01-15 10:30:46] INFO: Waiting for voice events...
```

To fully verify, run a test:
1. Join a voice channel on Discord
2. Check your Telegram chat
3. You should receive a notification

## Troubleshooting

### Error: "ModuleNotFoundError: No module named 'discord'"

```bash
# Reinstall dependencies
pip install -r requirements.txt
```

### Error: "Invalid token provided"

- Verify your `.env` file contains valid tokens
- See [Configuration](/discord-voice-telegram-notifier/en/configuration.html) to get tokens correctly

### Error: "Bot is not in the server"

- Add the bot to your Discord server via the invitation URL
- Verify the bot has proper permissions

### Bot stops after starting

- Check logs for error messages
- Verify all environment variables are correct

---

Have everything set up? Continue with [Configuration](/discord-voice-telegram-notifier/en/configuration.html) to get your tokens.
