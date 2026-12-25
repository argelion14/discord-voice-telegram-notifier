# Repository Guidelines

## Architecture

`discord_telegram_bot.py` starts Voz locally. Docker serves `app.main:create_app` on port 8080. Keep one FastAPI worker so Discord and Telegram share one asyncio loop without duplicate notifications.

- `app/bot.py` filters voice events. `app/telegram.py` queues deliveries. `app/version.py` checks GitHub Releases.
- `app/web.py` handles panel actions. `app/activity.py` serves private activity data. Templates and local assets live in `app/templates/` and `app/static/`.
- `app/config.py` merges settings by tab. Keep SQLite migrations in `app/db.py` idempotent and preserve the original Fernet key.

## Task-specific skills

Read the relevant `.agents/skills/<name>/SKILL.md` before working in that area. Combine skills when the change crosses boundaries.

| Task | Skill |
| --- | --- |
| Discord events, Telegram delivery | `voz-avisos` |
| Installed version and update notifications | `voz-actualizaciones` |
| FastAPI routes and settings | `voz-panel` |
| Panel navigation, themes, accessibility | `voz-frontend` |
| Sessions, TOTP, recovery | `voz-seguridad` |
| SQLite migrations and restoration | `voz-database` |
| Regression tests and coverage | `voz-testing` |
| Compose, storage and proxies | `voz-docker` |
| Astro documentation and Compose generator | `voz-pages` |
| CI security, SBOMs and signatures | `voz-devsecops` |
| SemVer and image publication | `voz-release` |
| Issues, branches, PRs and badges | `voz-github` |
| Private code review | `voz-revisar-pr` |

## Development and verification

Use Python 3.12 in a virtual environment. Run `python -m pip install -r requirements-dev.txt`, `ruff check .` and `python -m pytest -q`. Follow PEP 8, four spaces, `snake_case` functions and `PascalCase` classes. Add `test_*` regressions under `tests/test_*.py` with temporary SQLite databases and mocked external services.

Preview a simulated update with `python -m scripts.preview_version --current 1.4.2 --latest 1.5.0` at `http://127.0.0.1:8081`. Validate Compose with `docker compose config --quiet`. For `docker compose up -d --build --wait`, use an isolated `./data` bind mount writable by UID 10001.

In `docs/`, use Node.js 24, `npm ci`, `npm run dev`, `npm test` and `npm run build`. Use two spaces and Prettier (`npm run format`). Match Spanish and English slugs under `docs/src/content/docs/`.

## Security and delivery

Require CSRF on mutations and full authentication for private APIs. Keep credentials, recovery codes, QR images, private IDs, `.env` and `data/` out of commits, logs and screenshots.

Use Conventional Commits. Target `main` with `.github/pull_request_template.md`. Describe impact, related issues, checks, limitations and screenshots for visible changes. Merging triggers release automation.
