---
layout: default
title: Ejemplos
lang: es
---

# 📖 Ejemplos y Casos de Uso

## 💼 Casos de Uso Comunes

### Comunidades/Servidores de Gaming

**Situación**: Tu comunidad juega en diferentes juegos a diferentes horas.

**Solución**: Ejecuta el bot para saber cuándo hay gente conectada sin estar todo el día en Discord.

**Beneficio**: Nunca te pierdes una sesión de grupo.

```env
# Bot en el servidor gaming
DISCORD_BOT_TOKEN=token_aqui
TELEGRAM_BOT_TOKEN=token_aqui
TELEGRAM_CHAT_ID=tu_chat_id
```

### Equipos de Trabajo Remoto

**Situación**: Tu equipo tiene reuniones de voz improvisadas y quieres estar enterado.

**Solución**: El bot notifica cuando alguien crea o se une a un canal de reunión.

**Beneficio**: No te pierdes reuniones importantes.

### Servidores de Educación

**Situación**: Administras clases virtuales en Discord.

**Solución**: Configura el bot para notificar cuando los estudiantes se conectan a las sesiones de voz.

**Beneficio**: Puedes verificar asistencia mediante notificaciones en Telegram.

### Monitoreo de Comunidad

**Situación**: Administras un servidor grande y quieres monitorear la actividad.

**Solución**: Canaliza todas las notificaciones a un canal privado en Telegram.

**Beneficio**: Panel de control de tu servidor en un solo lugar.

## 🔧 Ejemplos de Configuración

### Ejemplo 1: Bot Básico

El ejemplo más simple - notifica todos los eventos de voz:

```env
DISCORD_BOT_TOKEN=123456789:ABCdef...
TELEGRAM_BOT_TOKEN=1234567890:ABCdef...
TELEGRAM_CHAT_ID=987654321
```

**Resultado**: Recibirás todas las notificaciones de voz del servidor.

### Ejemplo 2: Filtro por Servidor

Monitorea solo un servidor específico:

```env
DISCORD_BOT_TOKEN=tu_token
TELEGRAM_BOT_TOKEN=tu_token
TELEGRAM_CHAT_ID=tu_chat
DISCORD_GUILD_ID=12345678  # ID del servidor a monitorear
```

**Resultado**: Solo notificaciones del servidor especificado.

### Ejemplo 3: Notificar a Múltiples Chats

Ejecuta múltiples instancias del bot con diferentes valores de `TELEGRAM_CHAT_ID`:

**Archivo `.env.production`**:
```env
DISCORD_BOT_TOKEN=token
TELEGRAM_BOT_TOKEN=token
TELEGRAM_CHAT_ID=1111111111  # Canal principal
```

**Archivo `.env.backup`**:
```env
DISCORD_BOT_TOKEN=token
TELEGRAM_BOT_TOKEN=token
TELEGRAM_CHAT_ID=2222222222  # Backup/logging
```

Ejecuta ambas:
```bash
DISCORD_BOT_TOKEN=... TELEGRAM_BOT_TOKEN=... TELEGRAM_CHAT_ID=... python bot.py &
DISCORD_BOT_TOKEN=... TELEGRAM_BOT_TOKEN=... TELEGRAM_CHAT_ID=... python bot.py &
```

## 📱 Ejemplos de Notificaciones

Así se ven las notificaciones reales en Telegram:

### Cuando alguien se une

```
👤 Juan se unió a #gaming
Servidor: Mi Comunidad
Hora: 10:30 AM
```

### Cuando alguien abandona

```
👤 María abandonó #reunión
Servidor: Equipo Trabajo
Hora: 11:45 AM
```

### Cambio de canal

```
👤 Carlos cambió de #chat-general a #llamada-importante
Servidor: Mi Comunidad
Hora: 02:15 PM
```

## 🎯 Flujo de Trabajo Completo

### Paso 1: Configuración Inicial

```bash
git clone https://github.com/argelion14/discord-voice-telegram-notifier.git
cd discord-voice-telegram-notifier
pip install -r requirements.txt
cp .env.example .env
# Edita .env con tus tokens
```

### Paso 2: Prueba Local

```bash
python discord_telegram_bot.py
```

### Paso 3: Verificar en Telegram

1. Únete a un canal de voz en Discord (donde tiene acceso el bot)
2. Revisa tu chat de Telegram
3. Deberías recibir una notificación en segundos

### Paso 4: Despliegue

```bash
# Si usas Railway/Render, simplemente haz git push
git add .
git commit -m "Configuración para despliegue"
git push origin main
```

### Paso 5: Monitoreo Continuo

- Accede a los logs del servicio
- Verifica que los eventos se están capturando
- Prueba ocasionalmente el bot uniéndote a canales de voz

## 💡 Tips y Trucos

### Automatizar Notificaciones

Puedes crear scripts que ejecuten automáticamente el bot en el arranque:

**En Linux/Mac**, agrega a `crontab`:
```
@reboot /home/usuario/mi-bot/start.sh
```

### Registrar Eventos

Modifica el bot para que guarde un registro de eventos:

```python
# En tu instancia de bot
with open('voice_events.log', 'a') as f:
    f.write(f"{user} joined {channel} at {timestamp}\n")
```

### Integración con Otras Herramientas

Puedes enviar notificaciones a múltiples destinos:
- Discord (webhook)
- Slack (webhook)
- Discord (este bot)
- Telegram (este bot)

### Filtros Avanzados

Crea diferentes perfiles según criterios:
- Hora del día
- Canal específico
- Usuario específico
- Servidor específico

## 🐛 Depuración

Si algo no funciona:

### Habilitar Logs Detallados

Modifica el bot para más verbosidad:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Verificar Tokens

Usa la API directamente:

```bash
# Discord
curl -X GET https://discord.com/api/v10/users/@me \
  -H "Authorization: Bot {token}"

# Telegram
curl https://api.telegram.org/bot{token}/getMe
```

### Probar Webhook de Telegram

```bash
curl -X POST https://api.telegram.org/bot{token}/sendMessage \
  -d "chat_id={chat_id}&text=Prueba"
```

---

¿Necesitas más ayuda? Revisa el [repositorio en GitHub](https://github.com/argelion14/discord-voice-telegram-notifier/issues) para reportar problemas.
