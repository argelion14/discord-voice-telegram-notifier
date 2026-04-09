---
layout: default
title: Instalación
lang: es
---

# ⚙️ Guía de Instalación

## Requisitos Previos

| Requisito | Versión Mínima | Donde Obtener |
|-----------|--------|---------------|
| Python | 3.10+ | [python.org](https://www.python.org) |
| pip | 21+ | Incluido con Python |
| Git | 2.0+ | [git-scm.com](https://git-scm.com) |
| Docker (opcional) | 20.10+ | [docker.com](https://www.docker.com) |

## Opción 1: Instalación Local

### Paso 1: Clonar el Repositorio

```bash
git clone https://github.com/argelion14/discord-voice-telegram-notifier.git
cd discord-voice-telegram-notifier
```

### Paso 2: Crear Entorno Virtual (Recomendado)

```bash
# En Windows
python -m venv venv
venv\Scripts\activate

# En macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### Paso 3: Instalar Dependencias

```bash
pip install -r requirements.txt
```

Las dependencias incluyen:
- `discord.py==2.3.2` - Bot de Discord
- `python-dotenv==1.0.1` - Manejo de variables de entorno
- `aiohttp==3.13.3` - Cliente HTTP asincrónico

### Paso 4: Configurar Variables de Entorno

```bash
# Copiar el archivo de ejemplo
cp .env.example .env

# O en Windows:
copy .env.example .env
```

Edita el archivo `.env` con tus credenciales (ver [Configuración](/discord-voice-telegram-notifier/es/configuracion.html)):

```env
DISCORD_BOT_TOKEN=tu_token_discord_aqui
TELEGRAM_BOT_TOKEN=tu_token_telegram_aqui
TELEGRAM_CHAT_ID=tu_chat_id_aqui
```

### Paso 5: Ejecutar el Bot

```bash
python discord_telegram_bot.py
```

Deberías ver en la consola:
```
Iniciando bot...
Bot conectado y listo para enviar notificaciones
```

## Opción 2: Instalación con Docker

### Requisitos
- Docker instalado y ejecutándose
- `docker-compose` (incluido en Docker Desktop)

### Paso 1: Preparar archivos

```bash
git clone https://github.com/argelion14/discord-voice-telegram-notifier.git
cd discord-voice-telegram-notifier
```

### Paso 2: Crear archivo `.env`

```bash
# Copiar y luego editar
copy .env.example .env
```

### Paso 3: Ejecutar con docker-compose

```bash
docker-compose up -d
```

Para ver los logs:
```bash
docker-compose logs -f
```

Para detener el bot:
```bash
docker-compose down
```

## Verificar la Instalación

Después de iniciar el bot, deberías ver mensajes como:

```
[2024-01-15 10:30:45] INFO: Bot conectado como @MiBot#1234
[2024-01-15 10:30:46] INFO: Esperando eventos de voz...
```

Para verificar completamente, realiza una prueba:
1. Únete a un canal de voz en Discord
2. Revisa tu chat de Telegram
3. Deberías recibir una notificación

## Solución de Problemas

### Error: "ModuleNotFoundError: No module named 'discord'"

```bash
# Reinstala las dependencias
pip install -r requirements.txt
```

### Error: "Invalid token provided"

- Verifica que tu archivo `.env` contiene tokens válidos
- Revisa [Configuración](/discord-voice-telegram-notifier/es/configuracion.html) para obtener tokens correctamente

### Error: "Bot is not in the server"

- Agrega el bot a tu servidor de Discord a través del URL de invitación
- Verifica los permisos del bot

### El bot se detiene después de iniciar

- Revisa los logs para mensajes de error
- Verifica que todas las variables de entorno estén correctas

---

¿Tenemos todo listo? Continúa con la [Configuración](/discord-voice-telegram-notifier/es/configuracion.html) para obtener tus tokens.
