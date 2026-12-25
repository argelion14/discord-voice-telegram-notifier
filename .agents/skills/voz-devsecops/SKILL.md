---
name: voz-devsecops
description: Diagnostica y configura los controles de seguridad de GitHub Actions de Voz, el análisis de imágenes, los inventarios SPDX y las firmas por digest. Para versionado y publicación usa voz-release.
---

# Verificar los controles de CI y la cadena de suministro

## Localizar el fallo

Consulta `CI-CD.md`, `.github/workflows/ci.yml` y el resultado del job para el SHA y evento afectados. Distingue hallazgos, fallos de descarga, permisos insuficientes y ausencia de informe.

- Bandit revisa Python. Gitleaks analiza el historial con resultados redactados. Dependency Review compara dependencias en PR. Trivy analiza configuración e imágenes por separado.
- Para CodeQL comprueba la configuración de GitHub y las reglas de la rama antes de proponer otro workflow. Scorecard genera un informe independiente de `CI / required`.
- Si cambian las dependencias del job `required`, alinea `needs` y el recuento en jq. Conserva el rechazo de fallos, cancelaciones y omisiones de jobs obligatorios.

## Comprobar la imagen

Sigue `.github/scripts/scan-image.sh` e `.github/scripts/image-policy.py`. Debe analizarse la imagen local prevista. Bloquea críticas, altas con corrección disponible e informes sin paquetes del sistema. Las altas sin corrección quedan visibles. Ejecuta `python -m pytest -q tests/test_image_policy.py`.

Al actualizar herramientas, verifica el SHA de las acciones y el SHA-256 de los binarios en `.github/scripts/install-tools.sh`. Revisa los permisos de cada job. Para GHCR contrasta los inventarios de Syft por arquitectura y la firma de Cosign con el digest de `image.txt`, la identidad del workflow y el emisor OIDC. Distingue la verificación de una firma existente de una nueva publicación.
