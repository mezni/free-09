grep -qxF 'node_modules/' .gitignore || echo 'node_modules/' >> .gitignore
git add .gitignore
git commit -m "chore: ignore node_modules"

git filter-repo --path frontend/node_modules --invert-paths --force

git reflog expire --expire=now --all
git gc --aggressive --prune=now

# 1. Re-add your remote repository URL (HTTPS or SSH)
git remote add origin <your-repo-url>

# 2. Force-push your rewritten branch and set upstream tracking (replace 'main' if using 'master')
git push -u --force origin main

# 3. Push any remaining branches and tags
git push --force origin --all
git push --force origin --tags
