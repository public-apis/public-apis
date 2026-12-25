# MCP Security Analysis — public-apis MCP Servers + Arena.ai deployment

**Verification date:** 2026-12-25
**Evidence classification:** DOCUMENTED (official MCP docs + CONTRIBUTING.md) + INFERRED (Arena.ai model)

---

## 1. Threat categories for MCP servers

### 1.1 Credential handling
- **stdio**: the server runs as a subprocess with env vars set (API keys, tokens).
  - Risk: keys read via env vars are exposed to any code running with the
    subprocess's environment — including later, in the same process, if the
    subprocess can be re-parented. Arena.ai must isolate per-user credentials.
- **HTTP / Streamable HTTP**: the server is reached over HTTPS with an auth header.
  - Risk: credentials in the request header; responses may be logged by
    intermediaries; servers can be reached by others if the URL is shared.

### 1.2 Tool-level permissions
- The MCP architecture exposes **tools** (callable functions). Any tool may:
  - Read local files (filesystem).
  - Execute commands (shell).
  - Write to the network (HTTP).
  - Edit a database.
  - Send user messages.
- Arena.ai must track and gate tool-level access; the README lists MCP servers,
  not their tool surface.

### 1.3 Prompt injection
- MCP servers execute arbitrary code inside an agent's context. A malicious
  server or server output can inject instructions to an agent.
- Defense: treat tool output as untrusted input; don't pass agent-control
  data into tool input without sanitization; require explicit user consent for
  write operations.

### 1.4 SSRF (server-side request forgery)
- Web-extraction MCP servers (contextfetch, crawlbrulee, scrape.ly, UnblockingAPI)
  fetch arbitrary URLs on the agent's behalf. They can be used to reach internal
  network addresses or cloud metadata endpoints.
- Defense: require all fetches to pass a host allowlist; block private IP ranges;
  block localhost + link-local (169.254.169.254).

### 1.5 Arbitrary file/code execution
- The `Filesystem` MCP server (official, in the upstream catalog) reads/writes
  local files. `Git` MCP server edits files. `GitHub` MCP server uses the
  GitHub API.
- Defense: do not expose these to untrusted models; sandbox them; restrict
  paths; reject `~`/absolute paths.

### 1.6 Supply chain
- The public-apis MCP catalog lists servers installed via npm (8), Glama (82),
  Cursor (6), MCP Registry (~40). Glama and MCP Registry are curated but
  **volunteer-published** — quality is unverified.
- Defense: install only from allowlisted registries; pin versions; verify
  commit signatures where possible.

### 1.7 Data exfiltration
- Servers can return data to the agent; the agent's response may be logged or
  sent to external services. Arena.ai must ensure MCP data handling is
  consistent with its privacy policy.
- Defense: per-server data-flow classification (read-only vs write,
  anonymity-preserving); for write-capable tools, require explicit user consent.

## 2. Security posture by transport

| Transport | Credential surface | Sandboxing requirement | Arena.ai multi-user viability |
|---|---|---|---|
| stdio | env var keys, file-system access | HIGH (subprocess, full env) | NOT multi-user by default |
| HTTP | API key in header | Low (network only) | YES — multi-user capable |
| stdio + HTTP | env vars + HTTP | HIGH | Mixed — gate stdio paths |

**Do not assume all MCP servers are safe for multi-user deployment.**
stdio servers are not safe for multi-user production without sandboxing
(isolated subprocess, restricted env, allowlisted cwd).

## 3. Security review of the 106 MCP entries — categories

| Category | Entries | Risk |
|---|---|---|
| Web extraction / scraping | crawlbrulee, contextfetch, scrape.ly, unblockingapi, octopus, octocrawl | SSRF, untrusted content |
| Filesystem access | filesystem, git, GitHub | High — restricted paths only |
| AI-agent/LLM tools | councilof.ai, kuro, workbench, midia, textkit, scrape.ly, contextfetch | Medium — tool output untrusted |
| Finance / trading | btb finance, crowdwisdom trading, silicon floor | Medium — research data, not financial advice |
| Education / research | scigantic, edgepedia, government/EU open data | Low |
| Legal / compliance | regsentry, legal services | Medium — legal data |
| Personal data | xposedornot, blacklist/breaches, findip, ipban, phone numbers | **High — personal data** |
| Email / marketing | sapling, zerobounce, disban, vincent deco | **High — personal data** |
| Social media | shortsync, shapelessai, socialtap | **High — posting side effects** |
| Calendar / scheduling | calendar/appointment servers | Medium — external side effects |
| Operational / infra | 12happy, live-monitoring, signal-lab | Low |

**Personal data servers** (XposedOrNot, FindIP, ZeroBounce, Disban, Phonelookups)
require explicit user-consent flows and are not appropriate for default
multi-user deployment.

## 4. Arena.ai security requirements for MCP

1. **Per-user credentials** — `IntegrationConnection` rows must be keyed by user.
2. **Tool allowlist** — every MCP server has an explicit tool allowlist.
3. **Capability gating** — read-only vs write/destructive tools tracked per entry.
4. **SSRF prevention** — web-extraction servers pass a host allowlist + private-IP block.
5. **Sandboxing** — stdio servers run in isolated subprocesses (restricted env, no ~/, no network).
6. **Audit logging** — every tool call is logged with timestamp, user, tool, latency, status.
7. **User confirmation for destructive actions** — write/send/delete/payment tools require explicit user consent.
8. **Secret redaction** — logs never contain keys.
9. **Privacy classification** — personal-data servers are flagged; consent flows require explicit identity.
10. **Rate limits** — per-user, per-server rate limits.

See `security/threat-model.md` for the full threat model.
