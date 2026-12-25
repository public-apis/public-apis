# Data-Quality Root-Cause Report

**HEAD:** `912c46d` | **Method:** structural re-derivation + audit + root-cause analysis of every data-quality defect a prior investigation might mistake for "clean"

## Executive conclusion

The catalog is **structurally green but enforceably broken**. The upstream format.py and links.py both fail on the current README tree (F-001, F-002), and no branch-level CI guards the research tree. The catalog is documentation-grade, not execution-grade.

## Part A — defects in the source catalog (README.md)

| ID | Defect | Count | Classification |
|---|---|---|---|
| D-01 | 88 rows with `HTTPS = No` | 88 | `HTTPS=No` ≠ broken endpoint; most are documentation/spec/portal rows (F-005) |
| D-02 | 27 duplicate-named entries | 27 | same API listed in 2 sections; no uniqueness enforcement |
| D-03 | 8 exact-URL duplicate groups | 8 | incl. 5 `apilayer.com/developers/suite` rows, 2 `isitdownstatus.com`, 2 `lukePeavey/quotable`, 2 `tastedive.com/read/api`, 2 `open-meteo.com`, 2 `ipstack.com`, 2 `marketstack.com`, 2 `weatherstack.com` |
| D-04 | 11 APILayer rows with null auth/https/cors | 11 | 3-column layout; never anonymous; `unknown_hold` execution |
| D-05 | MCP section has column-semantics mismatch with format.py | 106 | same column count, different meaning (F-004) |
| D-06 | README `## Index` and runtime bundle categories differ | 51 vs 52 | by design (APILayer featured = bundle-only category) |
| D-07 | CI does not gate the research branch | 0 | F-015 |

## Part B — root causes, by category

### CV1 — Hand-curated single-file source

The README is the catalog, the validator input, and the product surface — one file, ~3,420 lines, edited by hand. There is no machine-checkable contract between intent and source.

### CV2 — No uniqueness enforcement

format.py does not check duplicate names or URLs; links.py (offline) checks duplicates only post-Index, missing line 564 / 1237 / 1416 / 1519 / 2567. Net effect: duplicate-prone content flows in silently.

### CV3 — Category-section format drift

The API table has 5 columns (API | Description | Auth | HTTPS | CORS); the MCP table has 5 different columns (Name | Description | Auth | Transport | Install); the APILayer table has 3 columns (API | Description | Call this API). format.py expects exactly 5 columns and is not section-aware — it reads the MCP section as API rows (F-004).

### CV4 — validation validator is broken for the current tree

format.py exits 1 with 797 error lines (alphabetical ×29, MCP separator rows ×46, MCP rows as API rows, etc.). links.py exits 1 with 6 duplicate links. **The CI gate that should block this tree does not pass the current check — by construction the gate is broken.**

### CV5 — historical corrections without tree hygiene

Research-tree corrections (e.g. `42da63c`) ended up on the branch with same-day timestamps; no tag/release, no manifest, no CI. The artifact that claims "bundle reproduces deterministically" is verified by `--check` (CHECK PASS) — but the only check on the current tree is the 53-check validator + audit run, not full CI.

### CV6 — duplicates/idempotence untested in CI

The 53-check validator and audit run evidence the bundle is reproducible, but **CI does not enforce it on every commit on the session branch**.

## Part C — defects in the research tooling

| Tool | Status | Finding |
|---|---|---|
| `scripts/validate/format.py` | ❌ fails on current tree | F-001 / F-004 |
| `scripts/validate/links.py` offline gate | ❌ fails on current tree | F-002 |
| `scripts/validate/links.py` online gate | not exercised in this audit (live third-party calls) | F-016 |
| `research/scripts/extract_catalog.py` | ✅ structural parse, matches committed inventory | F-013 |
| `research/scripts/audit_research_data.py` | ✅ 52 PASS / 3-4 WARN / 0 FAIL | F-020 |
| `research/scripts/test_schema_validation.py` | ✅ 7/7 tests | F-021 |
| `research/scripts/generate_runtime_bundle.py` | ✅ CHECK PASS on regeneration | F-019 |
| `research/scripts/validate_runtime_bundle.py` | ✅ 53/53 checks | F-019 |
| `research/scripts/generate_runtime_examples.py` | ✅ 16 examples, 16 resolve | F-019 |

## Part D — Recommended corrective actions (NOT silently applied)

1. Add a section-aware format validator (API / APILayer / MCP as distinct schemas).
2. Add an offline duplicate-link gate covering the full README (not just post-Index).
3. Add a CI workflow for the session branch covering all of the above.
4. Resolve or explicitly document the 6 duplicate links and 27 duplicate names.
5. Resolve the 88 HTTPS=No rows via a record-type discriminator.
6. Bump stale `requirements.txt` pins (informational).

These are recommendations, not fixes.
