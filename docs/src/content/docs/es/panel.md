---
title: Panel y variables
description: Administra conexiones, sesiones y variables de entorno de Voz.
---

## Primera conexión

Crea un usuario de 1 a 64 caracteres y una contraseña de 12 a 256. Si prefieres automatizar el alta, proporciona las dos variables de administrador antes de crear la cuenta. Cambia la contraseña en **Cuenta** para invalidar sesiones anteriores.

## Variables opcionales

| Variable                                  | Efecto                                               |
| ----------------------------------------- | ---------------------------------------------------- |
| `ADMIN_USER` y `ADMIN_PASSWORD`           | Creación inicial de la cuenta                        |
| `DISCORD_TOKEN`                           | Token inicial de Discord                             |
| `TELEGRAM_BOT_TOKEN` y `TELEGRAM_CHAT_ID` | Destino inicial de Telegram                          |
| `SECRET_KEY`                              | Clave Fernet externa, en lugar de `/data/secret.key` |
| `COOKIE_SECURE`                           | Usa `true` para HTTPS                                |
| `DATA_DIR`                                | Ruta de datos del proceso, por defecto `/data`       |
| `SMOKE_TEST`                              | Con `1` desactiva ambas integraciones para pruebas   |

El Compose del repositorio importa las variables de administración, conexión, clave y cookies. El generado usa el alta web. Los tokens y el chat se leen del entorno una sola vez. Después se usa la configuración guardada en SQLite, incluso si vacías un campo.

## Uso diario

Guarda antes de actualizar el estado o enviar una prueba. Cambiar el token reinicia Discord. El historial conserva hasta 500 envíos correctos, con fecha UTC. Los tokens se cifran, pero un administrador autenticado puede verlos.
