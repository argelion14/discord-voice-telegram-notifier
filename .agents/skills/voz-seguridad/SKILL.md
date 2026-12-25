---
name: voz-seguridad
description: Implementa o revisa el acceso al panel de Voz, TOTP, recuperación, sesiones, dispositivos de confianza y protección de secretos. Para escáneres de CI usa voz-devsecops.
---

# Proteger el acceso a Voz

## Seguir el estado de autenticación

Cruza `auth` y `handle` en `app/web.py` con `app/twofa.py`, `app/security.py` y el middleware de `app/main.py`. Hay una sola cuenta administradora. Distingue la visita anónima, la contraseña verificada con segundo paso pendiente y la sesión completa con revisión vigente.

- Exige CSRF en las acciones POST. Prueba que una cookie pendiente no permite guardar, consultar `/api/version` ni leer las rutas de `app/activity.py`.
- Distingue el alta pendiente cifrada de diez minutos del desafío de inicio de sesión de cinco. Vincula cada desafío a la cuenta y revisión. Comprueba el vencimiento en servidor aunque se conserve la cookie.
- Mantén el consumo del desafío y del factor en una transacción. Prueba dos intentos con el mismo código y el mismo paso temporal, incluidos los límites de ±30 segundos. Comprueba el bloqueo por cuenta y por IP.
- Al cambiar factores revisa `invalidate`, la revocación de dispositivos y el registro de auditoría. Los códigos de recuperación se muestran una vez y se guardan como hashes. Evita incluirlos en sesiones, trazas o capturas.

## Recuperación y pruebas

Ensaya `app/cli.py` con un `DATA_DIR` temporal. La recuperación de emergencia desactiva la exigencia de 2FA y revoca accesos. Verifica que conserva la contraseña y rechaza otro usuario. Ejecuta `python -m pytest -q tests/test_twofa.py tests/test_app.py`.
