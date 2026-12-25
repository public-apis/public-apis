# Implementation Plan — Arena.ai Integration Center

**Verification date:** 2026-12-25
**Evidence classification:** INFERRED / PLANNING-LEVEL

---

## 1. Preconditions (must be true before Stage 1 begins)

1. **Arena.ai source access** — verify credential storage, OAuth service, HTTP
   client, MCP client, observability, data layer. Without this, all
   implementation is planning-level.
2. **Legal/licensing review** — per-provider terms for at least the top P0/P1
   integrations.
3. **Agreed ownership** — product owner must approve scope.

## 2. Stage 1 — Integration Foundation (weeks 1-6)

### 2.1 Catalog import pipeline
- Script imports README.md into structured JSON (this repo's
  `research/api-catalog/api-inventory.json` is the proof-of-concept).
- Validates: title syntax, category membership, duplicate entries, Index
  membership.
- Outputs per-entry status + structured JSON.
- Acceptance: 2,813 API rows + 106 MCP entries in structured form.

### 2.2 Secure credential storage
- Per-user encryption-at-rest vault (AES-256-GCM).
- Rotation and expiry support.
- Redaction in logs.
- Acceptance: Per-user isolation verified; secret redaction tested.

### 2.3 Connection Manager
- CRUD for `IntegrationConnection`.
- Per-user isolation.
- Test connection button.
- Acceptance: Connect/test/remove/reconnect works for apiKey and OAuth.

### 2.4 API Playground
- Request builder with methods, headers, params, body.
- Response viewer with JSON formatting.
- Request history.
- Acceptance: Test public APIs with anonymous auth.

### 2.5 Proxy configuration
- Global, per-integration, direct mode, exclusions.
- Connection testing.
- Acceptance: Per-integration proxy config tested.

### 2.6 FreeLLMAPI provider registry
- Import from Machine Learning category.
- OpenAI-compatibility classification.
- Acceptance: Top 50 model providers in registry.

**Total Stage 1 duration:** 4-6 weeks.

## 3. Stage 2 — API Experience (weeks 7-10)

- Extended API Playground (saved requests, code snippets).
- Usage tracking per user/workspace.
- Cost estimation and alerts.
- Error diagnostics with concrete error codes.

## 4. Stage 3 — MCP Foundation (weeks 11-18)

- MCP Hub (catalog browsing, search, filter).
- MCP connection manager (stdio, HTTP).
- Tool discovery.
- MCP security model (SSRF prevention, sandboxing, tool permissions).
- Acceptance: 5 MCP servers connected; tool discovery works; SSRF tested.

## 5. Stage 4 — Agent Tool Ecosystem (weeks 19-26)

- Tool registry (MCP tools + REST tools).
- Per-tool permissions (read/write/destructive).
- Execution engine (retry, timeout, audit).
- Model compatibility.
- Acceptance: 3 agentic workflows use tools; per-user enable/disable works.

## 6. Stage 5 — Workflow Engine (weeks 27-42, deferred)

- Workflow data model (Workflow + WorkflowNode).
- Node schema library (AI, API, MCP, condition).
- Execution scheduler.
- Workflow UI.
- Acceptance: 1 user builds a 3+ node workflow.

## 7. Stage 6 — Monitoring and Intelligence (weeks 43-50)

- Usage analytics (request counts, response times).
- Integration Assistant (AI-guided setup).
- Workflow automation (triggers).
- Acceptance: Dashboard shows per-user usage; Assistant helps setup.

## 8. Total timeline

~50 weeks (~11 months) for full integration. Stage 1 only (MVP) in ~4-6 weeks.

## 9. MVP scope (Stage 1-2, ~10 weeks)

- Catalog import (API + MCP)
- Connection Manager (apiKey + OAuth)
- Credential storage
- API Playground
- Proxy configuration
- FreeLLMAPI provider registry
- Usage tracking

## 10. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Credential leakage | Encryption + redaction + per-user isolation |
| MCP SSRF | Host allowlist + private-IP block |
| stdio RCE | Sandbox + restricted env |
| Catalog drift | Daily liveness sweep + re-import |
| Provider pricing changes | Per-provider re-verification |
| Arena.ai source unavailable | Plan Stage 1; verify source access in weeks 1-2 |

## 11. Cross-cutting acceptance criteria

- [ ] All 106 MCP servers + 2,813 API rows in structured form
- [ ] Per-user credential isolation verified
- [ ] No secrets in logs/URLs
- [ ] SSRF tests pass
- [ ] stdio sandbox tests pass
- [ ] Per-user cost controls in place
- [ ] Audit logs in place
- [ ] MCP supply-chain review done
- [ ] Reliability sign-off by Arena.ai product owner

## 12. What must NOT be done before Stage 1 lands

- Building Workflow Builder
- Adding more agent tools
- Exposing MCP servers to users before security review
- Adding new providers beyond FreeLLMAPI registry
