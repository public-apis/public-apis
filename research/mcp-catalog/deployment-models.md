# MCP Deployment Models — public-apis MCP catalog

**Verification date:** 2026-12-25
**Evidence classification:** VERIFIED (inventory) + INFERRED (Arena.ai application)

---

## 1. How MCP servers are deployed (from CONTRIBUTING.md + inventory)

Per the public-apis CONTRIBUTING.md MCP section:
> "MCP servers are installed into a client rather than called over HTTP, so
> `HTTPS` and `CORS` do not apply to it."

The Install column in each row indicates the marketplace(s) where the server
is published:

- **Glama** — the dominant directory (82 entries).
- **MCP Registry** — official registry (57 entries).
- **npm** — official npm install path (8 entries).
- **Cursor** — Cursor plugins (5 entries).
- **Anthropic Claude directory** — 7 entries.
- **No install link** — – (14 entries; e.g. Filesystem, Git, BlockVectra, CoworkingView).

## 2. Deployment shape per transport

### stdio
- Install: the server is launched by the client as a subprocess.
- Env: API keys, tokens, and other credential env vars are passed through the
  process environment.
- Filesystem: the server may read/write local files (filesystem, Git).
- Privilege: the server runs with the client's full environment.

### Streamable HTTP (catalog value `HTTP` — NOT spec-verified)
> The public-apis catalog records a generic `HTTP` value for remote servers.
> Per the 2026-07-28 MCP spec, Streamable HTTP is the standard remote binding,
> but no catalog server has been independently verified to implement it. Treat
> every `HTTP` entry as an unverified candidate, not a confirmed Streamable
> HTTP server.

- Install: the client reaches the server over HTTPS.
- Auth: API key in `Authorization` header or OAuth bearer token.
- Network: reachable by any client with the URL.
- Stateless: the server may not hold persistent state between calls.

### SSE (legacy)
- Not used in this catalog.

## 3. Deployment risk matrix

| Deployment model | Multi-user safe? | Risk | Arena.ai treatment |
|---|---|---|---|
| stdio (no sandbox) | NO | High | Gated, sandboxed |
| stdio (sandboxed) | YES | Medium | As opt-in per-user/workspace |
| Streamable HTTP (public) | YES | Low | Direct integration |
| Streamable HTTP (private) | YES | Medium | With access controls |

## 4. Arena.ai deployment model (proposed)

Arena.ai should deploy MCP servers through an **Integration Gateway**:
- **Per-user MCP connections** for stdio (isolated subprocess, restricted env).
- **Per-workspace HTTP connections** for Streamable HTTP.
- **Tool discovery** via the server's `initialize` handshake at connection time.
- **Tool enable/disable** per user/workspace.
- **Audit logging** for every tool call.
- **Secret redaction** in logs.

The public-apis catalog does NOT tell us whether each server holds state,
caches requests, or persists data — Arena.ai must verify before any
multi-tenant deployment.
