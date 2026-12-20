import { defineConfig } from "astro/config";
import starlight from "@astrojs/starlight";
import { site, base, repo } from "./src/project.mjs";

const group = (label, en, ...slugs) => ({
  label,
  translations: { en },
  items: slugs.map((slug) => ({ slug })),
});
export default defineConfig({
  site,
  base,
  trailingSlash: "always",
  integrations: [
    starlight({
      title: "Voz",
      expressiveCode: false,
      defaultLocale: "es",
      locales: { es: { label: "Español" }, en: { label: "English" } },
      favicon: "/voice.svg",
      social: [{ icon: "github", label: "GitHub", href: repo }],
      components: {
        Header: "./src/components/Header.astro",
        Hero: "./src/components/Home.astro",
      },
      customCss: [
        "@fontsource-variable/inter/index.css",
        "@fontsource-variable/manrope/index.css",
        "./src/site.css",
      ],
      editLink: { baseUrl: repo + "/edit/main/docs/" },
      sidebar: [
        group("Primeros pasos", "Getting started", "start", "connect"),
        group("Herramientas", "Tools", "demo", "compose", "simulator"),
        group("Despliegue", "Deployment", "docker", "devices", "proxy"),
        group(
          "Administración",
          "Administration",
          "panel",
          "filters",
          "maintenance",
          "help",
        ),
        group("Proyecto", "Project", "versions", "contribute"),
      ],
      head: [
        {
          tag: "meta",
          attrs: {
            property: "og:image",
            content: new URL(base + "/social.png", site).href,
          },
        },
        {
          tag: "meta",
          attrs: { name: "twitter:card", content: "summary_large_image" },
        },
        {
          tag: "meta",
          attrs: {
            name: "twitter:image",
            content: new URL(base + "/social.png", site).href,
          },
        },
      ],
    }),
  ],
});
