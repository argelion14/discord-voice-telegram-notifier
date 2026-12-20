export const slug = "argelion14/discord-voice-telegram-notifier";
export const repo = "https://github.com/" + slug;
export const site = "https://argelion14.github.io";
export const base = "/discord-voice-telegram-notifier";
export const image = "ghcr.io/" + slug;
export const locales = ["es", "en"];
export const link = (lang, path = "") =>
  base + "/" + lang + "/" + (path ? path + "/" : "");
