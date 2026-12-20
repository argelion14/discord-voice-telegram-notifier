---
title: Discord y Telegram
description: Configura los permisos de Discord, crea un bot en Telegram y encuentra el ID del chat.
---

## Discord

1. En [Developer Portal](https://discord.com/developers/applications), crea una aplicación. En **Bot** genera un token y guárdalo de forma privada.
2. En **Privileged Gateway Intents** activa **Server Members Intent**. Voz también usa los eventos de servidores y estados de voz. No necesita leer mensajes.
3. En **Installation** selecciona instalación en servidor, ámbito `bot` y permiso **View Channels**. Abre el enlace y elige tu servidor. Comprueba que pueda ver las salas privadas que quieres vigilar.

## Telegram

Abre [BotFather](https://t.me/BotFather), envía `/newbot` y sigue sus instrucciones. En privado pulsa **Iniciar** en el chat del bot. En un grupo añade el bot con permiso de escritura y envía `/start@NombreDelBot`.

Ejecuta este ejemplo con Python en una terminal privada. El token se introduce sin eco. Conserva el signo negativo si el ID es de grupo.

```python
import getpass, json, urllib.request
token = getpass.getpass("Token ")
try:
    with urllib.request.urlopen(f"https://api.telegram.org/bot{token}/getUpdates", timeout=10) as r:
        for update in json.load(r)["result"]:
            chat = update.get("message", {}).get("chat")
            if chat:
                print(chat["id"], chat["type"])
except (OSError, ValueError, KeyError):
    print("Revisa el token, la conexión y los webhooks")
```

## Conexiones

Pega los tokens y el ID únicamente en tu panel privado. Pulsa **Guardar configuración** y **Enviar notificación de prueba**. Si no llega el mensaje, revisa [errores habituales](../help/).
