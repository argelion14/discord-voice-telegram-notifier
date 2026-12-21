---
name: voz-avisos
description: Diagnostica o modifica avisos de voz de Discord a Telegram en Voz. Úsala ante mensajes ausentes, repetidos o tardíos, filtros, plantillas, reconexión de Discord y límites de Telegram.
---

# Seguir un aviso de extremo a extremo

Localiza el primer punto donde el evento deja de avanzar. Usa nombres e IDs ficticios y conserva las credenciales fuera de los informes.

## Aislar el fallo

- Si el panel está disponible pero Discord figura desconectado, comprueba los intents de `VoiceBot.run` en `app/bot.py`. Tras habilitar Server Members Intent, guardar el mismo token debe reactivar una tarea finalizada sin duplicar una activa. Revisa también `SMOKE_TEST`.
- Si la prueba de Telegram funciona pero faltan eventos, compara `before.channel` y `after.channel`. Reproduce la decisión con `notification` antes de investigar la red. Una prueba manual omite los filtros y el antirrebote.
- Si también falla el envío directo, revisa el estado HTTP y el destino guardado. Simula las respuestas de `aiohttp` en `app/telegram.py`. El historial registra envíos correctos. Un historial vacío por sí solo no demuestra que falte el evento.

## Casos que distinguen las causas

| Caso | Resultado esperado |
| --- | --- |
| Mismo canal, cambia el micrófono | Ningún aviso |
| Traslado con un extremo vigilado | Un traslado con origen y destino |
| Cualquiera de los extremos ignorado | Ningún aviso, aunque el otro esté vigilado |
| Entrada, salida y nueva entrada dentro del intervalo | Se suprime la segunda entrada. La salida tiene otra clave |
| HTTP 429 largo o en el cuarto intento | El envío siguiente respeta el tiempo restante, incluso si es una prueba |
| Cambio de chat mientras la cola espera | Los mensajes del destino anterior no se reenvían al nuevo |

Para plantillas contrasta `app/config.py` y `docs/src/tools/messages.mjs`. Sustituye solo las variables admitidas y evita reinterpretar llaves dentro de nombres.

Ejecuta desde la raíz `python -m pytest -q tests/test_app.py -k "events or retry or rate_limit or reconnect or intent"`. Si cambias la simulación, ejecuta también `npm test` desde `docs/`. Indica qué parte de la ruta se comprobó y qué quedó simulado. No envíes mensajes reales salvo que el usuario lo solicite.
