# Runtime Bundle — Validation Report

**Mission:** ARENA-PUBLIC-API-RUNTIME-CATALOG-PREPARATION-001
**Date:** 2026-12-25 · Branch `arena/d62caac2-public-apis` · Snapshot commit `c68ab5b63312ca94312ae235cf2a7ae6be484c1b`

All commands were executed locally; none used third-party network services.

## Toolchain

| Tool | Version |
|---|---|
| jsonschema | **4.26.0** (Draft 2020-12; `/tmp/qa-testvenv`) |
| Python | 3.11 (system) |
| requests | 2.34.2 (existing unit-test dependency) |

## Commands and actual results

### A. Schema
| # | Command | Result |
|---|---|---|
| 1 | `/tmp/qa-testvenv/bin/python - <<'EOF'` — `Draft202012Validator.check_schema(schema)` on `public-apis-runtime-bundle.schema.json` | **PASS** (schema is valid Draft 2020-12) |
| 2 | `/tmp/qa-testvenv/bin/python research/scripts/validate_runtime_bundle.py` — full validator | **53/53 PASS** (exit 0) |

### B. Generator / determinism
| # | Command | Result |
|---|---|---|
| 3 | `python3 research/scripts/generate_runtime_bundle.py` | bundle written (2,919 records) |
| 4 | `python3 research/scripts/generate_runtime_bundle.py --check` | **CHECK PASS** — fresh regeneration produces identical checksum/payload as committed (`generated_at` excluded by design) |
| 5 | Independent checksum: `sha256(canonical_json(bundle minus generated_at/checksum))` | **PASS** (identical to `bundle_checksum_sha256`) |

### C. Generated bundle vs schema
| # | Command | Result |
|---|---|---|
| 6 | Validator: `Draft202012Validator(schema).iter_errors(bundle)` — all 2,919 records | **PASS** (0 errors) |

### D. Examples
| # | Command | Result |
|---|---|---|
| 7 | `python3 research/scripts/generate_runtime_examples.py` | examples written: 16 entries (**13 present + 3 documented-absent**) |
| 8 | Validator: examples reference real records and classification labels match | **PASS** |

### E. Existing regression suite (must remain intact)
| # | Command | Result |
|---|---|---|
| 9 | `cd scripts && /tmp/qa-testvenv/bin/python -m unittest discover tests/` | **31/31 OK** |
| 10 | `/tmp/qa-testvenv/bin/python research/scripts/test_schema_validation.py` | **7/7 PASS** |
| 11 | `/tmp/qa-testvenv/bin/python research/scripts/audit_research_data.py` | **PASS=52 WARN=3 FAIL=0** (expected warnings: 27 duplicate-named, 8 duplicate-URL, 14 no-install MCP) |

### F. Security scan
| # | Command | Result |
|---|---|---|
| 12 | Validator: secret-value scan over bundle + examples (API-key/token/credential/embedded-credential/Bearer patterns) | **CLEAN** |

## Validation checklist map (mission requirement → actual)

| Requirement | Status |
|---|---|
| Schema validity | ✅ real validator, 0 errors |
| Unique identifiers (`catalog_id` within each kind) | ✅ API 2,813/2,813 · MCP 106/106 · categories 52/52 |
| Valid category references | ✅ all resolve; no orphans (APILayer featured section included) |
| Correct record counts | ✅ `entry_count` 2,919 = 2,813 + 106; statistics parity verified |
| Valid enumerations | ✅ schema enums enforced + recomputed statistics compared |
| Correct timestamps | ✅ generated_at + snapshot_date parse; verified_at null everywhere |
| Valid URL formats | ✅ docs_url/homepage_url/source_url/install_urls parse (http/https) |
| Authentication consistency | ✅ auth_class ↔ auth_mechanism consistent; null never anonymous; auth_template null |
| Execution-readiness consistency | ✅ no executable records; unknown_hold only for unknown auth; no fabricated endpoint_definition |
| MCP transport consistency | ✅ verified_transports []; no streamable_http claim; no http_rest claim; 69/69 raw-HTTP records → unknown |
| Checksum correctness | ✅ recomputed independently |
| No secret values | ✅ clean |
| No fabricated endpoint definitions | ✅ 0 non-null; api_url/homepage_url null for API records |

## Known warnings (expected, never auto-corrected)
- 27 duplicate-named API entries (upstream data property)
- 8 duplicate exact-match URLs (upstream data property)
- 14 MCP entries without an install link (upstream data property; `install_urls: []`)
- 3 documented-absent example classifications (no real record meets verified-endpoint/Streamable-HTTP/SSE criteria — intentionally not fabricated)

## Exit codes
| Script | Usage | Expected exit |
|---|---|---|
| `generate_runtime_bundle.py` | `--output`/`--check` | 0 success · 2 fresh-bundle checksum conflict (`--check`) · 3 bundle missing (`--check`) · 1 generation error |
| `validate_runtime_bundle.py` | (defaults) | 0 pass · 1 validation failure · 2 jsonschema unavailable · 3 fixtures missing |
