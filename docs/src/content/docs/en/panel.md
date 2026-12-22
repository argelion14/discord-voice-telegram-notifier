---
title: Panel and environment
description: Manage connections, sessions and initial environment values.
---

## First login

Create a username of 1–64 characters and a password of 12–256 characters. Alternatively provide both administrator variables before creating the account. Change your password in the avatar menu to invalidate older sessions.

## Optional variables

| Variable                                    | Effect                                            |
| ------------------------------------------- | ------------------------------------------------- |
| `ADMIN_USER` and `ADMIN_PASSWORD`           | Initial account                                   |
| `DISCORD_TOKEN`                             | Initial Discord token                             |
| `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` | Initial Telegram destination                      |
| `SECRET_KEY`                                | External Fernet key instead of `/data/secret.key` |
| `COOKIE_SECURE`                             | Set to `true` for HTTPS                           |
| `DATA_DIR`                                  | Process data path, default `/data`                |
| `SMOKE_TEST`                                | Set to `1` to disable both integrations for tests |

The repository Compose imports the admin, connection, key and cookie variables. Generated Compose uses web setup. Tokens and chat are imported only once. SQLite takes precedence afterwards, even when a value is cleared.

## Everyday use

Save before refreshing status or sending a test. Changing the token restarts Discord. History holds 500 successful messages in the configured time zone. Tokens are encrypted and visible to the authenticated administrator.

## Two-factor authentication

Open **Two-factor authentication** in the avatar menu, confirm your password, scan the QR code and verify the code. Keep the ten single-use recovery codes off your phone. You can revoke devices, regenerate codes and require the second factor once enabled.

If you lose your phone, sign in with one recovery code and use another to disable 2FA. If none remain, the host administrator can run `docker exec -it <container> python -m app.cli disable-2fa <username>`. Link a new authenticator and restore the policy.

Filter and export deliveries as CSV in **History**. Check **Audit log** for settings changes and **Logs** for operational events.
