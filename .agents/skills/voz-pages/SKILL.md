---
name: voz-pages
description: Mantén la web bilingüe de Voz en Astro Starlight, incluidos Pagefind, la demo, el generador Compose, el simulador, el archivo de versiones y el despliegue de GitHub Pages.
---

# Trabajar en la web pública de Voz

Consulta `docs/README.md`, `GITHUB_PAGES_SETUP.md` y `docs/src/project.mjs`. La web se sirve bajo una subruta. Usa `link(lang, path)` para rutas propias en componentes y enlaces relativos entre guías. Conserva las rutas antiguas de Jekyll en `docs/scripts/finish.mjs`.

## Seleccionar el cambio

- **Guías**. Mantén el mismo slug en `docs/src/content/docs/es/` y `docs/src/content/docs/en/`. Ajusta el sidebar en `docs/astro.config.mjs`. Verifica que cambiar de idioma conserva la página.
- **Demo y simulador**. Contrasta `docs/src/tools/messages.mjs` con `app/config.py` y `app/bot.py`. Usa datos ficticios y procesamiento local. Evita llamadas al panel real, credenciales o HTML construido con texto introducido por visitantes.
- **Compose**. Contrasta `docs/src/tools/compose.mjs` con el despliegue real. El generador usa GHCR y el Compose raíz compila localmente. Prueba loopback, rutas de datos, límites, red externa y HTTPS para ambos proxies.
- **Versiones**. Revisa `docs/scripts/github.mjs` y `docs/src/releases.mjs`. El archivo generado local puede ocultar cambios en los tags. Los documentos históricos se leen como datos, sin ejecutar MDX de tags anteriores. La publicación se controla desde `.github/workflows/deploy.yml`.

## Probar desde docs

Usa Node 24 y `npm ci` si faltan dependencias o cambió el lockfile. Ejecuta `npm test`, `npm run build` y `npm run verify`. La verificación usa Chromium de Playwright o el ejecutable indicado por `CHROME_PATH`. Revisa las capturas y YAML de `playwright-report/`. Comprueba los YAML generados con `docker compose -f RUTA config --quiet`, sustituyendo RUTA por cada archivo.

Para comprobar Pagefind usa `npm run preview` tras compilar. El servidor de desarrollo no genera el índice final. Distingue la validación del PR del despliegue real en main. No publiques los informes ni los archivos de entorno.
