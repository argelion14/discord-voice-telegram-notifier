---
layout: default
title: Despliegue
lang: es
---

# 🚀 Guía de Despliegue

Aquí encontrarás diferentes opciones para desplegar el bot en la nube.

## 🚂 Railway (Recomendado)

Railway es la opción más sencilla y tiene un tier gratuito generoso.

### Paso 1: Crear Cuenta en Railway

1. Ve a [railway.app](https://railway.app)
2. Haz clic en "Start Project"
3. Conecta tu cuenta de GitHub (o crea una)

### Paso 2: Crear Proyecto

1. Haz clic en "New Project"
2. Selecciona "Deploy from GitHub Repo"
3. Autoriza Railway en GitHub
4. Selecciona el repositorio `discord-voice-telegram-notifier`

### Paso 3: Configurar Variables de Entorno

En Railway:
1. Ve a "Variables"
2. Agrega tus variables:
   - `DISCORD_BOT_TOKEN`
   - `TELEGRAM_BOT_TOKEN`
   - `TELEGRAM_CHAT_ID`

### Paso 4: Configurar el Despliegue

1. En "Settings", busca "Start Command"
2. Asegúrate de que está configurado para ejecutar el bot:
   ```
   python discord_telegram_bot.py
   ```

3. En "Deployment", selecciona el rama `main`

### Paso 5: Verificar el Despliegue

Una vez desplegado:
- Ve a "Logs" para ver la salida
- Deberías ver: "Bot conectado y listo"
- Prueba el bot enviando un usuario a un canal de voz

<div class="alert alert-info">
✅ **Ventajas de Railway:**
- Tier gratuito con $5/mes
- Despliegue automático con git push
- Escala automáticamente
- Sin tarjeta de crédito requerida para comenzar
</div>

## 🎨 Render

Render es otra opción popular con hosting gratuito.

### Paso 1: Crear Cuenta

1. Ve a [render.com](https://render.com)
2. Crea una cuenta con GitHub

### Paso 2: Crear Nuevo Servicio Web

1. Haz clic en "New +"
2. Selecciona "Web Service"
3. Conecta tu repositorio GitHub

### Paso 3: Configurar

Campos importantes:
- **Name**: discord-voice-notifier
- **Environment**: Python 3
- **Build Command**: `pip install -r requirements.txt`
- **Start Command**: `python discord_telegram_bot.py`
- **Instance Type**: Free

### Paso 4: Agregar Secrets

En la sección "Environmental Variables":
- `DISCORD_BOT_TOKEN`
- `TELEGRAM_BOT_TOKEN`
- `TELEGRAM_CHAT_ID`

### Paso 5: Desplegar

Haz clic en "Create Web Service" y espera a que se complete el despliegue.

<div class="alert alert-warning">
⚠️ **Nota Render**: El tier gratuito pone el servicio en sleep tras 15 minutos de inactividad. Para desarrollo continuo, considera un plan de pago.
</div>

## 🐳 Docker en VPS Propio

Si tienes tu propio servidor, puedes desplegar con Docker.

### Requisitos

- VPS con Docker instalado
- SSH acceso al servidor
- Conocimiento básico de terminal

### Paso 1: Conectar al VPS

```bash
ssh usuario@tu-ip-vps
```

### Paso 2: Clonar el Repositorio

```bash
cd /opt
sudo git clone https://github.com/argelion14/discord-voice-telegram-notifier.git
cd discord-voice-telegram-notifier
```

### Paso 3: Crear `.env`

```bash
sudo nano .env
```

Agrega tus variables y presiona Ctrl+X, Y, Enter para guardar.

### Paso 4: Ejecutar con Docker Compose

```bash
sudo docker-compose up -d
```

Para verificar:
```bash
sudo docker-compose logs -f
```

### Paso 5: Configurar Auto-inicio (Opcional)

Para que el bot se reinicie automáticamente después de reboots:

```bash
sudo systemctl enable docker
```

Crea un archivo systemd en `/etc/systemd/system/discord-bot.service`:

```ini
[Unit]
Description=Discord Voice Telegram Notifier
After=docker.service
Requires=docker.service

[Service]
WorkingDirectory=/opt/discord-voice-telegram-notifier
ExecStart=/usr/bin/docker-compose up -d
ExecStop=/usr/bin/docker-compose down
Restart=always

[Install]
WantedBy=multi-user.target
```

Luego:
```bash
sudo systemctl daemon-reload
sudo systemctl enable discord-bot
sudo systemctl start discord-bot
```

## ☁️ Otras Opciones

### Heroku (Deprecated)

Heroku descontinuó su tier gratuito. No se recomienda.

### Oracle Cloud Free

Oracle ofrece una VM gratuita permanente:
1. Ve a [oracle.com/cloud/free](https://www.oracle.com/cloud/free/)
2. Crea una cuenta
3. Despliega el bot usando Docker en la VM gratuita

### AWS, Google Cloud, Azure

Todas estas plataformas tienen opciones de "siempre gratuito" pero requieren:
- Configuración más compleja
- Posibles costos de datos
- Recomendadas para usuarios avanzados

## 📊 Comparación de Opciones

| Servicio | Costo | Facilidad | Uptime | Recomendado |
|----------|-------|-----------|--------|------------|
| Railway | $5/mes | ⭐⭐⭐⭐⭐ | 99.9% | ✅ |
| Render | Gratis* | ⭐⭐⭐⭐ | 95% | ✅ |
| VPS Propio | $5-10/mes | ⭐⭐ | 99% | ⭐ |
| Oracle Cloud | Gratis | ⭐⭐ | 95% | ⭐ |

*Render gratuito duerme después de inactividad

## 🔍 Monitoreo

Después de desplegar, monitorea:

- **Logs**: Revisa regularmente los logs del bot
- **Errores**: Configura alertas para errores
- **Uptime**: Usa un servicio como UptimeRobot para verificar que el bot esté activo

## 🆘 Solución de Problemas

### El bot se desconecta constantemente

- Verifica que tu token de Discord es válido
- Revisa la conexión a internet del servidor
- Aumenta el timeout en el código si es necesario

### No recibe notificaciones

- Verifica que el bot está en el servidor Discord
- Revisa que tiene permisos para ver canales de voz
- Comprueba que el chat de Telegram es válido

### Alto consumo de recursos

- Esto normalmente no debería pasar
- Si ocurre, contacta al repositorio con detalles

---

¿Desplegado correctamente? Continúa con [Ejemplos de Uso](/discord-voice-telegram-notifier/es/ejemplos.html).
