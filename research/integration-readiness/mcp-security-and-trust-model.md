# MCP Security and Trust Model

Mission BQP-PUBLIC-API-INTEGRATION-READINESS-AND-REPOSITORY-HARDENING-001 — workstream E.

## Most important statement

**The catalog contains 0 executable MCP servers.** Every MCP record is a
documented claim. No transport has been verified, no install has been
tested, no auth has been provisioned, and no server has been started.

This mission **does not** install, start, or run any MCP server.

## Transport facts (claims, not verified)

The MCP Servers section of the README lists transports as backticked tokens.
The bundle normalizes these **exactly as listed** — never collapsing or
fabricating:

| Claimed transport | Records | Bundle classification |
|---|---|---|
| `stdio` | 11 | `stdio` (verified against source tokens, not verified as executed) |
| `stdio, HTTP` | 26 | `stdio` + `unknown` (per the bundle's documented rule: dual-listing is reported as `stdio` plus an `unknown` HTTP claim) |
| `HTTP` | 69 | `unknown` (HTTP-only claim; Streamable HTTP is NOT inferred from a bare `HTTP`) |
| — | 0 | Streamable HTTP inferred from a bare `HTTP` token — not allowed |

The bundle deliberately **never** emits `streamable_http`: no source row in
this catalog lists it, and inference is not permitted.

### Transport taxonomy (documented, not verified)
- **stdio** — newline-delimited JSON-RPC over child-process stdin/stdout
  (per the 2026-07-28 modelcontextprotocol spec).
- **Streamable HTTP** — single MCP endpoint; POST per JSON-RPC message;
  client `Accept` header lists `application/json` and `text/event-stream`;
  server MAY respond with either. A README cell reading `HTTP` alone is
  **not** proof of Streamable HTTP.
- **SSE** — deprecated since 2025-03-26; never emitted.
- **stdio + HTTP dual-listing** — reported as two claims, not reconciled.

## Install metadata (claims, not verified)

| Field | Count |
|---|---|
| `install_count = 0` (source empty/placeholder) | 14 |
| `install_count = 1` | 33 |
| `install_count = 2` | 50 |
| `install_count = 3` | 8 |
| `install_count = 4` | 1 |

Every URL is a **documented, source-listed** install reference — never a
verified install path. The bundle records `trust_level: untrusted-source-metadata`
for every MCP record.

## Trust claims vs verified facts (never conflate)

| Statement | Honest truth |
|---|---|
| "This MCP server is executable" | **FALSE** — no install instructions verified, no server started, no transport tested |
| "This MCP server uses Streamable HTTP" | **FALSE** — no source row lists `streamable-http` or `streamable_http`; all `HTTP`-only cells classify as `unknown` |
| "This MCP server supports stdio" | **CLAIMED** — source cell says `stdio`; no stdio process has been launched or verified |
| "This install URL is a real, working install" | **FALSE** — documented only |
| "This MCP server is verified" | **FALSE** — `verified_at: null` everywhere; `verification_status: untrusted-source-metadata` |

## MCP execution readiness

- MCP records classified `executable`: **0**
- API records classified `executable`: **0**
- MCP records that could be run by BQP directly: **0**

BQP may **consume** the MCP catalog as documentation for off-line import
and integration review. It may not run any MCP server from this catalog.

## What would be needed (deferred, not done)

- Transport verification — requires launching the server in an isolated
  environment (user approval, network policy, workstation security).
- Auth verification — requires credential provisioning and an endpoint
  contract; both are forbidden here.
- Install verification — requires an install-path smoke test.
- Per-server allowlist of verified transports — would need source evidence.

This mission adds **no** execution path and **no** verification claims.
