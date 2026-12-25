# BATTLEGROUND QUANTUM PRIME Integration Matrix

Mission BQP-PUBLIC-API-INTEGRATION-READINESS-AND-REPOSITORY-HARDENING-001 — workstream G.

## Mission constraint

BQP (Tauri 2 / Rust / React / TS / SQLite / local-first) is **historical
context only**. This mission **does not modify any app code, database,
migration, frontend, Rust, or build configuration**. It produces only the
integration contract and readiness model that BQP would consume.

## Integration model (offline, versioned, stable)

```
  MrSalimzadeh/public-apis  (the catalog)
            │
            │  checksum-verified versioned bundle (v2.0.0)
            ▼
  BATTLEGROUND QUANTUM PRIME  (Tauri 2 / Rust / React / TS / SQLite)
            │
            │  offline import at build/start time
            ▼
  SQLite tables / in-app search / offline lookup  (no live call)
```

BQP does **not** call the catalog. It consumes the bundle as documentation.

## Responsibility boundary

| Component | Role | Verified? |
|---|---|---|
| `MrSalimzadeh/public-apis` | Catalog source of truth | Yes — 53-check validator + schema + 74 unit tests |
| `research/arena-integration/public-apis-runtime-bundle.json` | Versioned integration contract (v2.0.0) | Yes — 53-check validator; 7/7 schema tests; 3/3 determinism runs |
| `research/arena-integration/public-apis-runtime-bundle.schema.json` | Authoritative Draft 2020-12 schema | Yes — `validate_runtime_bundle.py` check 1 |
| `research/arena-integration/runtime-bundle-examples.json` | 16 examples (13 real + 3 documented-absent) | Yes — `validate_runtime_bundle.py` |
| BATTLEGROUND QUANTUM PRIME | Local-first consumer of the bundle | **Not in scope** — no app changes in this mission |

## Integration contract (the surface BQP would consume)

| Surface | Availability | Constraints |
|---|---|---|
| Bundle JSON import | **Ready** (deterministic, checksummed) | Offline; read-only; never executed |
| Bundle checksum verification | **Ready** | SHA-256 of canonical payload — exposed as `bundle_checksum_sha256` |
| Record IDs (`catalog_id`, `provider_id` null, `category_id`) | **Stable** | Never renamed, never regenerated |
| `source_url` / README line provenance | **Ready** | Every record carries `provenance.source_id` and `provenance.source_line` |
| Auth class (`explicitly_anonymous` / `apiKey` / `OAuth` / `X-Mashape-Key` / `User-Agent` / `unknown`) | **Documented** | Never presented as a verified credential |
| HTTPS/CORS notes | **Documented** | Source-listed; never presented as verified fact |
| MCP transports | **Claimed** | Never presented as verified or executable |
| MCP install metadata | **Documented** | Never presented as a verified install path |
| `execution_readiness` (`catalog_only` / `unknown_hold` / `executable`) | **Ready** | `executable = 0` everywhere |
| Execution capability | **NOT available** | Never presented as an API surface |

## What BQP may NOT do

- Call any URL from this catalog.
- Run any MCP server from this catalog.
- Treat `auth: apiKey` as a credential to be used.
- Treat the catalog as a provider of real, verified API calls.
- Trust a "verified" badge without re-verification — `verified_at` is null
  everywhere.

## What BQP MAY do

- Offline-import the bundle at build or start time, and verify
  `bundle_checksum_sha256`.
- Index by `category_id`, `name`, `tags`, `name_key`.
- Search by `description` / `tags` / `category_id`.
- Surface `auth_class` / `auth_mechanism` / `cors_note` / `supports_https`
  as documentation, clearly labeled **unverified / source-listed**.
- Read the MCP catalog as documentation, clearly labeled **unverified**.
- Surface the `verification_status.json` pipeline as a trust
  *diagnostic* (not a license to call).

## BQP import mechanics (informational — contract, not app code)

A BQP integration would:

1. Fetch the bundle, verify `bundle_checksum_sha256` against the canonical
   payload (canonicalization is the same algorithm the validator uses).
2. Walk `apis[]` and `mcp_servers[]` in order, index by `catalog_id`.
3. Persist the bundle (and a copy of `schema.json`) alongside the app's
   local data.
4. Surface per-record documentation — with `unverified` labeling everywhere.
5. Never make a live call; everything is local-first.

No steps in this document describe app code, schema migrations, UI, or
build config. Those are BQP's own work; this mission only documents the
contract.

## Explicit non-goals (unchanged by this mission)

- BQP app code changes: **none**
- BQP database changes: **none**
- BQP frontend/Rust/build changes: **none**
- BQP live API execution: **none**
- BQP MCP execution: **none**
- BQP bundling/release changes: **none**
