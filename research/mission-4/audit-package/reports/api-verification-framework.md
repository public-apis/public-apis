# API Verification Framework — Mission 4

Status: **design + offline implementation** (`/research/scripts/mission4_intelligence_analyzer.py`). No execution testing is performed in this mission.

## Dimensions evaluated independently

Per API record, these dimensions are evaluated **separately** and are never collapsed into a single score:

| # | Dimension | Offline-evidenced? |
|---|---|---|
| 1 | API identity | ✓ (name + catalog_id + category_id) |
| 2 | Provider identity | ✗ (absent everywhere — never invented) |
| 3 | Documentation availability | ✓ (docs_url, well-formedness) |
| 4 | Endpoint definition availability | ✗ (null everywhere — 0/2,813) |
| 5 | HTTP method | ✗ (no evidence — not in source) |
| 6 | Parameter definitions | ✗ (no evidence — not in source) |
| 7 | Request format | ✗ (no evidence — not in source) |
| 8 | Response format | ✗ (no evidence — not in source) |
| 9 | Authentication requirements | ✓ (auth_mechanism from source) |
| 10 | OAuth flow details | ✗ (auth mechanism OAuth documented, flow details absent) |
| 11 | Rate limits / quotas | ✗ (absent everywhere) |
| 12 | Pricing / usage restrictions | ✗ (absent everywhere) |
| 13 | Terms of service / licensing | ✗ (license = null) |
| 14 | Deprecation / lifecycle status | ✗ (deprecated = null everywhere) |
| 15 | Verification timestamp / provenance | ✓ (provenance present; verified_at null — unverified) |

## Readiness classification (8 levels)

| Level | Name | Rule (evidence-bound) | Current count |
|---|---|---|---|
| 7 | execution_verified | Completed read-only smoke test + `verified_at` + explicit verification evidence | **0** |
| 6 | oauth_execution_candidate | OAuth documented + docs present; NOT verified | **151** |
| 5 | api_key_execution_candidate | Documented apiKey/X-Mashape-Key/User-Agent + docs present; NOT verified | **1,267** |
| 4 | anonymous_execution_candidate | explicitly anonymous (`No`) + docs present; NOT verified | **1,384** |
| 3 | endpoint_definition_backed | `endpoint_definition` present | **0** |
| 2 | documentation_backed | docs_url present; no auth candidate evidence (null auth) | **0** |
| 1 | catalog_only | Minimal evidence only | **0** |
| 8 | unknown_or_blocked | unknown_hold, deprecated, or structurally unusable | **11** |

> **Candidate ≠ verified.** Level 4–6 mean "eligible for future safe read-only verification" — no credential was used, no call was made, no response was validated. The catalog is NOT an execution surface.

## What this classification is NOT

- It does **not** mean the API is callable. It means the source documents it.
- It does **not** assert that docs URLs are reachable.
- It does **not** imply any rate-limit or pricing evidence (none exists).

## Safe future execution verification (cannot be done in this mission)

The tooling is designed for a future verification phase. Requirements:

1. **Allowlist** — only records the user explicitly confirms for verification (never a blanket re-check).
2. **Read-only methods** — GET/HEAD only; no state-changing, destructive, financial, or quota-consuming operations.
3. **Synthetic credentials** — never real credentials; never ship them into the repository.
4. **Strict timeouts** — short per-request timeouts (e.g., ≤ 10 s).
5. **Rate limits** — no more than a small explicit number of requests per domain.
6. **Evidence capture** — per-record verification evidence (date, observed status class, canonical URL, tool version) stored in a separate, traceable register — never inside the bundle.
7. **Exit codes + non-zero exit on verification failure** — never a silent pass.

## Current readiness summary

| Measure | Result |
|---|---|
| Records with full provenance | 2,813/2,813 |
| Records with docs_url | 2,813/2,813 |
| Records with endpoint_definition | 0/2,813 |
| Records with execution verification | 0/2,813 |
| Anonymous-execution candidates | 1,384 |
| API-key candidates (apiKey/X-Mashape-Key/User-Agent) | 1,267 |
| OAuth candidates | 151 |
| Unknown/blocked (APILayer unknown_hold) | 11 |
