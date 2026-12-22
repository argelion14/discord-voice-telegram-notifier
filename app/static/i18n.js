"use strict";
const rootElement = document.documentElement;
const preference = matchMedia("(prefers-color-scheme: dark)");
function applyTheme() {
  rootElement.dataset.theme = localStorage.getItem("voz-theme") || (preference.matches ? "dark" : "light");
}
applyTheme();
preference.addEventListener("change", applyTheme);
let lang = localStorage.getItem("voz-language") === "en" ? "en" : "es";
const en = {
  "Actualización disponible":"Update available", "Notas de":"Release notes for",
  "Ejecuta el comando en el servidor si usas una imagen publicada. Si has fijado un tag, cambia primero la versión en tu Compose. Este panel no instala actualizaciones.":"Run this command on the server for published images. For pinned tags, update the version in Compose first. This panel does not install updates.",
  "Administrador":"Administrator", "Editar perfil":"Edit profile", "Cambiar contraseña":"Change password",
  "Autenticación en dos pasos":"Two-factor authentication", "Cerrar sesión":"Sign out",
  "Conexiones":"Connections", "Eventos y filtros":"Events and filters", "Plantillas":"Templates",
  "Historial":"History", "Registro de auditoría":"Audit log", "Ajustes":"Settings", "Acerca de":"About",
  "Actividad de voz":"Voice activity", "Actualizar estado":"Refresh status",
  "Conectado":"Connected", "Desconectado":"Disconnected", "Sin envíos":"No deliveries", "Enviado":"Delivered",
  "Enviadas hoy":"Sent today", "Entradas / Salidas / Traslados · 24 h":"Joins / Leaves / Moves · 24 h",
  "Servidores vigilados":"Watched servers", "Canales vigilados":"Watched channels", "Todos":"All",
  "Últimas notificaciones":"Latest notifications", "Ver historial →":"View history →",
  "Sin notificaciones todavía":"No notifications yet", "Configurar conexiones →":"Set up connections →",
  "Token de Discord":"Discord token", "Token de Telegram":"Telegram token", "ID del chat de Telegram":"Telegram chat ID",
  "Guardar configuración":"Save settings", "Enviar notificación de prueba":"Send test notification",
  "Usa la configuración guardada.":"Uses saved settings.", "Mostrar":"Show", "Ocultar":"Hide",
  "Entrada":"Join", "Salida":"Leave", "Traslado":"Move", "Ignorar bots":"Ignore bots",
  "Antirrebote en segundos":"Cooldown in seconds", "Canales ignorados":"Ignored channels",
  "Usuarios ignorados":"Ignored users", "Servidores ignorados":"Ignored servers",
  "Separa los IDs con comas. Una lista vacía no restringe. Las exclusiones tienen prioridad.":"Separate IDs with commas. Empty lists allow all. Exclusions take priority.",
  "Restaurar mensaje original":"Restore original message", "Tipo":"Type", "Usuario":"User", "Fecha":"Date",
  "Evento":"Event", "Mensaje":"Message", "Acción":"Action", "Actualizar":"Refresh", "Exportar CSV":"Export CSV",
  "Nivel":"Level", "Anterior":"Previous", "Siguiente":"Next", "Prueba":"Test", "Actualización":"Update",
  "Zona horaria":"Time zone", "Formato de hora":"Time format", "Idioma":"Language", "Enviar sin sonido":"Send silently",
  "Ajustes de actualización":"Update settings", "Comprobar actualizaciones automáticamente":"Automatically check for updates",
  "Intervalo de comprobación":"Check interval", "Avisarme por Telegram cuando haya una versión nueva":"Notify me via Telegram about new versions",
  "Si desactivas las comprobaciones, se detienen las consultas a GitHub y los avisos de versión.":"Disabling checks stops GitHub requests and version notifications.",
  "Comprobaciones desactivadas por la configuración del contenedor.":"Checks are disabled by container settings.",
  "Guardar preferencias":"Save preferences", "Versión":"Version", "Al día":"Up to date", "Repositorio":"Repository",
  "Compilación":"Build", "Última consulta":"Last check", "Última publicación":"Latest release", "Comprobar ahora":"Check now",
  "Fecha desconocida":"Unknown date", "Desconocido":"Unknown", "Comprobación pendiente":"Check pending",
  "No se pudo comprobar":"Check failed", "dev · Compilación de desarrollo":"dev · Development build",
  "Configuración inicial":"Initial setup", "Iniciar sesión":"Sign in", "Entrar":"Sign in", "Contraseña":"Password",
  "Crea la cuenta de administración para proteger el panel.":"Create an administrator account to secure the panel.",
  "Accede para gestionar los avisos de voz.":"Sign in to manage voice notifications.",
  "Mínimo 12 caracteres.":"At least 12 characters.", "Crear administrador":"Create administrator",
  "Nombre visible":"Display name", "Eliminar avatar":"Remove avatar", "Guardar perfil":"Save profile",
  "Contraseña actual":"Current password", "Nueva contraseña":"New password", "Activada":"Enabled",
  "Desactivada":"Disabled", "Códigos disponibles":"Codes left", "Dispositivos de confianza":"Trusted devices",
  "Revocar dispositivos y otras sesiones":"Revoke devices and other sessions",
  "Exigir 2FA a todos los usuarios":"Require 2FA for all users", "Guardar política":"Save policy",
  "Regenerar códigos":"Regenerate codes", "Desactivar 2FA":"Disable 2FA", "Configurar 2FA":"Set up 2FA",
  "Confirma tu contraseña para vincular una aplicación de autenticación.":"Confirm your password to link an authenticator app.",
  "Códigos de recuperación":"Recovery codes", "Guárdalos ahora en un lugar seguro. Solo se muestran una vez y cada código sirve para un acceso.":"Store them safely now. They are displayed once and each code works once.",
  "Descargar .txt":"Download .txt", "Copiar":"Copy", "Copiado":"Copied", "Usa Ctrl+C":"Use Ctrl+C",
  "Vincula tu aplicación":"Link your app", "Escanea el QR o introduce la clave manualmente. Dispones de diez minutos.":"Scan the QR code or enter the key manually within ten minutes.",
  "Volver al panel":"Back to dashboard", "Activar 2FA":"Enable 2FA", "Código de seis dígitos":"Six-digit code",
  "Código TOTP o de recuperación":"TOTP or recovery code", "Código de recuperación":"Recovery code",
  "Verifica tu identidad":"Verify your identity", "Usar un código de recuperación":"Use a recovery code",
  "Confiar en este dispositivo durante 30 días":"Trust this device for 30 days", "Verificar":"Verify",
  "Volver al inicio":"Back to sign in", "Usar TOTP":"Use TOTP", "Cambiar tema":"Toggle theme",
  "Cargando…":"Loading…", "Sin resultados":"No results", "No se pudo cargar. Vuelve a intentarlo.":"Could not load. Try again.",
  "Hay cambios sin guardar. ¿Descartarlos?":"Discard unsaved changes?",
  "Selecciona PNG, JPG o WebP de hasta 1 MB.":"Select a PNG, JPG or WebP up to 1 MB.",
  "No se pudo verificar el código.":"Could not verify the code.", "Configuración guardada.":"Settings saved.",
  "Usuario o contraseña incorrectos.":"Incorrect username or password.", "Contraseña actual incorrecta.":"Incorrect current password.",
  "Perfil actualizado.":"Profile updated.", "Seguridad actualizada.":"Security updated.", "Contraseña actualizada.":"Password updated."
};
const es = Object.fromEntries(Object.keys(en).map(key => [key, key]));
const dictionaries = {es, en};
const t = key => Object.hasOwn(dictionaries[lang], key) ? dictionaries[lang][key] : key;
const originals = new WeakMap();
function translate(locale) {
  lang = locale;
  rootElement.lang = lang;
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const node = walker.currentNode;
    if (node.parentElement.closest('[translate="no"],textarea,code,script')) continue;
    const source = originals.get(node) || node.nodeValue;
    const key = source.trim();
    if (key.includes("Actualización disponible: v") || key.startsWith("Notas de v")) {
      originals.set(node, source);
      node.nodeValue = source.replace("Actualización disponible", t("Actualización disponible")).replace("Notas de", t("Notas de"));
    } else if (Object.hasOwn(es, key)) {
      originals.set(node, source);
      node.nodeValue = source.replace(key, t(key));
    }
  }
  document.querySelectorAll("[aria-label]").forEach(el => {
    el.dataset.label ||= el.getAttribute("aria-label");
    el.setAttribute("aria-label", t(el.dataset.label));
  });
}
