# Runtime Bundle Schema — Reconciliation & Migration Report

**Mission:** ARENA-PUBLIC-API-RUNTIME-CATALOG-PREPARATION-001
**Date:** 2026-12-25
**Status:** RECONCILED — one authoritative schema (v2.0.0)
**Supersedes:** `public-apis-runtime-bundle.schema.json` v1.0 ("proposed versioned bundle envelope")

---

## 1. The two contracts in comparison

### 1.1 Existing schema (v1.0) — at `research/arena-integration/public-apis-runtime-bundle.schema.json`

Envelope: `schema_version` (const "1.0") · `generated_at` · `source` (repository/ref/commit/source_url/snapshot_date) · `api_catalog` (count + entries[]) · `mcp_catalog` (count + entries[]) · `statistics` (six flat auth counts)

Records: `apiEntry` (id · name · url · description · section · category · auth[No/apiKey/OAuth/X-Mashape-Key/User-Agent/null] · https[Yes/No/null] · cors[Yes/No/Unknown/null] · line · verification=const source-listed-unverified · section_kind[standard/apilayer] · auth_raw/https_raw/cors_raw) and `mcpEntry` (id · name · url · description · auth · transport · install_urls · line · verification)

### 1.2 Proposed envelope (Agent 3 handoff)

Envelope: `bundle_version` · `catalog_version` · `generated_at` · `bundle_checksum_sha256` · `entry_count` · `source` · `categories` · `apis` · `mcp_servers` · Statistics

Richer records: categories (category_id/slug/display_name_en/display_name_fa/description/parent_category_id/sort_order), API records (catalog_id/provider_id/provider_name/name/description/category_id/docs_url/api_url/homepage_url/auth_class/auth_template/execution_readiness/endpoint_spec_availability/endpoint_definition/rate_limit/license/pricing_note/source_url/provenance/verification_status/verified_at/confidence/deprecated/tags/cors_note/supports_https), MCP records (…/claimed_transports/verified_transports/install_metadata/tools_known)

### 1.3 Decision: evolve the existing schema in place (v1.0 → v2.0.0)

**Chosen approach:** evolve the existing schema at the same path into an authoritative v2.0.0 contract.

Reasons:
- Exactly one authoritative schema — no competing schemas, no ambiguity.
- The 1.0 schema was itself labeled "proposed" (agent-prepared, never adopted); no committed runtime bundle existed against it (no bundle file was ever generated after its introduction).
- Preserving provenance means preserving the old record shape as the record-level foundation, NOT replacing it. v2.0 extends the record shape with namespaced provenance, normalized IDs, explicit auth classes, execution-readiness, and MCP transport maps — while keeping every useful 1.0 field.
- 1.0 did not carry execution-readiness, endpoint-definition, confidence, or transport-classification semantics at all; those are required by the integration-preparation contract.

### 1.4 Compatibility statement

- **1.0 is superseded, not deleted.** It is documented here; it is not maintained as an "authoritative" alternative.
- **Research inventories (`research/api-catalog/schema.json` and `research/mcp-catalog/*`) are unchanged** and remain valid sources of truth; this mission adds a *derivative* runtime bundle, it does not migrate or rewrite the research data.
- **Research reports remain usable** — no inventory or report was modified by this mission other than this new directory.

---

## 2. Field mapping (1.0 → 2.0)

### 2.1 Envelope

