# CI/CD Analysis — public-apis

**Verification date:** 2026-12-25
**Evidence classification:** VERIFIED (workflow file inspection + `gh run list`)

---

## Workflow inventory

| # | File | Trigger | Job |
|---|---|---|---|
| 1 | `.github/workflows/test_of_push_and_pull.yml` | push → master; PR → master | `tests` (format + PR link validation + push-time duplicate-link check) |
| 2 | `.github/workflows/test_of_validate_package.yml` | push → master; PR → master | `unittest` (unit tests) |
| 3 | `.github/workflows/validate_links.yml` | `workflow_dispatch` + cron `0 0 * * *` | `validate_links` (full-link liveness sweep) |

All workflows: `ubuntu-latest`, `actions/checkout@v4`, `actions/setup-python@v5`,
python 3.12.

## Workflow details

### 1. test_of_push_and_pull.yml (PR/push gate)

Steps:
1. Checkout
2. Setup Python 3.12
3. `pip install -r scripts/requirements.txt`
4. **Validate Markdown format** — `python scripts/validate/format.py README.md`
5. (PR only) **Validate pull request changes** — `scripts/github_pull_request.sh`
   → fetches the PR diff, runs the link checker on added lines only
6. (push only) **Checking if push changes are duplicated** —
   `python scripts/validate/links.py README.md --only_duplicate_links_checker`

**Role in CI:** the PR merge gate. A PR cannot merge if any added link is
unreachable or the format is broken.

**CI gaps:**
- No test against the MCP Servers section (different format, never validated).
- The link validator checks only *added* links on PRs — pre-existing broken
  links never block PRs.
- The duplicate-link check runs only on push (master), not on PR.
- No check for the APILayer featured section.
- No caching, no parallelism, no retry.

### 2. test_of_validate_package.yml (unit test gate)

Steps:
1. Checkout
2. Setup Python 3.12
3. Install dependencies
4. `cd scripts && python -m unittest discover tests/ --verbose`

**Role in CI:** runs the validator unit tests on every push/PR.

**CI gaps:**
- No integration test against the live README.md (only synthetic fixtures).
- No coverage report.
- Pinned dependencies are stale (see `scripts-analysis.md`).

### 3. validate_links.yml (daily sweep)

Steps:
1. Checkout
2. Setup Python 3.12
3. Install dependencies
4. **Validate all links from README.md** — `python scripts/validate/links.py README.md`

**Role in CI:** daily full-link sweep. The only link-health signal the project
has.

**CI gaps:**
- No retries, no caching, no allowlist of known-transient failures.
- Result is not triaged — a failed sweep does not create an issue or notify.
- The check runs sequentially over ~2,800 links at up to 25 s each — can run for hours.
- No report artifact (JSON, dashboard) is produced — only console output.
- Cloudflare heuristics misclassify real errors.

## Current upstream CI state (VERIFIED 2026-12-25)

Latest upstream runs (via `gh run list --repo public-apis/public-apis --limit 5`):

| Database ID | Name | Head branch | Status | Conclusion |
|---|---|---|---|---|
| 51796020800 | Tests of push & pull | patch-1 | completed | action_required |
| 51796020744 | Tests of validate package | patch-1 | completed | action_required |
| 51793091236 | Tests of validate package | codex/matlack-rest-listing | completed | success |
| 51793091102 | Tests of push & pull | codex/matlack-rest-listing | completed | failure |
| 51785802330 | Tests of validate package | add-domainkits-mcp | completed | action_required |

**Interpretation:** the PR gate is a mixed bag — some PRs pass unit tests and
some fail; `action_required` outcomes indicate the branch is missing required
checks or a manual action is needed. Failures may be transient or real. This is
normal for a 57k-fork community repo, but it means CI is a signal, not a hard
guarantee.

## Fork CI state (VERIFIED 2026-12-25)

`gh run list --repo MrSalimzadeh/public-apis --limit 5` returned an empty array —
**no CI has run on the fork** (it is a fresh fork with no activity). Any
"CI badge" or CI claim on the fork would be fabrication.

## Arena.ai relevance

Arena.ai's Integration Center does not need to replicate this CI:
- **Do** adopt the fast PR-time gate pattern (validate adapter/registry entry).
- **Do** adopt the slow daily sweep with structured results.
- **Do** add: retry, caching, allowlist, non-blocking warning vs failing hard,
  and a dashboard.
- **Do** separate MCP entries into their own validation layer.
- **Do not** gate releases on link liveness; transient failures should not block merges.

See `automation-opportunities.md` for the full opportunity map.
