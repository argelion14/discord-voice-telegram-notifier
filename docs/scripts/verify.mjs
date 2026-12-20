import { chromium } from "playwright";
import { AxeBuilder } from "@axe-core/playwright";
import { HtmlValidate } from "html-validate";
import { preview } from "astro";
import { existsSync, readFileSync, readdirSync, mkdirSync } from "node:fs";
import assert from "node:assert/strict";
import { base, site } from "../src/project.mjs";
import { parse } from "yaml";

const html = new HtmlValidate({
  rules: {
    "no-dup-id": "error",
    "no-dup-attr": "error",
    "element-permitted-content": "error",
    "close-order": "error",
    "void-content": "error",
    "missing-doctype": "error",
  },
});
const errors = new Set();
for (const file of readdirSync("dist", { recursive: true }).filter((f) =>
  f.endsWith(".html"),
)) {
  const src = readFileSync("dist/" + file, "utf8");
  const report = await html.validateString(src);
  for (const result of report.results)
    for (const m of result.messages) errors.add(m.ruleId + " " + m.message);
  const path =
    base + "/" + file.replaceAll("\\", "/").replace(/index.html$/, "");
  for (const [, value] of src.matchAll(/\s(?:href|src)="([^"]+)"/g)) {
    const url = new URL(value, site + path);
    if (url.origin !== site) continue;
    const target =
      "dist" +
      decodeURIComponent(url.pathname.slice(base.length)) +
      (url.pathname.endsWith("/") ? "index.html" : "");
    if (!url.pathname.startsWith(base + "/") || !existsSync(target))
      errors.add("Missing " + url.pathname);
    else if (
      url.hash &&
      target.endsWith(".html") &&
      !readFileSync(target, "utf8").includes(
        'id="' + decodeURIComponent(url.hash.slice(1)) + '"',
      )
    )
      errors.add("Missing " + url.pathname + url.hash);
  }
}
console.log("HTML and links", Array.from(errors).slice(0, 20));
const server = await preview({
  server: { host: "127.0.0.1", port: 0 },
  logLevel: "error",
});
let browser;
try {
  browser = await chromium.launch(
    process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {},
  );
  const origin = "http://127.0.0.1:" + server.port;
  const context = await browser.newContext({
    colorScheme: "dark",
    permissions: ["clipboard-read", "clipboard-write"],
  });
  const page = await context.newPage();
  page.setDefaultTimeout(12000);
  page.on("pageerror", (err) => errors.add(String(err)));
  page.on("response", (r) => {
    if (r.status() >= 400) errors.add(r.status() + " " + r.url());
  });
  const visit = async (path) => {
    await page.goto(origin + base + "/" + path);
    await page.evaluate(() => document.fonts.ready);
  };
  mkdirSync("playwright-report", { recursive: true });
  for (const lang of ["es", "en"]) {
    const es = lang === "es";
    for (const name of [
      "",
      "demo",
      "compose",
      "simulator",
      "start",
      "versions",
    ]) {
      await visit(lang + "/" + (name ? name + "/" : ""));
      for (const width of [1366, 375]) {
        await page.setViewportSize({ width, height: 900 });
        if (es)
          await page.screenshot({
            path: `playwright-report/${name || "home"}-${width}.png`,
            fullPage: true,
          });
        if (
          await page.evaluate(
            () => document.documentElement.scrollWidth > innerWidth + 1,
          )
        )
          errors.add("Overflow " + name + " " + width);
        if (es) {
          const audit = await new AxeBuilder({ page })
            .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"])
            .analyze();
          for (const v of audit.violations)
            errors.add(
              name +
                " " +
                v.id +
                " " +
                v.nodes[0].target +
                " " +
                v.nodes[0].failureSummary,
            );
        }
      }
      await page.setViewportSize({ width: 1366, height: 900 });
      if (name === "demo") {
        await page.click("button[type=submit]");
        assert.equal(await page.locator("#history li").count(), 3);
        await page.selectOption("[name=excluded]", "General");
        await page.click("button[type=submit]");
        assert.equal(await page.locator("#history li").count(), 3);
        await page.click("button[type=reset]");
        await page.waitForFunction(
          () => document.querySelectorAll("#history li").length === 2,
        );
      }
      if (name === "compose") {
        const [plain] = await Promise.all([
          page.waitForEvent("download"),
          page.click("#download"),
        ]);
        await plain.saveAs("playwright-report/local-" + lang + ".yml");
        await page.selectOption("[name=proxy]", "nginx");
        await page.check("[name=limits]");
        await page.selectOption("[name=arch]", "arm64");
        const [nginx] = await Promise.all([
          page.waitForEvent("download"),
          page.click("#download"),
        ]);
        await nginx.saveAs("playwright-report/nginx-" + lang + ".yml");
        await page.selectOption("[name=proxy]", "traefik");
        await page.fill("[name=domain]", "test.example.org");
        const [download] = await Promise.all([
          page.waitForEvent("download"),
          page.click("#download"),
        ]);
        const yaml = readFileSync(await download.path(), "utf8");
        await download.saveAs("playwright-report/traefik-" + lang + ".yml");
        assert.ok(
          parse(yaml).services["discord-voice-notifier"].labels.includes(
            "traefik.enable=true",
          ),
        );
        await page.click("[data-copy=yaml]");
        assert.equal(
          (
            await page.evaluate(() => navigator.clipboard.readText())
          ).replaceAll("\r", ""),
          yaml,
        );
        await page.fill("[name=port]", "99999");
        assert.ok(await page.isDisabled("#download"));
      }
      if (name === "simulator") {
        await page.fill("#template", "{user} / {channel}");
        assert.equal(await page.textContent("#preview"), "Luna / Minecraft");
        await page.selectOption("[name=event]", "join");
        await page.selectOption("[name=event]", "move");
        assert.equal(await page.inputValue("#template"), "{user} / {channel}");
      }
    }
  }
  await visit("es/");
  await page.click("[data-open-modal]");
  await page.locator("dialog input").first().fill("Telegram");
  await page.locator("dialog a[href]").first().waitFor();
  await page.keyboard.press("Escape");
  await page.selectOption(".prefs starlight-lang-select select", base + "/en/");
  await page.waitForURL(origin + base + "/en/");
  await page.goto(origin + base + "/es/instalacion.html");
  await page.waitForURL(origin + base + "/es/docker/");
  await page.locator(".snippet button").first().click();
  assert.match(
    await page.evaluate(() => navigator.clipboard.readText()),
    /docker run/,
  );
  await page.emulateMedia({ colorScheme: "light" });
  await visit("es/compose/");
  await page.screenshot({ path: "playwright-report/light.png" });
  console.log("Browser checks", Array.from(errors).slice(0, 20));
  assert.equal(errors.size, 0);
} finally {
  await browser?.close();
  await server.stop();
}
