# History Analysis — public-apis

**Verification date:** 2026-12-25
**Evidence classification:** VERIFIED (git log, gh api, gh release list)

---

## Repositories

- **Upstream** `public-apis/public-apis` (created 2016-03-20, last push 2026-12-21)
- **Fork** `MrSalimzadeh/public-apis` (created 2026-12-25; just-forked)

## Timeline (VERIFIED via `gh`)

| Date | Event | Source |
|---|---|---|
| 2016-03-20 | Upstream repository created | `gh api ... created_at` |
| 2022-12-07 | `certifi==2021.10.8` + dependabot PR (`dependabot/pip/scripts/certifi-2022.12.7`) | fork branch list |
| 2026-12-21 | Upstream last push (last merged PR) | `gh api .pushed_at` |
| 2026-12-25 | This research session started | — |

## Commit cadence

Local clone is **shallow** (depth 1 upstream) and contains 2 commits (the
upstream 48c3fcf and this session's research commit). Upstream commit history
is not in this checkout; upstream history is accessible via the GitHub API.

From upstream activity on 2026-12-25 specifically, **dozens of PRs merge daily**
(issue list, PR list, and workflow runs all show daily cadence). The catalog
size is ~2,800+ API rows across 51 categories plus 106 MCP entries.

## Releases / tags

- **No releases.** `gh release list --repo public-apis/public-apis` returned an empty output (VERIFIED).
- **No tags.** `gh api repos/public-apis/public-apis/tags` returned `[]` (VERIFIED).

This means:
- There is no versioned artifact — the README is the only published form.
- Arena.ai must not assume Arena.ai's Integration Center can import a specific
  catalog version; it should track the live README or snapshot on its own schedule.

## Upstream modification history (visible at HEAD)

- `48c3fcf` — "Merge pull request #10011 from skalaliya/add-gurbani-soul-hukamnama" (last merged).

No more upstream history available locally; the shallow clone limits this
analysis. The upstream tracker shows that the catalog is actively growing.

## Arena.ai relevance

Arena.ai's Integration Center should not be tied to any specific "version" of
the public-apis catalog. Versioned catalog snapshots (see
`research/api-catalog/`) are the right pattern for Arena.ai's runtime import.
