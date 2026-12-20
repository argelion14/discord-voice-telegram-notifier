import { execFileSync } from "node:child_process";
import { mkdirSync, writeFileSync } from "node:fs";
import { slug, image } from "../src/project.mjs";
const api = (path, ...args) =>
  JSON.parse(
    execFileSync("gh", ["api", "repos/" + slug + path, ...args], {
      encoding: "utf8",
      maxBuffer: 20_000_000,
    }),
  );
const repo = api("");
const releases = api("/releases?per_page=100", "--paginate", "--slurp")
  .flat()
  .filter(
    (r) => !r.draft && !r.prerelease && /^v\d+\.\d+\.\d+$/.test(r.tag_name),
  )
  .map(({ tag_name, published_at, body }) => ({
    tag_name,
    published_at,
    body,
  }));
const run = api(
  "/actions/workflows/ci.yml/runs?branch=main&event=push&status=completed&per_page=1",
).workflow_runs[0];
const stats = {
  stars: repo.stargazers_count,
  forks: repo.forks_count,
  ci: run?.conclusion,
};
if (releases.length) {
  try {
    const raw = execFileSync(
      "docker",
      ["buildx", "imagetools", "inspect", "--raw", image + ":latest"],
      { encoding: "utf8" },
    );
    stats.architectures = JSON.parse(raw)
      .manifests.filter((m) => m.platform?.os === "linux")
      .map((m) => m.platform.architecture.toUpperCase())
      .join(" / ");
  } catch {
    console.warn(
      "GHCR manifest unavailable. Using the supported platforms from release.yml.",
    );
  }
}
mkdirSync("src/generated", { recursive: true });
writeFileSync("src/generated/github.json", JSON.stringify({ stats, releases }));
