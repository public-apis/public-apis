# Automation Opportunities — public-apis

**Verification date:** 2026-12-25
**Evidence classification:** VERIFIED (source inspection) + INFERRED (proposed Arena.ai automation)

---

## Current automation

| Automation | Trigger | Output |
|---|---|---|
| Format validation | push/PR to master | exit 0/1 |
| PR link validation (added links) | PR to master | exit 0/1 |
| Duplicate-link check | push to master | exit 0/1 |
| Unit tests | push/PR to master | exit 0/1 |
| Full link-liveness sweep | daily cron + manual dispatch | exit 0/1 |

## Automation gaps

1. **No PR-time structured lint beyond links.** The PR gate only checks links,
   not the entry's schema, audience relevance, or Arena.ai-fit.
2. **No CI triage.** A failed link sweep or format run does not create an
   issue, notify an owner, or open a dashboard card — it just fails.
3. **No PR-time format check on APILayer + MCP sections.**
4. **No caching.** Every run re-checks every link — expensive and slow.
5. **No retries.** One transient failure = a failed build.
6. **No structured report artifact.** No JSON result to be consumed by later
   tooling.
7. **No integration test against the live README.**
8. **No automation of MCP-server validation.**
9. **No automation of "duplicate detection across categories"** — only exact
   URL duplication is checked.
10. **No scheduled PR review for stale entries.**
11. **No export of the catalog to a structured form** (no JSON in the repo).
12. **No incremental/index computation** — the Index cannot be diffed or
    compared across commits.

## Arena.ai automation opportunities (proposal — not implemented)

### 1. Catalog import automation
- Pull the README on a schedule; extract structured records (this repo's
  `research/api-catalog/api-inventory.json` is the starting point).
- Validate: title syntax, category membership, duplicate entries, missing Index
  entries.
- Output: `verified`/`unverified`/`failed` per-entry status + structured JSON.

**Dependency:** Arena.ai catalog schema (in `research/api-catalog/schema.json`).
**Risk:** Medium — needs a maintenance owner.

### 2. Adapter registry CI
- Every new Integration Center adapter PR passes format validation + liveness
  check of the adapter's root URL + schema validation.
- The PR gate is **strict** (format + link), the daily sweep is **non-blocking**
  with structured reporting.

### 3. Stale-entry detection
- Daily: any entry with no "last seen live" timestamp in 30+ days is flagged
  for review.
- Historical: any entry added in the last 7 days with "unverified" status is
  flagged for follow-up.

### 4. PR-time quality gates
- Reject PRs that add an entry in 2 categories with different URLs (catches
  the "Open-Meteo"-style duplication).
- Reject PRs that exceed description length.
- Reject PRs that break alphabetical ordering of sibling entries (after the
  upstream validator is fixed).

### 5. MCP-section validation
- Separate validator for the MCP table (Name | Description | Auth | Transport | Install).
- Check transport validity (stdio/HTTP/SSE), transport-spec consistency, and
  transport/install mismatch (e.g. HTTP transport but no install URL).

### 6. Structured report artifacts
- Daily sweep output as a JSON artifact (`research/api-catalog/verification-status.json`
  is a minimal example; Arena.ai should add per-entry status + timestamps).

### 7. Category freshness dashboard
- For every category: entry count, unique entries, duplicates, dead links —
  surfaced to Arena.ai's Integration Center as health signals.

## What should NOT be automated

- Auto-adding entries from third-party sources without human review.
- Auto-deleting entries — deletions should be deliberate and owner-approved.
- Auto-merging PRs from third-party contributors.
- Auto-updating entry liveness claims without live verification.
