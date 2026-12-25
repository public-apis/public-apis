# Remaining Gaps and Next Missions

Mission BQP-PUBLIC-API-INTEGRATION-READINESS-AND-REPOSITORY-HARDENING-001 — deferred work and risks.

## Known data-debt (pre-existing, preserved — NOT hidden)

### Format validator findings (67) — genuine README issues

- **30 alphabetical-order violations** across standard categories (Art &
  Design L337, Blockchain L399, Business L481, Calendar L557, Cryptocurrency
  L642, Currency Exchange L776, Data Validation L819, Development L847,
  Documents & Productivity L1163, Email L1251, Environment L1344, Finance
  L1403, Games & Comics L1602, Geocoding L1741, Government L1880, Jobs
  L2106, Machine Learning L2165, News L2299, Open Data L2334, Phone L2529,
  Photography L2549, Science & Math L2615, Security L2687, Shopping L2773,
  Social L2828, Sports & Fitness L2909, Text Analysis L3050, Transportation
  L3099, Video L3280, Weather L3355)
- **13 APILayer-row findings** (11 spacing errors L34–L44 + L036 desc>100 +
  L038 desc ends `.`)
- **24 standard-row findings** (title "... API" L375/L2925/L2963;
  descriptions >100 chars L420/L665/L671/L1290/L1374/L1609/L2100/L2115/L2209/L2429/L2452/L2780;
  descriptions ending with `.` L671/L2209; uncapitalized description L770;
  segment spacing L1617 (×4); HTTPS/CORS backticked values L2973)

**Decision: preserved, not fixed.** The README is an upstream catalog.
Sorting rows, rewriting descriptions, or un-backticking values is a
deliberate **data-change** decision that must be made (and reviewed) by the
upstream maintainer. This mission documents the debt, not a fix. To close:

- Sort each offending category alphathetically in the table body
  (keeps entries, reorders rows).
- Trim or reword the longest descriptions (or by deliberate decision,
  raise the limit).
- Fix L2973's backticked `Yes`/`Unknown` to bare.

### Duplicate-link findings (3 groups — genuine)

- same-section: `isitdownstatus.com` (L917/L976 DownStatus/isitdownstatus)
- same-section: `api.nasa.gov` (L2646/L2647 NASA/NASA InSight)
- landing-page sprawl: `apilayer.com/developers/suite` (L564/L1237/L1416/L1519/L2567)

**Decision: preserved, not fixed.** Every entry is a legitimate, named API in
its category. The shared landing-page URL is a documented sponsor-prefix
pattern (see `validator-improvements-report.md`). Fixing this requires a
deliberate decision: a per-category landing-page value (not a README edit),
a documented exception, or genuine deduplication.

## Findings not closed by this mission

| Finding | Status | Why not closed |
|---|---|---|
| F-005 (catalog conflates documentation with executable) | **Documented** | 0 `provider_id`/`endpoint_definition`; no data exists to flip |
| F-006 (no uniqueness gate on names) | **Documented** | Same-name collisions are legitimate; no data exists to enforce |
| F-007 (8 exact-URL groups) | **Documented** (links.py now classifies) | Not fixable by deletion; README edits out of mission scope |
| F-008 (APILayer featured rows null auth/https/cors) | **Documented** | By design — featured section has no auth/https/cors columns; featured entries legitimately lack auth metadata |
| F-009 (no execution capability) | **Documented** | 0 executable records by design |
| F-010 (MCP transports are claims only) | **Documented** | No verified transports by design |
| F-011 (MCP install metadata untrusted) | **Documented** | By design |
| F-012 (no tool list / protocol version / OAuth profile) | **Documented** | Out of mission scope; requires upstream source changes |
| F-013 (squashed history) | **Out of scope** | No history rewrite authorized |
| F-014 (duplicate timestamps) | **Out of scope** | No commit-history changes authorized |
| F-016 (link validator unthrottled) | **Out of scope** | Upstream daily network checker; network behavior is a separate concern needing its own mission |
| F-017 (PR-diff validation runs untrusted diff) | **Out of scope** | `github_pull_request.sh` — upstream tooling; semantics require its own mission |
| F-020 (audit WARN when jsonschema absent) | **Resolved by pinning** | CI pins jsonschema==4.26.0 — audit runs uninterrupted |
| F-021 (tests provide no research/ coverage) | **Deferred** | Added 74 upstream validator tests + CI; research tooling unit tests deferred |
| F-022 (stale requirements pins) | **Fixed** | requirements.txt now pins validated versions |
| F-024 (no SLSA provenance) | **Out of scope** | Requires repo settings/release/infra changes |
| F-025 (no provider identity) | **Documented** | No data source exists |
| F-026 (no per-category health signal) | **Documented** | No source exists |
| F-027 (session provenance drift) | **Out of scope** | Preflight gate; session state |
| F-023 (category-index drift not caught by CI) | **Fixed by format.py + CI** | `python scripts/validate/format.py README.md` runs in CI (hard gate) and checks index membership |
| F-028 (MCP section drift has no validator gate) | **Fixed** | `format.py` validates MCP rows in CI |

## Deferred work (explicit)

- **Sort the README rows** to close the 30 alphabetical-order violations —
  requires user approval + a deliberate data-change rationale.
- **Fix the genuine duplicate-link groups** (L917/L976/L2646/L2647, landing-page
  sprawl) — requires user approval + deliberate data-change rationale.
- **Fix the 67 genuine format findings** — user approval required for
  descriptor edits / rewordings.
- **Add per-function unit tests for research scripts** — significant
  expansion of the upstream test harness; deferred.
- **Rewrite `github_pull_request.sh`** — network / PR-diff gate; needs its
  own mission with user approval.
- **Add SLSA provenance / signed releases** — repo-settings level; deferred.
- **Add a per-category health / freshness signal** — requires source data.
- **Add a provider-identity dimension to the bundle** — requires source data.

## Risk summary

| Risk | Severity | Mitigation in this mission |
|---|---|---|
| README static-checks job is red on the branch | Medium | Documented as intended; debt preserved; not a regression |
| CI does not cover master | Low | Upstream workflows unchanged; branch-scoped CI added for this branch |
| CI does not cover research scripts per-function | Low | Verified via CI runtime-bundle + catalog-structure jobs |
| Network checker (validate_links.yml) unchanged | Low | Documented risk; separate mission |
| No MCP execution path | n/a | Structural by design (no credentials) |
