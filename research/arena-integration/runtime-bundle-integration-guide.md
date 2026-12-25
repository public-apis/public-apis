# Runtime Bundle — Agent 1 Integration Guide

**For:** Agent 1 (`arena/68950e38-arena-ai`) — Arena Glass AI application implementation (NOT this mission)
**Catalog source:** `MrSalimzadeh/public-apis` · snapshot commit `c68ab5b63312ca94312ae235cf2a7ae6be484c1b`
**Schema:** `research/arena-integration/public-apis-runtime-bundle.schema.json` (v2.0.0 — Draft 2020-12)
**Runtime bundle:** `research/arena-integration/public-apis-runtime-bundle.json` (catalog_version 1.0.0, entry_count 2,919)
**Examples:** `research/arena-integration/runtime-bundle-examples.json`
**Integrity checksum:** `bundle_checksum_sha256` inside the bundle (verify with `python3 research/scripts/validate_runtime_bundle.py` or the `--check` command below)

---

## 1. What this bundle is

A **versioned, read-only, offline-browsing catalog** of the public-apis README snapshot. It is designed to be imported into Arena Glass AI as a static data asset for the future **Integrations** area. It is **not** a runtime manifest, a credential store, an execution contract, or a database export.

It carries:
- 2,813 REST API records (2,802 standard + 11 APILayer featured rows)
- 106 MCP server records (source-listed; rest of the MCP section is not live-verified)
- 52 categories (51 standard + the APILayer featured section)

Every record is a **source-listed, unverified** observation. Nothing in it is live-tested, safety-reviewed, or guaranteed to work.

## 2. How to consume it

### 2.1 Files to read / import

| Artifact | Path | Purpose |
|---|---|---|
| Bundle | `research/arena-integration/public-apis-runtime-bundle.json` | The versioned catalog |
| Schema | `research/arena-integration/public-apis-runtime-bundle.schema.json` | Authoritative contract (Draft 2020-12) |
| Examples | `research/arena-integration/runtime-bundle-examples.json` | Representative records by classification |
| Reconciliation | `research/arena-integration/runtime-bundle-schema-reconciliation.md` | v1.0 → v2.0.0 field mapping |
| Data normalization | `research/arena-integration/runtime-bundle-data-normalization-report.md` | Rules, counts, limitations |
| Validation | `research/arena-integration/runtime-bundle-validation-report.md` | Commands + results |
| Changelog | `research/arena-integration/runtime-bundle-changelog.md` | Version history |

### 2.2 Import sequence (recommended)

1. **Read the bundle** (local, static asset — no network).
2. **Validate against the schema** (JSON Schema Draft 2020-12; jsonschema 4.26.0 or later).
3. **Verify the checksum** — recompute over the canonical payload (§2.3) and compare to `bundle_checksum_sha256`.
4. **Verify entry_count and statistics** — `entry_count` must equal `apis.length + mcp_servers.length` (2,919) and `statistics.totals` must match.
5. **Pin the snapshot** — display the upstream source URL + snapshot date to users (e.g. "Source: public-apis/public-apis @ 2026-12-25 · 2,813 API + 106 MCP records · not live-verified").
6. **Never execute** any record in this bundle by default. See §3 (auth) and §4 (execution readiness).
7. **Display provenance** — every record has `provenance` with the source line and raw values; show an honest "source-listed, not live-verified" badge.

### 2.3 Checksum verification

The checksum is SHA-256 (hex) over the canonical payload:

```
payload = bundle minus {generated_at, bundle_checksum_sha256}
         (array order preserved = source order; object keys recursively sorted)
canonical = JSON.stringify-style serialization:
            json.dumps(payload, sort_keys=True, separators=(',', ':'), ensure_ascii=False)
checksum = sha256(UTF-8(canonical))
```

Independent verification:
```
python3 research/scripts/generate_runtime_bundle.py --check
# fresh regeneration must reproduce the committed checksum and payload
```

`generated_at` is excluded by design (it changes per build); everything else is deterministic for a fixed snapshot.

### 2.4 Safe display rules

