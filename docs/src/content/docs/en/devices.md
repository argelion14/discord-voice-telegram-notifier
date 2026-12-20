---
title: Portainer, ZimaBoard and Raspberry Pi
description: Deploy on a home server and access the first setup over SSH.
---

## Remote access

Replace the username and hostname. Keep this tunnel open and visit `http://127.0.0.1:8080` on your computer.

```bash
ssh -N -L 8080:127.0.0.1:8080 user@zimaboard
```

## Portainer

On the host run `sudo install -d -m 700 -o 10001 -g 10001 /opt/voz/data`. In **Stacks → Add stack**, paste the [Compose](../compose/) with this absolute path. Deploy and check container status.

## ZimaBoard and CasaOS

Import Compose as a custom app or use the host terminal. Choose a persistent path like `/DATA/AppData/voz/data` with the same permissions. Check that the UI preserves the loopback binding. Create the administrator over SSH before enabling a proxy.

## Raspberry Pi

Check `uname -m`. Use a 64-bit OS reporting `aarch64` and select ARM64 or automatic detection. There is no 32-bit ARM image. Use persistent storage for SQLite.
