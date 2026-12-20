---
title: Getting started
description: Install Voz and receive your first Discord voice alert on Telegram.
---

Voz reports joins, moves and departures to Telegram. It does not record audio. The Spanish administration panel runs in the same container as the bot.

## Requirements

Use an AMD64 or ARM64 Linux host with Docker and Compose. You need permission to install a bot on Discord and a Telegram chat. [Explore the demo](../demo/) without accounts or tokens.

## Quick start

1. [Generate your Compose file](../compose/) using the defaults and save it as `docker-compose.yml` in a new directory.
2. Prepare a private data directory for the container user and start the service there.

```bash
sudo install -d -m 700 -o 10001 -g 10001 ./data
docker compose up -d --wait
curl -fsS http://127.0.0.1:8080/health
```

3. Open `http://127.0.0.1:8080` on the host. Create the administrator account. There is no default password. For remote access, open an [SSH tunnel](../devices/) first.
4. [Connect both bots](../connect/) and send a test. Join a voice channel, switch rooms and leave. Check all three messages in the history.

Create the account and set up [HTTPS](../proxy/) before exposing the service. If GHCR is unavailable, you can [build from source](../docker/).
