# Domain and Data Model — Agent Harness

> **Status:** Baseline (`docs/01-domain/domain-and-data-model.md`)
> **Companions:** `docs/00-overview/product.md`, `docs/00-overview/architecture.md`
> **Scope:** V0 thin slice (`agent-dev` via `external_client_mcp`): PostgreSQL 16 schema with RLS, run state machine, single-use approvals and hash-chained audit.

---

## 1. Ownership

| Context | Owns | Reads |
| :--- | :--- | :--- |
| `registry/` | `agent_specs`, `repositories` | — |
| `policy/` | `policy_versions`, `approvals` | `agent_specs`, `repositories`, `runs` |
| `execution/` | `runs`, `patch_artifacts` | `agent_specs`, `repositories`, `policy_versions`, `approvals` |
| `audit/` | `audit_events`, `audit_checkpoints` | `audit_outbox` |

`audit_outbox` is shared: the other contexts only insert, `audit/` consumes. Ownership between application contexts is enforced by code boundaries and review, not by the database, since they share one role. An import test does not inspect SQL.

---

## 2. Invariants

1. **Tenant isolation:** `tenant_id` comes from the verified token and is set per transaction. Without it, queries return no rows and writes fail. The API returns `404` for another tenant's resources.
2. **Server-computed digests:** `patch_sha256`, `tree_sha`, `args_sha256` and `request_sha256` are computed server-side and write-once. `tree_sha` is a Git object ID.
3. **Identity:** a person is the pair (`iss`, `sub`).
4. **Single-use approval:** bound to the run's exact values by a composite foreign key. It cannot be changed once consumed or expired.
5. **Append-only audit:** the application role cannot write the chain. The audit writer can only insert.
6. **No secrets:** no tokens, credentials or conversation history are stored.

---

## 3. Schema

