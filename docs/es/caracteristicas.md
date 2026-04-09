---
layout: default
title: Características
lang: es
---

# ✨ Características del Bot

## 🔔 Notificaciones en Tiempo Real

El bot monitorea continuamente los canales de voz y envía notificaciones a Telegram de manera instantánea cuando:

### Alguien se une a un canal de voz
Recibirás un mensaje similar a:
```
👤 Juan se unió a #general-voice
```

### Alguien abandona un canal de voz
```
👤 Juan abandonó #general-voice
```

### Alguien cambia de canal de voz
```
👤 Juan cambió de #general-voice a #gaming
```

## 🎯 Filtros Opcionales

Puedes crear múltiples instancias del bot con diferentes configuraciones:

- **Por servidor**: Monitorea solo servidores específicos
- **Por usuario**: Notifica solo cambios de usuarios específicos
- **Combinados**: Combina múltiples filtros para máxima flexibilidad

## ⚡ Arquitectura Asincrónica

El bot está construido con tecnologías asincrónicas modernas:

- **discord.py** - Framework asincrónico para Discord
- **aiohttp** - Cliente HTTP asincrónico para Telegram
- **asyncio** - Soporte nativo de operaciones concurrentes

Esto significa que el bot puede manejar múltiples eventos simultáneamente sin bloqueos.

## 🔒 Seguridad de Primera Clase

- **Tokens en variables de entorno** - Nunca se guardan en código
- **Validación al iniciar** - El bot verifica que todos los tokens sean válidos antes de ejecutarse
- **Sin hardcoding** - Todas las configuraciones son externas

## 🐳 Listo para Docker y la Nube

Incluye:

- **Dockerfile** oficial - Basado en Python 3.11 slim
- **docker-compose.yml** - Para desarrollo local rápido
- **GitHub Actions** - Construcción automática de imágenes in ghcr.io
- **Soporte Railway** - Modo worker preconfigurado

## 📊 Información Incluida en las Notificaciones

Cada notificación incluye:

- ✅ Nombre del usuario
- ✅ Nombre del canal de voz
- ✅ Nombre del servidor (Discord)
- ✅ Timestamp del evento
- ✅ Emoji descriptivo del tipo de evento

## 🎨 Notificaciones Personalizables

Aunque el bot viene con mensajes por defecto, puedes personalizar:

- Formato de los mensajes
- Canales de Telegram destino
- Qué eventos notificar

## 📈 Rendimiento

- **Lightweight** - Consumo mínimo de recursos
- **Eficiente** - Usa eventos, no polling
- **Escalable** - Puede manejar servidores grandes sin problemas

## 🌐 Completamente de Código Abierto

- Repositorio públicamente disponible en GitHub
- Código bien documentado y siguiendo PEP 8
- Contribuciones bienvenidas
- Licencia MIT

---

¿Listo para instalar el bot? Continúa con la [Guía de Instalación](/discord-voice-telegram-notifier/es/instalacion.html).
