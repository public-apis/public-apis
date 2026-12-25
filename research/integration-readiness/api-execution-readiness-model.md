# API Execution Readiness Model

Mission BQP-PUBLIC-API-INTEGRATION-READINESS-AND-REPOSITORY-HARDENING-001 — workstream D.

## The most important statement first

**The catalog contains 0 executable API records.**

The catalog is a **documented inventory of third-party public APIs**, not an
execution surface. Every record is documentation (name, description, URL,
category, auth class, HTTPS/CORS note, source line). There is no endpoint
definition, no `provider_id`, no `source_url`-verified call path, no tested
credentials, no rate-limit evidence, and no verified pricing.

This mission **does not** invent any of the above.

## Readiness layers (never conflated)

| Layer | Status (as of this mission) |
|---|---|
| **Catalog readiness** | Records are structurally valid. 2,813 API records pass the 53-check bundle validator and the 7/7 schema validator. |
| **Documented readiness** | Every record has a name, URL, description, auth class, HTTPS/CORS note, source line. **0 records have any provider-level provider identity.** |
| **Endpoint-definition** | **0 / 2,813 records** have an `endpoint_definition` (the `endpoint_definition` field is `null` everywhere in the bundle; the bundle schema defines it and the catalog never populates it). |
| **Provider identity** | **0 / 2,813 records** have a `provider_id`. All are `unverified`. |
| **Structural validation** | **100%** of records validate against `schema.json` (catalog) and the runtime bundle schema (bundle). |
| **Documented-only** | **100%** of records. |
| **Verified** | **0 / 2,813 API records** — `verified_at: null` everywhere; every API record carries `verification_status: source-listed-unverified` (the aggregate `verification_status.json` reports totals, not per-record statuses). |
| **Tested** | **0 / 2,813 records** — no cache-warming, no smoke call, no rate-limited verification. |

The source of truth for execution readiness is:

```
research/arena-integration/public-apis-runtime-bundle.json
  .statistics.api.execution_readiness
  = { "catalog_only": 2,802,
      "anonymous_executable": 0,
      "api_key_executable": 0,
      "oauth_executable": 0,
      "unknown_hold": 11 }
```

API entries: 2,813 (2,802 standard + 11 APILayer featured). MCP entries: 106.
Total bundle records: 2,919. The five keys above count API records only.

## Honest auth semantics (never invented)

Auth is reported exactly as the source README lists it. The normalized
`auth_class` values are:

| Auth class | Records | Meaning |
|---|---|---|
| `explicitly_anonymous` | 1,384 | README row says `No` (anonymous) — documented as explicit |
| `apiKey` | 1,257 | README row says `apiKey` (backticked) — **not** verified |
| `OAuth` | 151 | README row says `OAuth` — **not** verified |
| `X-Mashape-Key` | 7 | README row says `X-Mashape-Key` — **not** verified |
| `User-Agent` | 3 | README row says `User-Agent` — **not** verified |
| `unknown` | 11 | APILayer featured entries with **null** auth in source |

**Never** presented as credentialled, verified, rate-limited, or operational.
A record whose source says `apiKey` is documentation of an intended auth
class; it does not assert that a credential exists or that calls succeed.

## Execution-readiness claims

| Claim | Honest statement |
|---|---|
| Catalog is documentation-only | **TRUE** — every record is `catalog_only` or `unknown_hold` |
| Catalog is executable | **FALSE** — no record carries any executable readiness; every API record is `catalog_only` or `unknown_hold` (`anonymous_executable` = `api_key_executable` = `oauth_executable` = 0) |
| Catalog contains working API keys | **FALSE** — no key values anywhere in this repo |
| Catalog contains rate limits | **FALSE** — `rate_limit` is a documented source-listed note, not a verified limit |
| Catalog contains pricing | **FALSE** — no pricing fields are populated |
| Catalog contains verified HTTPS | **FALSE** — HTTPS is a documented source-listed note, not a verified fact |

## What would be needed to raise readiness (never done silently in this mission)

1. A provider `provider_id` dimension (owner identity) — absent everywhere;
   would need a verified source or database.
2. Endpoint definitions (request/response shapes) — absent everywhere; would
   need source-verified specs.
3. Verified credentials — **forbidden** in this repository by standing rules.
4. Smoke-testable call path — absent; requires user approval and a live
   network policy.
5. Rate-limit evidence — absent everywhere (source lists no limits).

Until those are present, the bundle remains a **documentation / integration
contract**, never an execution surface. No readiness field may be set to an
executable state without source evidence.

## What this mission actually changed

- None. No record was re-classified, re-tagged, or changed. The README was
  not modified. The bundle was not modified. The execution-readiness model
  is **documented, not re-populated**.
