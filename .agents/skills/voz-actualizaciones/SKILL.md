---
name: voz-actualizaciones
description: Investiga o cambia el indicador de versión, la consulta de GitHub Releases, la caché SQLite y los avisos de actualización del panel de Voz. Úsala también para simular los estados de Acerca de.
---

# Verificar la versión instalada y la publicada

Distingue la versión incluida en la imagen de la que GitHub publica. Empieza por `GET /health` y, con sesión, `GET /api/version`. La primera ruta solo expone estado y versión. La segunda lee la caché. Si la imagen dice `dev` o `ci`, comprueba los argumentos de Buildx y `Dockerfile` antes de atribuir el problema a GitHub.

## Seguir la decisión en app/version.py

- Comprueba `APP_REPOSITORY`, la preferencia del panel, el bloqueo de entorno `UPDATE_CHECK_ENABLED=false` y `SMOKE_TEST`. Al desactivar, ni la carga del panel ni el botón deben contactar con GitHub.
- Contrasta `parse_version`, `release_tag` e `is_newer`. Una versión estable consulta la última release estable. Una preliminar considera también las preliminares. Compara numéricamente, incluyendo `rc.2` frente a `rc.10`.
- Verifica la caché por repositorio y canal. Un 304 conserva la versión. Un 403 o 429 debe respetar el plazo de reintento incluso tras reiniciar. El límite manual de 60 segundos es independiente del intervalo automático.
- Los avisos salen por el cliente de Telegram existente. Marca la versión como notificada tras un envío correcto. Comprueba que dos consultas y un reinicio no vuelven a avisar.

## Probar sin red

Desde la raíz, ejecuta `python -m pytest -q tests/test_updates.py`. Para probar la interfaz inicia una variante cada vez y abre `http://127.0.0.1:8081/#about` tras crear el administrador temporal.

```bash
python -m scripts.preview_version --current 1.4.2 --latest 1.5.0
python -m scripts.preview_version --current 1.5.0 --latest 1.5.0
python -m scripts.preview_version --offline
```

Comprueba el pie de página, el enlace al tag y el texto copiado. El panel solo informa. Distingue el comando para imágenes publicadas de una recompilación local o de un cambio de tag fijo.
