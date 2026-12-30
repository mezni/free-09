# GitHub Integration — Agent Platform V0

## 1. Authentication

Use a GitHub App and short-lived installation access tokens. Do not use long-lived personal access tokens for platform automation.

## 2. Minimum permissions

- Fetch/read: `contents:read`.
- Publication: `contents:write` and `pull_requests:write`.
- Do not grant `workflows`.

Exact permissions should be reduced further where the GitHub API operation allows it.

## 3. Branch policy

- Publish only to `agent/<run_id>`.
- Never force-push.
- Protect base branches.
- Require human review.
- Require status checks on the up-to-date merge result, using strict checks or merge queue.
- Configure repository rulesets to constrain the App to the intended branch namespace.

`contents:write` alone does not provide branch-level restriction.

## 4. Patch restrictions

Block:
- `.github/**`;
- `CODEOWNERS`;
- submodule changes;
- new or modified symlinks;
- path traversal;
- changes that bypass protected workflows or ownership controls.

Flag tests, `conftest.py`, Makefiles, build scripts, dependency manifests and lockfiles for approver review.

Evaluate the resulting tree diff, not just the submitted patch text.

## 5. Untrusted branch CI

- Do not expose sensitive secrets to `agent/**` branch workflows.
- Keep `GITHUB_TOKEN` read-only.
- Exclude `agent/**` from cloud OIDC trust.
- Do not use persistent self-hosted runners for untrusted agent code.
- Onboard and verify repository rulesets before allowlisting a repository.

The platform repository's own `.github/workflows/ci.yml` is distinct from customer repository CI.

## 6. Publication recovery

If branch push succeeds but PR creation fails, record `PR_PENDING`. Retry PR creation idempotently after checking remote branch and existing PR. Never consume the approval a second time.

## 7. Verification

Test App permission scope, token expiry, repository allowlist, protected branch behavior, branch naming, no-force-push and idempotent PR recovery.
