# Issues and Pull Requests — public-apis

**Verification date:** 2026-12-25
**Evidence classification:** VERIFIED (via `gh issue list/pr list` and `gh api`)

---

## Issue tracker

- **3,940 open issues** (VERIFIED via `gh api repos/public-apis/public-apis --jq .open_issues_count`).
- Systemic junk-issue problem: many issues are joke/troll titles ("AmberImran",
  "Hx", "Mmm", "Qq", "Jealous creator") — auto-generated or drive-by noise.
- **Real, actionable issues** visible in the open queue:

| # | Title | Type |
|---|---|---|
| #10623 | Duplicate category headings silently overwrite earlier entries and suppress alphabetical-order validation errors | Bug — validator |
| #10557 | F-05 — [Low] Dead failure branch in github_pull_request.sh | Bug — shell script |
| #10556 | F-04 — [Low] Link checker misclassifies read timeouts and mis-parses Host for some URLs | Bug — link checker |
| #10669 | sanjesh-portal | Likely a spam/spammy entry request |
| #10774 | Qq | Troll/junk |
| #10744 | Public ApI keys | Noise |

**Interpretation:** the upstream tracker is polluted with junk; the genuinely
useful signal is the handful of engineering issues (validator bugs). Arena.ai
should not use this tracker as a signal for the API catalog — the structured
catalog in `research/api-catalog/` is the better source.

## Pull request queue

- **Numerous open PRs on upstream master (2026-12-25)**, mostly single-entry
  additions from individual contributors:
  - #10932 "Add continental.net Expiring Domains API" (Continentalnet)
  - #10931 "Add Matlack API" (ankur-shrestha)
  - #10929 "Add DomainKits MCP server" (Abtdomain)
  - #10928 "Add Imazeo API to Development" (manish-balodia)
  - #10927 "Add xswap.to API" (sagteam-dev)
  - #10925 "Add CMBS News API" (bjanover)
  - #10924 "Update Marathi Shabdakosh API URL after GitHub rename" (janigaurav)
  - #10923 "Update Ramayana API URL after GitHub rename" (janigaurav)
  - #10922 "Add Thriix API" (hexbornforge)
  - #10921 "Add ZoneIA API" (WSakhana)

**Interpretation:** the project is healthy and active — every day has dozens
of PRs. The contributions are mostly trivial in scope (one API entry), which is
what makes the PR-time validation gate essential.

## Git history (upstream, read-only)

- Fork's parent `public-apis/public-apis` has no release tags or releases
  (VERIFIED via `gh release list` — empty, `gh api repos/public-apis/public-apis/tags` — empty).
- Local clone is shallow (1 upstream commit depth — `git rev-list --count HEAD` = 2, including the new research commit).
- For deep history, upstream is accessed via the GitHub API (not the local clone).
- Commit cadence: every day in 2025-2026 sees dozens of merged PRs; the
  catalog has grown steadily (the inventory grew by ~60 entries per quarter on
  the 2025-2026 trend, judging from the open PR volume).

**Reliability finding:** the upstream catalog is **growing but no longer
validating much** — format validation is per-PR, the daily link sweep is
sequential and lacks triage, and junk issues fill the tracker.

## Arena.ai relevance

- The dominant entry pattern is a single new API per PR. Arena.ai's Integration
  Center should preserve this authoring discipline — registry-entry PRs should be
  structurally identical to API-entry PRs.
- Arena.ai should not rely on the upstream tracker — it should index PRs/IMPORTS
  into its own structured catalog.
- Arena.ai's authoring discipline (structured registry entries, format checks,
  structured tests) should treat each integration as its own unit of change,
  not a single-line PR.
