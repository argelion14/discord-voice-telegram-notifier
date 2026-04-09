# 📖 Documentation Site

This directory contains the Jekyll source code for the Discord Voice Telegram Notifier documentation website, automatically deployed to GitHub Pages.

## 📁 Structure

```
docs/
├── _config.yml           # Jekyll configuration
├── _layouts/
│   └── default.html     # Main layout template
├── _includes/
│   └── nav.html         # Navigation component
├── assets/
│   └── css/
│       └── style.css    # Main stylesheet
├── en/                  # English content
│   ├── index.md
│   ├── features.md
│   ├── installation.md
│   ├── configuration.md
│   ├── deployment.md
│   └── examples.md
├── es/                  # Spanish content
│   ├── index.md
│   ├── caracteristicas.md
│   ├── instalacion.md
│   ├── configuracion.md
│   ├── despliegue.md
│   └── ejemplos.md
└── Gemfile              # Ruby dependencies
```

## 🚀 Local Development

### Prerequisites

- Ruby 3.0+
- Bundler

### Setup

```bash
cd docs
bundle install
```

### Run Locally

```bash
bundle exec jekyll serve
```

Visit `http://localhost:4000/discord-voice-telegram-notifier/` in your browser.

## 🎨 Customization

### Styling

Edit `assets/css/style.css` to customize the appearance. The stylesheet uses CSS variables for easy theming:

```css
:root {
  --primary-color: #5865F2;     /* Discord Purple */
  --secondary-color: #57F287;   /* Discord Green */
  --text-dark: #2C2F33;
  --text-light: #72767D;
  --bg-light: #FFFFFF;
  --bg-gray: #F2F3F5;
}
```

### Content

Add new pages by creating markdown files with frontmatter:

```markdown
---
layout: default
title: Page Title
lang: en
---

# Your Title

Your content here...
```

### Navigation

Update navigation links in `_includes/nav.html` when adding new pages.

## 🔄 Deployment

The site is automatically deployed to GitHub Pages via GitHub Actions (`.github/workflows/deploy.yml`):

1. **Trigger**: Push to `main` branch in `docs/**`
2. **Build**: Jekyll compiles the markdown and templates
3. **Deploy**: Automatically pushed to the `gh-pages` branch
4. **Live**: Site available at `https://argelion14.github.io/discord-voice-telegram-notifier/`

### Workflow Steps

- ✅ Checks out code
- ✅ Sets up Ruby environment
- ✅ Installs dependencies
- ✅ Builds Jekyll site
- ✅ Validates build output
- ✅ Deploys to GitHub Pages
- ✅ Comments on PRs with build status

## 📝 Adding Content

### English Pages

1. Create file in `en/` directory
2. Add frontmatter with `lang: en`
3. Write markdown content
4. Navigation will auto-link

### Spanish Pages

1. Create file in `es/` directory
2. Add frontmatter with `lang: es`
3. Write markdown content (in Spanish)
4. Navigation will auto-link

### Best Practices

- Use clear, descriptive filenames
- Include header hierarchy (H1, H2, etc.)
- Add alt text for images
- Link between related content
- Use code blocks with language specification

## 🧪 Testing

### Local Testing

```bash
bundle exec jekyll build
# Check _site/ directory for generated files
```

### Link Checking

Manually verify all links work correctly in `_includes/nav.html` and content files.

### Responsive Testing

Test on multiple screen sizes (mobile, tablet, desktop) since the site is responsive.

## 🐛 Troubleshooting

### Build Fails

```bash
# Clean cache
bundle exec jekyll clean
bundle exec jekyll build
```

### Dependencies Issues

```bash
# Update gems
bundle update
```

### Navigation Links Not Working

- Check that `lang: en` or `lang: es` is set in frontmatter
- Verify path matches actual file location
- Ensure filenames don't have spaces

## 📚 Jekyll Resources

- [Jekyll Official Docs](https://jekyllrb.com/docs/)
- [GitHub Pages Jekyll Docs](https://docs.github.com/en/pages/setting-up-a-github-pages-site-with-jekyll)
- [Markdown Tutorial](https://www.markdownguide.org/)

## 📞 Support

For issues with the documentation site, open an issue on the [GitHub repository](https://github.com/argelion14/discord-voice-telegram-notifier/issues).

---

**Last Updated**: November 2024  
**Status**: ✅ Automated deployment active
