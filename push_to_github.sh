#!/usr/bin/env bash
# One-shot script: commit the local repo and push to GitHub.
#
# Prereqs:
#   1. Create an EMPTY repo on github.com named "githubpages-test"
#      (no README, no .gitignore, no license — keep it empty).
#      https://github.com/new
#   2. Have git authenticated with GitHub (SSH key set up, or use the
#      HTTPS URL and a Personal Access Token / credential helper).
#   3. Run this script from inside the project folder:
#        cd ~/Development/githubpages-test
#        bash push_to_github.sh <your-github-username>
#
# After it finishes, enable GitHub Pages:
#   Repo → Settings → Pages → Source: "Deploy from a branch"
#   Branch: main / (root) → Save.
#   Your site will be at: https://<your-github-username>.github.io/githubpages-test/

set -euo pipefail

if [ $# -lt 1 ]; then
  echo "Usage: bash push_to_github.sh <github-username> [ssh|https]"
  echo "  example: bash push_to_github.sh octocat ssh"
  exit 1
fi

USERNAME="$1"
PROTO="${2:-ssh}"
REPO="githubpages-test"

# 1. Clear any stale lock from earlier git activity.
if [ -f .git/index.lock ]; then
  echo "Removing stale .git/index.lock..."
  rm -f .git/index.lock
fi

# 2. Unstage the large CSVs (they're already in .gitignore but were staged before).
echo "Unstaging large CSV files..."
git rm --cached -q wpp2024_abbreviated_countries_only.csv 2>/dev/null || true
git rm --cached -q wpp2024_population_country.csv 2>/dev/null || true

# 3. Make sure everything else is staged.
git add -A

# 4. Commit (only if there's something to commit).
if ! git diff --cached --quiet; then
  git commit -m "Initial commit: population explorer site"
else
  echo "Nothing new to commit."
fi

# 5. Make sure we're on 'main'.
git branch -M main

# 6. Wire up the remote.
if [ "$PROTO" = "https" ]; then
  REMOTE_URL="https://github.com/${USERNAME}/${REPO}.git"
else
  REMOTE_URL="git@github.com:${USERNAME}/${REPO}.git"
fi

if git remote get-url origin >/dev/null 2>&1; then
  git remote set-url origin "$REMOTE_URL"
else
  git remote add origin "$REMOTE_URL"
fi
echo "Remote 'origin' = $REMOTE_URL"

# 7. Push.
git push -u origin main

echo
echo "Push complete."
echo "Now enable GitHub Pages:"
echo "  https://github.com/${USERNAME}/${REPO}/settings/pages"
echo "  Source: Deploy from a branch → Branch: main / (root) → Save"
echo
echo "Your site will appear at:"
echo "  https://${USERNAME}.github.io/${REPO}/"
