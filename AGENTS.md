# Repository Guidelines

## Project structure

`discord_telegram_bot.py` starts the application. In `app/main.py`, FastAPI manages the Discord client and Telegram worker on one asyncio event loop. Keep a single server worker to avoid duplicate notifications.

- `app/bot.py` handles voice events and filters. `app/telegram.py` queues and retries notifications.
- `app/web.py` defines panel routes. Edit Jinja templates in `app/templates/` and browser assets in `app/static/`.
- `app/config.py`, `app/db.py`, and `app/security.py` handle configuration, SQLite persistence, and authentication.
- `docs/` contains the Astro Starlight site. Keep matching page slugs under `docs/src/content/docs/es/` and `docs/src/content/docs/en/`.

## Local development and builds

From the repository root, activate a Python 3.12 virtual environment and run `python -m pip install -r requirements-dev.txt`.

- `python -m scripts.preview_version --current 1.4.2 --latest 1.5.0` previews the panel with a simulated update at `http://127.0.0.1:8081`.
- `docker compose config --quiet` validates the Compose configuration.
- `docker compose up -d --build --wait` builds and starts the service at `http://127.0.0.1:8080`. Use a development-only `./data/` writable by UID 10001.

For documentation, use Node.js 24 in `docs/`. Run `npm ci`, then `npm run dev` for a local preview. Run `npm test` and `npm run build` before submitting changes.

## Style and naming

Follow PEP 8 with four-space indentation, `snake_case` for Python modules and functions, and `PascalCase` for classes. Run `ruff check .` from the root. Use two spaces for Astro and JavaScript and run `npm run format` in `docs/` for Prettier.

## Testing

Run `python -m pytest -q` for the Python suite or target a file such as `tests/test_updates.py`. Name files `tests/test_*.py` and functions `test_*`. Add regression tests for changed behavior. Use temporary SQLite databases and mock Discord, Telegram, and GitHub calls. CI sets no minimum coverage percentage.

## Commits and pull requests

Use Conventional Commits such as `fix: respect Telegram retry delays`. Release automation uses `feat:` for minor versions and `!:` or `BREAKING CHANGE` for major versions.

Target `main` and complete `.github/pull_request_template.md`. Explain the change and its impact, link related issues, and report checks run. Include screenshots for visible changes. Keep `.env`, tokens, private chat IDs, and `data/` out of commits, logs, and screenshots.