```sql
-- Run once by a migration role. Login users are granted one of the two roles below.
CREATE ROLE harness_app   NOLOGIN NOSUPERUSER NOBYPASSRLS;
CREATE ROLE harness_audit NOLOGIN NOSUPERUSER NOBYPASSRLS;

CREATE FUNCTION current_tenant_id() RETURNS text LANGUAGE sql STABLE AS
$$ SELECT NULLIF(current_setting('app.current_tenant', true), '') $$;

-- registry/
CREATE TABLE agent_specs (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id text NOT NULL,
  agent_name text NOT NULL,
  version integer NOT NULL,
  runtime_mode text NOT NULL CHECK (runtime_mode IN ('external_client_mcp','server_orchestrator')),
  spec_digest text NOT NULL,
  status text NOT NULL CHECK (status IN ('published','suspended')),
  created_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (tenant_id, agent_name, version),
  UNIQUE (tenant_id, id, spec_digest)
);

CREATE TABLE repositories (
  tenant_id text NOT NULL,
  repo_id text NOT NULL,
  ci_controls_verified_at timestamptz,          -- NULL = not allowed yet
  PRIMARY KEY (tenant_id, repo_id)
);

-- policy/
CREATE TABLE policy_versions (
  tenant_id text NOT NULL,
  version text NOT NULL,
  bundle_sha256 text NOT NULL,
  active boolean NOT NULL DEFAULT false,
  created_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (tenant_id, version)
);
CREATE UNIQUE INDEX one_active_policy ON policy_versions (tenant_id) WHERE active;

-- execution/
CREATE TABLE runs (
  run_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id text NOT NULL,
  spec_id uuid NOT NULL,
  spec_digest text NOT NULL,
  policy_version text NOT NULL,
  requester_iss text NOT NULL,
  requester_sub text NOT NULL,
  idempotency_key text NOT NULL,
  request_sha256 text NOT NULL,
  repo_id text NOT NULL,
  base_branch text NOT NULL,
  base_sha text NOT NULL,
  patch_sha256 text,
  tree_sha text,
  status text NOT NULL DEFAULT 'RECEIVED' CHECK (status IN (
    'RECEIVED','REJECTED','TESTING','TEST_FAILED','PENDING_APPROVAL','DENIED',
    'EXPIRED','INVALIDATED','PUBLISHING','PUBLISH_FAILED','PR_PENDING','PR_OPENED')),
  failure_code text,
  sandbox_exit_code integer,
  risk_flags jsonb NOT NULL DEFAULT '[]',
  commit_sha text,
  pr_url text,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  CHECK (status IN ('RECEIVED','REJECTED') OR (patch_sha256 IS NOT NULL AND tree_sha IS NOT NULL)),
  UNIQUE (tenant_id, run_id),
  UNIQUE (tenant_id, requester_iss, requester_sub, idempotency_key),
  UNIQUE (tenant_id, run_id, requester_iss, requester_sub, repo_id, base_branch,
          base_sha, patch_sha256, tree_sha, spec_digest, policy_version),
  FOREIGN KEY (tenant_id, spec_id, spec_digest) REFERENCES agent_specs (tenant_id, id, spec_digest),
  FOREIGN KEY (tenant_id, repo_id) REFERENCES repositories (tenant_id, repo_id),
  FOREIGN KEY (tenant_id, policy_version) REFERENCES policy_versions (tenant_id, version)
);

CREATE FUNCTION guard_run() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF TG_OP = 'INSERT' THEN
    IF NEW.status <> 'RECEIVED' THEN RAISE EXCEPTION 'a run starts as RECEIVED'; END IF;
    RETURN NEW;
  END IF;
  IF (OLD.patch_sha256 IS NOT NULL AND NEW.patch_sha256 IS DISTINCT FROM OLD.patch_sha256)
     OR (OLD.tree_sha IS NOT NULL AND NEW.tree_sha IS DISTINCT FROM OLD.tree_sha) THEN
    RAISE EXCEPTION 'digests are write-once';
  END IF;
  IF NEW.status <> OLD.status AND (OLD.status || '>' || NEW.status) <> ALL (ARRAY[
    'RECEIVED>REJECTED','RECEIVED>TESTING',
    'TESTING>TEST_FAILED','TESTING>PENDING_APPROVAL',
    'PENDING_APPROVAL>DENIED','PENDING_APPROVAL>EXPIRED',
    'PENDING_APPROVAL>INVALIDATED','PENDING_APPROVAL>PUBLISHING',
    'PUBLISHING>PUBLISH_FAILED','PUBLISHING>PR_PENDING','PR_PENDING>PR_OPENED']) THEN
    RAISE EXCEPTION 'illegal transition % to %', OLD.status, NEW.status;
  END IF;
  NEW.updated_at := now();
  RETURN NEW;
END $$;
CREATE TRIGGER runs_guard BEFORE INSERT OR UPDATE ON runs FOR EACH ROW EXECUTE FUNCTION guard_run();

CREATE TABLE patch_artifacts (
  artifact_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id text NOT NULL,
  run_id uuid NOT NULL,
  kind text NOT NULL CHECK (kind IN ('patch','test_report','sandbox_log')),
  uri text NOT NULL,
  sha256 text NOT NULL,
  size_bytes bigint NOT NULL CHECK (size_bytes >= 0),
  created_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (tenant_id, run_id, kind),
  FOREIGN KEY (tenant_id, run_id) REFERENCES runs (tenant_id, run_id)
);

-- policy/ approvals
CREATE TABLE approvals (
  approval_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id text NOT NULL,
  run_id uuid NOT NULL,
  requester_iss text NOT NULL,
  requester_sub text NOT NULL,
  approver_iss text,
  approver_sub text,
  decision text CHECK (decision IN ('approve','deny')),
  tool_name text NOT NULL,
  args_sha256 text NOT NULL,
  repo_id text NOT NULL,
  base_branch text NOT NULL,
  base_sha text NOT NULL,
  patch_sha256 text NOT NULL,
  tree_sha text NOT NULL,
  spec_digest text NOT NULL,
  policy_version text NOT NULL,
  expires_at timestamptz NOT NULL,
  consumed_at timestamptz,
  created_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (tenant_id, run_id),
  CHECK (num_nulls(approver_iss, approver_sub, decision, consumed_at) IN (0,4)),
  CHECK (approver_sub IS NULL OR (approver_iss, approver_sub) <> (requester_iss, requester_sub)),
  FOREIGN KEY (tenant_id, run_id, requester_iss, requester_sub, repo_id, base_branch,
               base_sha, patch_sha256, tree_sha, spec_digest, policy_version)
    REFERENCES runs (tenant_id, run_id, requester_iss, requester_sub, repo_id, base_branch,
               base_sha, patch_sha256, tree_sha, spec_digest, policy_version)
);

CREATE FUNCTION guard_approval() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF TG_OP = 'INSERT' THEN
    IF NEW.consumed_at IS NOT NULL THEN RAISE EXCEPTION 'created undecided'; END IF;
  ELSIF OLD.consumed_at IS NOT NULL THEN
    RAISE EXCEPTION 'approval already consumed';
  ELSIF clock_timestamp() >= OLD.expires_at THEN
    RAISE EXCEPTION 'approval expired';
  END IF;
  RETURN NEW;
END $$;
CREATE TRIGGER approvals_guard BEFORE INSERT OR UPDATE ON approvals FOR EACH ROW EXECUTE FUNCTION guard_approval();

-- audit/
CREATE TABLE audit_outbox (
  outbox_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  tenant_id text NOT NULL,
  run_id uuid,
  actor_iss text,
  actor_sub text,
  event_type text NOT NULL,
  payload jsonb NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now(),
  processed_at timestamptz,
  UNIQUE (tenant_id, outbox_id)
);

CREATE TABLE audit_events (
  tenant_id text NOT NULL,
  seq bigint NOT NULL,
  outbox_id bigint NOT NULL,
  prev_hash text NOT NULL,
  record text NOT NULL,                          -- canonical JSON, the exact bytes hashed
  event_hash text NOT NULL,
  PRIMARY KEY (tenant_id, seq),
  UNIQUE (tenant_id, prev_hash),
  UNIQUE (tenant_id, seq, event_hash),
  UNIQUE (tenant_id, outbox_id),
  FOREIGN KEY (tenant_id, outbox_id) REFERENCES audit_outbox (tenant_id, outbox_id),
  CHECK (event_hash = encode(sha256(convert_to(record,'UTF8')),'hex')),
  CHECK ((record::jsonb->>'tenant_id') IS NOT DISTINCT FROM tenant_id),
  CHECK ((record::jsonb->>'seq') IS NOT DISTINCT FROM seq::text),
  CHECK ((record::jsonb->>'prev_hash') IS NOT DISTINCT FROM prev_hash)
);

CREATE FUNCTION guard_chain() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE last_seq bigint; last_hash text;
BEGIN
  SELECT seq, event_hash INTO last_seq, last_hash
    FROM audit_events WHERE tenant_id = NEW.tenant_id ORDER BY seq DESC LIMIT 1;
  IF NEW.seq <> COALESCE(last_seq,0) + 1 OR NEW.prev_hash <> COALESCE(last_hash,'GENESIS') THEN
    RAISE EXCEPTION 'event does not extend the chain';
  END IF;
  RETURN NEW;
END $$;
CREATE TRIGGER audit_chain BEFORE INSERT ON audit_events FOR EACH ROW EXECUTE FUNCTION guard_chain();

CREATE TABLE audit_checkpoints (                 -- read cache; the signer's store is authoritative
  tenant_id text NOT NULL,
  head_seq bigint NOT NULL,
  head_hash text NOT NULL,
  key_id text NOT NULL,
  signature text NOT NULL,
  signed_at timestamptz NOT NULL,
  PRIMARY KEY (tenant_id, head_seq),
  FOREIGN KEY (tenant_id, head_seq, head_hash) REFERENCES audit_events (tenant_id, seq, event_hash)
);

-- Row-level security on every table
DO $$
DECLARE t text;
BEGIN
  FOREACH t IN ARRAY ARRAY['agent_specs','repositories','policy_versions','runs','patch_artifacts',
                           'approvals','audit_outbox','audit_events','audit_checkpoints'] LOOP
    EXECUTE format('ALTER TABLE %I ENABLE ROW LEVEL SECURITY', t);
    EXECUTE format('ALTER TABLE %I FORCE ROW LEVEL SECURITY', t);
    EXECUTE format('CREATE POLICY tenant_isolation ON %I USING (tenant_id = current_tenant_id()) WITH CHECK (tenant_id = current_tenant_id())', t);
  END LOOP;
END $$;

-- Least privilege: nothing is granted unless listed. No DELETE anywhere.
GRANT SELECT ON agent_specs, repositories, policy_versions, runs, patch_artifacts, approvals TO harness_app;
GRANT INSERT ON agent_specs, repositories, policy_versions, runs, patch_artifacts, approvals, audit_outbox TO harness_app;
GRANT UPDATE (status) ON agent_specs TO harness_app;
GRANT UPDATE (ci_controls_verified_at) ON repositories TO harness_app;
GRANT UPDATE (active) ON policy_versions TO harness_app;
GRANT UPDATE (status, patch_sha256, tree_sha, failure_code, sandbox_exit_code, risk_flags, commit_sha, pr_url) ON runs TO harness_app;
GRANT UPDATE (approver_iss, approver_sub, decision, consumed_at) ON approvals TO harness_app;

GRANT SELECT ON audit_outbox, audit_events, audit_checkpoints TO harness_audit;
GRANT UPDATE (processed_at) ON audit_outbox TO harness_audit;
GRANT INSERT ON audit_events, audit_checkpoints TO harness_audit;
```

