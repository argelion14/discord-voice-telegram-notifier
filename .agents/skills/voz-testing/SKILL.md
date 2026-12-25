---
name: voz-testing
description: Diseña y ejecuta pruebas de regresión de Voz, reproduce fallos intermitentes y analiza cobertura de Python, integraciones simuladas y documentación.
---

# Elegir pruebas que reproduzcan el cambio

## Seleccionar el recorrido

Ejecuta `python -m pytest -q` seguido de los archivos afectados para una comprobación focalizada.

| Archivo | Qué comprobar |
| --- | --- |
| `tests/test_app.py` | Arranque, panel, Discord, cola, reintentos y límites de Telegram |
| `tests/test_twofa.py` | TOTP, autorización, recuperación, perfil y migraciones |
| `tests/test_updates.py` | Caché y avisos de versiones instaladas |
| `tests/test_version.py` | Cálculo de versiones de publicación |
| `tests/test_image_policy.py` | Decisiones sobre informes de Trivy |

## Aislar el escenario

- Define `DATA_DIR` temporal y limpia credenciales y ajustes heredados antes de llamar a `create_app`. Usa `TestClient` como gestor de contexto. Para observar SQLite desde otro hilo abre otra conexión temporal a la misma base.
- Simula el transporte de GitHub con `httpx.MockTransport` y los clientes de Discord y Telegram con dobles asíncronos. Controla reloj y esperas en pruebas de caché, TOTP y reintentos.
- Para persistencia, cierra la primera instancia y abre otra con el mismo directorio. Comprueba tanto el resultado visible como los datos conservados.
- Para la web pública ejecuta `npm test` desde `docs/`. El panel FastAPI requiere pruebas propias de navegador.

Compara el fallo antes y después cuando sea reproducible. Para replicar la cobertura de CI usa `python -m pytest -q --cov=app --cov-report=term-missing --cov-report=xml`. Informa de los recorridos no probados y de los servicios simulados.
