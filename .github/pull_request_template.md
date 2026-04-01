## 📝 Description

Please include a summary of the changes and what problem they solve:

- **What**: Describe what was changed
- **Why**: Explain the motivation for this change
- **Impact**: How does this affect the codebase?

## 🔗 Related Issues

Closes #(issue number)

## 🧪 Type of Change

Please delete options that are not relevant:

- [ ] 🐛 Bug fix (non-breaking change that fixes an issue)
- [ ] ✨ New feature (non-breaking change that adds functionality)
- [ ] 🔨 Breaking change (fix or feature that would cause existing functionality to change)
- [ ] 📚 Documentation update
- [ ] ♻️ Code refactoring
- [ ] 🎨 Style/formatting changes
- [ ] ⚡ Performance improvement
- [ ] 🔒 Security fix

---

## ✅ Security & Token Check

**IMPORTANT: Read before submitting!**

### Token Security Checklist

- [ ] **No Discord tokens** in any commit (i.e., no hardcoded `DISCORD_TOKEN`)
- [ ] **No Telegram tokens** in any commit (i.e., no hardcoded `TELEGRAM_BOT_TOKEN`)
- [ ] **No Chat IDs** or sensitive data exposed
- [ ] **No `.env` files** or credentials accidentally committed
- [ ] **No AWS keys, API keys, passwords**, or any other secrets

### How to Check

Before submitting, run these checks:

```bash
# Check entire commit history for common patterns
git log -p | grep -i "token\|secret\|api_key\|password" --color=never

# Check current changes
git diff --cached | grep -i "token\|secret\|api_key\|password"

# Use git-secrets (if installed)
git secrets --scan
```

### If Tokens Are Found in History

**IMMEDIATE ACTION REQUIRED:**

1. **Rotate the token immediately** in Discord/Telegram settings
2. **Remove from history** using `git filter-branch`:
   ```bash
   git filter-branch --tree-filter 'grep -r "YOUR_TOKEN" . && rm -f <file_with_token>' HEAD
   git push --force-with-lease
   ```
3. **Or use BFG Repo-Cleaner** (easier):
   ```bash
   bfg --replace-text <(echo 'YOUR_TOKEN') .
   git push --force-with-lease
   ```

---

## 🐍 Python Best Practices Checklist

Before submitting, verify your code follows these standards:

### Code Quality

- [ ] **PEP 8 Compliance**: Code follows [PEP 8](https://pep8.org/) style guide
  ```bash
  # Check with flake8
  flake8 discord_telegram_bot.py
  ```

- [ ] **Type Hints**: Where applicable, functions have type annotations
  ```python
  async def send_telegram_message(text: str) -> None:
      pass
  ```

- [ ] **Docstrings**: Functions and classes have docstrings (Google style)
  ```python
  def my_function(param: str) -> bool:
      """
      Brief description.
      
      Args:
          param: Description of param
          
      Returns:
          Description of return value
      """
  ```

- [ ] **No Unused Imports**: All imports are used
  ```bash
  # Check with autoflake or pylint
  autoflake --check discord_telegram_bot.py
  ```

- [ ] **No Magic Numbers**: Hardcoded values are extracted to constants
  ```python
  # ❌ Bad
  if len(token) < 50:
      pass
  
  # ✅ Good
  MIN_TOKEN_LENGTH = 50
  if len(token) < MIN_TOKEN_LENGTH:
      pass
  ```

### Error Handling

- [ ] **Try/Except Blocks**: Proper exception handling with specific exceptions
  ```python
  # ❌ Bad
  try:
      do_something()
  except:
      pass
  
  # ✅ Good
  try:
      do_something()
  except aiohttp.ClientError as e:
      logger.error(f"API error: {e}")
  ```

- [ ] **Logging**: Use logging instead of `print()`
  ```python
  import logging
  
  logger = logging.getLogger(__name__)
  logger.info("Bot started")
  ```

### Async/Await

- [ ] **Proper async/await usage**: Await is used correctly for async functions
- [ ] **No blocking operations** in async code: Use async libraries (aiohttp, motor, etc.)

### Dependencies

- [ ] **Requirements Updated**: Any new dependencies added to `requirements.txt`
- [ ] **Dependency Versions Pinned**: Specific versions to ensure reproducibility
  ```bash
  pip freeze > requirements.txt
  ```

### Testing & Validation

- [ ] **Code has been tested locally**: Features work as expected
- [ ] **Error messages are user-friendly**: Clear and actionable
- [ ] **Environment variables validated**: Invalid config exits gracefully

---

## 📋 Testing Checklist

- [ ] **Tested locally**: Verified the changes work as expected
- [ ] **No regressions**: Existing functionality still works
- [ ] **Edge cases handled**: Considered error scenarios
- [ ] **Logs are informative**: Debug information is helpful

### Test Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run the bot locally
python discord_telegram_bot.py

# Check code style
flake8 discord_telegram_bot.py
pylint discord_telegram_bot.py

# Check for security issues
bandit discord_telegram_bot.py
```

---

## 📚 Documentation Checklist

- [ ] **README.md updated** (if applicable)
- [ ] **Docstrings added** for new functions/classes
- [ ] **Comments explain the "why"**, not the "what"
- [ ] **CHANGELOG or commit messages** are clear and descriptive

---

## 🐳 Docker & Deployment

- [ ] **Dockerfile still builds**:
  ```bash
  docker build -t bot:test .
  docker run bot:test
  ```

- [ ] **docker-compose.yml still works** (if applicable)

---

## 🔄 Review Guidance

**For reviewers**, please pay special attention to:

1. ✅ **Security**: No tokens, secrets, or sensitive data exposed
2. ✅ **Code quality**: Does it follow Python best practices?
3. ✅ **Async/Event handling**: Are Discord events handled correctly?
4. ✅ **Error handling**: Are exceptions caught and logged?
5. ✅ **Documentation**: Is the code understandable?

---

## 📝 Additional Notes

Add any additional context or notes about this PR:

---

**Before clicking "Create Pull Request", ensure all checks above are completed!** ✨
