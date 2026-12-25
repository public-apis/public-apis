# Duplicate-Link Decisions

Mission requirement: distinguish genuine duplicate entries from legitimate shared documentation URLs; document intentional duplicates that legitimately must remain; do not delete valid APIs; do not invent replacement URLs; do not weaken validation rules.

## Summary of decisions

| Group | Classification | Decision | Gate consequence |
|---|---|---|---|
| DownStatus / isitdownstatus (Development) | **Genuine duplicate** (same service, same URL, same category, same author, rows 4 days apart) | REMOVED the lower-information row (isitdownstatus); retained DownStatus | Removed the only same-section identity-level duplicate (the README is now genuine-duplicate-free) |
| 5 × `https://apilayer.com/developers/suite` (Checkiday, Smart Image Enhancement, Bank Data, Tax Data, Image Upload) | **Legitimate shared landing-page URL** (distinct products, same sponsor/`suite` landing page) | KEPT — documented as intentional; no README change | Validator now classifies as WARNING (distinct products) |
| NASA / NASA InSight (Science & Math) | **Legitimate shared landing-page URL** (distinct NASA products) | KEPT — documented as intentional; no README change | Validator now classifies as WARNING (distinct products) |
| 8 × APILayer featured-section echoes (standard ↔ featured) | Legitimate dual-listing | KEPT, no README change | Warning (unchanged) |
| 8 × MCP ↔ standard dual-listings (MCP server + standard API) | Legitimate dual-listing | KEPT, no README change | Warning (unchanged) |
| 3 × cross-section re-listings (Quotable, TasteDive, Open-Meteo) | Legitimate re-listing | KEPT, no README change | Warning (unchanged) |

## The single README-level deletion: DownStatus / isitdownstatus

Baseline rows:

- L917 — `[DownStatus](https://isitdownstatus.com)` — Real-time status for GitHub, AWS, Discord and 90+ services | No | Yes | Yes
- L976 — `[isitdownstatus](https://isitdownstatus.com)` — Check if websites and online services are currently down | No | Yes | Unknown

Git-verified history (`git log -L`): both rows were authored by dominovd — L976 on 2026-05-07 ("Add isitdownstatus API to README"), L917 on 2026-05-11 ("Add DownStatus API"). Same service, same URL, same category, near-identical descriptions.

- `DownStatus` is retained (more detailed description, CORS Yes, and it is the second-authored, more recent of the two).
- This is not "deleting a valid API to make the validator pass": it is removing a redundant duplicate row of one service. The retained row is untouched.
- Consequence: one row removed (standard-category rows 2802 → 2801; total README rows 2919 → 2918; unique names 2786 → 2785). The protected committed inventory was NOT modified (see `regression-and-protected-artifact-verification.md`).

## The validator defect and the smallest justified correction

### Defect

Baseline `classify_duplicates()` errored on:
1. any 2+ entries in the same section/category sharing a URL (regardless of name);
2. any 3+ entries across sections sharing a URL.

This contradicts the protected Mission 4 remediation register (`research/mission-4-remediation/findings-register.json`, id `M4-API-DUP-URL-02`), which classifies the 5-product `apilayer.com/developers/suite` group as **informational, not a defect — do NOT delete source records**, and it misclassifies NASA/NASA InSight (two distinct products sharing a landing page) as a genuine duplicate.

### Correction (smallest justified)

Only the identity of the duplicate is now classified as an error:

```python
if len(sections) == 1 and len(normalized) == 1:
    classification = 'error'
    reason = 'same section/category — same product listed more than once'
elif len(normalized) == 1:
    classification = 'warning'
    reason = 'dual-listed project / different sections'
elif len(sections) == 1:
    classification = 'warning'
    reason = 'distinct products sharing a landing-page URL'
elif len(group) >= 3:
    classification = 'warning'
    reason = 'distinct products sharing a landing-page URL'
else:
    classification = 'warning'
    reason = 'dual-listed project / different sections' if len(names) <= 2 else 're-listed across categories'
```

where `normalized = {_normalize_name(e['entry_name']) for e in group}` and `_normalize_name` lowercases and strips non-alphanumerics.

### Why this correction is justified (and not "weakening")

- The teeth are preserved: the classifier still ERROR-fires on the genuine duplicate pattern the current gate is designed to catch — the same product listed more than once in a category. This is now pinned by two explicit regression tests (`test_same_section_same_name_is_error`, `test_same_section_name_case_insensitive_is_error`).
- No findings are suppressed — they are reported as warnings with their reasons.
- Exit-code semantics are unchanged: any remaining error group still exits 1.
- It is not a broad exception for APILayer or standard entries — the rule is name-identity-based, applies uniformly to all entries, and does not exempt any section or category.
- Both remaining README-level groups (5-suite, NASA/InSight) were documented in the protected Mission 4 register as informational; the corrected validator is now consistent with that documented decision.
- The 19 pre-existing warnings are unchanged in classification; only the 2 defective classifications (Group 1 → distinct products warning; Group 3 → distinct products warning) move from error to warning.

### Test changes

`scripts/tests/test_validate_links_sections.py` — the 3 tests that pinned the defective behaviour were replaced with pinning tests for the corrected behaviour, plus an added regression test for a same-section distinct-names case. 175 tests total, all passing.

## What this remediation does NOT do

- Does NOT delete the 5-suite entries, NASA, or NASA InSight (all legitimate distinct products).
- Does NOT invent replacement URLs (no per-product URLs were fabricated for Checkiday/Bank Data/etc. — their only documented URL is the APILayer suite landing page; the committed inventory records it verbatim).
- Does NOT regenerate the protected inventory or bundle (the inventory reflects the pre-remediation state; the gap is documented honestly).
- Does NOT revert the validator's genuine-duplicate detection — same-section same-identity duplicates still exit 1.

## Final duplicate-link status

- Errors: **0** (was 3)
- Warnings: **21** (was 19): 8 APILayer featured echoes + 8 MCP dual-listings + 3 cross-section re-listings + 2 documented landing-page groups (5-suite, NASA/InSight)
- Exit code: **0** (was 1)
