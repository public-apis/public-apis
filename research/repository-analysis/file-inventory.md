# File Inventory — public-apis

**Verification date:** 2026-12-25
**Evidence classification:** VERIFIED (file tree from `find`, content from `cat`)

Every file in the upstream repository, classified by what it does, why it
exists, and how it relates to Arena.ai.

---

## Root files

### `README.md` (3,417 lines)
- **What it does:** The entire catalog. Contains the APILayer featured section,
  the MCP Servers section, the `## Index`, 51 API category sections, and
  `## License`.
- **Why it exists:** It is the only published artifact of the project; the Index
  navigation makes it usable by humans.
- **Technical notes:** ~2,813 API rows + 106 MCP rows. Duplicates across
  categories exist (27 duplicate names). Entry format is rigid (5 columns); MCP
  format (5 columns, different semantics) is not covered by the format validator.
- **Limitations:** No structured data; no pricing; no rate limits; no health
  status; no API versions; no endpoints; no SDKs.
- **Arena.ai relevance:** **Primary discovery source.** The catalog is the best
  free-tier API directory available. Must be imported into a structured Arena.ai
  catalog with enrichment (schema and metadata from `schema.md`/`schema.json`).

### `LICENSE`
- **What it does:** MIT License, copyright 2022 public-apis.
- **Why it exists:** Grants reuse of the repository content.
- **Limitations:** The repository content is free to reuse, but the listed
  APIs' own terms are not in this file — Arena.ai must check each provider's
  terms before redistribution.

### `CONTRIBUTING.md`
- **What it does:** Publishing rules: the entry format, the auth/HTTPS/CORS
  accepted values, the minimum entries per category, the Postman-collection
  requirement, and the MCP-server format.
- **Why it exists:** Keeps contributions uniform and machine-checkable.
- **Limitations:** The format rules are the binding contract — the validator
  enforces them; drift between CONTRIBUTING.md and the validator would be a
  silent failure mode (none observed today; the PR template explicitly checks
  format compliance).
- **Arena.ai relevance:** The contributor checklist in `.github/PULL_REQUEST_TEMPLATE.md`
  is a useful template for Arena.ai's integration-PR quality gate.

### `.gitignore`
- **What it does:** Standard Python ignore boilerplate (~180 lines): caches,
  virtualenvs, build artifacts, Django/Flask-specific paths.
- **Why it exists:** Prevents junk files from being committed.
- **Note:** Ignores `research/` artifacts are not covered here (during this
  mission, the research directory is intended to be committed).

### `.gitattributes`
- **What it does:** `* text=auto` and export-ignore rules for `.github`, `/build`,
  `.travis.yml`, `README.md`.
- **Note:** Exporting the repo (e.g., to a documentation site) will strip README.md — a deliberate choice.

## `.github/`

### `ISSUE_TEMPLATE.md`
- **What it does:** Points contributors to pull requests instead of issues.
- **Why it exists:** The repo does not use the issue tracker for content
  submissions; PRs are the intended channel.

### `PULL_REQUEST_TEMPLATE.md`
- **What it does:** PR quality checklist: format, alphabetization, description
  length ≤100, no trailing punctuation, segment spacing, marketing refusal,
  minimum-entries rule, single-commit squash.
- **Arena.ai relevance:** Direct template for Arena.ai's "Integration PR" gate.

### `assets/`
- **What it does:** Marketing assets (banner, sponsor logos). Not used by
  tooling; rendered by the README.

### `workflows/test_of_push_and_pull.yml`
- **What it does:** Runs on push/PR to master: `format.py`, then (on PR) the
  PR-diff link validator; (on push) duplicate-link check.

### `workflows/test_of_validate_package.yml`
- **What it does:** Runs on push/PR to master: unit test suite.

### `workflows/validate_links.yml`
- **What it does:** Daily full-link sweep; cron `0 0 * * *` + manual dispatch.

## `scripts/`

### `requirements.txt`
- **What it does:** Five pinned dependencies (`requests>=2.32.4`, plus pinned
  `certifi==2021.10.8`, `charset-normalizer==2.0.10`, `idna==3.3`,
  `urllib3==1.26.8`).
- **Concern:** `urllib3` and `certifi` are pinned ~5 years old while `requests`
  is current — inconsistent. The fork has an open dependabot PR for certifi only.

### `github_pull_request.sh`
- **What it does:** Fetches the PR diff, extracts added lines, runs the link
  checker on just those additions.
- **Weak spots:** Dead `$?` branch under `set -e`; no diff-size guard.
- **Arena.ai relevance:** PR-time link check is the right pattern for Arena.ai's
  adapter/registry registry-entry gate.

### `validate/format.py`
- **What it does:** Format validator for the main API table (see `architecture.md`).
- **Weak spots:** Regex-free but brittle; doesn't cover MCP section or APILayer
  featured section; duplicate-heading bug; naive Index parsing.
- **Arena.ai relevance:** The **two-layer validation pattern** (fast PR-time
  gate + slow daily sweep) is a pattern worth adopting with retries, caching,
  and a status dashboard.

### `validate/links.py`
- **What it does:** Link extraction, duplicate check, HTTP liveness check with
  Cloudflare heuristics and random browser-ish User-Agent.
- **Weak spots:** Sequential, 25 s/link timeout, heuristic Cloudflare match,
  naive duplicate comparison (exact match, trailing-slash normalized).
- **Arena.ai relevance:** Arena.ai should not inline this; it should build its
  own health checker with retries, caching, per-link status, and structured
  results (see `automation-opportunities.md`).

### `tests/test_validate_format.py` / `tests/test_validate_links.py`
- **What it does:** Unit tests for the validator and link-checker.
- **Coverage:** Good for validator logic; no integration test against the live
  README.

### `scripts/README.md`
- **What it does:** Script usage documentation (install, run, test).

## Not present

- No data files (no JSON, YAML, or CSV catalogs).
- No release/tag artifacts.
- No changelog.
- No API schemas (OpenAPI/JSON Schema/GraphQL SDL).
- No per-API metadata (pricing, quotas, SDK, rate limits).
- No security/privacy documentation.
- No automated MCP-server validation.
- No structured categories, no dependency graph, no release automation.

## Arena.ai relevance of the file inventory

Every missing file above is an opportunity for Arena.ai's Integration Center
(Phase G):
- Structured catalog: `research/api-catalog/api-inventory.{json,csv}` — done.
- Schema for future enrichment: `research/api-catalog/schema.json` — done.
- Validation scripts: `research/scripts/extract_catalog.py` — done.
- Per-category deep dives: `research/api-catalog/categories/*.md` — in progress.