---

## 4. Transaction rules

Every transaction starts with:

```sql
SELECT set_config('app.current_tenant', $1, true);
```

**Authentication failures** have no verified tenant. Record them under the reserved tenant `_system`, which no token may claim.

### 4.1 Run states

| From | To |
| :--- | :--- |
| `RECEIVED` | `REJECTED`, `TESTING` |
| `TESTING` | `TEST_FAILED`, `PENDING_APPROVAL` |
| `PENDING_APPROVAL` | `DENIED`, `EXPIRED`, `INVALIDATED`, `PUBLISHING` |
| `PUBLISHING` | `PUBLISH_FAILED`, `PR_PENDING` |
| `PR_PENDING` | `PR_OPENED` |

### 4.2 Deciding an approval

In one transaction:

1. Check the caller has the `approver` role and is not the requester (`403`).
2. Check the echoed `tree_sha`, that the spec is still published and that the policy version is still active (`409`). On drift, move the run to `INVALIDATED`.
3. Consume:

```sql
UPDATE approvals
   SET approver_iss = $1, approver_sub = $2, decision = $3, consumed_at = now()
 WHERE approval_id = $4 AND tree_sha = $5
   AND consumed_at IS NULL AND expires_at > now()
RETURNING approval_id;           -- zero rows: 409
```

