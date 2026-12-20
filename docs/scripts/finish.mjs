import { writeFileSync, readFileSync, existsSync } from "node:fs";
import sharp from "sharp";
import { site, base, link } from "../src/project.mjs";
const old = {
  es: {
    caracteristicas: "start",
    instalacion: "docker",
    configuracion: "panel",
    despliegue: "devices",
    ejemplos: "simulator",
  },
  en: {
    features: "start",
    installation: "docker",
    configuration: "panel",
    deployment: "devices",
    examples: "simulator",
  },
};
function redirect(file, to, lang) {
  writeFileSync(
    "dist/" + file,
    `<!doctype html><html lang="${lang}"><head><meta charset="utf-8"><title>Voz</title><link rel="canonical" href="${site + to}"><meta http-equiv="refresh" content="0;url=${to}"></head><body><a href="${to}">Voz</a></body></html>`,
  );
}
for (const [lang, pages] of Object.entries(old)) {
  for (const [name, target] of Object.entries(pages))
    redirect(lang + "/" + name + ".html", link(lang, target), lang);
}
if (!existsSync("dist/index.html")) {
  const home = readFileSync("dist/es/index.html", "utf8");
  writeFileSync(
    "dist/index.html",
    home.replace(
      "<head>",
      `<head><meta http-equiv="refresh" content="0;url=${link("es")}">`,
    ),
  );
}
writeFileSync(
  "dist/404.html",
  `<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex"><title>404 · Voz</title>
<style>body{background:#0b0e16;color:#fff;font:1.2rem system-ui;max-width:38rem;margin:16vh auto;padding:24px}a{color:#66e6ca}</style></head>
<body><main><img src="${base}/voice.svg" alt="Voz"><h1>404 · Página no encontrada</h1>
<p><a href="${link("es")}">Inicio</a> · <a href="${link("es", "start")}">Primeros pasos</a></p>
<p lang="en">Page not found. <a href="${link("en")}">Go to the English site</a></p></main></body></html>`,
);
writeFileSync(
  "dist/robots.txt",
  `User-agent: *\nAllow: /\nSitemap: ${site + base}/sitemap-index.xml\n`,
);
const wave = Array.from({ length: 100 }, (_, i) => {
  const h =
    12 +
    180 * Math.sin(i * 0.22) ** 2 * (0.35 + 0.65 * Math.sin(i * 0.93) ** 2);
  return `<rect x="${56 + i * 11}" y="${465 - h / 2}" rx="4" width="7" height="${h}" fill="${i < 42 ? "#8993ff" : "#66e6ca"}"/>`;
}).join("");
const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630">
<rect width="1200" height="630" fill="#0b0e16"/>
<g font-family="sans-serif" font-weight="bold"><text x="60" y="160" font-size="110" fill="#66e6ca">Voz</text>
<text x="60" y="290" font-size="80" fill="#f3f5ff">Discord → Telegram</text></g>${wave}</svg>`;
await sharp(Buffer.from(svg)).png().toFile("dist/social.png");
