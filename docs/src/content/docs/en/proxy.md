---
title: Traefik and Nginx Proxy Manager
description: Use HTTPS after creating the administrator locally.
---

Complete [local setup](../start/) first. Use a subdomain pointing to your proxy and restrict access through a VPN if possible. This public website never needs access to your panel.

## Traefik

Choose Traefik in the [generator](../compose/). Enter the domain and shared external network. Confirm Traefik uses that network, the Docker provider, the `websecure` entrypoint and the selected certificate resolver. Labels route traffic to internal port 8080.

## Nginx Proxy Manager

Join the proxy to the network selected in the generator. Under **Proxy Hosts** add your domain and forward via HTTP to `discord-voice-notifier` on port `8080`. Request a certificate in **SSL** and enable **Force SSL**.

## Sessions

The generator enables `COOKIE_SECURE=true` with a proxy. Recreate the container and use HTTPS. The panel ignores forwarded IP headers, so proxy clients may share a login rate limit.