4. Move the run to `PUBLISHING` or `DENIED` with `WHERE status = 'PENDING_APPROVAL'`.
5. Insert the audit event into the outbox.

The push happens after commit.

### 4.3 Idempotency

`POST /runs` requires an `Idempotency-Key` header, scoped to tenant and requester. Same key and same `request_sha256` returns the existing run. Same key with a different request returns `409`. Add this to the API section of `architecture.md`.

### 4.4 Audit writer

- One writer per tenant takes outbox rows in `outbox_id` order, assigns the next `seq` and builds the canonical JSON (RFC 8785).
- `record` holds every audited field: `tenant_id`, `seq`, `prev_hash`, `outbox_id`, `run_id`, actor, `event_type`, `payload` and `created_at`.
- `event_hash = SHA-256(record)`. Readers use `record` as the source of truth.
- The verifier also compares each `record` with its other columns and its outbox row, and checks signed checkpoints.
- The writer inserts the event and sets `processed_at` in one transaction.

---

## 5. Field trust

| Field | Source | Trust |
| :--- | :--- | :--- |
| `repo_id`, `base_branch`, `base_sha`, patch | Client | Untrusted until validated |
| `tenant_id`, identities | Verified token | Authoritative |
| Digests | Control plane | Authoritative |
| `risk_flags`, test report, logs | Derived from untrusted code | Evidence only |
| Checkpoint signature | External signer | Authoritative in the signer's store |

---

## 6. Limits

- A database superuser can bypass RLS and triggers and rewrite history. Only checkpoints held outside the database can reveal that.
- A compromised application role can still forge outbox events or approver identities. Database constraints do not replace authentication in the gateway.
- `GRANT`s separate the application from the audit writer, not one code context from another.

---

## 7. Deferred past V0

- `agent-bi` metadata: query caps, allowed views, references to database masking policies.
- WORM mirror of audit records and checkpoints (RustFS after validation, S3 Object Lock or Azure Blob WORM).
- Retention and erasure rules.
