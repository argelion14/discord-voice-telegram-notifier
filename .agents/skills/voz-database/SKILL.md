---
name: voz-database
description: Modifica el esquema o la persistencia SQLite de Voz, prepara migraciones compatibles y verifica copias o restauraciones de config.db y la clave Fernet.
---

# Conservar instalaciones existentes

## Identificar el formato

Lee `Database.__init__`, `migrate` y `save` en `app/db.py`. Distingue tablas SQL, JSON de configuración, caché de versiones y datos cifrados. Los valores del entorno inicializan instalaciones nuevas. Respeta las cadenas vacías, listas vacías y opciones desactivadas guardadas.

## Migrar y verificar

1. Crea una base temporal con el esquema anterior y datos ficticios representativos. Incluye la clave original de prueba y algún ajuste ausente en ese formato.
2. Aplica cambios idempotentes. Comprueba columnas existentes antes de alterarlas. Agrupa el cambio de esquema y el relleno de datos relacionados en una transacción. Evita duplicar registros al reabrir.
3. Conserva la distinción entre `history`, limitado a 500 mensajes, y `deliveries`, usado por los contadores. Prueba el cambio de día en la zona configurada y la ventana móvil de 24 horas.
4. Abre dos veces la base migrada. Verifica descifrado, historial, revisión de sesión y preferencias. Añade el caso a las pruebas del módulo afectado.

## Restaurar

Identifica el montaje real y la fuente de la clave mediante `app/security.py`. Para una copia con el servicio detenido conserva juntos `config.db` y `secret.key` o la referencia segura a `SECRET_KEY`. Prueba la restauración en otra carpeta antes de sustituir datos. Si falta la clave, comunica el bloqueo y conserva los originales.
