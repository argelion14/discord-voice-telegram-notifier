---
title: Contributing
description: Suggest improvements, report bugs and test changes before opening a PR.
---

## Participate

Read [issues](https://github.com/argelion14/discord-voice-telegram-notifier/issues) and the [contribution guide](https://github.com/argelion14/discord-voice-telegram-notifier/blob/main/CONTRIBUTING.md). Include the version, architecture and reproduction steps. Remove private names, tokens and IDs.

## Check changes

From the repository root, use a Python 3.12 virtual environment and Node 24 for Pages.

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

Update both languages. Open a PR targeting `main` and check CI and Pages. Follow the [security policy](https://github.com/argelion14/discord-voice-telegram-notifier/security/policy) to report vulnerabilities privately.
