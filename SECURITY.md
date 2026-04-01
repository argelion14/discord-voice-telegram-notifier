# 🔒 Security Policy

## Reporting Security Vulnerabilities

If you discover a security vulnerability in this project, **please do not open a public issue**. Instead, we ask that you please report the vulnerability to us privately.

### How to Report

1. **Email**: Send a detailed report to the repository owner with:
   - Description of the vulnerability
   - Affected components or versions
   - Potential impact
   - Proof of concept (if applicable)
   - Suggested fix (if you have one)

2. **GitHub Security Advisory**: You can also use GitHub's private vulnerability reporting feature:
   - Go to the repository
   - Click on "Security" tab
   - Select "Report a vulnerability"

### Timeline

We will:
- Acknowledge receipt within 48 hours
- Provide a timeline for a fix within 1 week
- Work with you to verify the fix before public disclosure
- Credit you in the security advisory (unless you prefer anonymity)

---

## Security Best Practices

### 🔑 Token Management

**Never hardcode tokens in your code or commit them to git.**

1. **Use Environment Variables**:
   ```bash
   export DISCORD_TOKEN="your_token_here"
   export TELEGRAM_BOT_TOKEN="your_token_here"
   export TELEGRAM_CHAT_ID="your_chat_id_here"
   ```

2. **Use `.env` files (Development only)**:
   - Create a `.env` file (add to `.gitignore`)
   - Never commit `.env` to version control
   - Use `python-dotenv` to load variables

3. **Use Secrets Management (Production)**:
   - GitHub Secrets (for CI/CD)
   - Docker Secrets (for Docker Swarm)
   - Kubernetes Secrets (for Kubernetes)
   - HashiCorp Vault
   - AWS Secrets Manager
   - Azure Key Vault

### 🤖 Discord Bot Security

1. **Token Rotation**:
   - Rotate your Discord bot token regularly
   - If your token leaks, regenerate it immediately in developer portal

2. **Minimal Permissions**:
   - Grant only necessary intents in code
   - This project requires:
     - `voice_states` - for voice channel events
     - `members` - for member information
     - Avoid `message_content` if not needed

3. **Rate Limiting**:
   - The bot respects Discord's rate limiting automatically via `discord.py`
   - Avoid sending too many Telegram messages in quick succession

### 📱 Telegram Bot Security

1. **Token Protection**:
   - Never share your Telegram bot token
   - If compromised, delete and recreate the bot via BotFather

2. **Chat ID Security**:
   - Ensure you only notify trusted groups
   - Verify the `TELEGRAM_CHAT_ID` is correctly set

3. **Bot Commands**:
   - This bot doesn't accept user commands (safer)
   - It only sends notifications based on Discord events

### 🐳 Docker Security

1. **Image Scanning**:
   - GitHub automatically scans container images for vulnerabilities
   - Check the "Packages" section for security advisories

2. **Base Image**:
   - Uses official `python:3.11-slim` (lightweight and maintained)
   - Regularly rebuild images to get security patches

3. **Container Permissions**:
   - Run containers with minimal privileges
   - Don't run as root if possible

### 🚀 Deployment Security

1. **HTTPS Only**:
   - When deploying, use HTTPS for any exposed endpoints
   - The bot connects to Discord/Telegram APIs over HTTPS

2. **Network Security**:
   - Restrict outbound traffic to Discord and Telegram APIs only
   - Use firewalls to block unnecessary ports

3. **Monitoring**:
   - Log bot activity (without exposing tokens)
   - Monitor for unusual behavior
   - Set up alerts for failed authentications

---

## Vulnerable Dependency Management

### Automated Scanning

- GitHub Dependabot automatically scans dependencies for vulnerabilities
- Enable "Dependabot security updates" in repository settings
- Review and approve security updates promptly

### Manual Checking

```bash
# Check current dependencies
pip install pip-audit
pip-audit

# Keep dependencies updated
pip install --upgrade discord.py python-dotenv aiohttp
```

### Pinned Versions

Dependencies are pinned in `requirements.txt` to ensure consistency:
```
discord.py==2.3.2
python-dotenv==1.0.1
aiohttp==3.13.3
```

---

## Supported Versions

| Version | Supported          |
|---------|-------------------|
| latest  | ✅ Fully supported |
| older   | ❌ Not supported  |

We only support the latest version. Please keep your deployment up to date.

---

## Security Checklist for Deployment

Before deploying this bot to production:

- [ ] Tokens are stored in environment variables, not in code
- [ ] `.env` file is in `.gitignore`
- [ ] Using a private repository or securing sensitive data
- [ ] Regularly rotating Discord and Telegram bot tokens
- [ ] Running the latest version with security updates
- [ ] Dependencies are up to date
- [ ] Container images are from official sources
- [ ] Network policies restrict traffic appropriately
- [ ] Monitoring and logging are enabled
- [ ] Regular backups of configuration (excluding tokens)

---

## Additional Resources

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [CWE Top 25](https://cwe.mitre.org/top25/)
- [Discord.py Security Best Practices](https://discordpy.readthedocs.io/en/stable/)
- [Telegram Bot API Security](https://core.telegram.org/bots/security)
- [Docker Security Best Practices](https://docs.docker.com/engine/security/)

---

## Questions?

If you have security concerns or questions, please reach out privately rather than opening a public issue.

Thank you for helping keep this project secure! 🛡️
