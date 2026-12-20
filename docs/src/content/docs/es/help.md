---
title: Preguntas frecuentes
description: Diagnostica errores de Discord, Telegram, Docker y el panel web.
---

## ¿Por qué aparece Discord desconectado?

Revisa el token, activa Server Members Intent y vuelve a guardar. Comprueba los permisos de visibilidad y las listas de canales. El estado correcto de `/health` solo confirma el panel y SQLite.

## ¿Por qué no recibo mensajes?

Guarda antes de probar. Para un 400 revisa el ID y su signo. Para un 401 comprueba el token. Para un 403 inicia el chat o concede permisos al bot. Si `getUpdates` está vacío, envía un comando nuevo y revisa otros consumidores o webhooks.

## ¿Qué pasa con un 429?

Telegram ha limitado los envíos. La cola de 200 avisos y las pruebas esperan el intervalo solicitado. Si supera 60 segundos o se agotan cuatro intentos puede perderse el mensaje actual. La cola no sobrevive al reinicio.

## ¿Por qué falla el panel?

Ejecuta `docker compose logs --tail=50`. Revisa permisos, clave original y variables de administrador. Si el navegador no mantiene la sesión, verifica HTTPS y `COOKIE_SECURE`. Tras cinco intentos fallidos desde la misma IP espera cinco minutos.
