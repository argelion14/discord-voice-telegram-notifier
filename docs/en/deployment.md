---
layout: default
title: Deployment
lang: en
---

# 🚀 Deployment Guide

Here you'll find different options for deploying the bot in the cloud.

## 🚂 Railway (Recommended)

Railway is the easiest option and has a generous free tier.

### Step 1: Create Railway Account

1. Go to [railway.app](https://railway.app)
2. Click "Start Project"
3. Connect your GitHub account (or create one)

### Step 2: Create Project

1. Click "New Project"
2. Select "Deploy from GitHub Repo"
3. Authorize Railway on GitHub
4. Select the `discord-voice-telegram-notifier` repository

### Step 3: Configure Environment Variables

In Railway:
1. Go to "Variables"
2. Add your variables:
   - `DISCORD_BOT_TOKEN`
   - `TELEGRAM_BOT_TOKEN`
   - `TELEGRAM_CHAT_ID`

### Step 4: Configure Deployment

1. In "Settings", look for "Start Command"
2. Make sure it's configured to run the bot:
   ```
   python discord_telegram_bot.py
   ```

3. In "Deployment", select the `main` branch

### Step 5: Verify Deployment

Once deployed:
- Go to "Logs" to see the output
- You should see: "Bot connected and ready"
- Test the bot by having a user join a voice channel

<div class="alert alert-info">
✅ **Railway Advantages:**
- Free tier with $5/month
- Automatic deployment on git push
- Auto scaling
- No credit card required to start
</div>

## 🎨 Render

Render is another popular option with free hosting.

### Step 1: Create Account

1. Go to [render.com](https://render.com)
2. Create an account with GitHub

### Step 2: Create New Web Service

1. Click "New +"
2. Select "Web Service"
3. Connect your GitHub repository

### Step 3: Configure

Important fields:
- **Name**: discord-voice-notifier
- **Environment**: Python 3
- **Build Command**: `pip install -r requirements.txt`
- **Start Command**: `python discord_telegram_bot.py`
- **Instance Type**: Free

### Step 4: Add Secrets

In the "Environmental Variables" section:
- `DISCORD_BOT_TOKEN`
- `TELEGRAM_BOT_TOKEN`
- `TELEGRAM_CHAT_ID`

### Step 5: Deploy

Click "Create Web Service" and wait for deployment to complete.

<div class="alert alert-warning">
⚠️ **Render Note**: The free tier puts the service to sleep after 15 minutes of inactivity. For continuous deployment, consider a paid plan.
</div>

## 🐳 Docker on Your Own VPS

If you have your own server, you can deploy with Docker.

### Requirements

- VPS with Docker installed
- SSH access to the server
- Basic terminal knowledge

### Step 1: Connect to VPS

```bash
ssh user@your-vps-ip
```

### Step 2: Clone Repository

```bash
cd /opt
sudo git clone https://github.com/argelion14/discord-voice-telegram-notifier.git
cd discord-voice-telegram-notifier
```

### Step 3: Create `.env`

```bash
sudo nano .env
```

Add your variables and press Ctrl+X, Y, Enter to save.

### Step 4: Run with Docker Compose

```bash
sudo docker-compose up -d
```

To verify:
```bash
sudo docker-compose logs -f
```

### Step 5: Configure Auto-startup (Optional)

For the bot to restart automatically after reboots:

```bash
sudo systemctl enable docker
```

Create a systemd file at `/etc/systemd/system/discord-bot.service`:

```ini
[Unit]
Description=Discord Voice Telegram Notifier
After=docker.service
Requires=docker.service

[Service]
WorkingDirectory=/opt/discord-voice-telegram-notifier
ExecStart=/usr/bin/docker-compose up -d
ExecStop=/usr/bin/docker-compose down
Restart=always

[Install]
WantedBy=multi-user.target
```

Then:
```bash
sudo systemctl daemon-reload
sudo systemctl enable discord-bot
sudo systemctl start discord-bot
```

## ☁️ Other Options

### Heroku (Deprecated)

Heroku discontinued its free tier. Not recommended.

### Oracle Cloud Free

Oracle offers a permanent free VM:
1. Go to [oracle.com/cloud/free](https://www.oracle.com/cloud/free/)
2. Create an account
3. Deploy the bot using Docker on the free VM

### AWS, Google Cloud, Azure

All these platforms have "always free" options but require:
- More complex configuration
- Possible data costs
- Recommended for advanced users

## 📊 Options Comparison

| Service | Cost | Ease | Uptime | Recommended |
|---------|------|------|--------|------------|
| Railway | $5/mo | ⭐⭐⭐⭐⭐ | 99.9% | ✅ |
| Render | Free* | ⭐⭐⭐⭐ | 95% | ✅ |
| Own VPS | $5-10/mo | ⭐⭐ | 99% | ⭐ |
| Oracle Cloud | Free | ⭐⭐ | 95% | ⭐ |

*Render free sleeps after inactivity

## 🔍 Monitoring

After deployment, monitor:

- **Logs**: Regularly check bot logs
- **Errors**: Set up alerts for errors
- **Uptime**: Use a service like UptimeRobot to verify the bot is active

## 🆘 Troubleshooting

### Bot disconnects constantly

- Verify your Discord token is valid
- Check the server's internet connection
- Increase timeout in code if necessary

### Not receiving notifications

- Verify the bot is in the Discord server
- Check that it has permissions to see voice channels
- Verify the Telegram chat is valid

### High resource consumption

- This normally shouldn't happen
- If it does, report it to the repository with details

---

Deployed successfully? Continue with [Usage Examples](/discord-voice-telegram-notifier/en/examples.html).
