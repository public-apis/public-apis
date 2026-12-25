# BQP Integration Blueprint — Mission 4

Status: **design + integration preparation** (no BQP application changes; no code executed). This is an integration reference for the Battleground Quantum Prime (BQP) application. The BQP application repository is **never** modified by this mission.

## Integration principles

1. **Local-first security model** — BQP must never require remote API execution merely to import or browse the catalog. Browsing ≠ execution.
2. **Read-only import** — the bundle is a read-only, immutable data artifact.
3. **Versioned, stable IDs** — catalog_id, category_id, source_id — never rewritten.
4. **Offline operation** — the integration must work offline against the committed bundle.
5. **Credential isolation** — no credentials in the BQP application; no credential visibility in the bundle.
6. **Explicit non-goals** — the BQP application does not execute any catalog API in this mission.

## Integration architecture (15 concerns)

| # | Concern | Design |
|---|---|---|
| 1 | Catalog acquisition | Fetch `research/arena-integration/public-apis-runtime-bundle.json` (or its committed snapshot) at build/deploy time; vendor it locally. Never fetch remotely at runtime. |
| 2 | Bundle integrity verification | Recompute `bundle_checksum_sha256` from the canonical payload; verify against the committed value. Fail closed on mismatch. |
| 3 | Schema validation | Validate against `public-apis-runtime-bundle.schema.json` (Draft 2020-12); fail fast on any violation. |
| 4 | Provenance verification | Confirm `source.commit`, `source.ref`, artifact SHA-256s (`api_inventory_sha256`, `mcp_inventory_sha256`). Pin the catalog snapshot to the exact commit. |
| 5 | Local import | Extract categories + records offline. Preserve category ordering (`sort_order`) and source order (`catalog_id`). |
| 6 | Incremental catalog updates | Fetch new bundle on an explicit release-pin (never per-request). Compare against previous snapshot's `catalog_version`. Report deltas (added/removed/changed). |
| 7 | Rollback | Keep the previous known-good bundle + SHA-256; on import failure, serve the previous bundle. No half-imports. |
| 8 | Version compatibility | Read `bundle_version`; refuse to load unknown major versions. Accept `2.0.x` per the compatibility contract. |
| 9 | Offline operation | The entire integration runs offline against vendored files. No runtime network dependency. |
| 10 | Error recovery | Bounded import attempts; preserve the last known-good bundle; surface import failures loudly, never silently fall back to stale or invented data. |
| 11 | Data migration | Migrations between snapshots must be explicit, reviewable, and reversible — not implicit in the import path. |
| 12 | User-facing trust indicators | Display evidence state (`source-listed-unverified`) prominently. NEVER render a verification badge for unverified records. Display readiness level with the explicit "not verified" caveat. |
| 13 | Credential isolation | BQP never stores, receives, or proxies credentials for catalog APIs. Credentials remain with the user's BQP account or never enter the application. |
| 14 | Future API execution boundaries | Execution is a separate, explicit mission. Bounded allowlist, safe read-only operations, strict timeouts, limited requests, no real credentials, no destructive actions. |
| 15 | Future MCP integration boundaries | MCP records are catalog information. MCP server execution requires explicit user approval + sandboxing + a risk review. Never launch untrusted MCP servers. |

## Acceptance test specification

| # | Test | Expected |
|---|---|---|
| 1 | Vendor bundle; verify checksum | passes; identical to `a5057437…` |
| 2 | Schema validate vendored bundle | 7/7 |
| 3 | Provenance: `source.commit` pin matches expected commit | pass |
| 4 | Extract 2,813 API records + 106 MCP records | counts match |
| 5 | Offline behavior: no outbound requests during import | pass |
| 6 | Corrupt the bundle byte-wise; import must fail closed | error; previous bundle served |
| 7 | Tamper with a record (e.g., flip a readiness enum); checksum fails | import fails |
| 8 | Unknown major version refused | import fails |
| 9 | Trust indicator: record with `source-listed-unverified` renders an explicit "unverified" badge | pass |
| 10 | Readiness level display does not claim execution readiness | pass |
| 11 | Offline rollback after failure | last known-good bundle restored |
| 12 | Incremental update: delta vs. previous snapshot is computed and reported | pass |

## BQP integration readiness — current state

**Readiness: catalog-ready for browsing/import; NOT execution-ready.**

- All 2,813 API records are documentation-only.
- All 106 MCP records are claims-only; no MCP execution is permitted.
- These constraints must be surfaced to users and operators, never hidden behind a single "verified" badge.
