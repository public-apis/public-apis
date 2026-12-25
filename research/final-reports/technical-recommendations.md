# Technical Recommendations — Arena.ai Integration Center

**Verification date:** 2026-12-25
**Evidence classification:** INFERRED (no Arena.ai source)

---

## 1. Architectural recommendations

### 1.1 Build the Integration Center as a NEW product area
Do NOT absorb into Model Manager or Prompt Manager. The separation of
concerns is required: FreeLLMAPI (provider registry) vs Integration Center
(connection + tool discovery + execution).

### 1.2 Use the public-apis catalog as the discovery source
- Import the full catalog (2,813 + 106) into structured records.
- Mark each entry with import timestamp + source.
- Re-import on schedule; track drift.

### 1.3 Build a structured catalog, not a README
- Adopt `research/api-catalog/schema.json` as the import schema.
- Enrich with per-entry metadata over time.
- Never present upstream metadata as Arena.ai truth.

### 1.4 Adopt the two-layer validation pattern
- PR-time: format validation + schema check (fast, offline).
- Daily sweep: liveness check with caching + retries (structured).

### 1.5 MCP first for agent capabilities
- MCP is the primary tool-calling protocol for Arena.ai agents.
- stdio-only servers: sandboxed, opt-in.
- HTTP-only servers: direct deployment.
- Personal-data servers: explicit user consent.

### 1.6 Build the Integration Gateway
- Per-provider adapters; consistent envelope; retries; timeout; rate limits;
  audit logging; secret redaction; usage metering; cost estimation.

### 1.7 Frontend separation
- Frontend does NOT call third-party APIs directly.
- Frontend calls Arena.ai backend; backend calls third-party APIs.

## 2. Security recommendations

### 2.1 Encryption at rest
- AES-256-GCM for credentials.
- Per-user isolation.
- Redaction in logs.

### 2.2 SSRF prevention
- Host allowlist.
- Private-IP block (RFC 1918, loopback, link-local).
- Cloud metadata endpoint block (169.254.169.254).
- Redirect limits (≤3 hops).

### 2.3 Sandboxing for stdio servers
- Isolated subprocess.
- Restricted env (no inherited API keys).
- Allowed cwd (no `~/`).
- Resource limits (memory, CPU).

### 2.4 MCP supply-chain review
- Allowlist registries.
- Pin versions.
- Verify per-server.
- Quarterly re-review.

### 2.5 Cost controls
- Per-user budgets.
- Per-workspace budgets.
- Spending confirmation before expensive calls.
- Request limits per connection.

## 3. Operational recommendations

- Daily liveness check on the catalog (non-blocking).
- Audit logging (every credential access, connection change, tool execution).
- Health monitoring (per-connection).
- Stale-entry detection (30+ days unverified).
- Recurring MCP server review (weekly).

## 4. Anti-recommendations (do NOT do)

- Do NOT claim an API works because its URL returns 200.
- Do NOT assume a marketplace listing means "secure".
- Do NOT treat a free tier as unlimited.
- Do NOT pass personal data without consent.
- Do NOT enable stdio servers in multi-user contexts without sandboxing.
- Do NOT ship the Integration Center before Stage 1 (catalog, credentials,
  connection manager).
- Do NOT depend on third-party orchestration frameworks (LangChain, n8n) for
  Arena.ai's internal Integration Center.
- Do NOT couple the Workflow Builder to Stage 1 — defer it.
- Do NOT expose secrets to clients, logs, or URLs.
- Do NOT use the upstream README as a runtime source of truth.

## 5. File and code recommendations

- Add a machine-readable schema (see `research/api-catalog/schema.json`).
- Add a structured PR template for Integration Center additions.
- Add an audit logger.
- Add a connection health dashboard.
- Add a cost-estimation tool.
- Add a per-server security review checklist.
