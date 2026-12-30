1. Ensure `node_modules/` is ignored and commit the change:
   ```bash
   grep -qxF 'node_modules/' .gitignore || echo 'node_modules/' >> .gitignore
   git add .gitignore
   git commit -m "chore: ignore node_modules"
   ```

2. Strip `frontend/node_modules` from all commits in history:
   ```bash
   git filter-repo --path frontend/node_modules --invert-paths --force
   ```

3. Expire reflogs and aggressively prune unreachable objects to shrink `.git`:
   ```bash
   git reflog expire --expire=now --all
   git gc --aggressive --prune=now
   ```

4. Re-add your remote repository (replace `<REPO_URL>` with your HTTPS or SSH URL):
   ```bash
   git remote add origin <REPO_URL>
   ```

5. Force-push your rewritten branch and set upstream tracking:
   ```bash
   git push -u --force origin main
   ```

6. Force-push any remaining branches and tags:
   ```bash
   git push --force origin --all
   git push --force origin --tags
   ```
