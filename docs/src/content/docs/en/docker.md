---
title: Docker and Compose
description: Use a published image, Docker CLI or a local build.
---

## Docker Compose

[Generate a file](../compose/) with the [latest release](../versions/) or pin an earlier tag for reproducibility. Follow the [quick start](../start/). Check changes with `docker compose config --quiet`.

## Docker CLI

Use an existing `./data` directory writable by the container user. You can replace `latest` with a specific version.

```bash
docker run -d --name voz --restart unless-stopped \
  -p 127.0.0.1:8080:8080 --mount "type=bind,source=$PWD/data,target=/data" \
  ghcr.io/argelion14/discord-voice-telegram-notifier:latest
```

## Build locally

The repository Compose file uses the local Dockerfile. Run just one instance per volume.

```bash
git clone https://github.com/argelion14/discord-voice-telegram-notifier.git
cd discord-voice-telegram-notifier
docker compose up -d --build --wait
```

For direct Python execution, install Python 3.12 and `requirements.txt`. Run `DATA_DIR=./data python discord_telegram_bot.py` in a directory writable by your user.
