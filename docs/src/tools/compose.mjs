import { stringify } from "yaml";
import { image } from "../project.mjs";
const identifier = /^[a-zA-Z0-9][a-zA-Z0-9_.-]{0,62}$/;
const host =
  /^(?=.{1,253}$)(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)+[a-zA-Z]{2,63}$/;
export function compose(o) {
  if (!/^(latest|\d+\.\d+\.\d+)$/.test(o.version)) throw Error("version");
  if (!["auto", "amd64", "arm64"].includes(o.arch)) throw Error("arch");
  if (!/^[1-9]\d{0,4}$/.test(o.port) || Number(o.port) > 65535)
    throw Error("port");
  if (
    !/^(?:\.?\/)(?:[\w.-]+\/)*[\w.-]+$/.test(o.path) ||
    o.path
      .split("/")
      .slice(1)
      .some((p) => p === ".." || p === ".")
  )
    throw Error("path");
  if (!["none", "traefik", "nginx"].includes(o.proxy)) throw Error("proxy");
  const service = {
    image: image + ":" + o.version,
    ...(o.arch !== "auto" && { platform: "linux/" + o.arch }),
    ...(o.restart && { restart: "unless-stopped" }),
    ports: [`127.0.0.1:${o.port}:8080`],
    volumes: [{ type: "bind", source: o.path, target: "/data" }],
  };
  const result = { services: { "discord-voice-notifier": service } };
  if (o.secure || o.proxy !== "none")
    service.environment = { COOKIE_SECURE: "true" };
  if (o.logs)
    service.logging = {
      driver: "json-file",
      options: { "max-size": "10m", "max-file": "3" },
    };
  if (o.health)
    service.healthcheck = {
      test: [
        "CMD",
        "python",
        "-c",
        "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/health',timeout=5).close()",
      ],
      interval: "30s",
      timeout: "10s",
      retries: 3,
      start_period: "10s",
    };
  if (o.limits) {
    if (
      !/^\d{1,2}(\.\d{1,2})?$/.test(o.cpu) ||
      Number(o.cpu) < 0.25 ||
      Number(o.cpu) > 32
    )
      throw Error("cpu");
    if (
      !/^\d{3,5}$/.test(o.memory) ||
      Number(o.memory) < 256 ||
      Number(o.memory) > 65536
    )
      throw Error("memory");
    service.deploy = {
      resources: { limits: { cpus: o.cpu, memory: o.memory + "M" } },
    };
  }
  if (o.proxy !== "none") {
    if (!identifier.test(o.network)) throw Error("network");
    service.networks = ["proxy"];
    result.networks = { proxy: { external: true, name: o.network } };
    if (o.proxy === "traefik") {
      if (!host.test(o.domain)) throw Error("domain");
      if (!identifier.test(o.resolver)) throw Error("resolver");
      service.labels = [
        "traefik.enable=true",
        "traefik.docker.network=" + o.network,
        "traefik.http.routers.voz.rule=Host(" +
          String.fromCharCode(96) +
          o.domain +
          String.fromCharCode(96) +
          ")",
        "traefik.http.routers.voz.entrypoints=websecure",
        "traefik.http.routers.voz.tls=true",
        "traefik.http.routers.voz.tls.certresolver=" + o.resolver,
        "traefik.http.services.voz.loadbalancer.server.port=8080",
      ];
    }
  }
  return stringify(result, { lineWidth: 0 });
}
