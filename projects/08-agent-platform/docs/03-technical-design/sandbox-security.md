# Sandbox Security — Agent Platform V0

## 1. Objective

Execute untrusted repository tests without granting the workload access to platform infrastructure, credentials or external networks.

## 2. Process separation

The Runner is a separate process and the only process allowed to access the Docker socket. Docker socket access is effectively host-root privilege.

The sandbox is an on-demand container launched by Runner. It is not a long-running service.

## 3. Fixed job contract

The caller supplies a validated job request, not arbitrary Docker configuration. The platform controls:
- image digest;
- command template;
- working directory;
- mounts;
- environment variables;
- resource limits;
- timeout;
- output limits.

## 4. Required container restrictions

- Pinned prebuilt image.
- Non-root user.
- `--network=none`.
- `--read-only`.
- `--cap-drop=ALL`.
- `--security-opt=no-new-privileges`.
- CPU, memory and PID limits.
- Bounded tmpfs.
- Execution timeout.
- No secrets.
- No database, GitHub, audit or artifact-store access.
- No Docker socket inside sandbox.

## 5. Input handling

Checkout and patch application occur in a controlled worktree. Disable Git hooks and submodule processing. Validate paths and reject traversal, symlink and forbidden metadata changes.

## 6. Output handling

Logs and reports are untrusted. Cap bytes, line count and duration. Treat output as plain text; do not execute or render it as trusted HTML or instructions.

## 7. Failure behavior

Timeout, resource exhaustion, container failure or non-zero test outcome is not a successful test. Failed/timeout runs cannot proceed to approval.

## 8. Verification

Test network isolation, absence of secrets, read-only filesystem, non-root identity, resource limits, timeout enforcement and bounded output.
