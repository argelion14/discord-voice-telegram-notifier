---
title: Portainer, ZimaBoard y Raspberry Pi
description: Despliega Voz en un servidor doméstico y administra el primer acceso por SSH.
---

## Acceso remoto

Sustituye el usuario y el nombre del servidor. Mantén abierto el túnel mientras accedes a `http://127.0.0.1:8080` en tu ordenador.

```bash
ssh -N -L 8080:127.0.0.1:8080 usuario@zimaboard
```

## Portainer

En el host prepara `/opt/voz/data` con `sudo install -d -m 700 -o 10001 -g 10001 /opt/voz/data`. En **Stacks → Add stack**, pega el [Compose](../compose/) con esa ruta absoluta, despliega y revisa el estado del contenedor.

## ZimaBoard y CasaOS

Importa el Compose en la interfaz de aplicaciones personalizadas o usa la terminal del equipo. Elige un directorio persistente como `/DATA/AppData/voz/data`, prepara los mismos permisos y comprueba que la interfaz conserva el puerto en loopback. Crea el administrador por SSH antes de activar el proxy.

## Raspberry Pi

Comprueba `uname -m`. Usa un sistema de 64 bits que muestre `aarch64` y selecciona ARM64 o detección automática. No hay imagen ARM de 32 bits. Reserva almacenamiento persistente para SQLite.
