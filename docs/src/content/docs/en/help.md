---
title: Troubleshooting
description: Diagnose Discord, Telegram, Docker and login problems.
---

## Why is Discord offline?

Check the token, enable Server Members Intent and save again. Verify channel visibility and filters. A healthy `/health` endpoint only confirms the panel and SQLite.

## Why are messages missing?

Save before testing. For 400 check the chat ID and sign. For 401 check the token. For 403 start the chat or grant write access. If `getUpdates` is empty, send a new command and check for other consumers or webhooks.

## What happens on 429?

Telegram has limited delivery. The 200-message queue and tests share the requested delay. If it exceeds 60 seconds or four attempts fail, the current message may be dropped. Restarting clears the queue.

## Why is the panel unavailable?

Run `docker compose logs --tail=50`. Check permissions, original key and admin variables. If login does not persist, check HTTPS and `COOKIE_SECURE`. After five failed attempts from one IP wait five minutes.
