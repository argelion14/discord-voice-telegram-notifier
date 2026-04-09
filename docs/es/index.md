---
layout: default
title: Discord Voice Telegram Notifier
lang: es
---

<div class="hero">
  <h1>🤖 Discord Voice Telegram Notifier</h1>
  <p>Un bot de Discord que envía notificaciones automáticas a Telegram cuando hay actividad en canales de voz</p>
  <a href="/discord-voice-telegram-notifier/es/caracteristicas.html" class="btn">Conoce más</a>
  <a href="https://github.com/argelion14/discord-voice-telegram-notifier" target="_blank" class="btn btn-secondary">Ver en GitHub</a>
</div>

## 🎯 ¿Qué es?

**Discord Voice Telegram Notifier** es un bot de Discord que monitoreapermanentemente los canales de voz de tu servidor y te envía notificaciones a Telegram cada vez que:

- ✅ Un usuario se une a un canal de voz
- ✅ Un usuario abandona un canal de voz
- ✅ Un usuario cambia de canal de voz

Perfecto para estar atento a la actividad de tu comunidad sin estar todo el día en Discord.

## 🚀 Inicio Rápido

### Requisitos Previos
- Python 3.10 o superior
- Token de bot de Discord
- Token de bot de Telegram
- ID del chat de Telegram

### Instalación Local

```bash
# Clonar el repositorio
git clone https://github.com/argelion14/discord-voice-telegram-notifier.git
cd discord-voice-telegram-notifier

# Instalar dependencias
pip install -r requirements.txt

# Crear archivo .env con tus tokens
cp .env.example .env
# Editar .env con tus credenciales

# Ejecutar el bot
python discord_telegram_bot.py
```

### Con Docker

```bash
docker-compose up -d
```

## ✨ Características Principales

- 🔔 **Notificaciones en Tiempo Real** - Recibe actualizaciones instantáneamente
- 🎯 **Filtros Opcionales** - Puedes limitar a servidores o usuarios específicos
- ⚡ **Asincrónico** - Mediante `aiohttp` y `discord.py` para máximo rendimiento
- 🔒 **Seguro** - Manejo seguro de tokens mediante variables de entorno
- 🐳 **Docker Ready** - Contenedor listo para Railway, Render o tu propio VPS
- 📝 **Fácil Configuración** - Solo variables de entorno, nada de archivos complicados

## 📚 Documentación

Selecciona un tema:

<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 1.5rem; margin-top: 2rem;">
  <a href="/discord-voice-telegram-notifier/es/caracteristicas.html" class="card" style="text-decoration: none; color: inherit;">
    <h3>✨ Características</h3>
    <p>Conoce todas las capacidades del bot y qué puede hacer por ti</p>
  </a>
  
  <a href="/discord-voice-telegram-notifier/es/instalacion.html" class="card" style="text-decoration: none; color: inherit;">
    <h3>⚙️ Instalación</h3>
    <p>Guía paso a paso para instalar el bot localmente o con Docker</p>
  </a>

  <a href="/discord-voice-telegram-notifier/es/configuracion.html" class="card" style="text-decoration: none; color: inherit;">
    <h3>🔑 Configuración</h3>
    <p>Cómo obtener tus tokens y configurar las variables de entorno</p>
  </a>

  <a href="/discord-voice-telegram-notifier/es/despliegue.html" class="card" style="text-decoration: none; color: inherit;">
    <h3>🚀 Despliegue</h3>
    <p>Deploya el bot en Railway, Render, o tu propio servidor</p>
  </a>

  <a href="/discord-voice-telegram-notifier/es/ejemplos.html" class="card" style="text-decoration: none; color: inherit;">
    <h3>📖 Ejemplos</h3>
    <p>Casos de uso y ejemplos de cómo utilizar el bot</p>
  </a>

  <a href="https://github.com/argelion14/discord-voice-telegram-notifier" class="card" style="text-decoration: none; color: inherit;" target="_blank">
    <h3>💻 Código Fuente</h3>
    <p>Explora el código en GitHub y contribuye al proyecto</p>
  </a>
</div>

## 🤝 Contribuciones

¿Tienes ideas para mejorar el bot? Las contribuciones son bienvenidas. Consulta [CONTRIBUTING.md](https://github.com/argelion14/discord-voice-telegram-notifier/blob/main/CONTRIBUTING.md) para más detalles.

## 📄 Licencia

Este proyecto está bajo la licencia MIT. Consulta [LICENSE](https://github.com/argelion14/discord-voice-telegram-notifier/blob/main/LICENSE) para más detalles.

## 🔐 Seguridad

Para información sobre seguridad y vulnerabilidades, consulta [SECURITY.md](https://github.com/argelion14/discord-voice-telegram-notifier/blob/main/SECURITY.md).
