# Voz · Discord → Telegram

[Documentación](https://argelion14.github.io/discord-voice-telegram-notifier/es/) · [English](https://argelion14.github.io/discord-voice-telegram-notifier/en/) · [Demo](https://argelion14.github.io/discord-voice-telegram-notifier/es/demo/) · [Generador de Compose](https://argelion14.github.io/discord-voice-telegram-notifier/es/compose/) · [Simulador](https://argelion14.github.io/discord-voice-telegram-notifier/es/simulator/)

Recibe avisos de entrada, salida y traslado en canales de voz. El panel en español permite editar las conexiones, los filtros y los mensajes. El bot observa los estados de voz y no graba audio.

## Despliegue en Linux o ZimaBoard

Necesitas Docker con Compose y el puerto local 8080 libre. Desde la raíz de este repositorio, prepara un directorio privado para el usuario del contenedor (UID 10001). En una instalación nueva ejecuta lo siguiente.

```bash
sudo install -d -m 700 -o 10001 -g 10001 ./data
docker compose up -d --build --wait
curl -fsS http://127.0.0.1:8080/health
```

Si ya tienes datos, haz una copia antes de actualizar y comprueba que el UID 10001 pueda leer y escribir en la carpeta y sus archivos. El montaje es `./data:/data`. Nunca hagas público el directorio.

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
- Usa una zona IANA como `Europe/Madrid` o `America/Bogota` y un formato como `%d/%m/%Y %H:%M:%S %Z`. El historial muestra la fecha de envío en UTC y conserva los 500 últimos envíos correctos, incluidas las pruebas.
- La cola en memoria admite 200 avisos. Se realizan hasta cuatro intentos ante fallos transitorios, con esperas de 1, 2 y 4 segundos. Tras un HTTP 429, la cola y los envíos de prueba respetan la espera completa de Telegram. Si supera los 60 segundos o se agotan los intentos, se abandona el aviso actual y se mantiene la pausa para el siguiente. Los mensajes pendientes pueden perderse al reiniciar o cambiar de destino. Un reintento tras un timeout puede duplicar un aviso. El último error de Telegram se borra al enviar correctamente.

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

El [procedimiento de CI/CD](CI-CD.md) explica cómo proteger `main`, ejecutar una simulación y configurar GHCR. Cada push a `main` espera al CI de ese commit antes de preparar la release. Docker Hub queda como opción manual independiente.
