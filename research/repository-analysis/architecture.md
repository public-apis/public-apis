# Architecture — public-apis

**Verification date:** 2026-12-25
**Evidence classification:** VERIFIED (source inspection of `scripts/validate/format.py` and `scripts/validate/links.py`, workflow files, and git history)

---

## 1. Shape of the system

```
                    ┌─────────────────────────────────────────────┐
                    │                 README.md                     │
                    │  (the "data model" — 51 categories + MCP)    │
                    └─────────────────────────────────────────────┘
                                   │
        ┌──────────────────────────┼──────────────────────────────┐
        │                          │                               │
┌───────▼────────┐      ┌──────────▼──────────┐     ┌───────────────▼────────┐
│ format.py      │      │ links.py            │     │ github_pull_request.sh │
│ (structure)    │      │ (liveness + dupes)  │     │ (PR-time link check)   │
└───────┬────────┘      └──────────┬──────────┘     └───────────────┬────────┘
        │                          │                               │
        ▼                          ▼                               ▼
  Validate columns,       Extract links from index,      Fetch PR diff via API,
  ordering, min count,    check duplicates, resolve     validate only the added
  field rules for every   liveness with fake UA +       links
  entry                   Cloudflare heuristics
        │                          │                               │
        ▼                          ▼                               ▼
┌──────────────────────────────────────────────────────────────────────────────┐
│                     GitHub Actions (push / PR / cron)                          │
│   test_of_push_and_pull.yml  ·  test_of_validate_package.yml  ·  validate_links.yml │
└──────────────────────────────────────────────────────────────────────────────┘
```

The repository has **no server, no database, no API, no build pipeline, no
release process**. It is a plain static artifact plus a CI gate.

## 2. The validator package (`scripts/validate/`)

### format.py — structural/format validation

Responsibilities:
- Parses the Markdown table rows under `### <Category>` headings.
- Checks per-row: title link syntax (`[TITLE](URL)`), no trailing " API" in the
  title, description length ≤ 100 chars, first char capitalized, no trailing
  punctuation, auth in the allowed set (`apiKey`, `OAuth`, `X-Mashape-Key`,
  `No`, `User-Agent`), HTTPS in {Yes, No}, CORS in {Yes, No, Unknown}.
- Checks per-file:
  - Alphabetical ordering of entries within each category (case-insensitive, upper-cased for comparison via `.upper()`).
  - Minimum 3 entries per category.
  - Each `###` category header exists in the `## Index` list.
  - Column count == 5 (`API | Description | Auth | HTTPS | CORS`).
  - Every segment padded with exactly one space on each side.

