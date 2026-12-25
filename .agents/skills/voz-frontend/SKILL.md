---
name: voz-frontend
description: Diseña o prueba la interfaz del panel FastAPI de Voz, sus pestañas, temas, traducciones, iconos, formularios y accesibilidad móvil. Para el sitio Astro usa voz-pages.
---

# Mantener la interfaz de administración

## Seguir la interacción

Parte de `app/templates/base.html` y `app/templates/panel.html`. Revisa las vistas de cuenta y segundo factor cuando cambie el menú. Usa `app/static/style.css`, `app/static/icons.svg` y recursos locales compatibles con la CSP. Conserva el logo compartido con `docs/public/voice.svg`.

- Sincroniza el hash, la sección visible, el foco y los atributos ARIA en `app/static/panel.js`. Prueba enlace directo, recarga, atrás y adelante, flechas, Inicio y Fin. Verifica que Escape cierre el menú y devuelva el foco.
- Comprueba que descartar o conservar cambios pendientes funciona al navegar y al enviar otro formulario. Una pestaña no debe borrar campos de otra.
- Historial, auditoría y logs cargan bajo demanda. Prueba carga inicial, regreso sin petición adicional, actualización, paginación y error. Inserta contenido remoto como texto.
- Mantén los diccionarios de `app/static/i18n.js`. Evita traducir texto introducido por usuarios, códigos o nombres propios. Comprueba persistencia de tema e idioma.

## Validar

Arranca `python -m scripts.preview_version --current 1.4.2 --latest 1.5.0` y abre `http://127.0.0.1:8081/`. Usa datos ficticios. Revisa ambas apariencias a 375 px y en escritorio. El desplazamiento horizontal debe limitarse a navegación y tablas. Para un PR guarda capturas sin credenciales, QR ni identificadores privados.
