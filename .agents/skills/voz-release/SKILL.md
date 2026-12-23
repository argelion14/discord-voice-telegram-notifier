---
name: voz-release
description: Revisa o modifica el CI, el cálculo SemVer y la publicación automática de Voz en GitHub Releases y GHCR. Úsala al fallar CI / required, Buildx, un borrador o una reejecución parcial.
---

# Reconstruir el recorrido de una release

Toma el SHA objetivo, evento, rama y número de intento como punto de partida. Consulta `CI-CD.md`, `.github/workflows/ci.yml` y `.github/workflows/release.yml`. Para diagnosticar un fallo identifica el último paso correcto y los efectos externos que ya ocurrieron.

## Invariantes de publicación

1. El check estable `CI / required` exige éxito en `build`, `smoke`, `compose`, `python` y `security`. Un job omitido o cancelado no cuenta. `.github/scripts/wait-ci.sh` debe comprobar el push a main del SHA exacto.
2. `.github/scripts/version.py` calcula la siguiente versión con el historial y los tags. Comprueba el primer tag, los cambios incompatibles y la prioridad de MINOR sobre PATCH. El modo manual de Release es una simulación.
3. La publicación real prepara un borrador para el mismo SHA. El build pasa versión sin prefijo v, commit, fecha UTC y repositorio. Prueba y analiza con Trivy AMD64 y ARM64 del mismo OCI. Comprueba los inventarios SPDX de Syft por arquitectura antes de publicar.
4. En una reejecución parcial el cálculo inicial puede haberse omitido. Revisa `.github/scripts/check-release.py` antes de cada copia y de publicar el borrador. Una versión estable igual o superior o una consulta fallida debe bloquear la operación.
5. Comprueba que Cosign firma el digest de la versión antes de actualizar los alias. Contrasta los digest de la versión, mayor.menor y latest con el manifiesto de la release. Las copias no son atómicas. Si una falla, identifica qué etiquetas cambiaron y conserva el borrador.

## Validación

Ejecuta `python -m pytest -q tests/test_version.py` y valida los YAML modificados con `actionlint` cuando esté disponible. Si una versión antigua del validador rechaza `queue: max`, identifica esa incompatibilidad por separado. Revisa SHA completos verificables, permisos por job y credenciales de checkout desactivadas.

Para probar localmente el script de smoke se necesita una imagen cargada, puerto 8080 libre y un archivo escribible en `GITHUB_STEP_SUMMARY`. No confundas Docker Hub manual con GHCR. Un diagnóstico o una simulación no autoriza publicar, mover tags ni reejecutar jobs con escritura.
