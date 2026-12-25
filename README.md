# Voz · Discord → Telegram

**[GitHub Actions · `main`](https://github.com/argelion14/discord-voice-telegram-notifier/actions?query=branch%3Amain)**

[![CI](https://github.com/argelion14/discord-voice-telegram-notifier/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/argelion14/discord-voice-telegram-notifier/actions/workflows/ci.yml?query=branch%3Amain)
[![Release en GHCR](https://github.com/argelion14/discord-voice-telegram-notifier/actions/workflows/release.yml/badge.svg?branch=main&event=push)](https://github.com/argelion14/discord-voice-telegram-notifier/actions/workflows/release.yml?query=branch%3Amain+event%3Apush)
[![GitHub Pages](https://github.com/argelion14/discord-voice-telegram-notifier/actions/workflows/deploy.yml/badge.svg?branch=main)](https://github.com/argelion14/discord-voice-telegram-notifier/actions/workflows/deploy.yml?query=branch%3Amain)
[![OpenSSF Scorecard](https://github.com/argelion14/discord-voice-telegram-notifier/actions/workflows/scorecard.yml/badge.svg?branch=main)](https://github.com/argelion14/discord-voice-telegram-notifier/actions/workflows/scorecard.yml?query=branch%3Amain)
[![Docker Hub manual](https://github.com/argelion14/discord-voice-telegram-notifier/actions/workflows/dockerhub-push.yml/badge.svg?branch=main)](https://github.com/argelion14/discord-voice-telegram-notifier/actions/workflows/dockerhub-push.yml?query=branch%3Amain)

Pulsa una insignia para consultar los registros. Release muestra solo ejecuciones por `push`. Scorecard se ejecuta semanalmente o bajo demanda y Docker Hub solo de forma manual. `no status` indica que aún no hay resultados para ese filtro.

[Documentación](https://argelion14.github.io/discord-voice-telegram-notifier/es/) · [English](https://argelion14.github.io/discord-voice-telegram-notifier/en/) · [Demo](https://argelion14.github.io/discord-voice-telegram-notifier/es/demo/) · [Generador de Compose](https://argelion14.github.io/discord-voice-telegram-notifier/es/compose/) · [Simulador](https://argelion14.github.io/discord-voice-telegram-notifier/es/simulator/)

Recibe avisos de entrada, salida y traslado en canales de voz. El panel en español permite editar las conexiones, los filtros y los mensajes. El bot observa los estados de voz y no graba audio.

## Despliegue en Linux o ZimaBoard

Necesitas Docker con Compose y el puerto local 8080 libre. Desde la raíz del repositorio ejecuta lo siguiente.

```bash
docker compose up -d --build --wait
curl -fsS http://127.0.0.1:8080/health
```

El único servicio monta `./data` del host en `/data` mediante un **bind mount**. Conserva la carpeta y su contenido al actualizar. Voz no cambia los permisos ni el propietario.

En Linux, si Docker crea la carpeta como `root`, el UID 10001 de la imagen podría no tener acceso de escritura. Puedes usar una carpeta existente y configurar `user:` en el servicio con el UID y GID de su propietario, por ejemplo `user: "1000:1000"` si coinciden. En instalaciones existentes comprueba también el acceso a la base y a su clave.

Abre [el panel local](http://127.0.0.1:8080/) y crea un usuario y una contraseña de 12 a 256 caracteres. Si accedes desde otro equipo, abre primero un túnel SSH sustituyendo el usuario y el nombre del servidor.

```bash
ssh -N -L 8080:127.0.0.1:8080 usuario@zimaboard
```

Mantén el túnel abierto y usa la misma dirección local en tu navegador. **Crea el administrador antes de exponer el servicio.** La primera persona que complete el formulario controlará el panel.

### Variables opcionales

Puedes copiar `.env.example` a `.env` antes de arrancar. Restringe sus permisos con `chmod 600 .env`. Compose inyecta las variables. El inicio directo con Python lee el entorno del proceso.

| Variable | Uso |
| --- | --- |
| `ADMIN_USER`, `ADMIN_PASSWORD` | Se usan juntas si falta la cuenta. Una pareja incompleta o inválida impide el arranque. |
| `DISCORD_TOKEN` | Token inicial del bot de Discord. |
| `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` | Credenciales y destino iniciales de Telegram. |
| `SECRET_KEY` | Clave [Fernet](https://cryptography.io/en/latest/fernet/) estable. Si se omite se genera en `/data/secret.key`. |
| `COOKIE_SECURE` | Usa `true` con HTTPS. Déjala vacía durante el acceso local por HTTP. |

Los tokens y el chat se importan una sola vez al crear la configuración en SQLite. El panel prevalece incluso si dejas campos vacíos. Puedes retirar del entorno los valores iniciales y recrear el contenedor tras el alta. Conserva siempre la clave original. Si prefieres gestionarla fuera del volumen, genera una antes del primer inicio con `python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"` en un entorno con las dependencias instaladas. Guárdala de forma privada.

## Versión y actualizaciones

En **Acerca de** puedes ver la versión instalada, el repositorio, la fecha de compilación UTC y el commit corto. **Al día** significa que la instalación es igual o posterior a la última publicación compatible. **Actualización disponible** enlaza las notas. **No se pudo comprobar** muestra el motivo sin detener el bot. El pie de página también muestra la versión y los avisos de actualización.

La imagen de GHCR recibe `APP_VERSION`, `APP_COMMIT`, `APP_BUILD_DATE` y `APP_REPOSITORY` mediante Buildx. Cuando compilas sin argumentos se muestra **Compilación de desarrollo** (`dev`). Las compilaciones `dev`, `ci` y el modo `SMOKE_TEST=1` no consultan GitHub.

| Variable | Comportamiento |
| --- | --- |
| `APP_REPOSITORY` | Repositorio de GitHub en formato `owner/repo`. Por defecto, `argelion14/discord-voice-telegram-notifier`. |
| `GITHUB_TOKEN` | Opcional. Solo se envía al API de GitHub. Para una publicación privada usa un token de lectura del contenido de ese repositorio. Nunca lo pongas en argumentos de compilación ni en Git. |
| `UPDATE_CHECK_ENABLED` | Por defecto activado. `false` bloquea las consultas automáticas y manuales y los avisos de versión, incluso si se activaron en SQLite. |
| `UPDATE_CHECK_INTERVAL_HOURS` | Intervalo inicial de 1, 6, 12 o 24 horas. Por defecto 6. Después de guardar las preferencias se aplica el intervalo del panel. |

**Privacidad.** Para evitar incluso la primera consulta, establece `UPDATE_CHECK_ENABLED=false` en el entorno del contenedor antes de arrancarlo. En el Compose de este repositorio puedes ponerlo en `.env` y ejecutar `docker compose up -d --force-recreate`. Si usas otro Compose, añade la variable en `environment`. También puedes desactivar las comprobaciones en el panel y guardar las preferencias. Al quitar el bloqueo de entorno se vuelve a aplicar la preferencia guardada. Estas opciones no detienen los avisos de actividad de Discord.

Las versiones estables consultan [la última release de GitHub](https://docs.github.com/en/rest/releases/releases#get-the-latest-release). Las preliminares comparan también las versiones de prueba entre las 100 publicaciones más recientes. Se aplica SemVer, sin contar el prefijo `v` ni los metadatos de compilación. La aplicación no envía la configuración de los bots a GitHub.

El panel y `GET /api/version` (con sesión) leen la caché. `GET /health` es público y devuelve por ejemplo `{"status":"ok","version":"1.4.2"}`. SQLite conserva el resultado y el ETag por repositorio y canal. Las [peticiones condicionales](https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api#use-conditional-requests-if-appropriate) autenticadas que reciben 304 no consumen cuota primaria. **Comprobar ahora** permite una consulta manual cada 60 segundos y respeta las esperas indicadas por GitHub. Si activas los avisos de actualización, se usa el chat y el modo silencioso configurados. Cada versión se marca en SQLite tras su envío correcto.

### Actualización manual

Haz una copia de seguridad antes de actualizar. Si usas GHCR con una versión fija, cambia primero el tag de la imagen en tu Compose. Con un tag móvil como `latest` basta con ejecutar en el servidor el comando que puedes copiar desde el panel.

```bash
docker compose pull && docker compose up -d
```

El Compose de este repositorio compila el código local. En ese caso actualiza el código y ejecuta `docker compose up -d --build`. El panel no ejecuta comandos ni necesita acceso al socket de Docker.

### Probar los tres estados sin Internet

Con Python 3.12 y las dependencias instaladas, ejecuta desde la raíz uno de estos comandos cada vez. Abre `http://127.0.0.1:8081`, crea un administrador temporal y entra en **Acerca de**. Usa Ctrl+C entre pruebas. Cada ejecución utiliza una base temporal, sin tus credenciales, y simula GitHub. No introduzcas tokens reales.

```bash
# Actualización disponible
python -m scripts.preview_version --current 0.0.1 --latest 1.5.0
# Al día
python -m scripts.preview_version --current 1.5.0 --latest 1.5.0
# No se pudo comprobar
python -m scripts.preview_version --offline
```

## Discord

1. Crea una aplicación en el [Developer Portal](https://discord.com/developers/applications). En **Bot**, genera o restablece el token y cópialo al panel sin el prefijo Bot.
2. En **Bot → Privileged Gateway Intents** activa **Server Members Intent** y guarda. Si el bot se detuvo por este permiso, vuelve a guardar la configuración del panel con el mismo token para reconectar. El código solicita `guilds`, `voice_states` y `members`. Solo el último es privilegiado. Consulta la [guía de intents de discord.py](https://discordpy.readthedocs.io/en/stable/intents.html) si necesitas aprobación. No se requieren presencia ni contenido de mensajes.
3. En **Installation** u **OAuth2 URL Generator** prepara la instalación en servidor con el ámbito `bot` y permiso **View Channels**. Abre el enlace y selecciona el servidor. Comprueba los permisos particulares de los canales privados que quieras vigilar.
4. Activa el modo desarrollador en los ajustes avanzados de Discord. Usa el menú contextual de un servidor, canal o usuario para copiar su ID numérico.
5. Guarda el token en el panel. Si cambia, se cierra el cliente anterior y se inicia otro sin reiniciar el contenedor. Pulsa **Actualizar estado** al cabo de unos segundos, después de guardar los cambios pendientes. Borrar el token desconecta el bot.

## Telegram

1. Abre [@BotFather](https://t.me/BotFather), envía `/newbot` y sigue el [tutorial oficial](https://core.telegram.org/bots/tutorial). Guarda el token en el panel.
2. Para un chat privado, abre el bot y pulsa **Iniciar**. Para un grupo, añade el bot con permiso para enviar mensajes y escribe un comando dirigido a él, por ejemplo `/start@NombreDeTuBot`.
3. Ejecuta este bloque con Python en una terminal privada. El token se pide sin eco. El programa solo imprime los IDs y tipos de chat encontrados en las actualizaciones pendientes.

```python
import getpass
import json
import urllib.request

token = getpass.getpass("Token de Telegram (oculto) ")
try:
    with urllib.request.urlopen(f"https://api.telegram.org/bot{token}/getUpdates", timeout=10) as r:
        updates = json.load(r)["result"]
    for update in updates:
        chat = update.get("message", {}).get("chat")
        if chat:
            print(chat["id"], chat["type"])
except Exception:
    print("Revisa el token, la conexión y si existe un webhook activo.")
```

4. Copia el ID con su signo, guarda los cambios y pulsa **Enviar notificación de prueba**. Si no aparece ningún ID, envía otro mensaje y comprueba si otro proceso consume las actualizaciones. [getUpdates](https://core.telegram.org/bots/api#getupdates) es incompatible con un webhook activo. Para el funcionamiento normal solo se utiliza [sendMessage](https://core.telegram.org/bots/api#sendmessage).

## Configuración de avisos

- Puedes activar cada evento por separado. Silenciar el micrófono o cambiar el estado de escucha sin cambiar de canal no genera avisos.
- Separa los IDs con comas o espacios. Una lista vacía no restringe. Para traslados basta que el origen o destino esté vigilado. Si cualquiera está ignorado se descarta el traslado. Puedes excluir usuarios y bots.
- El antirrebote inicial es de 10 segundos por servidor, usuario y tipo de evento. Con 0 se desactiva. El modo silencioso activa `disable_notification`.
- Las plantillas son texto plano. Admiten `{user}`, `{guild}`, `{time}`, `{channel}`, `{from_channel}` y `{to_channel}`. El canal principal es el destino o, al salir, el origen. Los extremos inexistentes quedan vacíos. Cada plantilla admite hasta 2000 caracteres y el resultado se corta a 4096.
- Usa una zona IANA como `Europe/Madrid` o `America/Bogota` y un formato como `%d/%m/%Y %H:%M:%S %Z`. El historial muestra la fecha de envío en la zona configurada y conserva los 500 últimos envíos correctos, incluidas las pruebas.
- La cola en memoria admite 200 avisos. Se realizan hasta cuatro intentos ante fallos transitorios, con esperas de 1, 2 y 4 segundos. Tras un HTTP 429, la cola y los envíos de prueba respetan la espera completa de Telegram. Si supera los 60 segundos o se agotan los intentos, se abandona el aviso actual y se mantiene la pausa para el siguiente. Los mensajes pendientes pueden perderse al reiniciar o cambiar de destino. Un reintento tras un timeout puede duplicar un aviso. El último error de Telegram se borra al enviar correctamente.

## Panel, perfil y autenticación en dos pasos

En **Dashboard** verás el estado de Discord y Telegram, los contadores de hoy y de las últimas 24 horas y los diez envíos más recientes. Guarda cada pestaña por separado. En **Historial** filtra por usuario, fecha local o evento y exporta el resultado a CSV. Los mensajes antiguos sin usuario se buscan por texto. **Registro de auditoría** identifica los cambios sin guardar valores de configuración. **Logs** muestra los últimos 500 eventos operativos del panel, Discord y Telegram.

Las pestañas aceptan enlaces como `/#events` o `/#about`. Usa las flechas, Inicio y Fin para navegar. El idioma y el tema se guardan en el navegador. Desde el avatar puedes editar el nombre visible, subir una imagen y cambiar la contraseña. El nombre de acceso sigue siendo el original.

### Activación y prueba de 2FA

1. Accede mediante HTTPS y abre **Avatar → Autenticación en dos pasos**. Confirma la contraseña y pulsa **Configurar 2FA**.
2. En diez minutos, escanea el QR con tu autenticador o copia la clave. Introduce los seis dígitos y pulsa **Activar 2FA**. Sincroniza el reloj del servidor y el del móvil.
3. Descarga los diez códigos de recuperación y guárdalos fuera del dispositivo. Solo se muestran una vez. No compartas la clave, el QR ni los códigos.
4. Cierra sesión, vuelve a entrar con tu usuario y contraseña e introduce un código nuevo en menos de cinco minutos. Deja **Confiar en este dispositivo** desmarcado para probar el segundo paso. Espera al siguiente código si ya usaste el actual.
5. Cierra sesión y repite el acceso con **Usar un código de recuperación**. Comprueba que quedan nueve y que el código consumido ya no sirve.
6. Para probar la desactivación, desmarca primero la política obligatoria si procede. Usa la contraseña y otro código TOTP o de recuperación. Vuelve a activar 2FA después de la prueba.

Voz tiene una cuenta administradora. Solo se puede exigir 2FA tras verificar el alta. Regenerar códigos exige contraseña y TOTP. Al activar, regenerar o desactivar se invalidan las demás sesiones y los dispositivos de confianza. También puedes revocar la confianza de 30 días desde el mismo menú. Los fallos del segundo paso tienen un bloqueo progresivo por cuenta y dirección desde el quinto intento.

### Si pierdes el móvil

Accede con un código de recuperación, desactiva 2FA con otro y vincula el nuevo móvil. Si no quedan códigos, desde el host con acceso autorizado al contenedor sustituye los marcadores por el nombre del contenedor y el usuario de acceso.

```bash
docker exec -it <contenedor> python -m app.cli disable-2fa <usuario>
```

El comando conserva la contraseña, desactiva también la exigencia de 2FA, revoca las sesiones y dispositivos y registra la operación. Vuelve a configurar el segundo factor cuanto antes. Conserva una copia protegida de la base y de la clave Fernet antes de actualizar la imagen.

## Traefik y seguridad

Tras crear el administrador, descomenta las etiquetas y los dos bloques de redes de `docker-compose.yml`. Ajusta el dominio, el resolver de certificados y el nombre de la red externa compartida con Traefik. Comprueba que el DNS apunta al servidor y que existe el entrypoint `websecure`. Pon `COOKIE_SECURE=true` en `.env` y ejecuta `docker compose up -d --force-recreate`. Accede por HTTPS. Puedes retirar `ports` si solo usas la red de Traefik.

- La aplicación usa Argon2id y una cookie firmada HttpOnly, SameSite Strict, con vigencia renovable de ocho horas. Los formularios POST incluyen [protección CSRF](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html). Cambiar la contraseña invalida las sesiones anteriores.
- Se permiten cinco intentos por dirección y un máximo global de 50 en cinco minutos. Los contadores están en memoria. Al ignorar las cabeceras reenviadas, los clientes detrás de un mismo proxy comparten límite. Restringe el acceso mediante VPN o una lista de IP en Traefik.
- Los tokens se cifran en `/data/config.db`. Un administrador autenticado puede verlos. El historial y los filtros se almacenan en claro. Informa a los miembros del servidor sobre los avisos y limita el acceso al chat.
- Para una copia coherente, detén el servicio con `docker compose stop`, respalda la base y la clave en almacenamiento protegido y vuelve a arrancar con `docker compose start`. Conserva también la clave externa si la usas. Con la base y la clave se pueden descifrar los tokens. Perder la clave impide recuperarlos.
- Evita registrar cuerpos de peticiones, cabeceras de autorización y URLs de la API de Telegram en proxies y herramientas de diagnóstico. Rota las credenciales si se filtran.
- `/health` es público y verifica la respuesta de la aplicación y SQLite. Discord y Telegram pueden estar sin configurar. Consulta sus estados en el panel.

## Desarrollo y pruebas

Usa Python 3.12 y un solo proceso. Desde la raíz en Linux o macOS ejecuta lo siguiente.

```bash
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-dev.txt
ruff check .
python -m pytest -q
DATA_DIR=./data python discord_telegram_bot.py
```

En PowerShell usa `$env:DATA_DIR="./data"` antes de ejecutar el script. Las pruebas utilizan directorios temporales y simulan las APIs externas. No arranques otra instancia contra el mismo volumen. Para comprobar el recorrido real, entra en un canal vigilado, cambia a otro y desconéctate. Verifica los tres mensajes en el chat y en el historial.

Cada push a `main` prepara una versión candidata tras superar el CI. En **Actions → Release → Review deployments** selecciona `production` para [aprobar o rechazar la publicación](CI-CD.md#aprobar-una-publicación). Solo tras aprobar se crea el borrador y se publica en GHCR. Docker Hub sigue siendo una opción manual independiente.
