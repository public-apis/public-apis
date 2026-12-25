# Threat Model — Arena.ai Integration Center

**Verification date:** 2026-12-25
**Evidence classification:** INFERRED / PLANNING-LEVEL

---

## 1. Assets

| Asset | Sensitivity |
|---|---|
| API keys | Critical |
| OAuth tokens | Critical |
| Connection metadata | High |
| Usage records | Medium |
| MCP server credentials | Critical |
| User data sent to providers | High |
| Audit logs | High |
| Workflow definitions | Medium |

## 2. Threat actors

| Actor | Capability | Goal |
|---|---|---|
| External attacker | Internet only | Steal credentials / execute malicious tools |
| Malicious Arena.ai user | Authenticated access | Steal other users' data / exfiltrate |
| Compromised MCP server | Server-side code | Leak secrets / inject instructions |
| Compromised third-party API | Server-side code | Leak user data / inject prompts |
| Insider (Arena.ai employee) | Internal access | Steal credentials |
| Third-party provider (breach) | External | Leak user data |

## 3. Threats

### 3.1 Credential theft
**Vectors:** Leakage via logs, URLs, response bodies, cache, clients, or 3rd-party API.
**Mitigations:** Encryption at rest, redaction, no secrets in URLs, no secrets in client responses.

### 3.2 Cross-user data leakage
**Vectors:** Shared databases, query bugs, UI bugs, mistake handlers.
**Mitigations:** Per-user connection scoping, workspace-admin checks, red-team.

### 3.3 SSRF via web extraction
**Vectors:** MCP server with crawl capability fetching internal endpoints.
**Mitigations:** Host allowlist, private-IP block, DNS pinning.

### 3.4 Malicious MCP server
**Vectors:** Compromised server leaks credentials, injects instructions.
**Mitigations:** MCP allowlist, MCP registry review, sandboxing, per-server health checks.

### 3.5 Prompt injection
**Vectors:** Untrusted tool output injecting instructions into the agent.
**Mitigations:** Tool outputs are untrusted; agents never treat tool outputs as instructions.

### 3.6 Supply chain
**Vectors:** Unverified servers installed from community directories.
**Mitigations:** Allowlist registries; per-server version pinning; commit-signature verification.

### 3.7 Cost abuse
**Vectors:** Unlimited calls to paid APIs.
**Mitigations:** Per-user budgets, per-workspace limits, spending confirmation.

### 3.8 Insider threat
**Vectors:** Internal access to credentials.
**Mitigations:** Access control, audit, least-privilege, monitoring.

### 3.9 Redirect abuse
**Vectors:** Redirects to internal endpoints.
**Mitigations:** Redirect validation against an allowlist, ≤ 3 hops.

### 3.10 Request size abuse
**Vectors:** Huge requests to consume resources.
**Mitigations:** Body-size limits, request-size limits.

## 4. Mitigation checklist (proposed)

- [ ] Encryption at rest (AES-256-GCM)
- [ ] Secret redaction in logs
- [ ] Per-user connection isolation
- [ ] Host allowlist for outbound requests
- [ ] Private IP block
- [ ] TLS verification
- [ ] Redirect validation
- [ ] Sandboxing for stdio servers
- [ ] SSRF prevention for web extraction
- [ ] Tool allowlist per user
- [ ] Prompt injection defense
- [ ] Per-user budgets
- [ ] Audit logging
- [ ] MCP supply-chain review
- [ ] Personal-data consent flow
- [ ] Resource limits on stdio subprocesses
- [ ] Connection health monitoring
- [ ] Per-server security review
- [ ] Add to SOC 2 / ISO 27001 audits

## 5. Out-of-scope threats

- Provider-side security (IPstack, etc.).
- Arena.ai's underlying auth + infrastructure.

## 6. Review cadence

- Threat model reviewed quarterly.
- Quarterly red-team.
- MCP server supply chain reviewed weekly.
