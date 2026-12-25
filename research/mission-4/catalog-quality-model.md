# Catalog Quality Model — Mission 4

## Model summary

A versioned, transparent **catalog quality score** (0–100) computed per API record. It is an **agent observation, not objective truth** — every score carries its methodology version and decomposes by explicit, weighted dimensions.

Methodology: `catalog-quality-methodology-v1.0.0` (2026-12-25).
Evidence: derived from the committed bundle by `research/scripts/mission4_intelligence_analyzer.py`.

## Dimensions and weights (sum to 100)

| Dimension | Weight | Calculation | Missing-data behavior |
|---|---|---|---|
| Provenance completeness | 25 | 25 if `provenance` block complete (source_id, source_line ≥1, source_url, source_section, section_kind) else 0 | 0 for dimension |
| Documentation availability | 20 | 20 if `docs_url` present + well-formed; else 0 | 0 for dimension |
| Auth normalization | 15 | 15 if `auth_mechanism` ∈ documented set; else 0 | 0 for dimension |
| HTTPS evidence | 10 | 10 if `supports_https=true`; 3 if false; else 0 | 0 (partial for false) |
| CORS evidence | 10 | 10 if `cors_note` = Yes/No; 5 if Unknown; else 0 | 0 (5 for Unknown) |
| Duplicate docs_url | 10 | 10 − 2×(extra records sharing canonical docs_url); floor 0 | 0 if missing |
| Duplicate name | 5 | 5 − (extra records with same name); floor 0 | 0 if missing |
| Description quality | 5 | 5 if description ≥ 20 chars; 2 if present but short; 0 if missing | 0 if missing |

## Scoring result (reproducible)

| Measure | Value |
|---|---|
| Records scored | 2,813 |
| Mean score | 97.51 |
| Min / max | 60 / 100 |
| Distribution (buckets of 10) | 60: 11 · 80: 81 · 90: 1,070 · 100: 1,651 |
| Below 70 | 11 (all APILayer unknown_hold records) |
| Below 60 | 0 |

**Dominant low scores** (11 records): all APILayer featured records with `auth_mechanism = null`, `supports_https = null`, `cors_note = null` — missing-data penalties (15 + 10 + 10 loss) — structural, not defects.

## MCP records

MCP records are NOT scored by this model — they carry a different risk model (`mcp-security-and-trust-assessment.md`). A scalar quality score for MCP would be misleading because MCP trust is dimensional (transport, publisher, supply-chain, permissions).

## Reproducibility

```bash
cd /path/to/public-apis
python3 research/scripts/mission4_intelligence_analyzer.py --summary > intelligence-analysis.json
```

Output is JSON, deterministic (byte-identical across runs), no timestamps, no network. See `automated-tooling-architecture.md`.

## Duplicates: intentional vs defective

| Type | Count | Classification |
|---|---|---|
| OpenAPI landing-page sprawl (apilayer.com/developers/suite) | 5 records, 1 group | Intentional (APILayer featured links) |
| Same project across categories (IPstack, etc.) | 12 groups | Documented data debt — honestly classified, not masked |
| Same project, single category (NASA / NASA InSight) | 1 group | Same project — documented |
| APILayer sponsored landing page (apilayer.com/developers/suite) | 1 group (5 records) | Intentional sponsor-listed links |
| Duplicate names | 27 groups | Documented data debt |
| Note (remediation 2026-12-25): canonical URLs now PRESERVE query parameters (see research/mission-4-remediation/analyzer-correctness-report.md). The historical 15-group count assumed query-dropping canonicalization; the corrected count is 14 groups. |
| True errors | 0 | — |

Duplicates must not be deleted or silently re-written — they are the source's intentional data layout. The quality model flags them as informational, never as defects.
