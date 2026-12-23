---
name: voz-github
description: Gestiona issues, ramas, commits, pull requests, etiquetas y badges del repositorio Voz en GitHub. Para una revisión privada del diff usa voz-revisar-pr.
---

# Preparar una contribución en GitHub

## Delimitar el cambio

Comprueba `git status -sb`, el remoto y la rama solicitada. Para un issue busca duplicados y usa la plantilla correspondiente en `.github/ISSUE_TEMPLATE/`. Define el problema y los criterios comprobables. Distingue preparar un texto de publicarlo.

## Preparar el PR

- Confirma la base actual en GitHub y compara `git diff --stat origin/main...HEAD` con `git diff --stat origin/main HEAD` cuando las referencias estén actualizadas. Tras un squash pueden reaparecer cambios ya integrados. Si ocurre, aísla los commits pertinentes desde la base actual sin reescribir ramas compartidas.
- Revisa los archivos seleccionados y `git diff --cached --check`. Respeta los cambios ajenos. Elige un mensaje Conventional Commit acorde al impacto real y considera el título final si se fusionará con squash.
- Busca un PR abierto con la misma base y rama. Sigue `.github/pull_request_template.md`. Describe impacto, pruebas y límites. Añade `Closes #N` cuando el PR resuelva el issue y se pretenda cerrarlo al fusionar. Para trabajo parcial usa `Refs #N`.
- Tras publicar, comprueba URL, base, SHA y estado. Distingue las pruebas locales de los checks remotos. Abrir el PR deja pendientes la revisión y la fusión.

## Insignias

Obtén el archivo, la rama y el evento de cada workflow. Para Release filtra por push a main y evita contar simulaciones. Enlaza la insignia al historial equivalente. Distingue la falta de ejecuciones de una ejecución fallida.
