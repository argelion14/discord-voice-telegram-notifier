# CI/CD de Voz

## Activación y protección de main

1. En **Settings → Actions → General**, permite GitHub Actions y las acciones de StepSecurity y Docker. En **Workflow permissions**, selecciona **Read and write permissions** si la política de la organización lo permite y guarda. Los YAML declaran permisos explícitos que limitan cada job. La casilla para crear y aprobar PR se puede dejar desactivada. Revisa antes otros workflows que hereden los permisos por defecto. [Ajustes de Actions](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository).
2. Abre un PR de `development` a `main` con estos cambios. Espera al primer CI correcto. GitHub ofrece el nombre del check para selección después de una ejecución correcta en el repositorio en los últimos siete días. Si la interfaz muestra el nombre del workflow como prefijo, busca el job exacto **CI / required** de GitHub Actions. [Checks obligatorios](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks).
3. En **Settings → Rules → Rulesets → New ruleset → New branch ruleset**, pon un nombre, selecciona **Active** y añade únicamente `main` a **Target branches**. Deja vacía la lista de bypass para incluir también a administradores.
4. Activa **Require a pull request before merging**. Si trabajas solo, puedes dejar cero aprobaciones. Con revisores puedes exigir una o más. Activa **Block force pushes** y **Restrict deletions**. La exigencia de PR bloquea los pushes directos ordinarios. Evita **Restrict updates** porque también impediría actualizar la rama mediante merges sin bypass.
5. Activa **Require status checks to pass**. Añade únicamente **CI / required** con GitHub Actions como origen, marca **Require branches to be up to date before merging** y guarda. Si el PR se queda atrás, actualiza su rama y espera el nuevo resultado. [Reglas disponibles](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets).
6. Si el paquete ya existe en GHCR, abre **Packages → paquete → Package settings → Manage Actions access**, añade el repositorio con **Write** y revisa que esté vinculado. En **Change visibility**, conserva Private para limitar las descargas o selecciona Public para permitir descargas anónimas. Verifica también las políticas de creación de paquetes de tu organización y las reglas de creación de tags `v*`. [Acceso y visibilidad](https://docs.github.com/en/packages/learn-github-packages/configuring-a-packages-access-control-and-visibility).

## Controles de seguridad

Conserva el análisis existente de CodeQL. Para bloquear la fusión por sus alertas, exige sus resultados en el ruleset de `main` además de **CI / required**. Activa **Dependency graph** y permite `actions/dependency-review-action` y `ossf/scorecard-action` si utilizas una lista de acciones permitidas. Los workflows no modifican estos ajustes.

CI analiza cada PR, cada push a `main` y la rama predeterminada los lunes a las 04:17 UTC. También admite ejecución manual. Los cinco trabajos deben terminar correctamente, incluidos los escáneres.

| Control | Criterio de bloqueo |
| --- | --- |
| Gitleaks CLI | Secretos en el historial descargado. Los resultados se redactan. |
| Bandit | Hallazgos altos en la aplicación o los scripts Python. |
| Dependency Review | Dependencias con vulnerabilidades altas o críticas introducidas por el PR. Solo se ejecuta en PR. |
| Trivy config | Configuraciones altas o críticas en archivos compatibles, incluido el Dockerfile. |
| Trivy image | Cualquier crítica, alta con versión corregida o informe sin análisis de paquetes del sistema. |

Consulta los hallazgos de Trivy en el log y sus recuentos en el resumen. Revisa las alertas altas pendientes de corrección cada semana. Si un escáner falla, comprueba el error y la descarga de sus bases antes de reintentar. Al actualizar `install-tools.sh`, contrasta cada binario Linux x64 con su SHA-256 oficial.

El artefacto `coverage` conserva `coverage.xml` siete días, sin umbral mínimo. OpenSSF Scorecard se ejecuta por separado los lunes a las 05:37 UTC o bajo demanda. Su informe JSON se guarda durante 14 días sin bloquear merges ni enviarlo a la API de Scorecard.

## PR de prueba y simulación

- En el PR, comprueba los cinco jobs y el resumen de **CI / required**. Ejecuta `python -m pytest -q tests/test_image_policy.py` para probar la política de imágenes con informes simulados.
- El primer merge que incorpore estos archivos ya ejecutará la publicación real. GitHub ofrece **Run workflow** cuando el archivo con `workflow_dispatch` existe en la rama predeterminada. Si quieres ensayar antes de esa primera publicación, usa un repositorio de pruebas con estos archivos en su rama predeterminada y el disparador push desactivado durante la preparación.
- En **Actions → Release → Run workflow**, selecciona la rama que quieras validar. La ejecución manual calcula la versión, comprueba Compose, Ruff y pytest, construye las dos arquitecturas y prueba cada una. Los jobs de borrador, GHCR y publicación deben quedar omitidos. Comprueba el resumen y que no aparezcan tags, releases ni imágenes nuevas. **Actions → CI → Run workflow** permite ensayar también el traspaso de la imagen AMD64 entre jobs.
- En la primera publicación real comprueba el SHA de `main` en CI, en el tag y en el fichero `image.txt` de la release. Inspecciona ambas arquitecturas con `docker buildx imagetools inspect ghcr.io/argelion14/discord-voice-telegram-notifier:latest`. En Actions comprueba que no hay otra ejecución provocada por el tag.

## Inventarios y firmas

Release analiza con Trivy cada variante probada del OCI y genera `voz-amd64.spdx.json` y `voz-arm64.spdx.json` con Syft. En simulación revisa el artefacto `sbom`. La publicación real adjunta ambos inventarios y `image.txt` a la release.

Cosign usa OIDC de GitHub para firmar el digest del índice de GHCR después de subir la versión y antes de actualizar los alias. Si la firma falla puede quedar la etiqueta de versión sin firmar. Reintenta el mismo SHA y verifica la firma antes de desplegar. La firma de la imagen no cubre los archivos adjuntos.

Desde el directorio donde descargaste `image.txt`, ejecuta en Bash con Cosign 3 instalado

```bash
cosign verify \
  --certificate-identity 'https://github.com/argelion14/discord-voice-telegram-notifier/.github/workflows/release.yml@refs/heads/main' \
  --certificate-oidc-issuer 'https://token.actions.githubusercontent.com' \
  "$(grep '^ghcr.io/argelion14/discord-voice-telegram-notifier@sha256:' image.txt)"
```

Docker Hub manual analiza su propia imagen y firma el digest de la etiqueta del commit antes de actualizar `main` y `latest`. Para verificarlo sustituye `release.yml` por `dockerhub-push.yml` y usa la referencia de Docker Hub con el digest del resumen.

## Comportamiento y recuperación

El workflow consulta por API la ejecución de `ci.yml` de tipo `push` en `main` con el SHA exacto. Solo continúa con `success`. Falla si hay error de API o si no se confirma el resultado en unos 40 minutos. Reejecuta primero CI y después Release si hace falta. Se usa una [cola de concurrencia](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency) con hasta 100 ejecuciones pendientes para evitar que un tercer push sustituya al segundo.

El primer tag estable es `v0.1.0`. Desde el tag estable alcanzable más próximo, `BREAKING CHANGE` en el mensaje o `!:` en el asunto incrementa MAJOR, `feat:` o `feat(ámbito):` incrementa MINOR y el resto incrementa PATCH. En squash merge cuenta el mensaje final. No se crean commits de versión.

La release crea un borrador, exporta una imagen OCI para linux/amd64 y linux/arm64, y prueba ambas variantes con `SMOKE_TEST=1`. Este modo sirve el panel sin conectar a Discord ni a Telegram, incluso si se guarda un token desde el panel. No lo habilites en producción. Skopeo copia el mismo archivo probado a GHCR con las etiquetas de versión completa, mayor.menor y latest. Se adjunta `image.txt` con el digest antes de publicar el borrador.

Si algo falla después de crear el borrador, reintenta la ejecución para el mismo SHA. Los tres tags de GHCR se escriben en serie y pueden quedar parcialmente actualizados si falla una copia. Si otro SHA tiene reservado el tag en un borrador, resuelve primero ese borrador. Antes de cada copia y de publicar el borrador, incluso en reejecuciones parciales, se consulta GitHub. Si ya hay una versión estable igual o superior o falla la consulta, se detiene la publicación.

El tag lo crea GitHub al publicar la release. Los cambios se autentican con [GITHUB_TOKEN](https://docs.github.com/en/actions/concepts/security/github_token). Los eventos `push` del tag y `release` creados así no inician otros workflows. Además, estos dos workflows escuchan pushes solo a `main` y ninguno escucha `release`. No se usan PAT ni dispatch desde los jobs.

El anterior `docker.yml` queda sustituido. Para publicar también en Docker Hub, usa **Actions → Docker Hub manual** sobre `main` con los secretos `DOCKERHUB_USERNAME` y `DOCKERHUB_TOKEN`. Es un proceso independiente de GHCR.
