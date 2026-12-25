# Provenance and Evidence Model — Mission 4

## The core rule

Every data claim about an API or an MCP server must carry an explicit evidence state. States are never collapsed into a single `verified` flag.

## The evidence states

| State | Meaning | Current evidence |
|---|---|---|
| `source_listed` | The upstream README / source repository documents this record | **2,813 API + 106 MCP — ALL records** (provenance object present; `verification_status = source-listed-unverified`) |
| `documented` | A usable documentation link is present (and well-formed) | **2,802 API** (those carrying docs_url + auth evidence) + **92 MCP** (install URLs present). Note: API employs a documented-auth proxy — see the caveat below |
| `structurally_validated` | Record parses against the bundle schema and passes validator gates | **2,813 API + 106 MCP** (verified by `validate_runtime_bundle.py` 53/53 + schema 7/7) |
| `externally_verified` | An external observation confirms the record (reachability, status) | **0 records** |
| `execution_verified` | The service was actually executed and responses validated | **0 records** — no record carries `verified_at` (all null) |
| `unknown` | Evidence genuinely unavailable | **11 API** (unknown_hold) + **106 MCP** (transport trust untrusted-claimed) |
| `deprecated` | The record is documented as deprecated | **0 records** — all `deprecated: null` |
| `unavailable` | The record is unavailable (removed, decommissioned) | **0 records** |

**Caveat on `documented` for API**: in this dataset the state means "the README lists a docs link and the record is NOT structurally blocked." It does NOT mean the docs were re-opened, re-read, or confirmed live. The 92-of-106 MCP `documented` state means install URLs are present — again, unverified.

## What is NOT documented and MUST NOT be implied

- **Endpoint definitions.** `endpoint_definition = null` for all 2,813 API records. Schema-validated presence is meaningless — it is the absence of evidence.
- **Provider identity.** `provider_id = null` / `provider_name = null` for all records.
- **Credentials.** No credential material of any kind; `auth_template` is null everywhere.
- **Rate limits / pricing.** `rate_limit = null`, `pricing_note = null` for all 2,813 API records.
- **Verification timestamps.** `verified_at = null` everywhere; `verification_status = source-listed-unverified` (schema-constrained).
- **Lifecycle / deprecation.** `deprecated = null` for all records.

## Provenance requirements (per record)

- `source_id` — unique, pattern-valid (`api-...` / `mcp-...`) — required at schema level.
- `source_line` — integer ≥ 1 — the README line.
- `source_url` — the upstream repository URL (identical for every record: `https://github.com/public-apis/public-apis`). **This is an identically-sourced snapshot, not per-record provenance.**
- `source_section` — the README section/category the record was drawn from.
- `section_kind` — `standard` or `apilayer`.
- For MCP: `transport_raw` + `transport_class_map` — the raw claimed transport and how it was normalized. `transport_class_map` documents the fact that HTTP never gets relabelled as Streamable HTTP.

## Recommended future provenance upgrades (NOT implemented in Mission 4)

- A per-record, per-section source pin (commit + line) — already present as `source_line`.
- For external verification: per-record verification evidence (check date, HTTP status class, canonical URL observed, tool version) stored as structured evidence — NOT inside the bundle (to keep the bundle immutable/deterministic), but in a separate, traceable evidence register.
