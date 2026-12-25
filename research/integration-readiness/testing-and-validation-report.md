# Testing and Validation Report

Mission BQP-PUBLIC-API-INTEGRATION-READINESS-AND-REPOSITORY-HARDENING-001 — workstream H.

## Test inventory (this mission, real runs)

### Unit tests (upstream validate package)

```
$ cd scripts && python3 -m unittest discover tests/
Ran 74 tests in 0.006s
OK

  -- 31 legacy upstream tests (unchanged)
  -- 27 new section-aware format validator tests (scripts/tests/test_validate_format_sections.py)
  -- 16 new section-aware duplicate-link analyzer tests (scripts/tests/test_validate_links_sections.py)
```

### Validators on current README (real runs, exit-code verified)

```
$ python3 scripts/validate/format.py README.md
(exit 1 — 67 genuine findings; see integration-readiness-report.md)

$ python3 scripts/validate/links.py README.md --only_duplicate_links_checker
(exit 1 — 3 genuine duplicate-link groups; see integration-readiness-report.md)
```

### Research tooling (real runs)

```
$ python3 research/scripts/generate_runtime_bundle.py --check
CHECK PASS: committed bundle reproduces from the current source snapshot   # 3/3 runs

$ python3 research/scripts/validate_runtime_bundle.py
Tally: 53 passed, 0 failed out of 53 checks

$ python3 research/scripts/test_schema_validation.py
Tally: 7 passed, 0 failed out of 7 tests

$ python3 research/scripts/audit_research_data.py
Tally: PASS=52 WARN=3 FAIL=0
```

### CI definition

`.github/workflows/research_branch.yml` — see `repository-hardening-report.md`.

## Determinism proof

The `--check` exit code is deterministic across 3 runs (CHECK PASS each time).

A fresh re-extraction check confirms README → inventory counts match the
committed inventory:

```
API entries extracted: 2813 (2802 standard + 11 APILayer featured)
MCP entries extracted: 106
committed API total:   2813
committed unique names: 2786
committed APILayer featured: 11
```

## Secret scan

Grep over the modified/added files (format.py, links.py, requirements.txt,
research_branch.yml, both test files) found only documentation / test-fixture
matches — no credentials, no tokens, no keys, no private keys, no PII.

The deep-intelligence F-018 (repository secrets) was re-verified by this
mission: no file in the workspace contains a credential.

## Schema validation

The authoritative schema (`research/arena-integration/public-apis-runtime-bundle.schema.json`)
was not modified. `test_schema_validation.py` 7/7 PASS:
- bundle validates (Draft 2020-12)
- invalid enums rejected
- null-valued records accepted where permitted
- etc.

## Baseline vs new (this mission)

| Metric | Before (Mission 1 / pre-mission-2) | After this mission |
|---|---|---|
| Unit test count | 31 | **74** |
| CI workflows covering the research branch | 0 | **1** (.github/workflows/research_branch.yml) |
| Section-aware README format validator | no | **yes** |
| Section-aware offline duplicate-link analyzer | no | **yes** |
| `requirements.txt` pins | stale (certifi 2021.10.8, urllib3 1.26.8) | **pinned** (certifi 2026.11.20, urllib3 2.8.1) |
| Runtime bundle determinism | documented (Mission 1) | **re-verified 3/3 runs** |
| `--check` exit-code contract | documented | **re-verified** |

## Re-validation contract

This suite of checks is re-runnable. Re-run at any time with:
- `cd scripts && python -m unittest discover tests/` (74 tests)
- `python3 research/scripts/generate_runtime_bundle.py --check` (determinism)
- `python3 research/scripts/validate_runtime_bundle.py` (53 checks)
- `python3 research/scripts/test_schema_validation.py` (7 tests)
- `python3 research/scripts/audit_research_data.py` (PASS=52 WARN=3 FAIL=0)
- `python scripts/validate/format.py README.md` (honest failure on README debt)
- `python scripts/validate/links.py README.md --only_duplicate_links_checker` (honest failure on README debt)

## What was deliberately NOT verified
- No live API call, no MCP server launch, no network probing. This mission
  does not call third parties. The upstream `validate_links.yml` daily
  network checker is out of scope.
- No bundle re-generation was required. The bundle was verified, not
  rewritten.

## Audit remediation (BQP-PUBLIC-API-MISSION-3-AUDIT-REMEDIATION-001) — 2026-12-25

The test inventory above is the Mission 2 record. After the audit remediation
(F-M01 / F-L01 through F-L07):

- Unit tests: **87** (74 Mission 2 + 13 regression tests added to
  `scripts/tests/test_validate_format_sections.py` — extra-column enforcement
  and duplicate-category-heading alphabetical checks).
- Format validator on current README: **72 findings** (67 Mission 2 + 5
  genuine extra-column findings — rows carrying a 6th meaningful column, e.g.
  a Postman link in a standard category), exit 1. Trailing empty cells (an
  observed formatting variation) are not re-flagged.
- Duplicate-link checker: **unchanged** (3 genuine error groups + 19
  dual-listing warnings), exit 1 — the duplicate-link analysis was not
  altered.
- Runtime bundle: byte-identical to Mission 2; checksum unchanged
  (`a5057437c2b6027b66ef1c0d0f4757fd2a8c4d89c45e4bbe5d4d0b6960128d29`);
  3/3 determinism runs; 53/53 checks; 7/7 schema tests; PASS=52 WARN=3
  FAIL=0 audit remain.
