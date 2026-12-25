# Security Assessment — Arena.ai Integration Center

**Verification date:** 2026-12-25
**Evidence classification:** INFERRED (no Arena.ai source)

---

## 1. Summary

The Integration Center's security posture is the **single most critical
architectural decision** in this mission. It determines whether Arena.ai can
safely expose external services to users and agents.

## 2. Cross-cutting risks (high)

### 2.1 Credential exposure
- **Risk:** API keys and OAuth tokens leaked to logs, clients, or other users.
- **Mitigation:** Encryption at rest, per-user isolation, redaction in logs,
  no secrets in URLs.

### 2.2 SSRF
- **Risk:** A web-extraction server (contextfetch, crawlbrulee) is used to
  reach internal networks or cloud metadata endpoints.
- **Mitigation:** Host allowlist, private-IP block, DNS pinning, redirect
  limits, TLS verification.

### 2.3 Arbitrary code execution via stdio
- **Risk:** stdio servers run unsandboxed, exposing full env, filesystem, and
  network.
- **Mitigation:** Sandbox stdio subprocesses, restricted env, allowed cwd,
  resource limits.

### 2.4 Prompt injection
- **Risk:** Untrusted tool output injects instructions into the agent.
- **Mitigation:** Tool outputs are untrusted; agents never interpret tool
  outputs as instructions.

### 2.5 Supply chain
- **Risk:** Unverified MCP servers installed from community directories.
- **Mitigation:** Allowlist registries, sandbox, verify per-server.

### 2.6 Personal data
- **Risk:** Personal-data servers (breaches, phone/email) leaking data.
- **Mitigation:** Consent flows, personal-data flags, no default enablement.

### 2.7 Financial loss
- **Risk:** Unlimited spend on paid APIs.
- **Mitigation:** Per-user budgets, request limits, spending confirmation.

## 3. Risks by transport

| Transport | Highest risk | Mitigation |
|---|---|---|
| stdio | RCE via subprocess | Sandbox |
| HTTP | SSRF via web-extraction | Host allowlist |
| stdio + HTTP | Both | Sandbox + allowlist |

## 4. What this is NOT

- Not an audit — Arena.ai source not inspected.
- Not a penetration test.
- Not a certification.

## 5. Recommended next steps

1. Implement threat model (see `security/threat-model.md`).
2. Run a red-team against the MCP Hub before multi-user rollout.
3. Audit the credential store under SOC 2 / ISO 27001 / equivalent exchange.
4. Schedule a recurring review of MCP server updates (supply chain monitoring).
