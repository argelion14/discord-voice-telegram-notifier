import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { parse } from "yaml";
import { compose } from "../src/tools/compose.mjs";
import { templates, preview, allowed } from "../src/tools/messages.mjs";
const config = {
  version: "0.1.0",
  path: "./data",
  port: "8080",
  arch: "auto",
  health: true,
  logs: true,
  restart: true,
  proxy: "none",
};
const data = {
  event: "move",
  from: "A",
  to: "B",
  user: "Luna",
  guild: "Club",
  time: "20:33",
};
test("Compose, TLS, proxies and resources", () => {
  for (const proxy of ["none", "traefik", "nginx"])
    for (const arch of ["auto", "arm64", "amd64"]) {
      const doc = parse(
        compose({
          ...config,
          arch,
          proxy,
          network: "proxy",
          domain: "voz.example.com",
          resolver: "le",
          cpu: "0.5",
          memory: "512",
          limits: true,
        }),
      );
      const service = doc.services["discord-voice-notifier"];
      assert.equal(
        service.platform,
        arch === "auto" ? undefined : "linux/" + arch,
      );
      assert.equal(
        service.environment?.COOKIE_SECURE,
        proxy === "none" ? undefined : "true",
      );
      assert.equal(service.deploy.resources.limits.cpus, "0.5");
      assert.equal(service.ports[0], "127.0.0.1:8080:8080");
      assert.equal(!!service.labels, proxy === "traefik");
      assert.equal(!!doc.networks, proxy !== "none");
      assert.match(service.healthcheck.test[3], /8080\/health/);
    }
});
test("Compose uses one service and a direct bind mount", () => {
  const root = parse(
    readFileSync(new URL("../../docker-compose.yml", import.meta.url), "utf8"),
  );
  for (const [doc, path] of [
    [root, "./data"],
    [parse(compose(config)), "./data"],
    [parse(compose({ ...config, path: "/opt/voz/data" })), "/opt/voz/data"],
  ]) {
    assert.deepEqual(Object.keys(doc.services), ["discord-voice-notifier"]);
    const app = doc.services["discord-voice-notifier"];
    assert.deepEqual(app.volumes, [
      { type: "bind", source: path, target: "/data" },
    ]);
    assert.equal(app.depends_on, undefined);
    assert.equal(app.cap_add, undefined);
    assert.equal(app.user, undefined);
    assert.equal(doc.volumes, undefined);
  }
});
test("Invalid and unsafe values", () => {
  for (const settings of [
    { path: "/" },
    { path: "./../local" },
    { path: "/tmp/$(id)" },
    { port: 65536 },
    { port: "-1" },
    { version: "1:2" },
    {
      proxy: "traefik",
      network: "proxy",
      domain: "invalid host",
      resolver: "le",
    },
  ])
    assert.throws(() => compose({ ...config, ...settings }));
});
test("Message formats mirror the bot", () => {
  for (const event of ["join", "move", "leave"])
    for (const es of [true, false]) {
      const input = { ...data, event };
      for (const text of templates(event, es))
        assert.match(preview(text, input), /Luna/);
      assert.equal(
        preview("{from_channel}-{to_channel}-{channel}", input),
        { join: "-B-B", move: "A-B-B", leave: "A--A" }[event],
      );
    }
  assert.equal(preview("{user.x}", data), null);
  assert.equal(preview("{user}", { ...data, user: "{time}" }), "{time}");
  assert.equal(preview("x".repeat(2001), data), null);
});
test("Event and room precedence", () => {
  assert.ok(allowed(data, { move: true, room: "A" }));
  for (const filter of [
    { move: false },
    { room: "Z" },
    { ignored: "Luna" },
    { guild: "Other" },
    { room: "B", excluded: "A" },
  ])
    assert.ok(!allowed(data, { move: true, ...filter }));
});
