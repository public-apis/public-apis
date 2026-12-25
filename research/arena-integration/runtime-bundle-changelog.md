# Runtime Bundle Changelog

All changes to `public-apis-runtime-bundle.schema.json`, `public-apis-runtime-bundle.json`, and related artifacts.

The bundle runtime contracts constrain the research repository to **data**: schemas, bundles, documentation, validation. Arena Glass AI source is never touched.

## 2.0.0 — 2026-12-25

**Schema reconciliation** (v1.0 → v2.0.0)
- Authoritative contract: `research/arena-integration/public-apis-runtime-bundle.schema.json`, `bundle_version: "2.0.0"`.
- Supersedes the v1.0 "proposed bundle envelope" (preserved in `runtime-bundle-schema-reconciliation.md` with a full field mapping).
- One authoritative schema. No competing schema was maintained.
- Envelope: `bundle_version` · `catalog_version` (dataset release 1.0.0) · `generated_at` · `bundle_checksum_sha256` · `entry_count` · `source` · `categories` · `apis` · `mcp_servers` · `statistics`.
- Source artifact hashes are now pinned in `source.artifacts` (sha256 of both inventories); `source.source_schema_version` added.

**Data**
- First versioned runtime bundle generated from the actual source inventories: 2,813 API records (2,802 standard + 11 APILayer featured) + 106 MCP records = **2,919 records**, **52 categories** (51 standard + 1 featured APILayer section).
- Deterministic: identical checksum across regenerations from the same snapshot. `generated_at` is excluded from the checksum by design.
- Authentication classification split — three explicit groups, never conflating null with anonymous:
  - API: required 1,418 / explicitly_anonymous 1,384 / unknown 11
  - MCP: required 47 / explicitly_anonymous 59 / unknown 0
- Execution readiness: evidence-based. No verified endpoint definitions exist → 2,802 `catalog_only` + 11 `unknown_hold` (the unknown records), 0 executable.
- Endpoint specification: all records `link_only` (0 `none`, 0 `verified_definition`).
- MCP claimed transports: stdio 37 (11 stdio + 26 stdio-HTTP), unknown 95 (HTTP labels) — verified transports always `[]`; Streamable HTTP never claimed.

**Examples**
- `runtime-bundle-examples.json`: 13 present + 3 documented-absent examples (anonymous API, apiKey API, OAuth API, X-Mashape-Key API, User-Agent API, unknown-auth API, catalog_only API, stdio MCP, stdio+HTTP MCP, HTTP-label MCP, apiKey MCP, OAuth MCP, anonymous MCP).

**Tooling**
- `research/scripts/generate_runtime_bundle.py` — deterministic generator + `--check` reproducibility verification
- `research/scripts/generate_runtime_examples.py` — examples generator
- `research/scripts/validate_runtime_bundle.py` — 53-check validation suite (exit 0/1/2/3)

**Compatibility**
- Research inventories and research reports are **untouched**.
- 1.0 record fields are preserved via `provenance`/`auth_mechanism`/`cors_note`/`supports_https` (see field mapping in the reconciliation report).
- No Arena Glass AI source is modified by this mission; integration guidance lives in `runtime-bundle-integration-guide.md`.

## Unreleased (future, not started)
- If a verified endpoint definition source ever exists, add it with provenance and flip `endpoint_spec_availability` — do not fabricate.
- If a deprecation/licensing source exists, populate `deprecated`/`license` honestly.
- Per-provider credential-placement structure (`auth_template`) — only from real evidence, never invented.
