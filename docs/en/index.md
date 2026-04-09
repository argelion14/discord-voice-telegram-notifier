---
layout: default
title: Discord Voice Telegram Notifier
lang: en
---

<div class="hero">
  <h1>🤖 Discord Voice Telegram Notifier</h1>
  <p>A Discord bot that sends automatic Telegram notifications when there's activity in voice channels</p>
  <a href="/discord-voice-telegram-notifier/en/features.html" class="btn">Learn More</a>
  <a href="https://github.com/argelion14/discord-voice-telegram-notifier" target="_blank" class="btn btn-secondary">View on GitHub</a>
</div>

## 🎯 What is it?

**Discord Voice Telegram Notifier** is a Discord bot that continuously monitors your server's voice channels and sends you Telegram notifications whenever:

- ✅ A user joins a voice channel
- ✅ A user leaves a voice channel
- ✅ A user switches voice channels

Perfect for staying aware of your community's activity without spending all day on Discord.

## 🚀 Quick Start

### Prerequisites
- Python 3.10 or higher
- Discord bot token
- Telegram bot token
- Telegram chat ID

### Local Installation

```bash
# Clone the repository
git clone https://github.com/argelion14/discord-voice-telegram-notifier.git
cd discord-voice-telegram-notifier

# Install dependencies
pip install -r requirements.txt

# Create .env file with your tokens
cp .env.example .env
# Edit .env with your credentials

# Run the bot
python discord_telegram_bot.py
```

### With Docker

```bash
docker-compose up -d
```

## ✨ Main Features

- 🔔 **Real-Time Notifications** - Get updates instantly
- 🎯 **Optional Filters** - Limit to specific servers or users
- ⚡ **Asynchronous** - Built with `aiohttp` and `discord.py` for maximum performance
- 🔒 **Secure** - Safe token handling through environment variables
- 🐳 **Docker Ready** - Container ready for Railway, Render, or your own VPS
- 📝 **Easy Configuration** - Just environment variables, no complex configs

## 📚 Documentation

Choose a topic:

<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 1.5rem; margin-top: 2rem;">
  <a href="/discord-voice-telegram-notifier/en/features.html" class="card" style="text-decoration: none; color: inherit;">
    <h3>✨ Features</h3>
    <p>Learn about all the bot's capabilities and what it can do for you</p>
  </a>
  
  <a href="/discord-voice-telegram-notifier/en/installation.html" class="card" style="text-decoration: none; color: inherit;">
    <h3>⚙️ Installation</h3>
    <p>Step-by-step guide to install the bot locally or with Docker</p>
  </a>

  <a href="/discord-voice-telegram-notifier/en/configuration.html" class="card" style="text-decoration: none; color: inherit;">
    <h3>🔑 Configuration</h3>
    <p>How to get your tokens and configure environment variables</p>
  </a>

  <a href="/discord-voice-telegram-notifier/en/deployment.html" class="card" style="text-decoration: none; color: inherit;">
    <h3>🚀 Deployment</h3>
    <p>Deploy the bot on Railway, Render, or your own server</p>
  </a>

  <a href="/discord-voice-telegram-notifier/en/examples.html" class="card" style="text-decoration: none; color: inherit;">
    <h3>📖 Examples</h3>
    <p>Use cases and examples of how to use the bot</p>
  </a>

  <a href="https://github.com/argelion14/discord-voice-telegram-notifier" class="card" style="text-decoration: none; color: inherit;" target="_blank">
    <h3>💻 Source Code</h3>
    <p>Explore the code on GitHub and contribute to the project</p>
  </a>
</div>

## 🤝 Contributions

Do you have ideas to improve the bot? Contributions are welcome. Check [CONTRIBUTING.md](https://github.com/argelion14/discord-voice-telegram-notifier/blob/main/CONTRIBUTING.md) for more details.

## 📄 License

This project is licensed under the MIT License. See [LICENSE](https://github.com/argelion14/discord-voice-telegram-notifier/blob/main/LICENSE) for more details.

## 🔐 Security

For security and vulnerability information, see [SECURITY.md](https://github.com/argelion14/discord-voice-telegram-notifier/blob/main/SECURITY.md).
