# Regression and Protected-Artifact Verification

Baseline: remote HEAD `055e339515e54cce9e2c4588d6d8449ce19a919e`, working tree clean, branch `arena/d62caac2-public-apis`.
Verification method: sha256 hashes of protected artifacts re-computed in the recovery workspace immediately before remediation (`/tmp/fmt-before.txt`, `/tmp/dup-before.txt`, git status).

## Protected artifacts (all byte-identical after remediation)

| Artifact | Baseline SHA-256 | After SHA-256 | Status |
|---|---|---|---|
| `research/api-catalog/api-inventory.json` | `ac3c9962…` | `ac3c9962…` | ✅ unchanged |
| `research/api-catalog/api-inventory.csv` | `f74f1938…` | `f74f1938…` | ✅ unchanged |
| `research/api-catalog/verification-status.json` | `8fcaa518…` | `8fcaa518…` | ✅ unchanged |
| `research/api-catalog/schema.json` | `1fb2986a…` (re-hashed; not in Mission 4 checksums) | `1fb2986a…` | ✅ unchanged |
| `research/mcp-catalog/mcp-inventory.json` | `468b754e…` | `468b754e…` | ✅ unchanged |
| `research/mcp-catalog/mcp-inventory.csv` | `11f5e772…` | `11f5e772…` | ✅ unchanged |
| `research/arena-integration/public-apis-runtime-bundle.json` | `60481c52…` | `60481c52…` | ✅ unchanged (bundle --check also PASS) |
| `research/arena-integration/public-apis-runtime-bundle.schema.json` | `ec32ad2c…` | `ec32ad2c…` | ✅ unchanged |
| `research/arena-integration/runtime-bundle-examples.json` | `9f1773a9…` | `9f1773a9…` | ✅ unchanged |
| `research/mission-4/audit-package/**` (27 files) | see `research/mission-4/audit-package/SHA256SUMS.txt` | identical (verified 27/27) | ✅ unchanged — audit package NOT regenerated |
| `research/mission-4-remediation/**` (11 files) | see `research/mission-4-remediation/SHA256SUMS.txt` | identical (verified) | ✅ unchanged |

Full hashes are recorded in `change-manifest.json` and in this file's addendum below.

## Files intentionally changed (by this remediation)

| File | Change |
|---|---|
| `README.md` | `554a7376…` → `221e93a1…` — 35 row-level changes (34 formatting/alphabetical/description edits + 1 genuine duplicate row removed). All other ~2,800 rows byte-identical. |
| `scripts/validate/links.py` | `c59ae2a6…` → `59b37ef9…` — duplicate-classification defect correction (see `duplicate-link-decisions.md`); no exit-code semantics change |
| `scripts/tests/test_validate_links_sections.py` | pins corrected classification; adds 2 identity-duplicate teeth tests |

## Unchanged by this remediation (verified)

- `scripts/validate/format.py` — intentionally untouched; hash `44c631f9…` both before and after — validator behavior pinned by 175 unit tests (no rule changes).
- `research/scripts/*` — unchanged.
- `.github/workflows/*` — unchanged.
- Mission 4 historical reports (`research/mission-4/*.md`) and audit package — unchanged.
- The original workspace `/home/user/public-apis` — untouched (verified; it is read-only in this mission).

## Git integrity

- Branch: `arena/d62caac2-public-apis` (unchanged)
- Baseline ancestry preserved: new commits (when made) will be linear descendants of `055e3395`
- Working tree before commit: `M README.md`, `M scripts/validate/links.py`, `M scripts/tests/test_validate_links_sections.py`, untracked `research/mission-5a-readme-remediation/`
- No remote pushes, PRs, merges, settings changes: **not performed**

## Regression checks

| Check | Result |
|---|---|
| `cd scripts && python -m unittest discover tests/` | **175/175 OK** (was 172) |
| `python scripts/validate/format.py README.md` | exit 0 (was exit 1, 72 findings) |
| `python scripts/validate/links.py README.md --only_duplicate_links_checker` | exit 0 (was exit 1, 3 error groups + 19 warnings) |
| `python3 research/scripts/generate_runtime_bundle.py --check` | PASS (exit 0) |
| `python3 research/scripts/validate_runtime_bundle.py` | exit 0 — 53/53 |
| `python3 research/scripts/test_schema_validation.py` | exit 0 — 7/7 |
| `python3 research/scripts/audit_research_data.py` | exit 0 — PASS=52 WARN=3 FAIL=0 |
| Protected artifact hashes | all identical to baseline (see table above) |

## Addendum — exact protected-artifact hashes (post-remediation)

```
ac3c99626ebd37b43ad8fbd9395424581091707007b414c7da5c33df897c26b8  research/api-catalog/api-inventory.json
468b754ec0078af54d44a5f916019b4a0caa0d4434eaf622bd00f13465d7472b  research/mcp-catalog/mcp-inventory.json
60481c52726db91885b3f06a678d052e956366269e6c70aebd0337358513de87  research/arena-integration/public-apis-runtime-bundle.json
8fcaa51821e980c56d5fad57893fcbd9beb19c42cfb16576b10918cad0b55964  research/api-catalog/verification-status.json
f74f1938b65970b7e0b5863eb92cd9b85709cf2ccd5058c7814c0ce08e632873  research/api-catalog/api-inventory.csv
11f5e772711a611f2d53efb33e94ad517933c647171dee590fa906692a492242  research/mcp-catalog/mcp-inventory.csv
1fb2986a6a1758c880bff25fcb92fdfa7009c1817deba3d441ee396b81729624  research/api-catalog/schema.json
ec32ad2c79cdb7aa7f8935760918667e55b0d06aa44536606ae0a17d42e8f97f  research/arena-integration/public-apis-runtime-bundle.schema.json
9f1773a91a21aeccd0b853d305f48674082e2e726dd08457960bd7201e83bf17  research/arena-integration/runtime-bundle-examples.json
```
