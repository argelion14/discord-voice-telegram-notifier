---
title: Filtros y plantillas
description: Elige eventos, canales, usuarios y formatos de mensaje.
---

## A quién vigilar

Activa el modo desarrollador de Discord para copiar IDs numéricos. Separa los IDs con comas o espacios. Una lista vacía permite todos los valores. Para un traslado basta con vigilar uno de los dos canales. Ignorar cualquiera de los dos bloquea el aviso. Puedes excluir usuarios y bots.

## Cuándo avisar

Entradas, salidas y traslados se activan de forma independiente. Silenciar el micrófono no genera un evento. El intervalo por servidor, usuario y tipo de evento es de 10 segundos por defecto. Usa 0 para desactivarlo. El modo silencioso quita el sonido de Telegram.

## Texto del aviso

Prueba estas variables en el [simulador](../simulator/).

- `{user}` y `{guild}` muestran el nombre visible y el servidor.
- `{channel}` es el destino o, al salir, el origen.
- `{from_channel}` y `{to_channel}` quedan vacíos cuando no existen.
- `{time}` usa una zona IANA como `Europe/Madrid` y un formato como `%d/%m/%Y %H:%M:%S`.

La plantilla admite 2000 caracteres de texto plano. El envío se limita a 4096.
