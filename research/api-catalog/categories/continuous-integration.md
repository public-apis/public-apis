# Continuous Integration — Category Analysis

**Category:** Continuous Integration  
**Entries:** 6 (unique: 6)  
**Source:** public-apis/public-apis README.md — `### Continuous Integration`  
**Verification date:** 2026-12-25  
**Evidence classification:** VERIFIED (structural parse) — NOT independently liveness-verified  

## Scope

Main category entry — 6 rows in README.md (source: public-apis/public-apis, 2026-12-25).

## Statistical summary

- Auth distribution (n=6):
  - OAuth: 1 (16.7%)
  - apiKey: 5 (83.3%)

- HTTPS distribution:
  - No: 1 (16.7%)
  - Yes: 5 (83.3%)

- CORS distribution:
  - No: 1 (16.7%)
  - Unknown: 5 (83.3%)

## Entries (alphabetical, source order preserved from README)

| # | Name | Auth | HTTPS | CORS |
|---:|---|:---|:---|:---|
| 1 | [Azure DevOps Health](https://docs.microsoft.com/en-us/rest/api/resourcehealth) | apiKey | No | No |
| 2 | [Bitrise](https://api-docs.bitrise.io/) | apiKey | Yes | Unknown |
| 3 | [Buddy](https://buddy.works/docs/api/getting-started/overview) | OAuth | Yes | Unknown |
| 4 | [CircleCI](https://circleci.com/docs/api/) | apiKey | Yes | Unknown |
| 5 | [Codeship](https://docs.cloudbees.com/docs/cloudbees-codeship/latest/api-overview/) | apiKey | Yes | Unknown |
| 6 | [Travis CI](https://docs.travis-ci.com/api/) | apiKey | Yes | Unknown |

## Arena.ai relevance

See the master Arena.ai relevance analysis in `research/arena-integration/opportunity-map.md`.
This per-category file is a structural snapshot, NOT a live verification.

## Unknowns

- Per-entry pricing, rate limits, quotas, SDK availability, endpoints, and deprecation status are not in the README and are not verified.
- Per-entry security posture (privacy, data sensitivity) is not in the README and is not verified.
- Live liveness (HTTP 200) was NOT tested for any entry in this category.
