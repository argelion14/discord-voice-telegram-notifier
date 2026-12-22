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

In **Stacks → Add stack**, paste the [Compose](../compose/) with an absolute path such as `/opt/voz/data`. Deploy and check the status of Voz.

## ZimaBoard and CasaOS

Import Compose as a custom app or use the host terminal. Choose a persistent path like `/DATA/AppData/voz/data`. Check that the UI preserves the bind mount and the loopback binding. Create the administrator over SSH before enabling a proxy.

## Raspberry Pi

Check `uname -m`. Use a 64-bit OS reporting `aarch64` and select ARM64 or automatic detection. There is no 32-bit ARM image. Use persistent storage for SQLite.
