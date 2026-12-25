# Testing and Regression Report — Mission 4

## Baseline reproduction (Stage 0)

| Check | Result |
|---|---|
| HEAD | `1ec0fd47…` (exact expected baseline) |
| Parent | `27298f04…` |
| Working tree | Clean |
| Unit tests | 87/87 OK |
| Bundle determinism `--check` | PASS (3/3 reported by Mission 3) |
| Runtime validator | 53/53 |
| Schema tests | 7/7 |
| Structural audit | PASS=52 WARN=3 FAIL=0 |
| Format validator | 72 findings, exit 1 |
| Duplicate-link checker | 3 errors + 19 warnings, exit 1 |

## New tests added in this mission

File: `scripts/tests/test_mission4_intelligence_analyzer.py`

| Class | Tests | Coverage |
|---|---|---|
| CanonicalUrlTests | 7 | www-strip, trailing slash, **query preservation + utm variants distinct + fragment strip** (remediated 2026-12-25), default port, non-default port, garbage handling |
| ReadinessClassificationTests | 10 | anonymous/API-key/OAuth candidates, never-execution-verified, unknown_hold, missing docs, deprecated, missing name, endpoint-definition, documentation-backed |
| QualityScoreTests | 6 | full-evidence 100, missing docs, unknown auth, duplicate docs, missing provenance, CORS Unknown |
| McpRiskTests | 4 | stdio claim never verified, verified transport trust, install trust preserved, MCP compatibility is claim not verified |
| AnalysisIntegrationTests | 5 | duplicate detection (docs_url + names), empty arrays, determinism, committed-bundle totals |
| MalformedInputTests | 6 | missing file, invalid JSON, non-object root, missing keys, non-array apis, exit-0 on committed bundle |
| **Total** | **38** | All pass |

```bash
cd scripts && python3 -m unittest tests.test_mission4_intelligence_analyzer -v
# Ran 38 tests in ~1.3s — OK
```

## Determinism verification

- `intelligence-analysis.json` — byte-identical SHA-256 across two runs (`e4624b265530adc51edd31e450feca060f5bfea4b50e4645ca4ac530ce9be7d4`, verified twice at Mission 4 time).
  *(Remediation note 2026-12-25: the historical hash is preserved in the frozen audit package; the re-run determinism and corrected output are documented in research/mission-4-remediation/.)*
- No timestamps in analyzer output (verified by inspection + test)
- Bundle itself: `--check` PASS with identical checksum for fresh regeneration

## Regression comparison

| Metric | Baseline (Mission 3 state) | After Mission 4 |
|---|---|---|
| Unit tests | 87 | 87 existing + 38 new = **125** |
| Format findings | 72 | 72 — **unchanged** |
| Duplicate-link errors/warnings | 3/19 | 3/19 — **unchanged** |
| Bundle checksum | `a5057437…` | `a5057437…` — **unchanged** |
| Bundle validator | 53/53 | 53/53 — unchanged |
| Schema tests | 7/7 | 7/7 — unchanged |
| Audit | PASS=52 WARN=3 FAIL=0 | PASS=52 WARN=3 FAIL=0 — unchanged |

No test was weakened; no validation gate was removed.

## Adversarial and negative cases

The analyzer was tested against: malformed JSON, missing root keys, non-array arrays, non-object roots, non-string docs, garbage URLs, duplicate URL families (query-string variants, www variants), all readiness-levels (levels 2–8; never 7), provenance completeness, per-record empty arrays, and MCP records with zero install URLs.
