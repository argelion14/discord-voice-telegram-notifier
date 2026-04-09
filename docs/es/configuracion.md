---
layout: default
title: Configuración
lang: es
---

# 🔑 Configuración del Bot

## Obtener Tokens y Credenciales

Necesitas tres elementos clave:

1. **Token de Bot de Discord**
2. **Token de Bot de Telegram**
3. **ID del Chat de Telegram**

### 1️⃣ Token de Bot de Discord

#### Paso 1: Ir al Developer Portal

Accede a [Discord Developer Portal](https://discord.com/developers/applications)

#### Paso 2: Crear una Nueva Aplicación

- Haz clic en "New Application"
- Dale un nombre (ej: "Voice Telegram Notifier")
- Acepta los términos y crea

#### Paso 3: Ir a la Sección de Bot

- En el menú izquierdo, selecciona "Bot"
- Haz clic en "Add Bot"

#### Paso 4: Copiar el Token

- En la sección "TOKEN", haz clic en "Copy"
- Este es tu `DISCORD_BOT_TOKEN`

<div class="alert alert-warning">
⚠️ **Importante**: Nunca compartas este token. Si lo haces accidentalmente, regenerarlo inmediatamente en el Developer Portal.
</div>

#### Paso 5: Configurar Permisos del Bot

En la sección "OAuth2 > Scopes":
- Selecciona: `bot`

En "OAuth2 > Bot Permissions":
- Selecciona: `Read Messages`
- Selecciona: `View Channels`

#### Paso 6: Agregar el Bot a tu Servidor

1. Copia el URL generado bajo "OAuth2 > Scopes" (con `bot` seleccionado)
2. Abre el URL en tu navegador
3. Selecciona tu servidor Discord
4. Autoriza los permisos

### 2️⃣ Token de Bot de Telegram

#### Paso 1: Crear un Bot en Telegram

1. Abre Telegram
2. Busca `@BotFather`
3. Inicia una conversación con `/start`
4. Envía el comando `/newbot`

#### Paso 2: Seguir las Instrucciones

BotFather te pedirá:
- **Nombre del bot**: Ej: "Discord Voice Notifier"
- **Username del bot**: Ej: "discord_voice_bot"

#### Paso 3: Copiar el Token

BotFather te enviará un token similar a:
```
123456789:ABCdefGHIjklmnoPQRstuvwxyz
```

Este es tu `TELEGRAM_BOT_TOKEN`.

<div class="alert alert-warning">
⚠️ **Importante**: Este token es secreto. No lo compartas públicamente.
</div>

### 3️⃣ ID del Chat de Telegram

#### Opción A: Usando un Chat de Grupo

1. Invita tu bot a un grupo de Telegram
2. Da cualquier mensaje al bot (ej: `/start`)
3. Abre este URL en tu navegador:
```
https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/getUpdates
```
Reemplaza `{TELEGRAM_BOT_TOKEN}` con tu token

4. Busca en la respuesta JSON la sección `"chat"` y copia el `"id"`
5. Este es tu `TELEGRAM_CHAT_ID`

#### Opción B: Usando un Chat Privado

1. Escribe un mensaje a tu bot en privado
2. Ejecuta el URL anterior
3. Busca el campo `"from"` y copia el `"id"`

**Nota**: Para chats de grupo, el ID será negativo (ej: `-123456789`)

### Archivo `.env`

Una vez tengas los tres tokens, crea un archivo `.env` en la raíz del proyecto:

```env
# Token del Bot de Discord
DISCORD_BOT_TOKEN=123456789:ABCdefGHIjklmnoPQRstuvwxyz

# Token del Bot de Telegram
TELEGRAM_BOT_TOKEN=1234567890:ABCdefghijklmnopqrstuvwxyzABCdefghijk

# ID del Chat de Telegram (puede ser privado o grupo)
TELEGRAM_CHAT_ID=-123456789
```

<div class="alert alert-info">
ℹ️ **Tip**: Puedes tener múltiples archivos `.env` para diferentes configuraciones (servidores, usuarios, etc.) y cambiar entre ellos.
</div>

## Variables de Entorno Opcionales

Además de las tres variables requeridas, puedes configurar:

### `DISCORD_GUILD_ID` (Opcional)

Limita el bot a notificar solo sobre un servidor específico:

```env
DISCORD_GUILD_ID=1234567890
```

Para obtener el ID del servidor:
1. Habilita "Modo de Desarrollador" en Discord (Configuración > Avanzado)
2. Haz clic derecho en el servidor
3. Selecciona "Copiar ID del servidor"

### `DISCORD_USER_ID` (Opcional)

Notifica solo los cambios de un usuario específico:

```env
DISCORD_USER_ID=9876543210
```

### Filtros Múltiples

Puedes ejecutar varias instancias del bot con diferentes configuraciones de filtro editando los archivos de configuración.

## Validación de Configuración

El bot validará automáticamente tu configuración al iniciar:

```
✅ Discord Token válido
✅ Telegram Token válido
✅ Chat de Telegram válido
✅ Configuración lista
```

Si hay algún error, el bot te mostrará un mensaje descriptivo.

## Seguridad

<div class="alert alert-info">
**Buenas prácticas de seguridad:**

- ✅ Usa un archivo `.env` local, no comitas al repositorio
- ✅ Regenera tokens si los compartes accidentalmente
- ✅ Usa chatsa privados en Telegram si es posible
- ✅ Revisa regularmente permisos del bot en Discord
</div>

---

¿Ya tienes tus tokens configurados? Continúa con la [Guía de Instalación](/discord-voice-telegram-notifier/es/instalacion.html).
