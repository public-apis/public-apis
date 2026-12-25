# Runtime Bundle — Data Normalization Report

**Mission:** ARENA-PUBLIC-API-RUNTIME-CATALOG-PREPARATION-001
**Date:** 2026-12-25 (UTC) · Branch `arena/d62caac2-public-apis` · Snapshot commit `c68ab5b63312ca94312ae235cf2a7ae6be484c1b`
**Source data (recalculated here from the inventories; never copied from historical reports):**
- `research/api-catalog/api-inventory.json` — API records (2,813)
- `research/mcp-catalog/mcp-inventory.json` — MCP records (106)

---

## 1. Actual record counts (recalculated)

| Measure | API | MCP |
|---|---|---|
| Total entries | **2,813** | **106** |
| Standard category entries | 2,802 | — |
| Featured/sponsor (APILayer) entries | 11 | — |
| Unique names | 2,786 | 106 |
| Duplicate-named entries | 27 | 0 |
| Duplicate-URL groups (exact URL match) | 8 | 0 |
| Duplicate IDs | 0 | 0 |
| Categories | 51 standard | — |
| Total categories in bundle (incl. APILayer featured) | **52** | — |
| Missing name | 0 | 0 |
| Missing description | 0 | 0 |
| Missing URL | 0 | 0 |
| Missing category | 0 | — |
| Records with install links | — | 92 (14 without) |

## 2. Normalization decisions and transformation rules

Every transformation below is applied deterministically by `research/scripts/generate_runtime_bundle.py`. Raw source values are preserved in `provenance`.

### 2.1 Stable identifiers
- `catalog_id` = the source inventory's stable extraction `id` (`api-NNNN-<slug>` / `mcp-NNNN-<slug>`), unchanged. Verified unique across records; `api-...` and `mcp-...` namespaces are distinct.

### 2.2 Category identifiers (API records)
- `slug` = lowercase source category name with `&`→`and`, non-alphanumeric runs→`-`, trimmed. (e.g. `Art & Design` → `art-and-design`)
- `category_id` = `cat-<slug>`
- The APILayer featured section is not a standard category; it is represented as an honest 52nd category (`cat-apilayer-apis`) with a descriptive description so that the 11 featured rows resolve. Categories keep source order; `sort_order` = 1..51 (standard), 52 (featured).

### 2.3 Authentication normalization
| Source (`auth`) | `auth_class` | `auth_mechanism` |
|---|---|---|
| `No` | `explicitly_anonymous` | `No` |
| `apiKey` / `OAuth` / `X-Mashape-Key` / `User-Agent` | `required` | (preserved) |
| null | `unknown` | null |

- **Null is never anonymous.** 11 API records (all APILayer featured, 3-column rows with no Auth column) map to `unknown` → `unknown_hold`.
- MCP: 47 required / 59 explicitly anonymous / 0 unknown.

### 2.4 https / cors normalization
- `supports_https`: Yes → true · No → false · null → null (never invented)
- `cors_note`: preserved verbatim (`Yes` / `No` / `Unknown` / null)
- Endpoint/https/cors counts are derived by re-aggregating the records.

### 2.5 Execution readiness (evidence-based, conservative)
- No endpoint definitions exist in the source for any record → **no record is executable**.
- Rule applied: `auth_class == unknown` → `unknown_hold`; otherwise → `catalog_only`.
- Result: API 2,802 `catalog_only` / 11 `unknown_hold` / 0 executable; MCP carries no readiness field.

### 2.6 Endpoint specification availability
- `none` — no documentation link (0 records)
- `link_only` — a source-listed documentation/navigation URL exists but no verified endpoint definition (all 2,813 records)
- `verified_definition` — verified endpoint definition exists (0 records; nothing is verified)

### 2.7 MCP transport mapping (source label → claimed classes)
Only the source's explicit label is claimed; nothing is verified.

| Source transport label | `claimed_transports` | Not classified as |
|---|---|---|
| `stdio` | `["stdio"]` | — |
| `stdio, HTTP` | `["stdio", "unknown"]` | Streamable HTTP (the HTTP half is never relabelled) |
| `HTTP` | `["unknown"]` | Streamable HTTP, REST, SSE, stdio |
| `SSE` (none in source) | `["sse_legacy"]` | — |
| `Streamable HTTP` (none in source) | `["streamable_http"]` | — |
| other/ambiguous | `["unknown"]` | — |

- `verified_transports` is **always []** — nothing is live-tested.
- Plain REST-over-HTTP is never classified as MCP Streamable HTTP.
- `mcp_compatible` = true is a source-listed fact (record appears under the MCP section), NOT a spec-verified compatibility claim.

### 2.8 Provenance and raw fields
- API records preserve `source_id`, `source_line`, `source_url`, `source_section`, `section_kind` and the raw values `auth_raw`, `https_raw`, `cors_raw`, `call_this_api_url`.
- MCP records preserve `source_id`, `source_line`, `source_url`, `transport_raw`, `transport_class_map` (human-readable mapping description).
- Untrusted installation text (`install_hint`) is preserved as `install_metadata.install_hint` with `trust_level: "untrusted-source-metadata"` — **never executed, never presented as a command**.

### 2.9 Confidence
- All records carry `confidence: "high"` — meaning *structural parse fidelity* (source-derived values are extracted verbatim and nothing is inferred). It does NOT mean live verification, safety, or reliability.
- `verification_status: "source-listed-unverified"` on every record; `verified_at: null` everywhere.

### 2.10 Deprecated / tags / provider
- `deprecated: null` — no deprecation evidence exists; null, never "false".
- `tags: []` — the source lists no tags.
- `provider_id`, `provider_name` — always null; the source has no provider concept.

### 2.11 Statistics block
- All counts in the bundle are re-aggregated from the generated records (validated by `validate_runtime_bundle.py` — see §3). The bundle never restates a historical report figure.

## 3. Validation & integrity (post-generation)

`research/scripts/validate_runtime_bundle.py` — 53 checks, all PASS:

- Schema validity (real Draft 2020-12; jsonschema 4.26.0; both the schema itself and 2,919 records)
- Identifier uniqueness across namespaces
- Category reference resolution (all 52 categories resolvable from 2,802+11 API records; no orphans)
- Count integrity (entry_count / statistics / totals vs actual arrays)
- Timestamp validity (generated_at, snapshot_date; verified_at null everywhere)
- URL format validation (docs_url, homepage_url, source_url, install_urls)
- Authentication consistency (auth_class ↔ auth_mechanism); null auth never anonymous; auth_template null everywhere
- Execution-readiness consistency (0 executable, 0 verified_definition, unknown_hold only for unknown auth)
- MCP transport consistency (verified [] / no streamable_http claims / no http_rest claims / 37+ 26 stdio claims / 95 unknown)
- Checksum correctness (independently recalculated)
- Secret-value scan (bundle + examples) — clean
- Examples reference real records and match their stated classifications

## 4. Known limitations

- **No live verification, ever.** No endpoint, rate limit, pricing, license, security or transport fact in this bundle is runtime-verified. It is structural documentation of a README snapshot.
- **Endpoint/API URLs are not fabricated.** `api_url`/`homepage_url`/`endpoint_definition`/`rate_limit`/`license`/`pricing_note`/`auth_template` are null by construction and remain null until verified source evidence exists.
- **Persian display names are not fabricated.** `display_name_fa` is null (the source provides English-only names and does not document translations).
- **No Persian names, descriptions, or metadata are invented.**
- **Not a runtime manifest.** Do not treat the bundle as an executable contract; it documents what the upstream source says.
