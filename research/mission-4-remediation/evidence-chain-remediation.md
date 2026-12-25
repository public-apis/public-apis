# Evidence Chain — Mission 4 Remediation

Scope: Workstream 4 (evidence/documentation chain). All corrections in this document are revisions of claims documented in the Mission 4 reports; the frozen audit package (`research/mission-4/audit-package/`) is byte-identical to the published evidence and is NEVER modified.

## The seven evidence findings — preserved verbatim

The Mission 4 evidence chain's seven findings (M4-EVIDENCE-001…007) are **evidence-bound facts about the dataset**, unchanged by this remediation. They are preserved verbatim in the corrected register (`findings-register.json`) with their original text, component, root cause, impact, recommended action, and resolution status:

| ID | Severity | Resolution |
|---|---|---|
| M4-EVIDENCE-001 — Zero execution verification | high | open |
| M4-EVIDENCE-002 — Zero endpoint definitions | high | open |
| M4-EVIDENCE-003 — MCP compatibility claims unverified | high | open |
| M4-EVIDENCE-004 — Provider identity absent everywhere | medium | open |
| M4-EVIDENCE-005 — No lifecycle/deprecation evidence | medium | open |
| M4-EVIDENCE-006 — External reachability not assessable offline | low | open |
| M4-EVIDENCE-007 — Uniform source URL across all records | informational | documented-not-fixed |

## Corrected historical claims (non-frozen files only)

| Claim (Mission 4 reports) | Corrected | Authority |
|---|---|---|
| "findings register (43 findings)" (executive report) | **50 findings** (43 analyzer-derived + 7 mission-level). Corrected register: **49** (42 analyzer-derived — query-preserving — + 7 mission-level) | amended in `mission-4-executive-report.md` |
| Package README: "all 14 Mission 4 reports" | **12** markdown reports (the actual count; the audit package's own copy remains frozen) | documented here (package frozen) |
| Testing report class subtotals (6+9+6+4+5+6 = 36) | **38** (7+10+6+4+5+6) — historical tests, all passing | amended in `testing-and-regression-report.md` |
| Stale determinism hash fragment ("4b0...") | full hash `e4624b26…d4` (Mission 4 historical value) | amended in `testing-and-regression-report.md` |
| Manifest: analyzer "600 lines" / tests "510 lines" / JSON "540 lines" | **627** / **365** / **539** (verified at Mission 4 commit) | amended in `mission-4-change-manifest.json` |
| Manifest: `status: "committed-locally, no push"` / `final_commit_sha: null` | published + `final_commit_sha: 231d32f7…` | amended in `mission-4-change-manifest.json` |
| duplicated counts "15 groups / 19 extra records" / "same project 14 groups" | **14 groups / 17 extra records** / NASA 1 + APILayer sponsor 1 + cross-category 12 | amended in `catalog-quality-model.md`, `remaining-gaps-and-next-roadmap.md` |
| MCP install finding (M4-MCP-NO-INSTALL): catalog_ids lost in the historical register | 14 catalog_ids retained (preserved in corrected register) | `findings-register.json` (remediated) |
| Headline duplicates prose (43 findings) in the manifest's JSON summary | 42 analyzer-derived (corrected) | documented in `findings-register.json` |

## Historical artifacts — intentionally NOT rewritten (frozen evidence)

- `research/mission-4/audit-package/**` — byte-identical to the published evidence (SHA-256 verified at remediation start; hashes re-verified at remediation end).
- `research/mission-4/findings-register.json` — the historical register (50 findings, superseded by the remediated 49-finding register; preserved as evidence).
- `research/mission-4/intelligence-analysis.json` — the historical machine-readable analysis (frozen; superseded by `reconciled-intelligence-summary.json`).
- `research/mission-4/mission-4-change-manifest.json` — corrected only for stale metadata claims (line counts, publication status, final_commit_sha); the historical change log remains intact.

## Corrected GIT-METADATA (documenting, not rewriting)

The audit package's `GIT-METADATA.txt` states remote `arena/d62caac2-public-apis = 26605f70…` (Mission 1 baseline) — stale at publish time and now additionally stale: the actual remote after the authorized publish-fast-forward is `2184eda2f43b86fd6df0f32db6aea4ac4073ae0c`. The file is frozen; the corrected state is documented here and in the executive report.

## Reproduction instructions (corrected — dependency install included)

Historical audit-package commands omit dependency installation. Exact, current, re-runnable reproduction (from the repository root):

```bash
# dependencies (pinned in .github/workflows/research_branch.yml)
python3 -m pip install "jsonschema==4.26.0" "requests==2.34.2"

# analyzer tests (85 tests) + full unit suite (172 tests)
cd scripts && python3 -m unittest tests.test_mission4_intelligence_analyzer -v
cd scripts && python3 -m unittest discover tests/

# remediated analyzer — machine-readable summary (deterministic)
python3 research/scripts/mission4_intelligence_analyzer.py --summary \
    > research/mission-4-remediation/reconciled-intelligence-summary.json

# findings register — deterministic regeneration
python3 research/scripts/generate_findings_register.py

# bundle determinism gate (needs full git history — fetch-depth: 0 in CI)
python3 research/scripts/generate_runtime_bundle.py --check

# 53-check runtime validator — expect "53 passed, 0 failed"
python3 research/scripts/validate_runtime_bundle.py

# schema validation — expect "7 passed, 0 failed"
python3 research/scripts/test_schema_validation.py

# research audit — expect "PASS=52 WARN=3 FAIL=0"
python3 research/scripts/audit_research_data.py

# format validator — exit 1 (72 findings; honest, documented)
python3 scripts/validate/format.py README.md

# duplicate-link checker — exit 1 (3 errors + 19 warnings; honest, documented)
python3 scripts/validate/links.py README.md --only_duplicate_links_checker
```