Known weak spots (VERIFIED by reading the source and upstream issues):
- `get_categories_content` keys categories by heading text; **duplicate
  headings silently overwrite earlier entries and suppress alphabetical-order
  errors** (open issue #10623 — this is a live bug affecting the current upstream).
- The header-based category assignment means rows before the first `###` are
  never checked.
- The `Index` check uses a naive regex `\*\s\[(.*)\]` — order-insensitive.
- `check_entry` requires ≥5 segments; APILayer featured rows (3 columns) and
  MCP rows (different schema) are **not validated by this tool** — the tool
  was designed for the main API table only.

### links.py — liveness validation

Responsibilities:
- `find_links_in_text` — regex link extraction from Markdown.
- `check_duplicate_links` — exact-match duplicate detection (rstrip('/')).
- `check_if_link_is_working` — HTTP GET, 25 s timeout, random browser-ish
  `User-Agent`, host header set to the target host, with Cloudflare-protection
  heuristics for 403/503 responses.
- `start_links_working_checker` — sequential loop over all links, exits 1 on any error.

Known weak spots (VERIFIED from source + issues #10555/#10556/#10557):
- Single-threaded; ~2,800 links × 25 s timeout is unusable in practice — the
  daily cron depends on it anyway.
- Cloudflare detection is heuristic (403 + server header + HTML content
  flags) and can misclassify real errors.
- Read timeouts and redirects are conflated ("ERR:TMO" vs "ERR:TMR").
- Duplicate-link detection uses exact URL match; the same API linked through
  two different URL schemes (e.g. `http://jsonplaceholder.typicode.com/` vs
  `https://jsonplaceholder.typicode.com`) is invisible to this check.

### tests/ — unit tests for the validator

`test_validate_format.py` — 20+ tests covering title/description/auth/https/cors
checkers, alphabetical ordering, minimum entries, and segment-spacing rules.
`test_validate_links.py` — 6 tests covering link extraction, duplicates, host
parsing, Cloudflare heuristic.

Coverage is good for the validator's own logic but **not for the validator's
interaction with real README content** (no integration test against the live
catalog).

## 3. GitHub Actions workflows

| Workflow | Trigger | Steps |
|---|---|---|
| `test_of_push_and_pull.yml` | push to master; PRs to master | checkout → setup-python 3.12 → install deps → `format.py README.md` → (PR only) `github_pull_request.sh` → (push only) duplicate-link check |
| `test_of_validate_package.yml` | push to master; PRs to master | checkout → setup-python 3.12 → install deps → `python -m unittest discover tests/ --verbose` |
| `validate_links.yml` | `workflow_dispatch` + cron `0 0 * * *` | checkout → setup-python 3.12 → install deps → full link validation on README.md |

All three workflows use `ubuntu-latest`, `actions/checkout@v4`,
`actions/setup-python@v5`, python 3.12.

**CI gap:** the daily link-sweep will fail whenever any of ~2,800 links is
transiently unreachable; there is no retry, no caching, no allowlist, no
per-link status tracker. Failures have no automatic triage — issues are created
manually.

## 4. github_pull_request.sh

Fetches a PR's diff via `https://patch-diff.githubusercontent.com/raw/<repo>/pull/<n>.diff`,
emits added lines to `additions.txt`, then runs `links.py additions.txt`
(link-only validation, no duplicate-check). It exits non-zero if any added link
is unreachable.

**Known weak spots (verified from source + issue #10557):**
- The `if [[ $? != 0 ]]` check after a `set -e` script is dead code — under
  `set -e` a non-zero python exit would already abort; the branch is unreached.
- No timeout handling, no diff-truncation guard — a huge diff would make the
  validator unusably slow.
- It does not verify the PR's format compliance beyond link validity — that
  is delegated to `format.py` in the same workflow.

## 5. Localization of the MCP section

The MCP section (`## MCP Servers`, lines 49–166 of README.md) is **not** covered
by `format.py`. It has its own format (Name | Description | Auth | Transport |
Install), documented in CONTRIBUTING.md, but the validator's `get_categories_content`
and `check_file_format` do not treat it specially. In practice, the upper half
of the Index (categories) goes through format validation and the MCP section
goes unchecked.

## 6. Dependencies

| Package | Version | Purpose |
|---|---|---|
| `requests` | ≥2.32.4 | HTTP GET for liveness checks |
| `certifi` | 2021.10.8 (pinned) | CA bundle |
| `charset-normalizer` | 2.0.10 (pinned) | HTTP charset detection |
| `idna` | 3.3 (pinned) | Internationalized-domain name handling |
| `urllib3` | 1.26.8 (pinned) | HTTP transport |

**Concern:** `urllib3` and `certifi` are pinned to 2021-era versions even though
`requests` is ≥2.32.4 — a dependency inconsistency inherited from a Python-
2.7-era requirements file (VERIFIED by reading `scripts/requirements.txt`). The
dependabot branch `dependabot/pip/scripts/certifi-2022.12.7` (open on the fork)
is evidence that this drift is known.

## 7. Why this architecture matters for Arena.ai

- **Don't replicate the single-file, regex-parsed approach for a multi-product
  catalog.** Arena.ai needs a structured, versioned catalog with queryable
  schema and per-entry health status.
- **Do adopt the two-layer validation pattern** (fast PR-time gate + slow daily
  sweep), but with retries, caching, allowlists, and dashboards instead of exit
  codes.
- **Do separate MCP entries from REST API entries** — different format, different
  semantics, different validation.

See `data-quality.md`, `schema-analysis.md`, `automation-opportunities.md`.
