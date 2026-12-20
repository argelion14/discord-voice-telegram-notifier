# Voz · Documentación pública

La web estática se genera con Astro y Starlight. Usa Node 24, npm y Git con las etiquetas del proyecto. Desde esta carpeta ejecuta lo siguiente.

```sh
npm ci
npm run dev
```

Abre la URL que muestra Astro con el sufijo `/discord-voice-telegram-notifier/es/`. Para probar Pagefind, usa la compilación de producción.

```sh
npm test
npm run build
npx playwright install chromium
npm run verify
npm run preview
```

Para usar Chrome ya instalado con las pruebas, define `CHROME_PATH` con la ruta al ejecutable. En Linux, si faltan bibliotecas, instala Chromium con `npx playwright install --with-deps chromium`. Las pruebas generan capturas y archivos YAML en `playwright-report/`. No se publican.

## Editar la web

- Mantén los mismos nombres de archivo para cada idioma dentro de `src/content/docs/es/` y `src/content/docs/en/`. La barra lateral se configura en `astro.config.mjs`. Conserva los enlaces relativos entre guías.
- `src/components/` contiene la portada, el encabezado y las herramientas. `src/tools/` mantiene la lógica sin dependencias de navegador. Cambia las pruebas al modificar las reglas de `app/config.py` o `app/bot.py`.
- `scripts/finish.mjs` genera la tarjeta social, los accesos heredados de Jekyll y la página 404. La raíz lleva a la edición española.
- En local se leen los tags estables de Git. Para incluir metadatos de GitHub, instala y autentica `gh` y ejecuta `node scripts/github.mjs` antes de compilar. El archivo local ignorado `src/generated/github.json` tiene precedencia sobre los tags hasta que lo actualices o retires.
- El archivo de versiones usa las guías Markdown de cada tag y el README para versiones antiguas. No ejecuta componentes MDX de tags históricos. El contenido archivado y las notas se filtran antes de renderizarse.

Lee la [configuración de Pages](../GITHUB_PAGES_SETUP.md) para publicar.
