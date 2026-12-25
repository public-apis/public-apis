# Repository Overview — public-apis

**Source:** https://github.com/public-apis/public-apis (upstream, read-only reference)
**Fork:** https://github.com/MrSalimzadeh/public-apis (write workspace; no content modified during research)
**Verification date:** 2026-12-25
**Evidence classification:** VERIFIED (repository metadata via `gh`, file inspection via filesystem)

---

## What the repository is

`public-apis` is a single-page community directory of "free APIs" curated by the
community and a small set of API vendors (principally APILayer). It is not a
service of its own and does not host any API — it is a curated catalog of external
API services, published as a 3,400+-line Markdown README.

- **Purpose:** give developers a single, crowd-sourced list of public/free-tier APIs across 51 categories, plus a separate section for MCP (Model Context Protocol) servers.
- **Scale (VERIFIED, 2026-12-25, structural parse — see `verification-status.json`):**
  - 51 API-category sections (+ the APILayer featured section)
  - 2,813 API-row entries total (2,802 standard + 11 APILayer featured rows)
  - 2,786 unique API names (27 names appear in more than one row, mostly APILayer↔main-category duplicates and same-name-different-URL collisions)
  - 106 MCP server entries
  - 52 category headers total (51 index categories + APILayer featured section)
- **Scale of the project:** 57,742 forks, 4,795 subscribers, 3,940 open issues (VERIFIED via `gh api repos/public-apis/public-apis`).
- **Created:** 2016-03-20. **Last push to upstream master:** 2026-12-21 (VERIFIED).

## Repository structure

```
public-apis/
├── README.md               3,417 lines — the entire catalog (one giant Markdown file)
├── LICENSE                 MIT (c) 2022 public-apis
├── CONTRIBUTING.md         Contribution/format rules, including MCP server format
├── .gitignore              Python-oriented ignore rules (standard boilerplate)
├── .gitattributes          `* text=auto` + export-ignore for .github, /build, .travis.yml, README.md
├── .github/
│   ├── ISSUE_TEMPLATE.md   "Open a PR instead"
│   ├── PULL_REQUEST_TEMPLATE.md  PR checklist for format compliance
│   ├── assets/*.png        Sponsored banner / sponsors logos
│   ├── cs1586-APILayerLogoUpdate2022-LJ_v2-HighRes.png   APILayer sponsor logo
│   └── workflows/
│       ├── test_of_push_and_pull.yml    Format + PR validation + duplicate-link check on push
│       ├── test_of_validate_package.yml  Runs unit tests on push/PR
│       └── validate_links.yml            Daily full link-liveness sweep (cron + dispatch)
└── scripts/
    ├── github_pull_request.sh   Fetches the PR diff, validates added links only
    ├── requirements.txt       5 pinned dependencies (certifi, charset-normalizer, idna, requests, urllib3)
    ├── README.md              Script usage documentation
    ├── validate/
    │   ├── __init__.py        Re-exports format + links
    │   ├── format.py          Markdown-format validator (categories, columns, alphabetical order, description/auth/https/cors checks)
    │   └── links.py           Link extractor + duplicate-link check + HTTP liveness checker (with Cloudflare-protection heuristics)
    └── tests/
        ├── __init__.py
        ├── test_validate_format.py   20+ unit tests for the format validator
        └── test_validate_links.py    Unit tests for the link checker
```

There are **no** data files, JSON catalogs, generated artifacts, schemas, or
versioned release artifacts. The catalog's only machine-readable form is the
README table itself — the "database" is the document.

## Strengths

- **Single source of truth.** One readable artifact covers ~2,800 APIs and 106 MCP servers; the Index provides navigation.
- **Minimal dependency surface.** Just `requests` and its transitive deps; validator and tests are standard library.
- **Deterministic validation.** The format validator enforces column counts, alphabetical ordering, minimum entries per category (≥3), and field-level rules.
- **Two-layer link validation.** PR-time validation of *added* links only; a separate daily cron sweeps all links.
- **MCP section is separate and honest.** MCP entries use a different format (transport/auth/install instead of HTTPS/CORS) — the repo acknowledges that MCP is not the same kind of thing as a REST API.
- **Active community.** 57,742 forks; single-entry PRs merge daily; CI enforces quality gates.

## Weaknesses

- **The README is a monolith.** At ~3,400 lines it is hard to review, diff, and merge; large PRs are rejected implicitly in favor of tiny one-line additions.
- **No structured data.** No JSON/CSV/database; every downstream consumer must re-parse the Markdown.
- **No API metadata beyond name/description/auth/https/cors.** No pricing, rate-limit, quota, SDK, versioning, health status, endpoint documentation, or security info. The mission's request for richer metadata cannot be satisfied from the source alone.
- **Validation is fragile and admits known bugs.** See `validation-analysis.md` — duplicate category headings silently overwrite earlier entries (open issue #10623), the PR link validator can miss redirects/host quirks (#10556), a dead failure branch exists (#10557).
- **No liveness semantics.** The link checker tests HTTP reachability of the *URL*, not the API's actual endpoints. A 200 on a homepage says nothing about the API being functional.
- **Sponsored section is interleaved.** The APILayer featured section mixes marketing into the catalog, and several featured APIs (IPstack, Marketstack, etc.) are duplicated in main categories — flagged in `verification-status.json` as duplicate-named entries.
- **Fragile link validator.** Regex-based link extraction, single-threaded, 25 s timeout per link, no caching — the daily cron is slow and noisy (known false positives for Cloudflare-protected sites).
- **Shallow upstream history in this checkout** (the local clone is shallow, 1 upstream commit depth) — upstream history is best read through the GitHub API, which was used read-only.
- **Open issues are mostly junk.** 3,940 open issues, mostly joke/troll titles; only a handful are real engineering issues.

## Why it matters for Arena.ai

The catalog is the **most complete free-tier API directory available in one
artifact**. For Arena.ai it is:

1. A candidate **discovery/import source** for the Integration Center's API Marketplace (Phase G.1).
2. A reference for **category boundaries** — the 51 categories map directly to Arena.ai integration domains.
3. A **validation template** — its two-validator approach (format + links) is a natural starting pattern for the Integration Gateway's adapter registry.
4. A cautionary tale — its single-file design and regex validation are exactly the failure modes Arena.ai's catalog should avoid for a multi-user product.

**Recommendation:** do not treat the README as the source of truth for runtime
behavior. Import it into a structured Arena.ai catalog (see `research/api-catalog/`), enrich it with per-API metadata, and verify liveness independently.

## Licensing

- Repository: MIT (c) 2022 public-apis — readable, no copyleft concerns for content reuse.
- Individual listed APIs may have their own terms; Arena.ai must read each provider's terms before redistributing descriptions or docs.

See `licensing-analysis.md`.
