---
title: Updates and backups
description: Protect SQLite and the key before upgrading or restoring.
---

## Consistent backup

With the default path, stop the service and archive the volume privately. Back up any external `SECRET_KEY` separately.

```bash
docker compose stop
sudo tar -czf voz-backup.tar.gz ./data
sudo chmod 600 voz-backup.tar.gz
docker compose start
```

Encrypt backups before moving them. History and filters are stored in plain text. Anyone holding the database and key can read tokens. Inform server members and restrict access to the destination chat.

## Updating

Review [versions](../versions/) and update the generated Compose image tag. Run `docker compose pull` then `docker compose up -d --wait`. For source builds update the checkout and run `docker compose up -d --build --wait`.

## Recovery

Stop the service and restore to a fresh directory. Use the backed-up version, check UID 10001 permissions and restore the same key. Verify login and delivery before retiring the previous installation. Changing `ADMIN_PASSWORD` does not overwrite an existing account. Without the original key, configure connections again in a new volume.
