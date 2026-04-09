# 🚀 GitHub Pages Setup Instructions

## ✅ What's Already Done

The documentation website has been fully set up with:

- ✅ Jekyll site structure in `docs/` folder
- ✅ Bilingual content (English & Spanish)
- ✅ Responsive CSS styling
- ✅ GitHub Actions workflow for automatic deployment
- ✅ 6 comprehensive sections with full documentation

## 📋 Next Steps to Enable GitHub Pages

### Step 1: Enable GitHub Pages in Repository Settings

1. Go to your repository: `https://github.com/argelion14/discord-voice-telegram-notifier`
2. Click on **Settings** tab
3. In the left sidebar, find **Pages** (under "Code and automation")
4. Under "Build and deployment":
   - **Source**: Select `Deploy from a branch`
   - **Branch**: Select `main`
   - **Folder**: Select `/docs`
5. Click **Save**

### Step 2: Verify Actions Permissions

1. Go to **Settings** → **Actions** → **General**
2. Under "Workflow permissions":
   - Select **Read and write permissions**
   - Check **Allow GitHub Actions to create and approve pull requests**
3. Click **Save**

### Step 3: Trigger First Deployment

The site will automatically deploy. You can also manually trigger it:

1. Go to **Actions** tab
2. Find workflow **"Build and Deploy Documentation"**
3. Click on it and click **Run workflow** → **Run workflow**

### Step 4: Wait for Deployment

Wait 1-2 minutes for:
- ✅ Workflow to run
- ✅ Jekyll to build
- ✅ GitHub Pages to deploy

### Step 5: Verify Your Site

Your documentation site will be live at:

```
https://argelion14.github.io/discord-voice-telegram-notifier/
```

Or directly:
- Spanish: `https://argelion14.github.io/discord-voice-telegram-notifier/es/`
- English: `https://argelion14.github.io/discord-voice-telegram-notifier/en/`

---

## 🔧 What the Automation Does

### On Every Push to Main

The GitHub Action (`.github/workflows/deploy.yml`) automatically:

1. **Builds** the Jekyll site
   - Processes markdown files
   - Applies templates and layouts
   - Generates static HTML

2. **Validates** the build
   - Checks for errors
   - Reports generated files
   - Validates HTML structure

3. **Deploys** to GitHub Pages
   - Pushes to `gh-pages` branch (auto-created)
   - GitHub Pages serves the site
   - Changes live in seconds

### On Pull Requests

The workflow:
- ✅ Builds the site to verify no errors
- ✅ Comments on the PR with build status
- 💬 Allows preview before merging

---

## 📝 How to Update Documentation

### Add a New Feature to Documentation

1. **Create the page** (example for English):
```bash
# Create new feature page
touch docs/en/new-feature.md
```

2. **Add content** with frontmatter:
```markdown
---
layout: default
title: New Feature
lang: en
---

# 🆕 New Feature

Your content here...
```

3. **Update navigation** in `docs/_includes/nav.html`:
```html
<li><a href="{{ '/en/new-feature.html' | relative_url }}">New Feature</a></li>
```

4. **Commit and push**:
```bash
git add docs/
git commit -m "Add new feature documentation"
git push origin main
```

The site will automatically rebuild and deploy!

### Update Existing Content

1. Edit the markdown file
2. Commit and push
3. Changes automatically deploy in seconds

---

## 🎨 Customization

### Change Site Colors

Edit `docs/assets/css/style.css` and modify the CSS variables:

```css
:root {
  --primary-color: #5865F2;    /* Change this */
  --secondary-color: #57F287;  /* And this */
}
```

### Change Site Title/Description

Edit `docs/_config.yml`:

```yaml
title: Your New Title
description: Your new description
```

### Add Custom Pages

Create `docs/en/page-name.md` or `docs/es/nombre-pagina.md` with proper frontmatter.

---

## 📊 Current Site Structure

```
docs/
├── _config.yml              # Configuration
├── _layouts/default.html    # Main template
├── _includes/nav.html       # Navigation
├── assets/css/style.css     # Styles
│
├── en/                      # ENGLISH
│   ├── index.md            # Home
│   ├── features.md         # Features
│   ├── installation.md     # Installation
│   ├── configuration.md    # Configuration
│   ├── deployment.md       # Deployment
│   └── examples.md         # Examples
│
└── es/                      # SPANISH
    ├── index.md            # Inicio
    ├── caracteristicas.md  # Características
    ├── instalacion.md      # Instalación
    ├── configuracion.md    # Configuración
    ├── despliegue.md       # Despliegue
    └── ejemplos.md         # Ejemplos
```

---

## ✨ Features Included

- ✅ **Bilingual** - English & Spanish with language switcher
- ✅ **Responsive** - Mobile, tablet, and desktop optimized
- ✅ **Fast** - Static site generation
- ✅ **Minimal** - Clean, professional design
- ✅ **Automated** - Deploys on every push
- ✅ **SEO-Friendly** - Proper metadata and structure
- ✅ **Accessible** - Good contrast ratios and semantic HTML

---

## 🆘 Troubleshooting

### Site Not Deploying

1. Check **Actions** tab for errors
2. Verify branch is `main` and source is `docs/`
3. Ensure `_config.yml` has `baseurl: /discord-voice-telegram-notifier`

### Pages Not Loading

1. Wait a few minutes (first deployment takes longer)
2. Clear browser cache (Ctrl+Shift+Del)
3. Try incognito/private window
4. Check domain: `github.io` not `github.com`

### Build Failures

1. Check Actions tab for error messages
2. Verify markdown syntax is correct
3. Check that YAML frontmatter is valid
4. Ensure no special characters in filenames

### Navigation Links Broken

1. Verify `lang: en` or `lang: es` in frontmatter
2. Check file paths in `_includes/nav.html`
3. Ensure filenames match links (case-sensitive on Linux)

---

## 📚 Resources

- [Jekyll Documentation](https://jekyllrb.com/docs/)
- [GitHub Pages Docs](https://docs.github.com/en/pages)
- [Markdown Guide](https://www.markdownguide.org/)
- [GitHub Actions](https://docs.github.com/en/actions)

---

## ✅ Summary

Your documentation website is now ready! 

**To go live:**

1. ✅ Enable GitHub Pages in repository Settings
2. ✅ Verify Actions permissions
3. ✅ Visit your site at `github.io/discord-voice-telegram-notifier`
4. ✅ Start sharing the documentation

**Changes from now on:**
- Any push to main in `docs/` folder
- → GitHub Action runs automatically
- → Site rebuilds and deploys
- → Changes live in ~30 seconds

**Enjoy your automated documentation! 🚀**
