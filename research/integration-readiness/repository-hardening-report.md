# Repository Hardening Report

Mission BQP-PUBLIC-API-INTEGRATION-READINESS-AND-REPOSITORY-HARDENING-001 — workstreams A-03 / B / F / H.

## Scope

Harden the repository itself — build/verification tooling, CI, dependency
pins, and the documented trust boundaries — without rewriting history,
deleting entries, or changing upstream semantics.

## Changes made

### 1. Branch-level CI (`.github/workflows/research_branch.yml`) — NEW

**Triggers:** `push` to `arena/d62caac2-public-apis`; `pull_request` to the
same branch or `master` (scoped by paths: README, scripts, research, the
workflow itself).

**Permissions:** `contents: read` (least privilege). No secrets are read or
exposed. No secrets are required for any job.

**Dependencies:** pinned
- `requests==2.34.2` (HTTP client — only required by the validator package)
- `jsonschema==4.26.0` (research bundle validation; Draft 2020-12)
- Python 3.12 via `actions/setup-python@v5` (pinned, cached)
- GitHub Actions checkout/setup-python pinned at stable major versions (`@v4`, `@v5`)

**Jobs:**

| Job | Purpose | Hard gate |
|---|---|---|
| `unittest` | Run the 74 unit tests under the QA venv | YES — exits non-zero on failure |
| `runtime-bundle` | `--check` fresh bundle vs committed (deterministic re-proof); 53-check validator; 7/7 schema tests; structural audit | YES — each step fails the job |
| `catalog-structure` | Independent README → extraction → counts must match the committed inventory (2,813 API / 106 MCP) | YES |
| `readme-static-checks` | `format.py README.md` (section-aware, 67 genuine findings → exits 1) + `links.py --only_duplicate_links_checker` (offline, 3 error groups → exits 1) | YES — fails on real data debt |

The last job is intentionally **non-green by design as of this mission**: the
README genuinely fails it (see `remaining-gaps-and-next-missions.md`). It is
a hard gate so the data debt cannot silently accumulate or be papered over.
Do not disable it or add `continue-on-error` to hide the debt.

**Upstream workflows** (`.github/workflows/test_of_push_and_pull.yml`,
`test_of_validate_package.yml`, `validate_links.yml`) are kept as-is and are
not branch-scoped; they continue to run on `master` only (out of mission
scope to change master-scoping or schedule).

### 2. Pinned dependencies (`scripts/requirements.txt`) — MODIFIED

Previously (stale pins, mixed ages):
```
certifi==2021.10.8
charset-normalizer==2.0.10
idna==3.3
requests>=2.32.4
urllib3==1.26.8
```

Now (mirrors the validated QA venv):
```
certifi==2026.11.20
charset-normalizer==3.5.3
idna==3.22
requests==2.34.2
urllib3==2.8.1
```

Loose `requests>=2.32.4` range removed in favour of a single verified pin.
`jsonschema==4.26.0` is deliberately NOT in `requirements.txt` (the validate
package does not import it) and is pinned separately in CI for the research
tooling jobs.

### 3. Section-aware format validator (`scripts/validate/format.py`) — MODIFIED
(see `validator-improvements-report.md`)

### 4. Section-aware duplicate-link checker (`scripts/validate/links.py`) — MODIFIED
(see `validator-improvements-report.md`)

### 5. Regression tests (`scripts/tests/`) — ADDED
27 tests for the format validator, 16 tests for the duplicate-link analyzer.
31 existing tests pass unchanged. Total 74/74 passing.

## What was NOT changed (by design)
- Upstream README content, source inventory data, CSV files, schema, bundle
  JSON, examples JSON — untouched. No entry deleted, rewritten, sorted, or
  "corrected".
- Upstream GitHub workflows (`test_of_push_and_pull.yml`,
  `test_of_validate_package.yml`, `validate_links.yml`) — unchanged.
- `.github/workflows/research_branch.yml` only ADDS branch-scoped checks; it
  does not replace upstream master-scoped workflows.
- `scripts/github_pull_request.sh` — NOT rewritten. It is a PR-diff network
  gate that downloads an attacker-influenced PR diff and runs outbound link
  validation against it (findings F-016/F-017). Rewriting or hardening it
  is out of scope here and is recorded as deferred work.
- Bundle JSON, schema, examples — untouched (mission C requires preserving the
  contract).

## Trust boundary (explicit)

- This repository is a **catalog-as-a-service source of truth** consumed by
  offline tooling and by the BQP integration via a **versioned, checksummed
  bundle** — not an execution engine.
- BATTLEGROUND QUANTUM PRIME consumes the bundle **offline** at build/import
  time. The bundle is consumed, not called. No app code executes README
  content.
- MCP Servers in this catalog are **documented claims, not verified
  transports, not tested installs, not executable servers**.
- `research/arena-integration/public-apis-runtime-bundle.json` has no public
  executable surface; no HTTP endpoint is run from this repository.
- No credentials, tokens, keys, or PII exist in this repository (verified
  by the deep-intelligence audit F-018; re-verified by this mission — see
  `security-and-provenance-improvements.md`).

## Risk statement

The changes introduce no secrets and no new runtime dependencies. The
validation gates that fail today are the honest signal of the README's
pre-existing data debt; this is intended, not a regression.
