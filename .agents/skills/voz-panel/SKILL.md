---
name: voz-panel
description: Implementa ajustes y flujos del panel FastAPI de Voz, incluidos formularios Jinja2, sesiones, configuración cifrada y compatibilidad con bases SQLite existentes.
---

# Cambiar el panel sin perder configuración

## Elegir dónde vive el dato

- Sigue la acción `save` de `app/web.py`, `GROUPS`, `merge` y `parse` de `app/config.py` y `Database.save` en `app/db.py`. Las pestañas envían su propio grupo. Prueba que desmarcar una casilla la desactive y conserve los ajustes de los otros grupos. Los formularios sin grupo usan el formato completo anterior.
- Una base existente carga JSON previo. Añadir una clave solo a `initial()` deja instalaciones anteriores sin ella. Introduce un valor compatible al leer o una migración idempotente. Conserva los valores vacíos elegidos en la web y la clave Fernet original.
- Para un ajuste independiente, considera una acción y persistencia separadas como las preferencias de actualización. Evita reenviar los tokens o reiniciar Discord por cambios sin relación.

## Permisos y experiencia

Mantén la comprobación de administrador y revisión de sesión en cada ruta privada. Las acciones POST usan el token CSRF de `app/templates/base.html`. Evita formularios anidados, valores secretos en mensajes de sesión y scripts inline incompatibles con la CSP. Revisa el aspecto móvil, etiquetas y foco de teclado en `app/static/style.css`.

Utiliza `app/security.py` para credenciales. Comprueba que cambiar la contraseña invalida la sesión anterior. Las operaciones lentas de hash no deben bloquear el bucle compartido con Discord.

## Verificar

1. Crea una instalación temporal sin credenciales reales y otra con una fila JSON del formato anterior. Usa `TestClient` como gestor de contexto para ejecutar el arranque y cierre.
2. Prueba alta, acceso anónimo denegado, CSRF ausente, dato inválido sin escritura y guardado correcto que sobrevive al reinicio. Si hay tokens, verifica que los valores de prueba no aparecen en claro en SQLite ni en logs.
3. Ejecuta `python -m pytest -q tests/test_app.py tests/test_updates.py` y `ruff check app tests`. Para cambios visibles actualiza la ayuda aplicable en los dos idiomas.
