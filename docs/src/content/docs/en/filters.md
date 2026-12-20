---
title: Filters and templates
description: Choose which people, channels and events appear in messages.
---

## Who to monitor

Enable Discord developer mode to copy numeric IDs. Separate IDs with commas or spaces. Empty lists allow all values. A move needs at least one watched endpoint. Ignoring either endpoint suppresses the event. You can exclude users and bots.

## When to send

Enable joins, departures and moves independently. Muting a microphone does not trigger an alert. The default cooldown is 10 seconds per server, user and event type. Set it to 0 to disable it. Silent delivery disables Telegram sound.

## Alert text

Try the variables in the [simulator](../simulator/).

- `{user}` and `{guild}` give the display name and server.
- `{channel}` is the destination or the origin when leaving.
- `{from_channel}` and `{to_channel}` are empty for missing endpoints.
- `{time}` uses an IANA zone such as `Europe/Madrid` and a format like `%d/%m/%Y %H:%M:%S`.

Templates allow 2000 plain text characters. Messages are limited to 4096.
