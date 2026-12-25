# Tooling & Test Architecture

**HEAD:** `912c46d` | **Branch:** `arena/d62caac2-public-apis`

## 1. Upstream validator scripts (`scripts/validate/`)

### format.py — structural format checker

| Aspect | Detail |
|---|---|
| Lines | 277 |
| Entry point | `main(filename)` → `check_file_format(lines)` |
| Checks | 5-column layout per API row; auth/HTTPS/CORS key whitelist; minimum 3 entries/category; category alphabetical order; title/description rules; category header anchor match; exact-1-space segment separator |
| Result on current tree | **exit 1; 797 error lines** (29+ categories non-alphabetical; 46 MCP separator rows; 48+48 errors on MCP rows; 13 APILayer rows rejected for 3 columns; 234 segment-spacing errors) |
| Classification | ❌ broken on the current tree |

### links.py — link checker

| Aspect | Detail |
|---|---|
| Lines | 274 |
| Entry point | `main(filename, only_duplicate_links_checker)` |
| Checks | Duplicate link detection (offline); liveness check (online, sequential, `requests.get`, `timeout=25`, random fake UA) |
| Offline gate | **exit 1; 6 duplicate links** (F-002) |
| Online gate | not exercised in this audit (F-016) |
| Classification | ❌ broken on the current tree |

### Unit tests

| Suite | Tests | Result on 2026-12-25 |
|---|---|---|
| `scripts/tests/test_validate_format.py` | 20 | Ran 31, OK (with links validator) |
| `scripts/tests/test_validate_links.py` | 11 | Same |
| Total | **31** | ✅ OK |

## 2. Research scripts (`research/scripts/`)

| Script | Purpose | Tests | Status |
|---|---|---|---|
| `extract_catalog.py` | README → structured inventory (API + MCP) | manual only | ✅ matches committed inventory |
| `audit_research_data.py` | Structural audit of the inventory | manual only | ✅ PASS=52 WARN=3 FAIL=0 (with venv); 4 WARN bare |
| `test_schema_validation.py` | Schema-validation smoke test | pytest-style, 7 tests | ✅ 7/7 passed |
| `generate_runtime_bundle.py` | Deterministic bundle generation | 53-check validator downstream | ✅ CHECK PASS |
| `validate_runtime_bundle.py` | 53-check runtime validator (real jsonschema) | 53 checks | ✅ 53/53 |
| `generate_runtime_examples.py` | 16-example builder | 16 examples, all resolve | ✅ |

### Test commands actually run

```
# unit tests
cd scripts && /tmp/qa-testvenv/bin/python -m unittest discover tests/
# -> Ran 31 tests in 0.003s — OK

# schema validation tests
/tmp/qa-testvenv/bin/python research/scripts/test_schema_validation.py
# -> 7 passed, 0 failed

# runtime validator
/tmp/qa-testvenv/bin/python research/scripts/validate_runtime_bundle.py
# -> Tally: 53 passed, 0 failed out of 53 checks

# structural audit
/tmp/qa-testvenv/bin/python research/scripts/audit_research_data.py
# -> Tally: PASS=52 WARN=3 FAIL=0
```

## 3. CI workflows (`.github/workflows/`)

| Workflow | Trigger | Job |
|---|---|---|
| `test_of_push_and_pull.yml` | `push` to master; `pull_request` to master | `format.py` check + PR-diff link validation (PR only) + duplicate-link gate (push only) |
| `test_of_validate_package.yml` | `push` to master; `pull_request` to master | `unittest discover tests/` |
| `validate_links.yml` | cron `0 0 * * *` + `workflow_dispatch` | full link check (sequential, all URLs, ~2,800) |

**All three workflows are master-scoped.** The research branch, and the 28-finding deep-intelligence directory, are unguarded (F-015).

## 4. Dependency & pin hygiene

- `scripts/requirements.txt` pins: `certifi==2021.10.8`, `charset-normalizer==2.0.10`, `idna==3.3`, `urllib3==1.26.8`, `requests>=2.32.4` — **stale pins** (see F-022).
- The research scripts are stdlib-only; the runtime validator requires `jsonschema` (4.26.0 in this audit's venv).
- No dependency in the research tree is imported outside those requirements.

## 5. Coverage is documentation, not live

| Surface | Covered | Not covered |
|---|---|---|
| README format | structural validator — broken | enforcement on the current tree |
| README links (offline) | duplicate check | duplicates with pre-Index URLs |
| README links (online) | daily cron (not run in this audit) | every record live |
| Research scripts | none of the research scripts have unit tests | audit/test/validator scripts |
| Runtime bundle | 53-check validator | no CI run on the session branch |
| mcp_validator | none | none |

## 6. CI-runs are unreachable from this sandbox

CI workflows run on GitHub-hosted runners. The sandbox has **no GitHub Actions runner**. This audit does not claim CI success; it only verifies local runs of the same commands that CI would run, on the working tree.
