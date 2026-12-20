---
title: Traefik y Nginx Proxy Manager
description: Publica el panel por HTTPS después de crear la cuenta de administración.
---

Primero completa el [alta local](../start/). Para exponer el panel, usa un subdominio propio que apunte al proxy, preferiblemente con acceso restringido por VPN. Esta web pública nunca necesita acceso a tu panel.

## Traefik

Selecciona Traefik en el [generador](../compose/), indica el dominio y el nombre de la red externa compartida. Comprueba que Traefik esté unido a esa red, con el proveedor Docker, el punto de entrada `websecure` y el resolver de certificados indicado. Las etiquetas dirigen el tráfico al puerto interno 8080.

## Nginx Proxy Manager

Conecta el proxy a la red elegida en el generador. En **Proxy Hosts** añade el dominio y reenvía por HTTP a `discord-voice-notifier` en el puerto `8080`. Solicita un certificado en **SSL** y activa **Force SSL**.

## Sesiones

El generador activa `COOKIE_SECURE=true` al elegir un proxy. Recrea el contenedor y accede por HTTPS. El panel ignora las cabeceras de IP reenviadas, por lo que varios clientes del proxy pueden compartir el límite de intentos.
