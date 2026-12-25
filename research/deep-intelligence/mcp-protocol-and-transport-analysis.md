# MCP Protocol & Transport Analysis

**HEAD under audit:** `912c46d` | **Scope:** offline analysis of the MCP Servers section; no MCP servers launched; no network calls made to any MCP endpoint.

## 1. What the MCP section documents

The README's MCP Servers section has the following shape (one section; no index category):

| Name | Description | Auth | Transport | Install |
|:---|:---|:---|:---|:---|

Each of the 106 rows is structurally 5-column and has no HTTPS/CORS columns (those apply to REST APIs). The README itself says MCP entries list **transport** and **where to install** instead of HTTPS/CORS.

### Raw transport values (106 rows)

| Raw value | Count |
|---|---|
| `stdio` | 11 |
| `HTTP` | 69 |
| `stdio, HTTP` | 26 |

### Auth values (106 rows)

| Raw value | Count | Class |
|---|---|---|
| `No` | 59 | explicit-anonymous |
| `apiKey` | 27 | required |
| `OAuth` | 20 | required |

## 2. Official MCP transports — compared against claims

Authoritative MCP protocol facts (public spec, modelcontextprotocol.io):

| Transport | Status | Notes |
|---|---|---|
| **stdio** | Active (current) | newline-delimited JSON-RPC over stdin/stdout of a subprocess; stderr for logs |
| **Streamable HTTP** | Active (current; revision 2026-07-28) | single MCP endpoint; POST per message; response = JSON object or SSE stream; client MUST support both; per revision: Origin header validation; no Mcp-Session-Id (2026-07-28) |
| **HTTP+SSE** | Deprecated since 2025-03-26 | legacy; new implementations should not use it |
| **Custom** | Allowed | must preserve JSON-RPC framing + message patterns |

### Claim mapping (bundle, F-010)

| Raw | Mapped `claimed_transports` | Status |
|---|---|---|
| `stdio` | `[stdio]` | claim only; no verification |
| `HTTP` | `[unknown]` | claim only; never relabelled as Streamable HTTP |
| `stdio, HTTP` | `[stdio, unknown]` | claim only |

**No MCP record claims Streamable HTTP or SSE.** Every HTTP-claim is documented as `unknown`, and no MCP record carries `verified_transports`.

### What Arena.ai must NOT believe

- ❌ 69 `HTTP` rows implying "Streamable HTTP" — they are **raw source tokens** that do not distinguish Streamable HTTP from generic HTTP.
- ❌ 11 `stdio` rows implying "stdio verified" — they are claims, not verification.
- ❌ 26 dual-transport rows implying "Streamable HTTP ✓" — the `HTTP` part remains `unknown`.
- ❌ 14 install-link-free rows implying anything about MCP compatibility.

## 3. Install metadata (106 rows)

| Trust | Count |
|---|---|
| `untrusted-source-metadata` | 106 |

Install links span: Cursor, Glama, MCP Registry, npm, GitHub, Anthropic (Claude), Claude Code/Cursor, CLI, and other ecosystem directories. **14 entries have zero install links** (install-blocked):

BlockVectra · CoworkingView · Data and APIs · European Financial Data · Filesystem · Git · iGaming Tools · IndiaInsurances · Kuro · OpenApps · QRlanza · RealMarket · Requstory · Twinbay

Note: `install_urls` is the list of **distinct URLs** the source listed; the trust label is the same for all — `untrusted-source-metadata` — and is never "verified" by this audit or by the bundle.

## 4. Transport-protocol requirements (per the 2026-07-28 spec)

For any record Arena.ai decides to call, it must:

| Requirement | Currently documented in the source? |
|---|---|
| Supported transports (stdio / Streamable HTTP / other) | partial (raw tokens only; no per-transport contract) |
| Endpoint URL (for Streamable HTTP) | no — homepage URL is not a documented MCP endpoint |
| Authentication mechanism (OAuth profile, bearer scheme) | partial — `apiKey`/`OAuth`/`No` raw tokens, no profile |
| Tool list | **none** (tools_known = [] everywhere) |
| OAuth profile (RFC 9728 protected-resource metadata) | **none** |
| Protocol version (e.g. 2025-03-26) | **none** (no `protocol_version` field) |
| Capabilities (sampling, roots, elicitation) | **none** |

## 5. Key MCP analysis questions and answers (source-data only)

| Question | Answer | Confidence |
|---|---|---|
| How many MCP entries carry a verified protocol transport? | **0** | VERIFIED (structural) |
| How many entries claim stdio? | **37** (11 stdio-only + 26 dual) | VERIFIED |
| How many entries claim "HTTP" in any form? | **95** (69 HTTP-only + 26 dual) | VERIFIED |
| How many claim Streamable HTTP? | **0** | VERIFIED |
| How many claim SSE legacy? | **0** | VERIFIED |
| How many have install metadata? | **92** (14 link-free) | VERIFIED |
| How many tools are known? | **0** | VERIFIED |
| How many OAuth/apiKey auth? | 47 required | VERIFIED |

## 6. Transport risk notes

For any future integration consuming this data:

- **stdio** — any stdio-launched server runs with the client's environment and filesystem permissions; credentials are expected to be supplied by the environment, not by the HTTP auth profile. The bundle has no environment-management metadata and never will.
- **Streamable HTTP** — the spec requires a single MCP endpoint, Origin validation, and per-request response handling. No source entry documents any of these.
- **SSE legacy** — deprecated since 2025-03-26; not claimed by any record.

## 7. Bottom line

An Arena.ai MCP integration consumes these records as **source-listed claims**, not as facts. The protocol-accurate action is: read the install URL, verify the MCP server in a sandboxed environment, and never expose tools/credentials automatically. None of these are performable from this catalog.