| Field | Rule |
|---|---|
| `auth_class` | Display `required` / `explicitly_anonymous` / `unknown` — **never coerce `unknown` → anonymous** |
| `auth_mechanism` | Preserved raw value ("No"/`apiKey`/`OAuth`/`X-Mashape-Key`/`User-Agent`/null) |
| `execution_readiness` | Do NOT render as "executable" — no record in this snapshot is executable |
| `endpoint_spec_availability` | `link_only` means a documentation URL exists, NOT that a verified endpoint exists |
| `supports_https` | `true` = source claims HTTPS; it is NOT a live guarantee |
| `cors_note` | Source claim verbatim |
| MCP `claimed_transports` | Source-claimed label only — never treat `http`/`HTTP` as Streamable HTTP |
| MCP `install_metadata` | Untrusted installation hints — never present as executable commands |
| `mcp_compatible: true` | **Source-listed** in the MCP section — NOT spec-verified compatibility |
| `tools_known` | Always `[]` in this snapshot — never invent tools |
| MCP `homepage_url` | Source-listed URL — not a verified homepage |

## 3. Authentication semantics

| Class | Meaning | Rule |
|---|---|---|
| `required` | Source indicates authentication is required (apiKey / OAuth / X-Mashape-Key / User-Agent) | Keep flow details out of the UI until a verified, credential-documented provider exists |
| `explicitly_anonymous` | `auth == "No"` — source says no auth required | Browseable only; no verified endpoint exists yet |
| `unknown` | `auth == null` (APILayer 4-column featured rows) | **Never** display as anonymous; hold |

`auth_template` is always `null` in this snapshot — credential placement (header names, query params, OAuth scopes, token exchange) is not documented and must not be invented.

## 4. Execution readiness semantics

| Value | Meaning |
|---|---|
| `catalog_only` | Listed/browsable; cannot execute |
| `anonymous_executable` | Explicitly anonymous + verified endpoint (0 records in this snapshot) |
| `api_key_executable` | Key-auth + documented credential placement + verified endpoint (0 records) |
| `oauth_executable` | OAuth + documented flow + verified endpoint (0 records) |
| `unknown_hold` | Unresolved auth/endpoint (11 records) |

No record in this snapshot is executable. Do not flip a record to executable without (a) verified endpoint definition, (b) authenticated credential documentation, and (c) explicit operator approval.

## 5. MCP vs REST — do not merge

- MCP records (`mcp_catalog`-equivalent `mcp_servers`) are **not** ordinary REST APIs. Keep them separate in UI and in DB.
- `claimed_transports` does NOT equal verified transports. `verified_transports` is always `[]` in this snapshot.
- `HTTP`/`http_rest`-style labels are never Streamable HTTP. The MCP spec's standardized bindings (stdio + Streamable HTTP) are NOT verified for any record here.
- MCP install hints are untrusted descriptive text, never install commands.
- Do not spawn processes, install servers, or otherwise execute MCP anything in Phase A.

## 6. Data update procedure

1. Refresh the source inventories (`research/scripts/extract_catalog.py`) — only on the research repo, never in the Arena repo.
2. Regenerate the bundle: `python3 research/scripts/generate_runtime_bundle.py`
3. Re-verify: `python3 research/scripts/validate_runtime_bundle.py` (all checks must pass)
4. Review the changelog + data normalization report; bump `catalog_version` and `bundle_version` if the contract changed.
5. Re-run the research regression suite (unit tests, schema tests, audit) before pushing.
6. Update the snapshot date and display text in the app.

## 7. Known limitations (read before shipping)

- **No live API verification, ever** — all statistics are structural.
- **No per-API pricing/quotas/licensing** — absent, not zero.
- **No verified endpoints** — every record is `link_only` or `catalog_only`/`unknown_hold`.
- **No verified MCP transports** — stdio claims only (source-stated); HTTP-label records are `unknown`, never relabelled.
- **No Persian display names** — `display_name_fa` is null for every record; untranslated by design.
- **Duplicate names/URLs** (27/8) are preserved, not merged.
- **`confidence: "high"`** is structural-parse fidelity, not runtime safety.
- **The bundle has no credentials** — it describes authentication requirements, not user credentials. Credentials must live in a future Windows Credential Manager / DPAPI integration (Agent 1's Phase C), not in the bundle, SQLite, localStorage, logs, or diagnostics.
- **CSP**: the bundle must never trigger network access at import time. It is data for offline browsing.

## 8. Localization note for Agent 1

The source is English-only. Do not auto-translate names/descriptions into Persian. Display English source strings with an explicit `unverified`/`source-listed` badge; do not localize content as if it were verified.
