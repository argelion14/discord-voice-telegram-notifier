---
layout: default
title: Configuration
lang: en
---

# 🔑 Bot Configuration

## Get Tokens and Credentials

You need three key elements:

1. **Discord Bot Token**
2. **Telegram Bot Token**
3. **Telegram Chat ID**

### 1️⃣ Discord Bot Token

#### Step 1: Go to Developer Portal

Access [Discord Developer Portal](https://discord.com/developers/applications)

#### Step 2: Create a New Application

- Click "New Application"
- Give it a name (e.g., "Voice Telegram Notifier")
- Accept the terms and create

#### Step 3: Go to Bot Section

- In the left menu, select "Bot"
- Click "Add Bot"

#### Step 4: Copy the Token

- In the "TOKEN" section, click "Copy"
- This is your `DISCORD_BOT_TOKEN`

<div class="alert alert-warning">
⚠️ **Important**: Never share this token. If you do accidentally, regenerate it immediately in the Developer Portal.
</div>

#### Step 5: Configure Bot Permissions

Under "OAuth2 > Scopes":
- Select: `bot`

Under "OAuth2 > Bot Permissions":
- Select: `Read Messages`
- Select: `View Channels`

#### Step 6: Add Bot to Your Server

1. Copy the URL generated under "OAuth2 > Scopes" (with `bot` selected)
2. Open the URL in your browser
3. Select your Discord server
4. Authorize the permissions

### 2️⃣ Telegram Bot Token

#### Step 1: Create a Bot on Telegram

1. Open Telegram
2. Search for `@BotFather`
3. Start a conversation with `/start`
4. Send the command `/newbot`

#### Step 2: Follow Instructions

BotFather will ask you for:
- **Bot Name**: E.g., "Discord Voice Notifier"
- **Bot Username**: E.g., "discord_voice_bot"

#### Step 3: Copy the Token

BotFather will send you a token like:
```
123456789:ABCdefGHIjklmnoPQRstuvwxyz
```

This is your `TELEGRAM_BOT_TOKEN`.

<div class="alert alert-warning">
⚠️ **Important**: This token is secret. Do not share it publicly.
</div>

### 3️⃣ Telegram Chat ID

#### Option A: Using a Group Chat

1. Invite your bot to a Telegram group
2. Send any message to the bot (e.g., `/start`)
3. Open this URL in your browser:
```
https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/getUpdates
```
Replace `{TELEGRAM_BOT_TOKEN}` with your token

4. Search in the JSON response for the `"chat"` section and copy the `"id"`
5. This is your `TELEGRAM_CHAT_ID`

#### Option B: Using a Private Chat

1. Write a message to your bot in private
2. Execute the URL above
3. Look for the `"from"` field and copy the `"id"`

**Note**: For group chats, the ID will be negative (e.g., `-123456789`)

### `.env` File

Once you have the three tokens, create a `.env` file in the project root:

```env
# Discord Bot Token
DISCORD_BOT_TOKEN=123456789:ABCdefGHIjklmnoPQRstuvwxyz

# Telegram Bot Token
TELEGRAM_BOT_TOKEN=1234567890:ABCdefghijklmnopqrstuvwxyzABCdefghijk

# Telegram Chat ID (can be private or group)
TELEGRAM_CHAT_ID=-123456789
```

<div class="alert alert-info">
ℹ️ **Tip**: You can have multiple `.env` files for different configurations (servers, users, etc.) and switch between them.
</div>

## Optional Environment Variables

Beyond the three required variables, you can configure:

### `DISCORD_GUILD_ID` (Optional)

Limit the bot to notifying only about a specific server:

```env
DISCORD_GUILD_ID=1234567890
```

To get the server ID:
1. Enable "Developer Mode" in Discord (Settings > Advanced)
2. Right-click the server
3. Select "Copy Server ID"

### `DISCORD_USER_ID` (Optional)

Notify only about a specific user's changes:

```env
DISCORD_USER_ID=9876543210
```

### Multiple Filters

You can run several bot instances with different filter configurations by editing your configuration files.

## Configuration Validation

The bot will automatically validate your configuration on startup:

```
✅ Discord Token valid
✅ Telegram Token valid
✅ Telegram chat valid
✅ Configuration ready
```

If there are any errors, the bot will show you a descriptive message.

## Security

<div class="alert alert-info">
**Security best practices:**

- ✅ Use a local `.env` file, don't commit to repository
- ✅ Regenerate tokens if shared accidentally
- ✅ Use private chats on Telegram when possible
- ✅ Review bot permissions in Discord regularly
</div>

---

Have your tokens configured? Continue with the [Installation Guide](/discord-voice-telegram-notifier/en/installation.html).
