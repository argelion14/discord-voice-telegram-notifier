---
title: Discord and Telegram
description: Set Discord permissions, create a Telegram bot and find the chat ID.
---

## Discord

1. Create an application in the [Developer Portal](https://discord.com/developers/applications). Generate a token under **Bot** and keep it private.
2. Under **Privileged Gateway Intents** enable **Server Members Intent**. Voz also uses guild and voice state events. Message content is unnecessary.
3. Under **Installation**, choose server installation, scope `bot` and **View Channels**. Open the link, select a server and grant access to any private rooms you want monitored.

## Telegram

Send `/newbot` to [BotFather](https://t.me/BotFather). Start a private conversation with your bot or add it to a group with write access and send `/start@YourBotName`.

Run this Python snippet in a private terminal. Input is hidden. Keep the minus sign for negative group IDs.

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
    print("Check the token, network and webhooks")
```

## Connections

Enter your credentials only in your private panel. Click **Guardar configuración** to save, then **Enviar notificación de prueba** to send a test. See [troubleshooting](../help/) if it fails.