| 1.0 field | 2.0.0 field | Action |
|---|---|---|
| `schema_version` (const "1.0") | `bundle_version` (const "2.0.0") | renamed; version bumped (format contract changed) |
| `generated_at` | `generated_at` | **preserved**; excluded from the integrity checksum (non-deterministic per generation) |
| `source` (repo/ref/commit/source_url/snapshot_date) | `source` (+ `source_schema_version`, `artifacts.api_inventory_sha256`, `artifacts.mcp_inventory_sha256`) | **extended** with commit-pinned source inventory hashes and the source-inventory schema version |
| `api_catalog` | `apis` + statistics | split: flat catalog → category list + `apis` array + statistics block |
| `mcp_catalog` | `mcp_servers` | split (flat → explicit MCP namespace; categories null for MCP) |
| `statistics` (flat auth counts) | `statistics` (structured: api / mcp / totals) | **extended**; no flat auth-count fields survive |
| — (none) | `catalog_version` (dataset release "1.0.0") | new |
| — (none) | `bundle_checksum_sha256` | new (deterministic, documented) |
| — (none) | `entry_count` | new |
| — (none) | `categories` (52 categories incl. APILayer featured section) | new (derived from the inventory's 51 categories + the APILayer featured section) |

### 2.2 API record

| 1.0 field | 2.0.0 field | Action |
|---|---|---|
| `id` (`api-...`) | `catalog_id` | renamed (stable, identical value, same pattern) |
| `name` | `name` | preserved verbatim |
| `url` | `docs_url` | renamed + re-scoped: the upstream listed URL is preserved as documentation/navigation link (**not** a verified endpoint) |
| `description` | `description` | preserved verbatim |
| `section` | `provenance.source_section` | preserved, namespaced under provenance |
| `category` | `category_id` | resolved: slugify(name) → `cat-<slug>` (52 categories incl. `cat-apilayer-apis`) |
| `auth` (enum + null) | `auth_class` + `auth_mechanism` | split: `auth_class` (required / explicitly_anonymous / unknown) + `auth_mechanism` (the preserved raw value "No" / "apiKey" / "OAuth" / "X-Mashape-Key" / "User-Agent" / null) |
| `https` (Yes/No/null) | `supports_https` (boolean/null) + `cors_note`? — see below | normalized: Yes→true, No→false, null→null; original source value kept in `provenance.raw.https_raw` |
| `cors` (Yes/No/Unknown/null) | `cors_note` (Yes/No/Unknown/null) | preserved verbatim in `cors_note` |
| `line` | `provenance.source_line` | preserved under provenance |
| `verification` (const source-listed-unverified) | `verification_status` (const) | preserved (renamed) |
| `section_kind` (standard/apilayer) | `provenance.section_kind` | preserved under provenance |
| `auth_raw` / `https_raw` / `cors_raw` | `provenance.raw.{auth_raw,https_raw,cors_raw}` | preserved verbatim under provenance |
| — (none) | `provider_id`, `provider_name` | new — **always null** (source provides no provider concept) |
| — (none) | `api_url`, `homepage_url`, `endpoint_definition`, `rate_limit`, `license`, `pricing_note` | new — **always null** (nothing evidenced; never fabricate) |
| — (none) | `auth_template` | new — **always null** (credential placement is not documented) |
| — (none) | `execution_readiness` | new — `catalog_only` / `unknown_hold` (this snapshot contains no verified endpoints) |
| — (none) | `endpoint_spec_availability` | new — `none` / `link_only` / `verified_definition` (this snapshot: all `link_only`) |
| — (none) | `source_url` | new — upstream repo URL, preserved per record |
| — (none) | `provenance.source_url` + `source_line` | new — explicit per-record traceability |
| — (none) | `verified_at`, `confidence`, `deprecated`, `tags` | new — `verified_at` always null (nothing verified); `confidence` "high" (structural parse); `deprecated` null (no evidence); `tags` [] (no tags in source) |

### 2.3 MCP record

| 1.0 field | 2.0.0 field | Action |
|---|---|---|
| `id` (`mcp-...`) | `catalog_id` | renamed (stable, identical value) |
| `name` | `name` | preserved |
| `url` | `homepage_url` | renamed and preserved verbatim — this is the source's listed URL for the MCP server; it is documented as a source claim, NOT a verified homepage |
| `description` | `description` | preserved |
| `auth` | `auth_class` + `auth_mechanism` | split (see 2.2) |
| `transport` (source label: "stdio" / "stdio, HTTP" / "HTTP") | `claimed_transports` + `verified_transports` + `provenance.transport_raw`/`transport_class_map` | split: claimed (conservative mapping) / verified (always []) / raw label preserved |
| `install_urls` | `install_metadata.install_urls` | renamed (untrusted; preserved verbatim) |
| `line` | `provenance.source_line` | preserved |
| `verification` | `verification_status` | renamed (const) |
| — (none) | `category_id` | new — null (MCP servers have no API categories) |
| — (none) | `mcp_compatible` | new — `true` as a source claim (listed in the MCP section; NOT spec-verified) |
| — (none) | `install_metadata.install_hint` | new — preserved raw installation hint (untrusted, descriptive) |
| — (none) | `auth_template`, `tools_known` | new — both null/[] (nothing documented) |
| — (none) | `confidence`, `deprecated`, `tags` | new — same semantics as API records |

### 2.4 Information that cannot be migrated without loss

- **API `url` semantics:** v1.0 recorded a single `url` without classifying what it is. v2.0 maps it to `docs_url` (documented as a source-listed documentation/navigation link — NOT a verified endpoint) and leaves `api_url`/`homepage_url` null. This is a deliberate loss-by-design of per-record URL semantics, never a fabrication.
- **MCP `url` semantics:** v1.0 recorded a single `url`. v2.0 maps it to `homepage_url` (documented as the source-listed URL — NOT verified as a homepage). No data is lost.

None of the above discards raw source values: the research inventory (`research/mcp-catalog/mcp-inventory.json`, `research/api-catalog/api-inventory.json`) remains intact and valid.

---

## 4. Why this is safe

- All research reports and the research inventory stay untouched and valid.
- The runtime bundle is a derivative artifact; it can be regenerated from the source with a single command.
- The schema is versioned (2.0.0) and its checksum is integrity-checked.
