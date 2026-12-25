# CI Reliability — Mission 4 Remediation

Scope: Workstream 3 (CI reliability).

## The failure (reproduced)

`.github/workflows/research_branch.yml` runs `runtime-bundle` with the default checkout depth (depth 1). The generator's determinism gate re-resolves the data-snapshot source commit via
`git log -1 --format=%H -- research/api-catalog/api-inventory.json research/mcp-catalog/mcp-inventory.json`.

In a depth-limited clone the git log path filter degenerates to the tip commit — the generator silently substituted **current HEAD** for the data-snapshot commit and wrote a bundle whose `source.commit` is wrong. `--check` then fails with `checksum mismatch` — a misleading message that blames the committed bundle instead of the checkout.

**Reproduction (local, 2026-12-25):**
```
$ git clone --depth=1 file:///home/user/public-apis-recovery /tmp/shallow-clone
$ git log -1 --format=%H -- research/api-catalog/api-inventory.json research/mcp-catalog/mcp-inventory.json
2184eda2f43b86fd6df0f32db6aea4ac4073ae0c          ← tip, NOT the data-snapshot commit c68ab5b
$ python3 research/scripts/generate_runtime_bundle.py --check
fresh checksum:    bc7e784c…   ← fabricated-commit fresh payload
committed checksum: a5057437…   ← the committed bundle
CHECK FAILED (exit 2)   ← misleading "checksum mismatch"
```
In the full clone the same command returns the true data-snapshot commit `c68ab5b63312ca94312ae235cf2a7ae6be484c1b` and `--check` passes.

## The fix (smallest reliable correction)

### 1. Generator — honest source-commit resolution
`research/scripts/generate_runtime_bundle.py`:
- `git_shallow()` detects depth-limited checkouts (`git rev-parse --is-shallow-repository`).
- A shallow checkout **refuses to build or verify honestly** — `RuntimeError` → CLI exit **3** with an explicit message ("shallow/limited checkout: the data-snapshot commit cannot be resolved honestly…"). No fabricated `source.commit`, no misleading `checksum mismatch`.
- A missing resolution (`data_snapshot_commit()` → None) similarly exits 3 with a clear message — never silently substitutes current HEAD.
- `--check` contract made explicit: `0` = CHECK PASS; `2` = checksum mismatch (honest determinism failure); `3` = cannot verify honestly (missing bundle / shallow checkout / unresolvable commit).

### 2. CI — full-history checkout for the determinism gate
`.github/workflows/research_branch.yml`: the `runtime-bundle` job now uses `actions/checkout` with `fetch-depth: 0`, with an inline justification comment (the determinism gate re-resolves the data-snapshot commit from git history; a depth-limited checkout cannot do so honestly). Other jobs keep the default depth — they do not need history.

### Exit-code handling
- `unittest` job: steps fail fast; a failing unittest run surfaces as a failed job (no pass summary, no continue-on-error).
- `runtime-bundle` job: steps run in order (determinism gate → 53-check validator → schema validation → structural audit); any failure stops the job honestly — later steps do **not** present a pass.
- `catalog-structure` / `readme-static-checks`: unchanged (path-scoped, least privilege; `readme-static-checks` deliberately gates on genuine README data debt and may honestly fail).

## Verified locally (no remote GitHub run)

### Full-history reproduction (full clone of the branch)
| Step | Result |
|---|---|
| `unittest discover` | **172/172 OK** |
| `generate_runtime_bundle.py --check` | **CHECK PASS** — checksums `a5057437…` identical (exit 0) |
| `validate_runtime_bundle.py` | **53/53 passed** |
| `test_schema_validation.py` | **7/7 passed** |
| `audit_research_data.py` | **PASS=52 WARN=3 FAIL=0** |

### Shallow-checkout reproduction (depth 1)
| Step | Result |
|---|---|
| `unittest discover` | OK (172/172) |
| `generate_runtime_bundle.py --check` | **REFUSED honestly** (exit 3, explicit "shallow/limited checkout" message) |

## CI honestly does NOT claim
- A remote GitHub Actions run: **none was performed** (push not authorized; no branch settings changed).
- The runtime-bundle job's determinism gate can only mean "the committed bundle reproduces from the current source snapshot in full history" — it does not validate reachability, credentials, or execution (as designed).

## Statement on remote CI
**Remote CI could not be performed** — this environment performs no push and no third-party execution. All results above are local reproductions of the exact workflow steps against full-history and shallow clones of the branch. A remote run requires the (separate, authorized) push.
