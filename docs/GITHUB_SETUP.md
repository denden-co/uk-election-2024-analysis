# Setting Up GitHub Repository

## Step 1: Create Repository on GitHub

1. Go to https://github.com/new
2. Repository settings:
   - **Name**: `uk-election-2024-analysis`
   - **Description**: "Advanced sentiment analysis and statistical modeling of UK General Election 2024 social media data"
   - **Visibility**: Public (or Private if preferred)
   - **DO NOT** initialize with README, .gitignore, or license (we already have these)
3. Click "Create repository"

## Step 2: Connect Local Repository to GitHub

```bash
# Navigate to your project
cd ~/Desktop/"W 2"

# Add remote repository (replace YOUR_USERNAME with your GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/uk-election-2024-analysis.git

# Verify remote was added
git remote -v

# Push to GitHub
git branch -M main
git push -u origin main
```

## Step 3: Verify on GitHub

Visit your repository at:
```
https://github.com/YOUR_USERNAME/uk-election-2024-analysis
```

You should see:
- ✅ Professional README.md
- ✅ All your organized code in src/
- ✅ Documentation files
- ✅ License

## Step 4: Set Up GitHub Features (Optional but Recommended)

### Add Repository Topics
1. Click ⚙️ Settings on your repo
2. Under "About" section, click ⚙️ (gear icon)
3. Add topics: `sentiment-analysis`, `nlp`, `machine-learning`, `bert`, `politics`, `python`, `data-science`
4. Save

### Enable GitHub Pages (for documentation)
1. Go to Settings → Pages
2. Source: Deploy from main branch `/docs` folder
3. Save

### Add Branch Protection (if working with others)
1. Go to Settings → Branches
2. Add rule for `main` branch
3. Enable: "Require pull request reviews before merging"

## Step 5: Clone on Another Machine

Others (or you on a different machine) can now clone:

```bash
git clone https://github.com/YOUR_USERNAME/uk-election-2024-analysis.git
cd uk-election-2024-analysis
./setup.sh
```

## Common Git Commands

### Daily Workflow
```bash
# Pull latest changes
git pull origin main

# Make changes, then:
git add .
git commit -m "feat: your description"
git push origin main
```

### Working with Branches
```bash
# Create and switch to new branch
git checkout -b feature/new-feature

# Push branch to GitHub
git push -u origin feature/new-feature

# Create pull request on GitHub website
# After merge, delete local branch:
git checkout main
git branch -d feature/new-feature
```

## Troubleshooting

### Authentication Issues

If you get authentication errors, you need a Personal Access Token (PAT):

1. Go to https://github.com/settings/tokens
2. Click "Generate new token (classic)"
3. Give it a name: "UK Election Analysis"
4. Select scopes: `repo` (full control)
5. Click "Generate token"
6. **COPY THE TOKEN** (you won't see it again!)
7. When pushing, use token as password:
   ```bash
   Username: YOUR_USERNAME
   Password: [paste your token]
   ```

### Or Use SSH (Recommended)

1. Generate SSH key:
   ```bash
   ssh-keygen -t ed25519 -C "your_email@example.com"
   ```

2. Add to SSH agent:
   ```bash
   eval "$(ssh-agent -s)"
   ssh-add ~/.ssh/id_ed25519
   ```

3. Copy public key:
   ```bash
   cat ~/.ssh/id_ed25519.pub | pbcopy
   ```

4. Add to GitHub:
   - Go to https://github.com/settings/keys
   - Click "New SSH key"
   - Paste and save

5. Change remote to SSH:
   ```bash
   git remote set-url origin git@github.com:YOUR_USERNAME/uk-election-2024-analysis.git
   ```

## Repository Badges

Add these to your README.md for a professional look:

```markdown
[![GitHub Stars](https://img.shields.io/github/stars/YOUR_USERNAME/uk-election-2024-analysis)](https://github.com/YOUR_USERNAME/uk-election-2024-analysis/stargazers)
[![GitHub Forks](https://img.shields.io/github/forks/YOUR_USERNAME/uk-election-2024-analysis)](https://github.com/YOUR_USERNAME/uk-election-2024-analysis/network)
[![GitHub Issues](https://img.shields.io/github/issues/YOUR_USERNAME/uk-election-2024-analysis)](https://github.com/YOUR_USERNAME/uk-election-2024-analysis/issues)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
```

## Next Steps

After setting up GitHub:

1. ✅ Repository created and pushed
2. Add collaborators (if any) in Settings → Collaborators
3. Set up GitHub Actions for CI/CD (see `.github/workflows/`)
4. Enable Dependabot for dependency updates
5. Create project boards for task tracking
6. Write release notes for v1.0.0

## Resources

- [GitHub Guides](https://guides.github.com/)
- [Git Cheat Sheet](https://education.github.com/git-cheat-sheet-education.pdf)
- [About Pull Requests](https://docs.github.com/en/pull-requests)
- [Managing Releases](https://docs.github.com/en/repositories/releasing-projects-on-github)

---

**Your code is now ready for the world! 🌍**
