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

## � GitHub Actions - Automatic Docker Image Push

This repository includes an automated GitHub Action that builds and pushes
the Docker image to GitHub Container Registry (`ghcr.io`) on every push to
the `main` branch.

### How it works:

1. **Trigger**: Every push to `main` branch automatically triggers the
   workflow
2. **Build**: Docker image is built using the `Dockerfile`
3. **Push**: Image is pushed to `ghcr.io/argelion14/discord-voice-telegram-notifier`
4. **Tags**: Multiple tags are generated automatically:
   - `latest` - Latest version from main branch
   - `main-{SHA}` - Specific commit identifier
   - Branch name tags

### Prerequisites:

- Repository must be **private** (recommended for security)
- GitHub automatically provides `GITHUB_TOKEN` with necessary permissions
- No additional configuration needed!

### Viewing your built images:

Go to your repository → Packages → Select the image to see all available
tags and versions.

------------------------------------------------------------------------

## 🐳 Docker & Docker Compose

### Building locally

The `Dockerfile` is designed to be lightweight and efficient:

``` dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY discord_telegram_bot.py .

CMD ["python", "discord_telegram_bot.py"]
```

### Using Docker Compose with private images

If the repository is **private**, you need to authenticate with GitHub
Container Registry to pull the image.

#### Setup (One-time):

1. Create a Personal Access Token (PAT):
   - Go to GitHub → Settings → Developer settings → Personal access tokens
   - Generate a new token (classic)
   - Grant `read:packages` permission
   - Copy the token

2. Login to GitHub Container Registry:

   ``` bash
   echo "YOUR_GITHUB_TOKEN" | docker login ghcr.io -u YOUR_GITHUB_USERNAME --password-stdin
   ```

   Replace:
   - `YOUR_GITHUB_TOKEN` = Your personal access token
   - `YOUR_GITHUB_USERNAME` = Your GitHub username

#### Docker Compose Example:

Create a `docker-compose.yml` file:

``` yaml
version: '3.8'

services:
  discord-telegram-bot:
    image: ghcr.io/argelion14/discord-voice-telegram-notifier:latest
    container_name: discord-telegram-bot
    restart: unless-stopped
    environment:
      DISCORD_TOKEN: ${DISCORD_TOKEN}
      TELEGRAM_BOT_TOKEN: ${TELEGRAM_BOT_TOKEN}
      TELEGRAM_CHAT_ID: ${TELEGRAM_CHAT_ID}
```

Create a `.env` file in the same directory:

``` env
DISCORD_TOKEN=your_discord_bot_token
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
TELEGRAM_CHAT_ID=-1001234567890
```

#### Run the container:

``` bash
# Pull the latest image (requires docker login)
docker-compose pull

# Start the service
docker-compose up -d

# View logs
docker-compose logs -f discord-telegram-bot

# Stop the service
docker-compose down
```

------------------------------------------------------------------------

## ☁️ Deployment

### Railway (Traditional Method)

1.  Deploy from GitHub
2.  Add environment variables in Railway dashboard:

    ``` env
    DISCORD_TOKEN=your_token
    TELEGRAM_BOT_TOKEN=your_token
    TELEGRAM_CHAT_ID=your_chat_id
    ```

### Docker Compose (Self-hosted)

Follow the "Using Docker Compose with private images" section above to
deploy using the automatically built Docker image from GitHub Container
Registry.

------------------------------------------------------------------------

## 📩 Notifications

-   Join
-   Leave
-   Switch channels

------------------------------------------------------------------------

## 📄 License

MIT
