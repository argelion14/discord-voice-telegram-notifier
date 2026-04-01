# 🤝 Contributing Guide

Thank you for your interest in contributing to this project! This guide will help you understand how to contribute effectively.

---

## 🚀 Getting Started

### 1. Fork and Clone

```bash
# Fork the repository on GitHub
# Then clone your fork
git clone https://github.com/YOUR_USERNAME/discord-voice-telegram-notifier.git
cd discord-voice-telegram-notifier

# Add upstream remote
git remote add upstream https://github.com/argelion14/discord-voice-telegram-notifier.git
```

### 2. Create a Feature Branch

```bash
git checkout -b feature/your-feature-name
# or for bug fixes
git checkout -b bugfix/issue-description
```

### 3. Install Development Dependencies

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install development tools (optional but recommended)
pip install flake8 pylint black pytest bandit
```

---

## 📝 Code Standards

### Python Style Guide (PEP 8)

We follow [PEP 8](https://pep8.org/). Format your code automatically:

```bash
# Using black (recommended)
pip install black
black discord_telegram_bot.py

# Or autopep8
pip install autopep8
autopep8 --in-place discord_telegram_bot.py
```

### Linting

```bash
# Check code style
flake8 discord_telegram_bot.py

# Check for common issues
pylint discord_telegram_bot.py

# Check for security issues
bandit discord_telegram_bot.py
```

### Type Hints

Add type hints to functions:

```python
async def send_telegram_message(text: str) -> None:
    """Send a message to Telegram."""
    pass

def validate_env() -> None:
    """Validate environment variables."""
    pass
```

### Docstrings

Use Google-style docstrings:

```python
async def send_telegram_message(text: str) -> None:
    """Send a formatted message to Telegram.
    
    Args:
        text: The message text to send (supports HTML formatting)
        
    Raises:
        aiohttp.ClientError: If the API request fails
    """
```

---

## 🔐 Security First

### Never Commit Tokens

Before committing, check for exposed tokens:

```bash
# Check your changes for tokens
git diff --cached | grep -i "token\|secret\|password"

# Check entire history
git log -p | grep -i "token" | head -20

# Use git-secrets (recommended)
brew install git-secrets  # macOS
# or install from: https://github.com/awslabs/git-secrets

git secrets --install
git secrets --register-common
```

### Additional Pre-commit Hook

Create `.git/hooks/pre-commit`:

```bash
#!/bin/bash
# Prevent commits with tokens

PATTERNS="DISCORD_TOKEN|TELEGRAM_BOT_TOKEN|api_key|password|secret|token"

if git diff --cached | grep -iE "$PATTERNS" > /dev/null; then
    echo "❌ Error: Possible secret detected in staged changes"
    echo "Please remove all tokens and secrets before committing"
    exit 1
fi

exit 0
```

Make it executable:
```bash
chmod +x .git/hooks/pre-commit
```

---

## 📋 Before Submitting a PR

### Checklist

- [ ] Code follows PEP 8 style guide
- [ ] Type hints are added where applicable
- [ ] Docstrings are present for new functions
- [ ] No tokens or secrets are exposed
- [ ] `.env` file is in `.gitignore`
- [ ] Code has been tested locally
- [ ] No unused imports
- [ ] Error handling is proper
- [ ] Logging is used instead of print()
- [ ] Is async where it should be

### Test Locally

```bash
# Ensure the bot still runs
python discord_telegram_bot.py

# Run any available tests
pytest  # if tests directory exists

# Check Docker builds
docker build -t discord-telegram-bot:test .
docker run discord-telegram-bot:test
```

### Final Checks

```bash
# Clean up
git fetch upstream
git rebase upstream/main

# Verify changes
git diff upstream/main

# Update requirements if needed
pip freeze > requirements.txt
git add requirements.txt
```

---

## 💡 Commit Message Guidelines

Use clear, descriptive commit messages:

```bash
# Good ✅
git commit -m "feat: add support for filtering by user ID"
git commit -m "fix: handle bot reconnection on network failure"
git commit -m "docs: update Docker Compose examples"
git commit -m "refactor: extract message formatting to separate function"

# Bad ❌
git commit -m "update"
git commit -m "fix stuff"
git commit -m "changes"
```

### Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types:**
- `feat`: A new feature
- `fix`: A bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, missing semicolons, etc.)
- `refactor`: Code refactoring without feature changes
- `perf`: Performance improvements
- `test`: Adding or updating tests
- `ci`: CI/CD changes

**Example:**
```
feat(telegram): add message retry logic

- Retry failed messages up to 3 times
- Implement exponential backoff between retries
- Log retry attempts for debugging

Closes #123
```

---

## 🔄 Pull Request Process

1. **Create a pull request** from your feature branch to `main`
2. **Use the PR template** - it will be automatically loaded
3. **Fill in all sections** with relevant information
4. **Verify security checks** - no tokens or secrets
5. **Wait for review** - maintainers will provide feedback
6. **Address feedback** - make requested changes
7. **Merge** - once approved, your changes will be merged

---

## 📖 Common Issues & Solutions

### Issue: "Token detected in commits"

**Solution:**
```bash
# If not pushed yet, amend the commit
git reset --soft HEAD~1
# ... remove tokens from files ...
git commit -m "your message"

# If already pushed, rotate the token immediately and use:
git filter-branch --tree-filter 'grep -r "TOKEN_VALUE" .' HEAD
git push --force-with-lease
```

### Issue: "Code doesn't follow PEP 8"

**Solution:**
```bash
# Auto-format with black
pip install black
black discord_telegram_bot.py

# Then review changes and commit
git add discord_telegram_bot.py
git commit -m "style: format code with black"
```

### Issue: "Pre-commit hook is failing"

**Solution:**
```bash
# Check what's causing the issue
flake8 discord_telegram_bot.py
pylint discord_telegram_bot.py

# Fix the issues, then try again
git add .
git commit -m "fix: resolve linting issues"
```

---

## 🆘 Need Help?

- 📖 Read the [README.md](README.md)
- 🔒 Check the [SECURITY.md](SECURITY.md)
- 🐛 Open a discussion for questions
- 💬 Ask in comments on your PR

---

## 📚 Additional Resources

- [PEP 8 Style Guide](https://pep8.org/)
- [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html)
- [discord.py Documentation](https://discordpy.readthedocs.io/)
- [Telegram Bot API](https://core.telegram.org/bots)
- [Python Async Best Practices](https://docs.python.org/3/library/asyncio.html)

---

Thank you for contributing! 🚀
