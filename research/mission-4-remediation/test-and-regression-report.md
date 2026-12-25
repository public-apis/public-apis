# Test and Regression Report — Mission 4 Remediation

Scope: Workstream 5 (regression/adversarial testing).

## Test counts

| Suite | Before | After |
|---|---|---|
| Analyzer tests | 38 | **85** |
| Full unit suite (`scripts/tests/`) | 125 | **172** |
| New tests (remediation) | — | **47** |

## Historical tests — corrected where they encoded the bug

Three tests were re-based to documented behavior (documented in the test file header and this report):

| Test | Historical expectation | Corrected | Why |
|---|---|---|---|
| `test_query_dropped` (CanonicalUrlTests) | query parameters dropped | `test_query_preserved` — query parameters preserved | the historical policy was the defect (query-dropping) |
| `test_duplicate_docs_url_detection` (AnalysisIntegrationTests) | `?utm_source=x` vs non-query www-variant = duplicates | only identical query-bearing canonicals match | query is now preserved; variants are distinct |
| `test_endpoint_definition_backed` (ReadinessClassificationTests) | endpoint_definition present → level 3 (overriding candidates) | candidates 4/5/6 win (`test_candidates_win_over_definition`) — framework ordering; level 3 only with no candidate evidence (`test_endpoint_definition_backed_without_candidates`) | the historical ordering contradicted the framework |

No test was weakened or removed; the corrections re-base expectations on documented behavior.

## New adversarial/regression tests (47)

Class counts (85 tests): CanonicalUrlTests 13 · ReadinessClassificationTests 18 · QualityScoreTests 8 · McpRiskTests 16 · AnalysisIntegrationTests 7 · MalformedInputTests 15 · ValidationDirectTests 8.

**Canonicalization** (13): www-strip; trailing-slash strip; query preservation (substitution tests: tracking params never dropped, query variants distinct, query preserved across www); fragment strip; case-insensitive scheme/host; path case preserved; default-port strip; non-default-port preserved; empty/garbage rejected; missing scheme rejected (no fabrication); well-formedness.

**Readiness** (18): anonymous/API-key/OAuth candidates (4/5/6); never execution-verified; level 7 reachable with genuine evidence; level 7 rejected under contradictory label and unparseable timestamp; unknown_hold/missing docs/deprecated/missing-name blocked (8); candidates outrank definition (ordering, bug fix); valid definition without candidates → 3; arbitrary-string and field-missing definitions rejected; definition vs link_only spec contradictory → not level 3; documentation_backed + documentation_backed class mapping (not catalog_only, bug fix).

**Quality scoring** (8): full evidence = 100; missing docs penalty (duplicate_docs_url = 0 + documentation = 0 + notes); missing name → duplicate_name = 0; unknown auth = 0; duplicate docs penalty; missing provenance = 0; CORS Unknown = 5; methodology v1.1.0 documented + never security/trust.

**MCP trust** (16): stdio claim never verified; verified stdio trust; install trust preserved; claim not verified; mixed stdio+unknown not none_claimed; unspecified network; streamable_http/sse_legacy/http_rest never verified; stdio-only = none_claimed; invalid token rejected (banana); verified-but-unclaimed rejected; missing auth → unknown; No → no_credentials_required; apiKey → requires_credentials; generic HTTP never converted to Streamable HTTP.

**Analysis integration** (7): query-bearing www duplicates; distinct query variants not duplicates; duplicate names; empty arrays; determinism (no timestamps); committed bundle totals (14 URL groups / 27 name groups / 42 findings / mean > 80 / level 7 == 0); evidence-states all keys present at zero.

**Malformed input / exit contract** (15): 6 historical exit-2 tests retained (missing file, invalid JSON, non-object root, missing keys, non-array apis, committed bundle exit 0) + 9 exit-3 tests (entry_count mismatch, bad catalog_id, duplicate catalog_id, unknown category, missing provenance, invalid cors_note, invalid transport token, non-object endpoint_definition, missing MCP provenance) + exit-0 baseline.

**Validation direct** (8): committed bundle accepted; entry_count reported with location; type errors reported (supports_https); duplicate category_ids flagged; endpoint_definition absent/valid/string/bad-path.

## Regressions (verified, none introduced)

| Check | Mission 4 baseline | Remediated |
|---|---|---|
| Unit tests (full) | 125 | **172** |
| Bundle determinism (`--check`) | PASS | PASS (identical checksum `a5057437…`) |
| Runtime validator | 53/53 | 53/53 |
| Schema validation | 7/7 | 7/7 |
| Structural audit | PASS=52 WARN=3 FAIL=0 | PASS=52 WARN=3 FAIL=0 |
| Format validator | exit 1 (72 findings) | exit 1 (72 findings) — unchanged |
| Duplicate-link checker | exit 1 (3 errors + 19 warnings) | exit 1 (3 errors + 19 warnings) — unchanged |
| Canonicalization determinism | — | two runs byte-identical (reconciled-intelligence-summary.json) |
