# Security Architecture — Arena.ai Integration Center

**Verification date:** 2026-12-25
**Evidence classification:** INFERRED / PLANNING-LEVEL (Arena.ai source unavailable)

---

## 1. Credential security

### Requirements
- API keys stored encrypted at rest (per connection, per user).
- OAuth access tokens stored encrypted at rest (per connection, per user).
- OAuth refresh tokens stored encrypted at rest (per connection, per user).
- Secrets never returned to clients; only the last-characters and status.
- Secrets never logged.
- Secrets never in URLs.
- Key rotation: refresh tokens refresh automatically; expiring API keys require
  user action.
- Per-user isolation: user A's credentials are never returned for user B.
- Per-workspace isolation: workspace members can share but not access non-members.

### Storage
- Recommended: AES-256-GCM encrypted vault, env-managed encryption key, separate
  master key managed by platform (KMS).
- Never store keys in client-side storage, local storage, or URL parameters.

### Access control
- Connection owner is the only user with credential visibility.
- Workspace admins can view workspace-level connections (not credentials).
- System jobs can read credentials internally.

## 2. Network security

### SSRF prevention
- All outbound URLs are validated against an allowlist.
- Private IP ranges are blocked (RFC 1918, loopback, link-local, multicast).
- Cloud metadata endpoints blocked (169.254.169.254).
- DNS resolution is pinned at connection time.
- Redirect validation: only allowlisted hosts for redirects; cap redirect hops
  (e.g., ≤3).
- TLS verification on every request (no insecure skip).

### Request/response limits
- Request body size limit (e.g., 2 MB).
- Response size limit (e.g., 10 MB).
- Timeout policy (e.g., 15 s default, configurable).

## 3. MCP security

### Tool-level permissions
- Every tool has a permission tier (read / write / destructive).
- Read tools: no consent required.
- Write/destructive tools: explicit user consent per-call.
- User can disable a tool per-connection.

### Sandboxing
- stdio servers run in isolated subprocesses with:
  - Restricted env (no inherited API keys).
  - Allowed cwd (no `~/`).
  - No network by default (allowlist only).
  - Resource limits (memory, CPU).

### Data exfiltration
- Tool output is treated as untrusted input.
- Tool outputs that contain secrets are redacted before being sent to clients.
- Personal-data tools require explicit user-consent flow.

### Prompt injection
- Tool outputs are treated as untrusted data — never interpreted as
  instructions.
- Agents must not be able to call arbitrary endpoints from tool outputs.
- Dangerous tool calls require user confirmation.

## 4. Privacy

### Data minimization
- Only connection-required fields are stored (no raw API responses by default).
- Usage metering uses hashed identifiers.
- Audit logs redact secrets.

### Retention
- Connection credentials: deleted on connection deletion.
- Usage records: 90 days default.
- Audit events: 1 year (compliance).
- IntegrationLog: 30 days.

### User consent
- First connection to a personal-data MCP server requires explicit consent.
- Every destructive tool call requires explicit user consent.
- Data-sharing to external servers requires explicit user consent in the
  connection setup flow.

### Audit trails
- Every credential access, connection change, tool execution, and consent
  event is logged.
- Logs are viewable by connection owners.
- Logs are never shared with other users.

## 5. Cost protection

### Provider quotas
- Per-user and per-workspace quotas tracked per provider.
- Quota alerts at 80% and 100%.
- Request limits per connection.
- Cost estimation per provider (where known).
- Confirmation before expensive calls (e.g., paid per-call providers).

## 6. Threat model

Full threat model: see `security/threat-model.md`.

## 7. What is NOT handled here

- Provider-side security (e.g., whether the IPstack service is secure) —
  verify externally.
- Arena.ai's existing auth — assumed intact.
- Transport-layer encryption is relied on (TLS).

## 8. Known gaps

- No actual Arena.ai security infrastructure has been inspected.
- Threat model is planning-level, not an audit result.
- Threats against the MCP ecosystem itself (supply chain, malicious servers)
  are partly out of Arena.ai's control — mitigations are in the design.
