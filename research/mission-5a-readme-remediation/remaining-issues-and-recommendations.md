# Remaining Issues and Recommendations

Honest accounting of what remains unresolved or intentionally out of scope for this remediation.

## 1. README-vs-inventory parity (documented, expected, bounded)

- The committed, protected inventory (`research/api-catalog/api-inventory.json`) reports `total_entries=2813` (unique names 2786). The remediated README contains `2812` standard entries (unique names 2785) after the genuine dedup of the DownStatus/isitdownstatus duplicate.
- The README static gates (format + duplicate-link) PASS. The CI **catalog-structure** job (README extraction vs committed inventory) is expected to fail on the exact same counts until the inventory is regenerated.
- This is **not** an error: the protected inventory was intentionally NOT regenerated (Mission 1–4 protected-artifact rule; inventories must not be modified).
- **Recommendation:** on the next authorized inventory refresh, run `python research/scripts/extract_catalog.py README.md` (after the remediation commits are reviewed and the README state is final) to regenerate `api-inventory.json/csv`, `mcp-inventory.json/csv`, and `verification-status.json`; verify `research/arena-integration/public-apis-runtime-bundle.json --check` still passes; then commit the inventory change as a separate, explicitly authorized commit. Note: the runtime bundle is CHECKSUM-pinned to the source inventories, so regenerating the inventory WILL change the bundle and require a re-issue of the Mission 4 evidence — do not regenerate inventory and bundle casually.

## 2. Duplicate-classification validator change — review required

- `scripts/validate/links.py` was corrected to classify same-section/same-normalized-name groups as genuine duplicates (error) and all other same-URL groups as warnings. This resolved the 2 defective error groups that contradict the protected Mission 4 register decision (documented-not-fixed).
- A reviewer should confirm: no findings are suppressed (they become warnings with descriptive reasons), genuine duplicates still exit 1, and the corrected rule is not a bypass for APILayer/standard sections (it is name-identity-based, not section-based).
- The unit tests for the corrected behaviour are in `scripts/tests/test_validate_links_sections.py`.

## 3. NASA / NASA InSight and the 5-product suite URL — no per-product URLs

- The 5-suite group (Checkiday, Smart Image Enhancement, Bank Data, Tax Data, Image Upload) and the NASA/NASA InSight pair share documented landing-page URLs. README-level fixes such as inventing per-product URLs are forbidden (no verified per-product URLs exist in this repo). These remain valid, documented, informational entries.
- **Recommendation:** if the team wants per-product URLs for `apilayer.com/developers/suite` products, they must be sourced from verified per-product documentation, not fabricated.

## 4. 19 pre-existing warnings (unchanged, intentionally preserved)

All 19 pre-existing warnings (8 APILayer featured echoes, 8 MCP dual-listings, 3 cross-section re-listings) are legitimate by repo design and intentionally preserved as informational warnings. They do not affect the gate (exit 0).

## 5. Description-policy drift vs the committed inventory

- The remediated README trims 13 descriptions to ≤100 chars and rewords 1 (Zennet). The committed inventory keeps the original description texts (intentionally, as protected artifacts). The bundle (which is byte-pinned to the committed inventory) is therefore unaffected.
- Recommendation: include the 13 description trims + 1 rewording in the next inventory refresh (out of scope here).

## 6. CI status — NOT green-claimed

- Remote CI has not been run (no push authorized for this mission). The Mission 4 remediation correctly documented that `README static checks` was red at the baseline; it should now pass once this remediation is pushed, but only after a later authorized push. Do not claim CI is green based only on local tests.

## 7. The original workspace isolation note

- `/home/user/public-apis` was left untouched (verified; it is read-only from the mission's perspective). It holds uncommitted local modifications to `scripts/validate/format.py`, `scripts/validate/links.py`, `scripts/requirements.txt` and untracked `research/`/`.github/workflows/research_branch.yml`/test files — a residual local state from earlier work in this sandbox that is NOT part of this remediation. It was not modified, reverted, committed, or pushed.

## 8. No other open issues

- All 30 alphabetical violations fixed and verified (validator: 0 findings).
- All 13 APILayer findings fixed (spacing, URL space, 2 descriptions) — verified by `check_apilayer_entry` per row.
- All 24 standard-entry formatting findings fixed (13 description trims + 1 rewording + 4 `…API` title fixes + 1 period-trailing fix + 2 backticked-cell fixes + 1 padded-row fix + 1 6th-column removal).
- All 5 extra-column findings fixed (4 Postman-column removals + 1 spurious `No` cell removal).
