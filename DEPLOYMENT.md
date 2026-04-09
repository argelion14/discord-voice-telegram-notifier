# 🚀 Guía de Despliegue en Servidor Propio

Este documento explica cómo desplegar el bot de Discord usando Docker Compose en tu propio servidor.

## 📋 Requisitos Previos

- Docker instalado en el servidor
- Docker Compose instalado (o incluido en Docker Desktop)
- SSH acceso al servidor
- Git instalado (opcional, para clonar)
- ~500MB de espacio en disco

## 🚂 Despliegue Rápido

### Paso 1: Conectar al Servidor

```bash
ssh usuario@tu-servidor-ip
```

### Paso 2: Clonar el Repositorio

```bash
cd /opt
sudo git clone https://github.com/argelion14/discord-voice-telegram-notifier.git
cd discord-voice-telegram-notifier
```

O si prefieres descargar manualmente:
```bash
# Descarga los archivos que necesitas:
# - docker-compose.yml
# - Dockerfile
# - requirements.txt
# - discord_telegram_bot.py
# - .env.example
```

### Paso 3: Configurar Variables de Entorno

```bash
# Copiar el archivo de ejemplo
sudo cp .env.example .env

# Editar con tus tokens
sudo nano .env
```

Edita y asegúrate de que tienen estos valores:
```env
DISCORD_BOT_TOKEN=tu_token_aqui
TELEGRAM_BOT_TOKEN=tu_token_aqui
TELEGRAM_CHAT_ID=tu_chat_id
```

Presiona `Ctrl+X`, luego `Y`, y `Enter` para guardar.

### Paso 4: Iniciar el Bot

```bash
# Construir la imagen (primera vez)
sudo docker-compose build

# Iniciar en background
sudo docker-compose up -d
```

### Paso 5: Verificar que Está Funcionando

```bash
# Ver logs en tiempo real
sudo docker-compose logs -f

# Or solo verificar estado
sudo docker-compose ps
```

Deberías ver algo como:
```
CONTAINER ID   IMAGE           STATUS
xxxxx          notifier_bot    Up X seconds
```

## ✅ Verificación

1. **Prueba desde Telegram**: Únete a un canal de voz en Discord
2. **Verifica Telegram**: Deberías recibir una notificación
3. **Revisa logs**: `sudo docker-compose logs` para diagnosticar

## 🛠️ Comandos Útiles

### Ver logs del bot
```bash
sudo docker-compose logs -f
```

### Ver solo últimas líneas
```bash
sudo docker-compose logs -f --tail 50
```

### Detener el bot
```bash
sudo docker-compose down
```

### Reiniciar el bot
```bash
sudo docker-compose restart
```

### Actualizar código y reiniciar
```bash
sudo git pull origin main
sudo docker-compose up -d --build
```

### Eliminar todo (incluyendo volúmenes)
```bash
sudo docker-compose down -v
```

### Ver uso de recursos
```bash
sudo docker stats discord-voice-telegram-notifier
```

## 🔄 Auto-inicio del Bot

Para que el bot se reinicie automáticamente después de un reboot:

### Opción 1: Usar `restart: unless-stopped` (Incluido en docker-compose.yml)

Ya está configurado en el `docker-compose.yml`, así que el bot se reiniciará automáticamente.

### Opción 2: Crear un servicio systemd (Alternativa)

```bash
sudo nano /etc/systemd/system/discord-bot.service
```

Pega esto:
```ini
[Unit]
Description=Discord Voice Telegram Notifier
After=docker.service
Requires=docker.service

[Service]
Type=oneshot
WorkingDirectory=/opt/discord-voice-telegram-notifier
ExecStart=/usr/bin/docker-compose up -d
RemainAfterExit=true
ExecStop=/usr/bin/docker-compose down
Restart=always

[Install]
WantedBy=multi-user.target
```

Luego:
```bash
sudo systemctl daemon-reload
sudo systemctl enable discord-bot.service
sudo systemctl start discord-bot.service
```

## 📊 Monitoreo

### Logs Persistentes

Los logs se guardan automáticamente (últimas 3 archivos de 10MB cada uno):
```bash
# Ver en tiempo real
sudo docker-compose logs -f

# Ver logs históricos
sudo docker logs discord-voice-telegram-notifier
```

### Alertas de Errores

Si el bot falla, Docker lo reiniciará automáticamente. Para notificaciones:

```bash
# Instalar un monitor (opcional)
sudo apt-get install cronie

# Crear un script de chequeo
cat > /opt/check-bot.sh << 'EOF'
#!/bin/bash
if ! sudo docker-compose ps | grep -q "Up"; then
    echo "Bot down!" | mail -s "Discord Bot Alert" tu@email.com
fi
EOF

# Hacerlo ejecutable
chmod +x /opt/check-bot.sh

# Agregar a cron (cada 5 minutos)
(crontab -l 2>/dev/null; echo "*/5 * * * * /opt/check-bot.sh") | crontab -
```

