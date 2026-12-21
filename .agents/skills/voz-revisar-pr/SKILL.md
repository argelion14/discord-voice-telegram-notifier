---
name: voz-revisar-pr
description: Realiza una revisión privada de un PR o diff de Voz, centrada en regresiones de entrega, persistencia, autenticación, Docker y CI/CD. Úsala cuando se solicite una revisión o una recomendación antes de fusionar.
---

# Revisar cambios de Voz

Determina la base y la cabeza reales del PR. Si solo se dispone del repositorio local, identifica los SHA disponibles y señala si falta verificar el estado remoto. Separa el diff de la rama de los cambios sin commit. Para un PR usa la comparación de tres puntos contra la base y registra cualquier cambio de SHA durante la revisión.

## Priorizar por superficie modificada

- **Bot y Telegram**. Sigue un evento hasta el historial. Prueba movimientos, reconexión tras fallo, saturación, HTTP 429 y cambio de destino con mensajes pendientes.
- **Panel y SQLite**. Comprueba una base creada antes del cambio, conservación del cifrado, invalidación de sesiones, CSRF y posibles datos sensibles en respuestas públicas o excepciones.
- **Actualizaciones**. Comprueba el modo privado, los límites persistentes, 304 sin caché válida y una notificación por versión tras reiniciar.
- **Docker y Actions**. Compara build local e imagen publicada. Revisa si un fallo, una cancelación o un reintento parcial permite publicar un artefacto sin probar o retroceder latest.
- **Pages**. Verifica rutas con prefijo, paridad de idiomas, filtros y Compose generado. Comprueba que los PR externos no puedan publicar.

Selecciona solo las ramas pertinentes al diff. Si se pidió revisión estática, no ejecutes código del PR. Cuando procedan pruebas, aísla datos y servicios y distingue pruebas reales de simulaciones.

## Informe

Ordena los hallazgos por impacto. Para cada uno cita archivo y línea de la cabeza revisada, condición reproducible, efecto observable y corrección concreta. Distingue defectos nuevos de problemas previos. Si no hay hallazgos sustentados, dilo y menciona las lagunas relevantes. Indica si procede fusionar y qué verificaste realmente.

Una revisión privada se entrega en la conversación. Mantén el árbol intacto y no publiques comentarios, aprobaciones ni solicitudes de cambios en GitHub sin petición expresa.
