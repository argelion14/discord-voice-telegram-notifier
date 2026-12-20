---
title: Contribuir
description: Propón mejoras, comunica fallos y prueba cambios antes de abrir un PR.
---

## Participa

Revisa los [issues](https://github.com/argelion14/discord-voice-telegram-notifier/issues) y la [guía de contribución](https://github.com/argelion14/discord-voice-telegram-notifier/blob/main/CONTRIBUTING.md). Incluye versión, arquitectura y pasos para reproducir el problema. Oculta nombres privados, tokens e IDs.

## Verifica los cambios

Desde la raíz, usa Python 3.12 en un entorno virtual y Node 24 para Pages.

```bash
python -m pip install -r requirements-dev.txt
ruff check .
python -m pytest -q
cd docs
npm ci
npm test
npm run build
npm run preview
```

Actualiza ambos idiomas. Abre un PR contra `main` y revisa los resultados de CI y Pages. Sigue la [política de seguridad](https://github.com/argelion14/discord-voice-telegram-notifier/security/policy) para comunicar vulnerabilidades de forma privada.
