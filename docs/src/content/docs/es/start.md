---
title: Primeros pasos
description: Instala Voz y recibe tu primer aviso en Telegram desde un servidor de Discord.
---

Voz escucha los cambios de canal de Discord y envía un mensaje a Telegram cuando alguien entra, se mueve o sale. No graba audio. El panel de administración está en español y corre en el mismo contenedor.

## Antes de empezar

Necesitas un equipo Linux AMD64 o ARM64 con Docker y Compose, permisos para instalar el bot en Discord y un chat de Telegram. Puedes [explorar la demo](../demo/) sin cuentas ni tokens.

## Arranque rápido

1. [Genera tu Compose](../compose/) y guarda el archivo como `docker-compose.yml` en una carpeta nueva. Deja los valores predeterminados para esta guía.
2. Arranca el servicio en esa carpeta. El montaje bind conecta `./data` con `/data`. El usuario del contenedor debe poder escribir en la ruta elegida.

```bash
docker compose up -d --wait
curl -fsS http://127.0.0.1:8080/health
```

3. Abre `http://127.0.0.1:8080` en el equipo anfitrión y crea el administrador. No hay contraseña predeterminada. Si estás en otro equipo, abre primero un [túnel SSH](../devices/).
4. [Conecta los dos bots](../connect/) y envía una prueba. Entra en un canal, cambia de sala y sal. Comprueba los tres mensajes en el historial.

**Antes de exponer el servicio**, crea la cuenta y configura [HTTPS](../proxy/). Si la descarga de GHCR falla, puedes [compilar desde el código](../docker/).
