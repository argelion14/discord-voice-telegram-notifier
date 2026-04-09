---
layout: default
title: Examples
lang: en
---

# 📖 Examples and Use Cases

## 💼 Common Use Cases

### Gaming Communities/Servers

**Situation**: Your community plays different games at different times.

**Solution**: Run the bot to know when people are connected without being on Discord all day.

**Benefit**: Never miss a group gaming session.

```env
# Bot in gaming server
DISCORD_BOT_TOKEN=token_here
TELEGRAM_BOT_TOKEN=token_here
TELEGRAM_CHAT_ID=your_chat_id
```

### Remote Work Teams

**Situation**: Your team has impromptu voice meetings and you want to be informed.

**Solution**: Bot notifies when someone creates or joins a meeting channel.

**Benefit**: Don't miss important meetings.

### Education Servers

**Situation**: You manage virtual classes on Discord.

**Solution**: Configure the bot to notify when students connect to voice sessions.

**Benefit**: Verify attendance through Telegram notifications.

### Community Monitoring

**Situation**: You manage a large server and want to monitor activity.

**Solution**: Route all notifications to a private Telegram channel.

**Benefit**: Control panel of your server in one place.

## 🔧 Configuration Examples

### Example 1: Basic Bot

The simplest example - notify all voice events:

```env
DISCORD_BOT_TOKEN=123456789:ABCdef...
TELEGRAM_BOT_TOKEN=1234567890:ABCdef...
TELEGRAM_CHAT_ID=987654321
```

**Result**: You'll receive all voice notifications from the server.

### Example 2: Server Filter

Monitor only a specific server:

```env
DISCORD_BOT_TOKEN=your_token
TELEGRAM_BOT_TOKEN=your_token
TELEGRAM_CHAT_ID=your_chat
DISCORD_GUILD_ID=12345678  # Server ID to monitor
```

**Result**: Only notifications from the specified server.

### Example 3: Notify Multiple Chats

Run multiple bot instances with different `TELEGRAM_CHAT_ID` values:

**File `.env.production`**:
```env
DISCORD_BOT_TOKEN=token
TELEGRAM_BOT_TOKEN=token
TELEGRAM_CHAT_ID=1111111111  # Main channel
```

**File `.env.backup`**:
```env
DISCORD_BOT_TOKEN=token
TELEGRAM_BOT_TOKEN=token
TELEGRAM_CHAT_ID=2222222222  # Backup/logging
```

Run both:
```bash
DISCORD_BOT_TOKEN=... TELEGRAM_BOT_TOKEN=... TELEGRAM_CHAT_ID=... python bot.py &
DISCORD_BOT_TOKEN=... TELEGRAM_BOT_TOKEN=... TELEGRAM_CHAT_ID=... python bot.py &
```

## 📱 Notification Examples

Here's what real notifications look like in Telegram:

### When someone joins

```
👤 John joined #gaming
Server: My Community
Time: 10:30 AM
```

### When someone leaves

```
👤 Maria left #meeting
Server: Work Team
Time: 11:45 AM
```

### Channel switch

```
👤 Carlos switched from #general-chat to #important-call
Server: My Community
Time: 02:15 PM
```

## 🎯 Complete Workflow

### Step 1: Initial Setup

```bash
git clone https://github.com/argelion14/discord-voice-telegram-notifier.git
cd discord-voice-telegram-notifier
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your tokens
```

### Step 2: Local Test

```bash
python discord_telegram_bot.py
```

### Step 3: Verify in Telegram

1. Join a voice channel on Discord (where the bot has access)
2. Check your Telegram chat
3. You should receive a notification within seconds

### Step 4: Deploy

```bash
# If using Railway/Render, just git push
git add .
git commit -m "Configuration for deployment"
git push origin main
```

### Step 5: Continuous Monitoring

- Access the service logs
- Verify events are being captured
- Occasionally test the bot by joining voice channels

## 💡 Tips and Tricks

### Automate Notifications

Create scripts to automatically run the bot on startup:

**In Linux/Mac**, add to `crontab`:
```
@reboot /home/user/my-bot/start.sh
```

### Log Events

Modify the bot to save an event log:

```python
# In your bot instance
with open('voice_events.log', 'a') as f:
    f.write(f"{user} joined {channel} at {timestamp}\n")
```

### Integration with Other Tools

Send notifications to multiple destinations:
- Discord (webhook)
- Slack (webhook)
- Discord (this bot)
- Telegram (this bot)

### Advanced Filters

Create different profiles based on criteria:
- Time of day
- Specific channel
- Specific user
- Specific server

## 🐛 Debugging

If something doesn't work:

### Enable Detailed Logs

Modify the bot for more verbosity:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Verify Tokens

Use the API directly:

```bash
# Discord
curl -X GET https://discord.com/api/v10/users/@me \
  -H "Authorization: Bot {token}"

# Telegram
curl https://api.telegram.org/bot{token}/getMe
```

### Test Telegram Webhook

```bash
curl -X POST https://api.telegram.org/bot{token}/sendMessage \
  -d "chat_id={chat_id}&text=Test"
```

---

Need more help? Check the [GitHub repository](https://github.com/argelion14/discord-voice-telegram-notifier/issues) to report issues.
