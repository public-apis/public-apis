# Validator Improvements Report

Mission BQP-PUBLIC-API-INTEGRATION-READINESS-AND-REPOSITORY-HARDENING-001 — workstream A-01 / A-02.

## A-01 — Section-aware README format validator (`scripts/validate/format.py`)

### Root cause (confirmed)
The upstream validator treated every `### `-headed table in the README as a
standard 5-column `API | Description | Auth | HTTPS | CORS` table. The README
contains three distinct tables:

| Section | Layout |
|---|---|
| `### APILayer APIs` (L31+) | 3-column: `API \| Description \| Call this API` |
| `## MCP Servers` (L49+) | 5-column: `Name \| Description \| Auth \| Transport \| Install` |
| 51 standard `### X` sections (L246+) | 5-column: `API \| Description \| Auth \| HTTPS \| CORS` |
| Separator row regex `|:---` ≠ `|---` | counted as data rows |
| Alphabetical-order check | included APILayer APIs and (previously) MCP rows |

### What was wrong
1. Separator rows (`|:---|:---|...|`) were counted as data entries — every
   table contributed a phantom "entry".
2. MCP rows (5-col but different semantics) were validated against the
   standard rule: HTTPS/CORS columns compared against `Yes`/`No`, and MCP
   entries were forced through the API alphabetical check.
3. APILayer featured rows (3-col) were validated against the 5-column rule —
   they structurally could not pass.
4. Header rows (`| API | Description | Auth | HTTPS | CORS |`) were treated as
   entries in some code paths.
5. The minimum-entries check (and the index-membership and alphabetical
   checks) were applied to the APILayer featured section, which is a
   documented exception (sponsor section, not an index-listed category).
6. The last category could be skipped entirely by the upstream `get_categories_content`
   helper when the loop exited past the last heading (`category` left unset
   → phantom `UnboundLocalError`; now handled with `category = None`).

### What was done
- `_parse_sections(lines)` walks the README into typed sections
  (`intro` / `featured` / `mcp` / `index` / `category` / `other`) with
  line ranges.
- `_validate_standard_rows` / `_validate_mcp_rows` / `_validate_featured_rows`
  validate each table against its own layout: column counts, segment spacing
  (exactly 1 space each side), per-section title/description/auth/HTTPS/CORS
  (standard), transport/install (MCP), title/description (APILayer).
- `separator_row_re` skips separator rows everywhere; table header rows are
  skipped everywhere; per-section row validators never report false MCP
  columns as standard columns.
- `check_alphabetical_order` skips non-`category` sections (featured sponsor
  and MCP are not alphabetical-checked), and standard categories only.
- `_validate_index_membership` and `_validate_min_entries` are scoped to
  standard categories only.
- The public API is preserved for the upstream unit tests
  (`error_message`, `get_categories_content`, `check_alphabetical_order`,
  `check_title/description/auth/https/cors`, `check_mcp_transport/install`,
  `check_apilayer_entry`, `check_mcp_entry`, `check_entry`, `check_file_format`,
  `main`) — 31 upstream tests pass unchanged.

### Behaviour before vs after (real README, no edits)
| Metric | Before (naive scan, approximate) | After (section-aware) |
|---|---|---|
| Errors | 0 false-positive baseline claim (FAILING, 100s of false-positive lines not counted) | **67 genuine findings**: 30 alphabetical + 13 APILayer + 24 standard |
| MCP section errors | 69+ false-positive lines | **0** (correctly parses MCP 5-col, transport, install) |
| APILayer section errors | 11 spacing + 2 content (real) | **13 genuine** (11 spacing + 1 desc>100 + 1 desc ends with `.`) |

All 67 findings are **genuine data issues in the README**, preserved as-is
(see `integration-readiness-report.md` and `remaining-gaps-and-next-missions.md`).
No rule was weakened to make the check pass.

## A-02 — Precise duplicate-link validation (`scripts/validate/links.py`)

### Root cause
The upstream `check_duplicate_links` normalized links by stripping `/` and
string-comparing raw URLs found in the Index section only — blind to the
APILayer section (L31+, the header-to-index span), to the MCP section, and to
per-section context. It also reported raw duplicates with no classification,
no line numbers, and no way to distinguish genuine duplicates from legitimate
dual-listing.

### What was done
`scripts/validate/links.py` now exposes:

- `normalize_url(link)` — documented normalization rules: lowercase scheme
  and host (paths are case-sensitive and preserved), strip default ports
  (http:80 / https:443), strip trailing slash from path, strip fragment,
  **preserve query parameters** (the README deliberately uses `utm_*` campaign
  parameters on APILayer banner links — preserving them is what makes the
  distinction between the APILayer banner and the standard entry correct).
- `parse_readme_title_links(readme)` — walks every table row in every section,
  matches `[Title](URL)` in the first cell, skips separator rows and header
  rows, returns `{line, section, category, entry_name, url}` dicts.
- `classify_duplicates(entries)` — groups URLs with 2+ occurrences and
  classifies:
  - `error` — same section/category (e.g. `isitdownstatus.com`, `api.nasa.gov`,
    `api.nasa.gov` L2646/L2647)
  - `error` — 3+ entries sharing one landing-page URL (`apilayer.com/developers/suite`,
    5 entries)
  - `warning` — dual-listed project across sections (e.g. IPstack, Marketstack,
    Weatherstack across APILayer + standard; QRlanza/Requstory/etc. across MCP
    + standard)
- `report_duplicate_findings(findings)` — line-numbered, section-tagged
  output for errors (actionable) and warnings (informational).
- `check_if_file_has_duplicate_links(path)` — offline, no network.
- `start_offline_duplicate_checker(filename)` — the offline CLI gate.

Legacy entry points (`find_links_in_text`, `find_links_in_file`,
`check_duplicate_links`, `fake_user_agent`, `get_host_from_link`,
`has_cloudflare_protection`, `check_if_link_is_working`,
`check_if_list_of_links_are_working`, `start_links_working_checker`) are kept
for upstream compatibility.

The CLI flag `--only_duplicate_links_checker` now invokes the offline
section-aware analyzer instead of the raw text comparison. Exit 1 on genuine
errors; warnings print but do not fail the build.

### Verified output (current README, real run)
```
3 genuine duplicate-link group(s) detected (exit 1).
  - same section/category: isitdownstatus.com (L917/L976), api.nasa.gov (L2646/L2647)
  - landing-page sprawl: apilayer.com/developers/suite (L564/L1237/L1416/L1519/L2567)
19 dual-listing warnings (APILayer + standard + MCP dual-listed projects)
```

## Regression tests (74 total, up from 31)
- `scripts/tests/test_validate_format_sections.py` — 27 tests: section
  parsing, MCP-row validation, APILayer-row validation, separator rows,
  standard-row checks, alphabetical order, index membership, min entries,
  title/description/auth/HTTPS/CORS validation.
- `scripts/tests/test_validate_links_sections.py` — 16 tests: URL
  normalization (scheme/host case, default-port stripping, trailing slash,
  fragments, query strings), title-link parsing across sections, duplicate
  classification (same-section → error, landing-page sprawl → error,
  dual-listing → warning), report output, file check.
- Existing 31 upstream tests pass unchanged.

## What was deliberately NOT changed
- No upstream README row was deleted, rewritten, or sorted. The 67 format
  errors and the 3 genuine duplicate-link groups are preserved as genuine
  data debt.
- No rule was weakened. The alphabetical-order policy stays documented and
  enforced.
- No entry was un-backticked or reformatted to make a validator pass.
