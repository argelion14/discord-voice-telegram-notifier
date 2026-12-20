---
title: Actualizaciones y copias
description: Protege SQLite y la clave antes de actualizar o restaurar el bot.
---

## Copia coherente

Con la ruta predeterminada, detén el servicio y guarda el volumen en un archivo privado. Si usas `SECRET_KEY` conserva la clave aparte.

```bash
docker compose stop
sudo tar -czf voz-backup.tar.gz ./data
sudo chmod 600 voz-backup.tar.gz
docker compose start
```

Cifra la copia antes de trasladarla. El historial y los filtros se guardan en claro. Con la base y la clave se pueden leer los tokens. Informa a los usuarios del servidor y restringe el chat de destino.

## Actualización

Consulta [versiones](../versions/) y cambia el tag en el Compose generado. Ejecuta `docker compose pull` y `docker compose up -d --wait`. Si compilas localmente, actualiza el repositorio y ejecuta `docker compose up -d --build --wait`.

## Recuperación

Restaura la copia en una carpeta nueva con el servicio detenido. Usa la versión de la copia, comprueba los permisos del UID 10001 y restaura la misma clave. Prueba el acceso y el envío antes de retirar la instalación anterior. Cambiar `ADMIN_PASSWORD` no sustituye una cuenta existente. Sin la clave original tendrás que configurar de nuevo las conexiones en un volumen nuevo.
