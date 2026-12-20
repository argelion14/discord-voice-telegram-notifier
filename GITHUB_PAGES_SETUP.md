# Publicación de Voz en GitHub Pages

Se conserva [argelion14.github.io/discord-voice-telegram-notifier/](https://argelion14.github.io/discord-voice-telegram-notifier/). No hace falta dominio propio, DNS adicional, Ruby ni una rama de publicación manual.

## Configuración inicial

1. En **Settings → Pages → Build and deployment → Source** selecciona **GitHub Actions**. Mantén activado HTTPS. No configures un dominio personalizado.
2. En **Settings → Environments → github-pages** limita los despliegues a la rama `main`. Permite las Actions públicas de GitHub y StepSecurity en la política del repositorio.
3. En los PR que modifican `docs/` o el workflow, comprueba el job **Validar documentación y herramientas**. El job de publicación se omite. Se conserva el check obligatorio `CI / required` del bot.
4. Tras integrar el cambio, espera a que **Release** termine correctamente. El workflow **Pages** escucha su finalización en `main` y comprueba que la ejecución provenga de un push del mismo repositorio. La simulación manual de Release no publica.
5. Para reconstruir la web sin crear otra versión del bot, abre **Actions → Pages → Run workflow → main**. En otra rama se valida sin desplegar. Al terminar, revisa el enlace del resumen y prueba la búsqueda en español e inglés.

## Qué se publica

El job de compilación descarga el historial de Git y los tags. Las publicaciones públicas estables, las estadísticas y el último CI completado se consultan durante la compilación. Si GHCR no facilita su manifiesto público, se muestran las plataformas soportadas. Los datos se actualizan en cada despliegue. Los PR utilizan únicamente tags locales, sin inyectar credenciales en los scripts.

El artefacto contiene exclusivamente `docs/dist/`. El job de publicación utiliza el entorno `github-pages`, `pages: write` e `id-token: write`. No se comparte el volumen de la aplicación, la base de datos, claves ni credenciales de los bots. La demostración no abre una conexión al panel privado.

Consulta las [instrucciones de desarrollo](docs/README.md) y la [guía de workflows de Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages).
