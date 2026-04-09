---
layout: default
title: Features
lang: en
---

# ✨ Bot Features

## 🔔 Real-Time Notifications

The bot continuously monitors voice channels and sends instant Telegram notifications when:

### Someone joins a voice channel
You'll receive a message like:
```
👤 John joined #general-voice
```

### Someone leaves a voice channel
```
👤 John left #general-voice
```

### Someone switches voice channels
```
👤 John switched from #general-voice to #gaming
```

## 🎯 Optional Filters

You can create multiple bot instances with different configurations:

- **By Server**: Monitor only specific servers
- **By User**: Get notifications only for specific users
- **Combined**: Mix multiple filters for maximum flexibility

## ⚡ Asynchronous Architecture

The bot is built with modern asynchronous technologies:

- **discord.py** - Asynchronous framework for Discord
- **aiohttp** - Asynchronous HTTP client for Telegram
- **asyncio** - Native support for concurrent operations

This means the bot can handle multiple events simultaneously without blocking.

## 🔒 Security First

- **Tokens in Environment Variables** - Never stored in code
- **Validation on Startup** - Bot verifies all tokens are valid before running
- **No Hardcoding** - All configuration is external

## 🐳 Docker and Cloud Ready

Includes:

- **Official Dockerfile** - Based on Python 3.11 slim
- **docker-compose.yml** - For quick local development
- **GitHub Actions** - Automatic image building to ghcr.io
- **Railway Support** - Pre-configured worker mode

## 📊 Notification Information

Each notification includes:

- ✅ Username
- ✅ Voice channel name
- ✅ Server (Discord) name
- ✅ Event timestamp
- ✅ Descriptive emoji for event type

## 🎨 Customizable Notifications

While the bot comes with default messages, you can customize:

- Message format
- Telegram channels to send to
- Which events to notify

## 📈 Performance

- **Lightweight** - Minimal resource consumption
- **Efficient** - Uses events, not polling
- **Scalable** - Can handle large servers without issues

## 🌐 Fully Open Source

- Publicly available repository on GitHub
- Well-documented code following PEP 8
- Contributions welcome
- MIT License

---

Ready to install the bot? Continue with the [Installation Guide](/discord-voice-telegram-notifier/en/installation.html).
