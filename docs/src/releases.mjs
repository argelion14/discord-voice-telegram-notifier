import { execFileSync } from "node:child_process";
import { readFileSync, existsSync } from "node:fs";
import { repo } from "./project.mjs";
const git = (...args) =>
  execFileSync("git", args, {
    encoding: "utf8",
    stdio: ["ignore", "pipe", "pipe"],
  }).trim();
const stable = /^v\d+\.\d+\.\d+$/;
function load() {
  if (existsSync("src/generated/github.json"))
    return JSON.parse(readFileSync("src/generated/github.json", "utf8"));
  // An offline build only knows about local tags. Do not invent live statistics.
  try {
    return {
      releases: git("tag", "--sort=-version:refname")
        .split("\n")
        .filter((t) => stable.test(t))
        .map((tag_name) => ({ tag_name })),
    };
  } catch {
    return { releases: [] };
  }
}
const data = load();
export const stats = data.stats;
export const releases = data.releases
  .filter((r) => !r.draft && !r.prerelease && stable.test(r.tag_name))
  .sort((a, b) => b.tag_name.localeCompare(a.tag_name, "en", { numeric: true }))
  .map((r) => ({
    tag: r.tag_name,
    version: r.tag_name.slice(1),
    date: r.published_at?.slice(0, 10),
    notes: r.body || "",
    url: repo + "/releases/tag/" + r.tag_name,
  }));
export const latest = releases[0];
export function snapshot(tag, lang) {
  if (!stable.test(tag) || !["es", "en"].includes(lang))
    throw Error("Invalid archive");
  const dir = `docs/src/content/docs/${lang}`;
  const files = git("ls-tree", "--full-tree", "--name-only", tag, dir + "/")
    .split("\n")
    .filter((f) => f.endsWith(".md"));
  const read = (file) => git("show", tag + ":" + file);
  if (!files.length)
    return [
      { title: "README", body: read("README.md").replace(/^# .+\n/, "") },
    ];
  return files.map((file) => {
    const src = read(file);
    return {
      title: src.match(/^title: (.+)$/m)?.[1] || file,
      body: src.replace(/^---[\s\S]*?\n---\s*/, ""),
    };
  });
}
