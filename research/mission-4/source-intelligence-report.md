# Source Intelligence Report — Mission 4

Status: **complete** (offline analysis; external reachability explicitly NOT performed).

## Methodology and boundaries

The committed runtime bundle and its source inventories are analyzed deterministically from the repository — no network access, no scraping. External reachability is **not** available to this tooling (and was not performed). All reachability claims below are therefore `source_listed`-only, never `externally_verified`.

**Evidence boundary**: "Source-listed" means the README/source repository documents the record. Nothing in this report upgrades a source-listed fact into a verified one.

## Composition

| Component | Value | Source |
|---|---|---|
| Total records | 2,919 | bundle `.statistics.totals.records` |
| API records | 2,813 (2,802 standard + 11 APILayer featured) | bundle `.statistics.api` |
| MCP records | 106 | bundle `.statistics.mcp` |
| Categories | 52 | bundle `.statistics.totals.categories` |
| Unique API names | 2,786 | bundle inventory |

## API provenance quality (all records)

Every API record carries a complete provenance object: `source_id`, `source_line`, `source_url` (all = the upstream README source repo), `source_section`, `section_kind`, and a `raw` block (`auth_raw`, `https_raw`, `cors_raw`, `call_this_api_url`).

- Verified: 2,813/2,813 records have a complete provenance block (`provenance.section_kind` ∈ {standard, apilayer}, integer `source_line ≥ 1`).
- All records have `source_url = https://github.com/public-apis/public-apis` — the upstream repository's public-apis source. This is a **source identifier**, not an endpoint or a provider identity.
- No record has `provider_id` — provider identity is entirely unverified (0/2,813).

## Source-quality findings

### Duplicate source records
15 canonical docs_url groups (19 extra records) and 27 duplicate-name groups. The strongest cluster is the 5-way landing-page duplicate at `https://apilayer.com/developers/suite` (APILayer featured section) — these are **intentional** duplicates by design (APILayer featured links), recorded honestly rather than deleted. Real duplicates across categories (e.g., IPstack x3, NASA x2) are documented in `findings-register.json` (M4-API-DUP-URL-*/M4-API-DUP-NAME-*).

### Missing provenance
None at the record level. **Missing provider identity**: 2,813/2,813 (no `provider_id`, no `provider_name`). **Docs_url**: 0 missing (2,813/2,813 present, well-formed).

### Conflicting metadata
No contradictory values detected at record level. Legitimate documentation differences between the standard section and the APILayer section (different section kinds, read of the same source repository) are documented, not treated as errors.

### Stale or abandoned projects
**Not assessable offline** — no deprecated flags, no lifecycle evidence anywhere in the data. All 2,813 records carry `deprecated: null`, and MCP `verified_transports` and `verified_at` are empty/null everywhere. These are unknowns, not facts.

### Documentation versus endpoint definitions
Every record is `docs_url`-only: `endpoint_spec_availability = link_only` for all 2,813 API records; `endpoint_definition = null` for all. **The catalog contains no endpoint definitions.** This is the single largest structural gap in the source dataset.

## What a source-quality classifier needs

A real source-quality gate must answer, per record:
1. Is the source reachable and current (external)? — **blocked offline**
2. Is the canonical URL stable (landing-page deduplication)? — **computable offline** ✓
3. Does the record carry complete provenance? — **computable offline** ✓
4. Is the record a genuinely duplicate/landing-page sprawl? — **computable offline** ✓

External reachability remains a deliberate unknown, requiring a separate, rate-limited, allowlisted verification tool (see Workstream A deliverable in `api-verification-framework.md` and `bqp-integration-blueprint.md`).
