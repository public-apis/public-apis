# Authentication & Execution Analysis

**Scope:** offline, source-data-only analysis. No third-party endpoint is called; no MCP server is launched.

## 1. Auth taxonomy (API)

| Field value | Count | Class |
|---|---|---|
| `No` | 1,384 | explicitly_anonymous |
| `apiKey` | 1,257 | required (apiKey) |
| `OAuth` | 151 | required (OAuth) |
| `X-Mashape-Key` | 7 | required (X-Mashape-Key) |
| `User-Agent` | 3 | required (User-Agent) |
| **null** | **11** | **unknown** (APILayer featured; never anonymous) |
| **Total required + explicitly_anonymous + unknown** | **1,418 + 1,384 + 11 = 2,813** | ✓ |

**`auth_template`: null everywhere.** There is no credential placement documented anywhere in the catalog.

### 1.1 APILayer featured section (11 rows)

The APILayer section (`### APILayer APIs`) is a distinct 3-column layout (API | Description | Call this API — `Run In Postman` button cell). No auth/HTTPS/CORS columns exist in the source. The bundle therefore records:

- `auth_class = unknown`
- `auth_mechanism = null`
- `supports_https = null`
- `execution_readiness = unknown_hold`

These 11 records are never anonymous (null is never anonymous) and never guaranteed to be executable. Missing columns are **not** silently mapped to `No`.

### 1.2 Per-category auth (API)

The bundle does not currently carry per-category auth counts, but raw stats are available from `research/api-catalog/api-inventory.json` (`categories[].auth_values`). Highlights:

- Development (281) — mostly `apiKey` + `No`
- Government (152) — mostly `No`
- Finance (139) — mixed `apiKey`/`No`/`OAuth`
- Cryptocurrency (127) — mostly `No` (mostly blockchain-related read-only)
- Open Data (120) — mostly `No` + some `apiKey`
- Transportation (112) — mostly `No`
- Security (79) — mostly `No` + `apiKey`
- Machine Learning (76) — mostly `apiKey`/`OAuth`

(per-category auth distribution is in the inventory, not in the bundle — bundle carries only overall class counts)

## 2. MCP auth taxonomy

| Raw value | Count | Class |
|---|---|---|
| `No` | 59 | explicitly_anonymous |
| `apiKey` | 27 | required |
| `OAuth` | 20 | required |
| **null** | 0 | (none) |

**Mechanism breakdown:** `apiKey` 27, `OAuth` 20, `No` 59 — `auth_template` is null for all 106 (no OAuth profile / bearer scheme documented).

## 3. Execution readiness (source-data)

**No record is executable.** The bundle defines:

```
execution_readiness = catalog_only (2802) | unknown_hold (11) | executable (0)
```

This is the honest state of the source catalog. For an execution-ready record Arena.ai would need all of:

1. `endpoint_definition` — a callable URL pattern or spec (none present)
2. `rate_limit` — an advertised limit (none present)
3. `license` / `pricing_note` — an operational constraint (none present)
4. `verification_status != source-listed-unverified` — an actual check (none present)

**0 of 2,813 API records meet any of the above.** The right answer is `catalog_only` / `unknown_hold`, and that is what the bundle carries.

## 4. MCP Execution Feasibility

| Surface | Reality |
|---|---|
| Stdio (37 claimed) | No environment configuration present; no binary, no install_command, no version pin. Install hints are source-listed URLs only. |
| HTTP (69 claimed) | Raw `HTTP` is not labelled as Streamable HTTP; no endpoint URL beyond the homepage; no transport contract. |
| Dual (26 claimed) | Same; transport claims `[stdio, unknown]` — the HTTP part is never relabelled. |
| Install coverage | 92/106 have ≥ 1 install URL; 14 have zero (BlockVectra, CoworkingView, Data and APIs, European Financial Data, Filesystem, Git, iGaming Tools, IndiaInsurances, Kuro, OpenApps, QRlanza, RealMarket, Requstory, Twinbay). |
| Verified transports | None (verified_transports = [] everywhere). |
| Verified tools | None (tools_known = [] everywhere). |
| Verified install | None (install trust = untrusted-source-metadata everywhere). |

**Bottom line:** Arena.ai can render these as "source-listed MCP server — verify before use," never as "ready to use."

## 5. Recommended Arena.ai treatment

- Render required-auth records with an authentication gate.
- Render explicitly anonymous records without credential prompts.
- Render unknown-auth records with `unknown_auth` flag (never as anonymous).
- For MCP: render install links with the trust label "untrusted-source-metadata"; surface the 14 link-free entries as install-blocked.
- Do not auto-call any record. This catalog is reference, not a gateway.
- Execution requires a new, out-of-scope capability: verified endpoint definitions, rate-limit metadata, and an authenticated pipeline.
