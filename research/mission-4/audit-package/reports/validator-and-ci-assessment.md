# Validator and CI Assessment — Mission 4

## Current CI state (verified)

- Branch-scoped workflow: `.github/workflows/research_branch.yml`
- Triggers: `push` (arena/d62caac2-public-apis) + `pull_request` (same branch / master, path-scoped)
- Permissions: `contents: read` (least privilege)
- Pinned actions: checkout v4.4.0 (SHA-pinned), setup-python v5.6.0 (SHA-pinned) — both verified against official release tags via GitHub API
- Jobs: `unittest`, `runtime-bundle`, `catalog-structure`, `readme-static-checks`
- No `continue-on-error`; hard gates; README static checks intentionally fail on genuine debt

## Baseline vs this mission (reproducible)

| Metric | Baseline (Mission 3) | Mission 4 |
|---|---|---|
| Unit tests | 87 (OK) | 125 (87 existing + 38 new, OK) |
| Format findings | 72 (exit 1) | 72 (exit 1) — unchanged, honestly reported |
| Duplicate-link errors | 3 | 3 — unchanged |
| Duplicate-link warnings | 19 | 19 — unchanged |
| Bundle --check | PASS | PASS — unchanged (bundle not modified) |
| Runtime validator | 53/53 | 53/53 |
| Schema tests | 7/7 | 7/7 |
| Structural audit | PASS=52 WARN=3 FAIL=0 | PASS=52 WARN=3 FAIL=0 |

Mission 4 **adds** the 38 analyzer tests. No existing check was weakened; no validation gate was relaxed.

## Findings classification (per source)

### Format validator findings (72) — categorized honestly

| Category | Count | Classification |
|---|---|---|
| Alphabetical order | 30 | Genuine data debt (alphabetical ordering in README) |
| Description > 100 chars / spacing / capitalization | 24 standard | Genuine data debt |
| APILayer featured section findings | 13 | Genuine data debt (length/spacing) |
| Extra-column findings | 5 | Genuine extra-column defects (7 new in Mission 3) — verified: L1109, L1442, L1482, L1523, L2097 |

### Duplicate-link findings (3 error groups + 19 warnings)

| Group | Classification |
|---|---|
| apilayer.com/developers/suite (5 records) | Intentional — APILayer featured links |
| isitdownstatus.com (same section) | Genuine — two records in the same category share a URL |
| api.nasa.gov (same section) | Genuine — NASA + NASA InSight share a URL |
| 19 dual-listing warnings | Genuine — intentional cross-listing of the same project in different categories |

### Known validator limitations (documented, not hidden)

1. **Escaped pipes** — a README row with an escaped pipe in a cell produces a spurious "too many columns" or equivalent error (naive pipe split). PRE-existing; Mission 3 demonstrated the error class changed to a single clean error (not fixed).
2. **Malformed headers** — a wrong/mismatched header row in some shapes yields no column findings (silent). Pre-existing.
3. **Escaped pipes + alphabetical checks** — for duplicate category headings, the check reports the section's header line (Mission 3 fix) but a row with an escaped pipe can misinterpret a section as containing the wrong row. Documented, not fixed.

### Escalation for validator quality
- The `estimate` for escaped-pipe handling would be a pipe-aware segment splitter — NOT implemented here (would ripple across the validator and tests; belongs in a future dedicated validator-hardening mission).

## CI improvements considered and NOT made

- No new CI jobs — the Mission 4 analyzer is verified by unit tests, not CI gates; adding a CI job would change the workflow (out of scope without a documented requirement).
- No changes to triggers/permissions/paths — least-privilege CI is unchanged.