## 🐳 Información de Docker

### Ver contenedor en ejecución
```bash
sudo docker ps
```

### Ver todos los contenedores (incluso detenidos)
```bash
sudo docker ps -a
```

### Ver imagen compilada
```bash
sudo docker images | grep notifier
```

### Eliminar imagen (si quieres recompilar)
```bash
sudo docker image rm discord-voice-telegram-notifier_discord-voice-notifier
```

## 📈 Escalabilidad

Si necesitas ejecutar múltiples instancias con diferentes configuraciones:

### Config por Servidor

**Crear archivo `.env.gaming`:**
```env
DISCORD_BOT_TOKEN=token_server_gaming
TELEGRAM_BOT_TOKEN=telegram_token
TELEGRAM_CHAT_ID=chat_gaming
DISCORD_GUILD_ID=ID_del_servidor_gaming
```

**Crear archivo `.env.work`:**
```env
DISCORD_BOT_TOKEN=token_server_trabajo
TELEGRAM_BOT_TOKEN=telegram_token
TELEGRAM_CHAT_ID=chat_trabajo
DISCORD_GUILD_ID=ID_del_servidor_trabajo
```

**Ejecutar ambas instancias:**
```bash
# Instancia para gaming
env $(cat .env.gaming) docker-compose up -d -f docker-compose.yml

# Instancia para trabajo (cambiar puerto si es necesario)
env $(cat .env.work) docker-compose -f docker-compose.yml up -d
```

## 🆘 Solución de Problemas

### El bot no inicia
```bash
# Ver error detallado
sudo docker-compose logs

# Verificar que Docker está corriendo
sudo systemctl status docker

# Reiniciar Docker
sudo systemctl restart docker
```

### "Permission denied" al ejecutar comandos
```bash
# Agrégete al grupo docker
sudo usermod -aG docker $USER

# Aplica cambio (necesitas reloginear o:)
newgrp docker
```

### Token inválido
```bash
# Editar .env de nuevo
sudo nano .env

# Reiniciar bot
sudo docker-compose restart
```

### Bot consume mucho CPU/Memoria
```bash
# Ver uso de recursos
sudo docker stats

# Los límites están en docker-compose.yml:
# limits: 1 CPU, 512MB RAM
# reservations: 0.5 CPU, 256MB RAM
```

### No recibe notificaciones
1. Verifica que el bot está en el servidor Discord
2. Verifica permisos del bot (puede ver canales de voz)
3. Revisa logs: `sudo docker-compose logs -f`
4. Verifica que tokens son correctos: `sudo nano .env`

## 🔐 Seguridad

### Buenas Prácticas

1. **Nunca commits `.env` a Git** (ya está en `.gitignore`)
2. **Usa contraseñas fuertes** para SSH
3. **Firewall**: Solo abre SSH (puerto 22)
4. **Actualiza regularmente**: `sudo apt update && sudo apt upgrade`
5. **Backups**: Guarda una copia de `.env` en lugar seguro

### Restricciones de Usuario

```bash
# Crear usuario sin shell para mayor seguridad
sudo useradd -r -s /bin/false discord-bot

# Asignar permisos
sudo chown -R discord-bot:discord-bot /opt/discord-voice-telegram-notifier
```

## 📝 Mantenimiento

### Actualizar Bot

```bash
cd /opt/discord-voice-telegram-notifier

# Pull cambios
sudo git pull origin main

# Reconstruir y reiniciar
sudo docker-compose up -d --build
```

### Limpiar Espacio

```bash
# Limpiar imágenes/contenedores no usados
sudo docker system prune

# Limpiar todo (cuidado!)
sudo docker system prune -a
```

### Rotación de Logs

Ya está configurada en `docker-compose.yml`:
- Máximo 3 archivos de log
- 10MB cada uno
- Elimina automáticamente logs viejos

## 🎯 Próximos Pasos

1. ✅ Configura `.env` con tus tokens
2. ✅ Ejecuta `sudo docker-compose up -d`
3. ✅ Verifica con `sudo docker-compose logs -f`
4. ✅ Prueba uniéndote a un canal de voz
5. ✅ Configura alertas/monitoreo (opcional)

## 📞 Soporte

Si tienes problemas:

1. Revisa los logs: `sudo docker-compose logs`
2. Verifica tokens en `.env`
3. Comprueba conexión a internet
4. Abre un issue en GitHub: https://github.com/argelion14/discord-voice-telegram-notifier/issues

---

**¡Disfruta tu bot de Discord desplegado en tu propio servidor! 🚀**
