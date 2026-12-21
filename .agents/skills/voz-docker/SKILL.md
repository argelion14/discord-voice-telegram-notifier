---
name: voz-docker
description: Prepara o diagnostica instalaciones de Voz con Docker Compose, GHCR, ZimaBoard, CasaOS, Portainer, Traefik o Nginx Proxy Manager. Úsala para arranque, permisos del volumen, acceso, actualización y recuperación.
---

# Diagnóstico operativo de Voz

Identifica si el servicio usa `build:` del repositorio o una imagen de GHCR, el tag, la ruta persistente y el punto de acceso. Lee `Dockerfile`, `docker-compose.yml` y la guía de despliegue. Limita la inspección a los datos necesarios. Evita volcar el entorno o el Compose expandido con secretos.

## Comprobar antes de intervenir

Desde la carpeta del despliegue usa `docker compose config --quiet` y `docker compose ps`. Para el puerto predeterminado prueba `curl -fsS http://127.0.0.1:8080/health` desde el host o `Invoke-RestMethod http://127.0.0.1:8080/health` en PowerShell. Una respuesta correcta confirma el panel y SQLite. Comprueba Discord y Telegram por separado.

- **Reinicio continuo**. Revisa los últimos diagnósticos de arranque, la pareja de variables de administrador, los permisos del UID 10001 y la clave original de la base. No regeneres la clave para intentar descifrar datos existentes.
- **Funciona localmente pero falla desde fuera**. El puerto está ligado a loopback. Para el alta usa un túnel SSH. Con proxy comprueba red compartida, puerto interno 8080, TLS y `COOKIE_SECURE`. En Portainer verifica a qué ruta absoluta del host apunta el montaje.
- **Sigue la versión anterior**. Una imagen fijada requiere cambiar el tag. Una imagen móvil admite `docker compose pull && docker compose up -d`. Para código local actualizado usa `docker compose up -d --build`. Contrasta la versión antes y después.

## Intervenir con alcance limitado

Si se solicita una actualización o restauración, conserva una copia coherente de `config.db` y de `secret.key` o la clave externa, y anota la versión anterior. Si falta la clave o el montaje no corresponde a la instancia esperada, detén la intervención antes de escribir. Usa un volumen temporal para ensayos. Nunca sustituyas datos de producción con los de la prueba.

Al modificar el Compose generado en Pages, revisa `docs/src/tools/compose.mjs` y valida las variantes con y sin proxy. Para un diagnóstico de solo lectura, entrega la causa y la corrección sin reiniciar servicios.
