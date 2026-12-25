# Before / After Validation Results

Commands were run in the isolated recovery workspace `/home/user/public-apis-recovery` against the remediated README (`git checkout`-clean baseline at `055e3395`; README at start `554a7376...`).

Tooling: `python3.11` via `/tmp/review-venv/bin/python` (pinned `jsonschema`, `requests`, `pyyaml`); `git` for baseline comparisons.

## 1. Full unit test suite

Command: `cd scripts && python -m unittest discover tests/`

- Before: 172 tests, all OK (2.08s)
- After: 175 tests, all OK (2.20s)
- Exit code: **0** (both before and after)

## 2. README format validator

Command: `python scripts/validate/format.py README.md`

- Before: exit 1 — **72 findings**:
  - 30 alphabetical-order (30 categories)
  - 13 APILayer formatting (L034–L044)
  - 24 standard-entry formatting (L375, L420, L665, L671 ×2, L770, L1290, L1374, L1609, L1617 ×4, L2100, L2115, L2209 ×2, L2429, L2452, L2780, L2925, L2963, L2973 ×2)
  - 5 extra-column (L1109, L1442, L1482, L1523, L2097)
- After: exit 0 — **0 findings**
- Note: the last step of the pre-remediation CI gate (`README static checks` → format validator) is now expected to pass. Duplicate-link checker step also passes (below).

## 3. Duplicate-link validator (offline, section-aware)

Command: `python scripts/validate/links.py README.md --only_duplicate_links_checker`

- Before: exit 1 — 3 error groups, 19 warnings:
  - 5-suite URL error group (Checkiday, Smart Image Enhancement, Bank Data, Tax Data, Image Upload)
  - DownStatus / isitdownstatus same-section duplicate error group (Development)
  - NASA / NASA InSight same-section error group (Science & Math)
- After: exit 0 — **0 errors, 21 warnings** (13 dual-listing/echo warnings + 3 cross-section re-listings + 2 documented distinct-products landing-page groups)

## 4. Runtime bundle deterministic check

Command: `python3 research/scripts/generate_runtime_bundle.py --check`

- Before: PASS — `payloads identical: True`, `checksums identical: True` (CHECK PASS)
- After: PASS — identical output, exit 0
- `research/arena-integration/public-apis-runtime-bundle.json` unchanged (sha256 `60481c52…`)

## 5. 53-check runtime validator

Command: `python3 research/scripts/validate_runtime_bundle.py`

- Before: exit 0 — Tally: 53 passed, 0 failed out of 53 checks
- After: exit 0 — identical tally

## 6. JSON Schema validation

Command: `python3 research/scripts/test_schema_validation.py`

- Before: exit 0 — Tally: 7 passed, 0 failed out of 7 tests
- After: exit 0 — identical tally

## 7. Research structural audit

Command: `python3 research/scripts/audit_research_data.py`

- Before: exit 0 — Tally: PASS=52 WARN=3 FAIL=0
- After: exit 0 — identical tally

## 8. Catalog extraction (CI parity — documented)

Command: CI pattern (safe, `/tmp/catalog-extract` copy, never writes the protected workspace):
`cp research/scripts/extract_catalog.py README.md /tmp/catalog-extract/ && cd /tmp/catalog-extract && python3 extract_catalog.py README.md`

- Baseline (committed inventory): `total_entries=2813, apilayer_featured=11, main_categories=51, index_categories=51, unique_names=2786`; MCP rows 106
- After remediation (extracted from remediated README): `total_entries=2812, apilayer_featured=11, main_categories=51, index_categories=51, unique_names=2785`; MCP rows 106
- Delta: exactly −1 (the genuine duplicate row) and −1 unique name; featured/category/MCP counts **unchanged**

This is the expected, documented consequence of the genuine dedup. The CI catalog-structure parity assertion compares README-derived counts to the committed inventory; it will therefore report `total_entries mismatch: 2812 vs 2813` and `unique_names mismatch: 2785 vs 2786` until the protected inventory is regenerated on a later authorized refresh (which is explicitly out of scope for this mission). All other CI jobs should be unaffected by README changes. See `remaining-issues-and-recommendations.md`.

## 9. Git diff and protected-artifact integrity

- `git status` after remediation: `M README.md`, `M scripts/validate/links.py`, `M scripts/tests/test_validate_links_sections.py`, untracked `research/mission-5a-readme-remediation/` — **nothing else** (verified)
- Protected artifacts re-hashed against baseline (see `regression-and-protected-artifact-verification.md`): all byte-identical

## Remote CI status

**Not checked — remote CI is not green-claimed here.** CI runs on `arena/d62caac2-public-apis` pushes only; this remediation is local (no push, no PR). Remote CI must be verified separately after a later authorized push.
