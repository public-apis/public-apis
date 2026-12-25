# MCP Transport Comparison — stdio vs HTTP vs SSE

**Verification date:** 2026-12-25
**Evidence classification:** DOCUMENTED (official MCP docs, modelcontextprotocol.io)

---

## 1. Official transports (2026-07-28 spec)

The official MCP spec defines two standard bindings. NOTE: the public-apis catalog records a generic `HTTP` transport value — this is NOT independently verified to be Streamable HTTP. The two official bindings below are the reference for what Arena.ai must verify; the catalog value is only a close-but-unverified proxy.

The official MCP spec defines two standard bindings:

### 1a. stdio
- **Framing:** newline-delimited JSON-RPC over a client-launched subprocess's
  standard streams.
- **Lifecycle:** the client launches the server, passes stdin/stdout, the server
  exits when the client closes the pipes.
- **Use case:** local agents (Cursor, VS Code, Claude Code); local-file access;
  local-subprocess operations.
- **Privacy:** no network — the server is reachable only via stdio.
- **Caveat:** servers must be installed in the agent's environment; the client
  has full control over the env.

### 1b. Streamable HTTP
- **Framing:** each message is an HTTP POST to a single MCP endpoint; replies
  arrive as a JSON object or request-scoped SSE stream.
- **Lifecycle:** persistent connection managed by the client.
- **Use case:** remote agents; multi-user deployments; web-deployed clients.
- **Privacy:** all traffic over HTTPS; the server is reachable by any client
  with the URL.
- **Metadata:** HTTP headers mirror `_meta.io.modelcontextprotocol/*` for routing.

### 1c. SSE (legacy)
- The 2026-07-28 spec mentions SSE as a legacy fallback and a custom/older
  binding for Streamable HTTP. The public-apis CONTRIBUTING.md still declares
  `SSE` as a valid transport — this is stale relative to the 2026-07-28 spec.
- The public-apis catalog lists **zero** entries with `SSE` as transport — all
  entries are `stdio` or `HTTP`.

## 2. Side-by-side

| Property | stdio | Streamable HTTP | SSE (legacy) |
|---|---|---|---|
| Transport | newline-delimited JSON-RPC | HTTP POST + JSON/SSE reply | HTTP + SSE |
| Lifecycle | client-launched subprocess | persistent HTTP | persistent SSE |
| Network required | No | Yes | Yes |
| Auth | env vars / stdin | API key in header / OAuth | Cookie/header |
| Credential leakage surface | Environment of subprocess | HTTP headers (logs/intermediaries) | Headers + state |
| Sandboxing | Local subprocess, full env | Network only | Network only |
| Multi-user viability | HIGH risk — needs sandboxing | YES | YES |
| Cross-platform | No (local) | Yes | Yes |
| Official status | Current standard | Current standard | Legacy |

## 3. How Arena.ai should treat these

| Use case | Recommended transport |
|---|---|
| Agent calling local-file tools (filesystem/git/GitHub) | stdio + sandbox |
| Agent calling remote-network tools (web extraction, news, weather) | HTTP |
| Multi-user production deployments | HTTP only |
| Per-user, per-workspace tool registries | HTTP only |
| Internal Arena.ai tools (local subprocesses) | stdio + sandbox |

## 4. Inventory statistics for Arena.ai (VERIFIED structural parse)

- stdio-only: 11 (12%) — these need sandboxing
- stdio + HTTP: 26 (24%) — best-of-both
- HTTP-only: 69 (65%) — candidate direct-deployable; catalog value `HTTP` is
  not independently confirmed to be the 2026-07-28 Streamable HTTP binding
  — each server must be verified individually before deployment

**Arena.ai should prioritize HTTP-only MCP servers for multi-user deployment**;
stdio-only servers should be gated behind per-user sandboxing and only enabled
for individual users / workspaces.
