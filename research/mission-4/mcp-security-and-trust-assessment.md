# MCP Security and Trust Assessment — Mission 4

Status: **complete** (offline assessment; no MCP server launched; no code executed).

## Concepts kept strictly separate

| Concept | Evidence |
|---|---|
| MCP over Streamable HTTP | **NOT PRESENT** in this dataset. No record claims it. |
| Legacy HTTP+SSE | **NOT PRESENT**. No record claims it. |
| MCP over stdio | **Claimed for 37 records** (`claimed_transports` contains `stdio`) |
| Ordinary REST HTTP APIs | **NOT in the MCP section** — the MCP catalog maintains separation from ordinary REST APIs |

The MCP schema maps `stdio, HTTP` raw strings to `[stdio, unknown]` with the explicit note `HTTP part never relabelled as Streamable HTTP`. No transport is `verified`.

## Per-record risk model

| Risk dimension | Current state |
|---|---|
| Transport trust | `untrusted-claimed` for all 106 — claimed but never verified |
| Publisher trust | **unknown** — no publisher identity recorded (`provider_id` null everywhere) |
| Code provenance | **absent** — no signed packages/repos evidence |
| Permission scope | `process_execution` (stdio-claimed) — permission to execute local processes |
| Credential exposure | `requires_credentials` for 47 (apiKey/OAuth); `no_credentials_required` for 59 (`No`) |
| Network access | `none_claimed` for stdio-claimed; `network_claimed` otherwise (no record claims HTTP transport) |
| Local filesystem access | **potentially_claimed** for stdio — would depend on host environment |
| Process execution | **potentially_claimed** for stdio |
| Supply-chain risks | **untrusted** — every install metadata carries `trust_level: untrusted-source-metadata` (install URLs are untrusted source listings) |
| Tool discovery | 0 tools known for every record |
| Transport verification | 0/106 verified — nothing is execution-verified |

## Statistics (verified from the committed bundle)

| Measure | Value |
|---|---|
| MCP total | 106 |
| Claimed transports | `stdio`: 37 · `unknown`: 95 (95 + 37 = 132 > 106 because one record may carry two claims) |
| Verified transports | **0** |
| Install URL present | 92/106 (14 records have NO install URL — documented gap; the 14 are listed in the findings register) |
| Auth bearer | 47 `required` (apiKey/OAuth) + 59 `explicitly_anonymous` |
| mcp_compatible (claim) | 106/106 (`true`) — **never verified** |
| tools_known | 0 for all 106 |

## Findings

| # | ID | Severity | Summary |
|---|---|---|---|
| 1 | M4-MCP-UNAUTH-1 | **high** | 106/106 records claim compatibility without any verification evidence |
| 2 | M4-MCP-UNAUTH-2 | **high** | No transport is verified; stdio claims are unverified — no Streamable HTTP MCP exists in this dataset |
| 3 | M4-MCP-STDIO-1 | **medium** | 37 records claim stdio execution (potential local process execution) — unverified |
| 4 | M4-MCP-INSTALL-1 | **medium** | 14 records carry no install URL (documented source gap — listed in register) |
| 5 | M4-MCP-PROV-1 | **high** | No publisher identity, no signed package evidence, no install trust — all unverified |

## Security posture (explicit)

- Do **not** install or run any MCP server from this dataset without explicit user approval, source verification, and a sandboxed environment.
- Install URLs are untrusted source metadata — never execute, never fetch without an explicit allowlist.
- In BQP, MCP records must be displayed as **catalog information, never as executable capabilities**, until the future verification phase supplies evidence.
