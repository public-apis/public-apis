# Scripts Analysis — public-apis

**Verification date:** 2026-12-25
**Evidence classification:** VERIFIED (source inspection of `scripts/validate/format.py`, `scripts/validate/links.py`, `scripts/github_pull_request.sh`, `scripts/requirements.txt`)

---

## scripts/validate/format.py — format validator

### What it does

Reads a Markdown file (default README.md) and enforces structural rules per
`### Category` section and per row:

| Rule | Implementation |
|---|---|
| Title uses `[TITLE](LINK)` syntax | `link_re = re.compile('\[(.+)\]\((http.*)\)')` (match against first segment) |
| Title does not end with ` API` | `title.upper().endswith(' API')` → error |
| Description starts with capital letter | `description[0].upper() != first_char` → error |
| Description does not end with punctuation | `punctuation.replace('()', '')` (intentional allowance for ")") |
| Description ≤ 100 characters | `desc_length > max_description_length` → error |
| Auth in allowed set | `auth_keys = ['apiKey', 'OAuth', 'X-Mashape-Key', 'User-Agent', 'No']`; non-`No` must be wrapped in backticks |
| HTTPS in {Yes, No} | `https_keys = ['Yes', 'No']` |
| CORS in {Yes, No, Unknown} | `cors_keys = ['Yes', 'No', 'Unknown']` |
| ≥ 3 entries per category | `min_entries_per_category = 3` |
| Alphabetical ordering | `check_alphabetical_order` compares `sorted(api_list) != api_list` (case-insensitive via `.upper()`) |
| Every `###` category exists in `## Index` | naive `\*\s\[(.*)\]` regex on Index lines |
| Column count == 5 | `segments = line.split('|')[1:-1]`; error if `< num_segments` (5) |
| Each segment starts/ends with exactly 1 space | strict string-length check |

### How it works (control flow)

1. `get_categories_content` walks lines; on `### ` it opens a new category; on
   `| ` rows that match the title-link regex it appends the upper-cased title.
   Used only for alphabetical-order checking.
2. `check_file_format` walks lines again;
   - On `### ` → checks the header exists in the Index list and records the
     category state; at the next `### ` it checks the minimum-entries rule.
   - On `| ` rows → verifies 5 segments, padding rules, then calls
     `check_entry` for per-field errors.
3. `main` reads the file, calls `check_file_format`, prints all error
   messages, exits 1 if any errors exist.

### Dependencies

- `re`, `sys`, `string`, `typing` — standard library only.
- No network access. (Format validation is purely structural.)

### What depends on it

- CI: `test_of_push_and_pull.yml` (always), the fork's `validate_links.yml`
  (never — link validation is a separate script).
- Local contributors: the PR template lists format compliance as a checklist item.

### Maintained?

Yes — last functional change was the MCP-section addition in early 2026
(commit `48c3fcf`, 2026-12). The fork's `dependabot/pip/scripts/certifi-2022.12.7`
branch shows the dependency drift. Active issue queue confirms the validator
is actively watched.

### Limitations

- **Duplicate-heading bug** (issue #10623): duplicate `### Category` headers
  silently overwrite earlier entries and suppress alphabetical-order errors.
- **No MCP-section coverage**: the MCP table has a different column structure
  (Name | Description | Auth | Transport | Install) and is never validated.
- **No APILayer-section coverage**: the APILayer featured section uses a
  3-column format (`API | Description | Call this API`) and is never validated.
- **Naive Index check**: order-insensitive, exact-match on `## Index` lines;
  catches only missing categories, not wrong order.
- **Case-insensitive alphabetical check**: `[Cat]` vs `[cat]` compare equal;
  this is fine for display names but does not detect mismatched casing in the
  README.
- **No endpoint validation**: does not verify that the URL of an entry is the
  same as the URL in its` Index.
- **No database of valid values**: the auth/HTTPS/CORS sets are hardcoded.

### Arena.ai relevance

The authoring discipline of this validator is the pattern Arena.ai should
adopt for the Integration Center's registry (see `automation-opportunities.md`):
strict, fast, offline, structural validation at author time; loose, network-
dependent validation at sweep time.

---

## scripts/validate/links.py — link liveness validator

### What it does

- `find_links_in_text` — regex link extraction from a Markdown text (Index
  section only for README.md).
- `find_links_in_file` — extracts links only after the Index section marker
  `## Index` (so the README's header/footer marketing links are skipped).
- `check_duplicate_links` — exact-match duplicate detection (rstrip '/').
- `fake_user_agent` — random browser-ish User-Agent string.
- `get_host_from_link` — parses scheme/host/path/query/anchor.
- `has_cloudflare_protection` — 403/503 + Server=cloudflare + HTML flags.
- `check_if_link_is_working` — GET with 25 s timeout, `host` header set, random UA.
- `check_if_list_of_links_are_working` — sequential loop over all links.
- `start_links_working_checker` — prints error list and exits 1 if any link fails.

### Known bugs (verified from source + upstream issues)

- Issue #10556: read timeouts and host parsing are conflated ("ERR:TMO" is
  raised for any timeout, not specifically read timeouts).
- Issue #10557: the `$?` check after `github_pull_request.sh` is dead code.
- No retries, no caching, no parallelism. ~2,800 links × sequential × up to
  25 s timeout means the daily cron can run for hours.
- No HTTPS enforcement — links with any scheme are checked.
- Cloudflare detection is a heuristic with 403/503 + content flags; real
  errors with Server=cloudflare can be misclassified as "working".

### Arena.ai relevance

The link-liveness checker should not be adopted verbatim for Arena.ai. A
structured catalog with per-entry health status is the right answer — see
`automation-opportunities.md`.

---

## scripts/github_pull_request.sh — PR-time link validator

### What it does

1. Validates arguments (repo, PR number, filename).
2. `cd $GITHUB_WORKSPACE`.
3. Fetches the PR diff from
   `https://patch-diff.githubusercontent.com/raw/<repo>/pull/<n>.diff`.
4. Extracts added lines (`cat diff.txt | egrep "\+" > additions.txt`).
5. Runs `links.py additions.txt` (link-only check; no duplicate-check — that's
   the push-side workflow's job).
6. Prints pass/fail and exits non-zero on failure.

### Weak spots

- `set -e` makes the trailing `$?` check dead code (issue #10557).
- No timeout on the `curl` call.
- No diff-size guard — a 2,000-line diff would make the PR gate unusably slow.
- The link checker will attempt every added link — including the ones that are
  marketing links, not real API URLs.
- Hardcoded `https` scheme in `DUMMY_SCHEME` — works for the repo's GitHub
  Cloudflare endpoint but is brittle.

### Arena.ai relevance

PR-time link validation is the right pattern. In Arena.ai this pattern moves
into the adapter registry CI: every new adapter entry must pass a format +
liveness check, and the duplicate-link check is push-time.

---

## scripts/requirements.txt

| Package | Pin | Concern |
|---|---|---|
| `certifi` | `==2021.10.8` | ~5 years old; open dependabot PR on the fork |
| `charset-normalizer` | `==2.0.10` | ~5 years old |
| `idna` | `==3.3` | 2020-era |
| `requests` | `>=2.32.4` | Current |
| `urllib3` | `==1.26.8` | ~5 years old; incompatible with current `requests` |

**Inconsistency:** `requests>=2.32.4` (current) with `urllib3==1.26.8` (2021)
are pinned to different eras. The fork's dependabot PR addresses `certifi` only.

### Arena.ai relevance

For any Arena.ai validator, pin coherently: `requests` + matching
`urllib3`/`certifi`. Avoid the 2021-era pins.
