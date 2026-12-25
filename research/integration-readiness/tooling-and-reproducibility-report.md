# Tooling and Reproducibility Report

Mission BQP-PUBLIC-API-INTEGRATION-READINESS-AND-REPOSITORY-HARDENING-001 — workstream B.

## Design goals
- Deterministic — re-running the same inputs reproduces the same artifacts.
- Reproducible — the committed bundle re-derives byte-identically from the
  current source snapshot, proven by a real validator run.
- Honest exit codes — scripts fail loudly, never silently pass.
- Covered by tests — every new/changed validator is pinned by regression tests.

## Research scripts (read-only by design)

Every research script is **read-only against the repository and the research
datasets** and writes only to explicitly-named output paths. None mutates the
README or existing inventories.

| Script | Purpose | Determinism |
|---|---|---|
| `research/scripts/extract_catalog.py` | Independently re-parse the README into API/MCP inventories + CSVs | Deterministic; re-run idempotent from the same README |
| `research/scripts/generate_runtime_bundle.py` | Build the runtime bundle from source + git provenance | Deterministic given the same input snapshot (checksum verified 3/3 runs) |
| `research/scripts/generate_runtime_examples.py` | Build runtime bundle examples from real bundle records | Deterministic |
| `research/scripts/validate_runtime_bundle.py` | 53-check validator — structure, integrity, provenance, no-secrets, schema | Deterministic; exit 0 = pass (53/53) |
| `research/scripts/audit_research_data.py` | Structural audit of inventories + CSVs + verification-status | Deterministic; exit 0 = no FAIL (52 PASS / 3 WARN / 0 FAIL) |
| `research/scripts/test_schema_validation.py` | 7 schema-validation tests | Deterministic; PASS 7/7 |

### Determinism evidence (this mission)
```
$ python3 research/scripts/generate_runtime_bundle.py --check   # run 1
CHECK PASS: committed bundle reproduces from the current source snapshot
$ python3 research/scripts/generate_runtime_bundle.py --check   # run 2
CHECK PASS: committed bundle reproduces from the current source snapshot
$ python3 research/scripts/generate_runtime_bundle.py --check   # run 3
CHECK PASS: committed bundle reproduces from the current source snapshot
```

### Exit-code contract

| Script | Exit 0 | Exit 1 | Exit 3 |
|---|---|---|---|
| `generate_runtime_bundle.py --check` | CHECK PASS | (invalid input/structure) | check mismatch / determinism failure |
| `validate_runtime_bundle.py` | 53/53 checks pass | any check failed | — |
| `audit_research_data.py` | no FAIL (WARN allowed) | any FAIL | — |
| `test_schema_validation.py` | 7/7 tests pass | any test failed | — |
| `extract_catalog.py` | writes artifacts | parse failure | — |

## Test coverage of the research tooling

- No purpose-built unit tests exist for `research/scripts/*` — the mission's
  `A-02` and `H` workstreams add regression tests for the **upstream**
  validator package (74 total), which is the highest-ROI tooling to cover.
- The research tooling IS covered indirectly by CI:
  `runtime-bundle` job runs `--check` (determinism), the 53-check validator,
  the 7 schema tests, and the structural audit; `catalog-structure` job
  independently re-extracts and asserts counts.
- Adding unit tests for the research scripts is listed as deferred work
  (`remaining-gaps-and-next-missions.md`).

## CI: deterministic static gate

`.github/workflows/research_branch.yml` pins every dependency and invokes
the hard gates above. It requires no network access beyond a single PyPI
install of `jsonschema==4.26.0` and `requests==2.34.2` per job. See
`repository-hardening-report.md` for the gate matrix.

## What remains

- Per-function unit tests for research tooling — **deferred** (no upstream
  harness existed; adding one without breaking existing behaviour is a
  larger change).
- The upstream `validate_links.yml` daily network checker remains a separate,
  master-scoped, outbound-network workflow — left as-is and documented as
  deferred (`remaining-gaps-and-next-missions.md`).
