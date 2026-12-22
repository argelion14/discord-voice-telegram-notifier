---
title: Docker y Compose
description: Instala la imagen publicada, utiliza Docker CLI o compila el repositorio.
---

## Docker Compose

[Genera un archivo](../compose/) con la versión de [la última release](../versions/) o fija un tag anterior para reproducir una instalación. Sigue el [arranque rápido](../start/). Usa `docker compose config --quiet` antes de aplicar cambios.

## Docker CLI

Usa una carpeta `./data` existente en la que pueda escribir el usuario del contenedor. Puedes sustituir `latest` por una versión concreta.

```bash
docker run -d --name voz --restart unless-stopped \
  -p 127.0.0.1:8080:8080 --mount "type=bind,source=$PWD/data,target=/data" \
  ghcr.io/argelion14/discord-voice-telegram-notifier:latest
```

## Compilar localmente

El Compose del repositorio usa el Dockerfile local. Ejecuta una única instancia por volumen.

```bash
git clone https://github.com/argelion14/discord-voice-telegram-notifier.git
cd discord-voice-telegram-notifier
docker compose up -d --build --wait
```

Si usas Python directamente necesitas Python 3.12 y `requirements.txt`. Ejecuta `DATA_DIR=./data python discord_telegram_bot.py` en un directorio con permisos de escritura para tu usuario.
