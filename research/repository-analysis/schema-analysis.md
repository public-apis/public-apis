# Schema Analysis — public-apis

**Verification date:** 2026-12-25
**Evidence classification:** VERIFIED (README structure inspection) + INFERRED (proposed Arena.ai schema)

---

## 1. The catalog's actual schema (what the README enforces)

The repository has **no formal schema**. What exists is a convention enforced
by `scripts/validate/format.py` for the main API table:

| Column | Type | Constraints |
|---|---|---|
| API | `[TITLE](URL)` Markdown link | Title must not end with " API"; must match `\[(.+)\]\((http.*)\)` |
| Description | `string` | ≤100 chars; capital first char; no trailing punctuation |
| Auth | `string` | `No` (unquoted) or `\`apiKey\`` / `\`OAuth\`` / `\`X-Mashape-Key\`` / `\`User-Agent\`` (backtick-quoted) |
| HTTPS | `string` | `Yes` or `No` |
| CORS | `string` | `Yes`, `No`, or `Unknown` |

Additional file-level constraints (not per-row):
- ≥3 entries per category.
- Alphabetical ordering of entries per category (case-insensitive, upper-cased).
- Each category header (`### X`) must appear in the `## Index`.
- Each `###` header must be unique (the duplicate-heading bug is open issue #10623).

The MCP Servers section has a **different** convention (Name | Description |
Auth | Transport | Install) — see `CONTRIBUTING.md`. It is **not enforced** by
the validator.

The APILayer featured section has a **third** convention (API | Description |
Call this API) — also not enforced.

## 2. What the current schema cannot represent

| Missing field | Why it matters for Arena.ai |
|---|---|
| Provider/org name | Required for multi-tenant security review |
| Documentation URL | The root URL is not the docs |
| API version | Stable URLs change; Arena.ai needs versioning policy |
| Endpoint list | Root URL is not the endpoint surface |
| Pricing | Free tier vs paid vs trial — missing entirely |
| Rate limits | Free-tier quota — missing entirely |
| Auth method detail | `apiKey` doesn't say which header, which query param, which env var |
| SDK availability | Which languages/SDKs exist |
| CORS detail | `Unknown` is common — can't drive client-side calls |
| CORS detail for MCP | Not applicable — different concern |
| Health status | Never tracked |
| Freshness date | Never tracked |
| Security classification | Never tracked |
| Data sensitivity | Never tracked |
| Privacy policy | Never tracked |
| Terms of service | Never tracked |
| Geographic restriction | Never tracked |
| Known limitations | Never tracked |
| Deprecation status | Never tracked |
| Arena.ai relevance | Never tracked |
| Arena.ai integration type | Never tracked |

## 3. Proposed Arena.ai schema (Phase G/K)

Arena.ai should import the catalog into a structured schema. The mission-
mandated fields:

```json
{
  "id": "api-0001-ipstack",
  "name": "IPstack",
  "provider": "APILayer",
  "category": "Geocoding",
  "subcategory": null,
  "description": "Locate and Identify Website Visitors by IP Address",
  "official_website": "https://ipstack.com",
  "documentation_url": "https://ipstack.com/docs",
  "api_reference_url": null,
  "source_repository": null,
  "base_url": null,
  "authentication": {
    "required": true,
    "method": "apiKey",
    "header_name": null,
    "query_param": null
  },
  "pricing": {
    "model": "freemium",
    "free_tier": "unknown",
    "quota": "unknown",
    "rate_limit": "unknown"
  },
  "technical": {
    "protocol": "REST",
    "format": "JSON",
    "cors_supported": "Unknown",
    "sdk_languages": []
  },
  "reliability": {
    "last_verified": null,
    "status_page": null,
    "deprecation_status": null,
    "endpoint_verification": "unverified"
  },
  "security": {
    "data_sensitivity": "unknown",
    "personal_data": null,
    "privacy_policy": null,
    "terms_of_service": null
  },
  "arena_ai_relevance": {
    "use_cases": [],
    "agent_tool_suitability": "unknown",
    "workflow_suitability": "unknown",
    "implementation_complexity": null,
    "risk_level": null,
    "priority": null
  },
  "verification": {
    "status": "unverified",
    "confidence": "unknown",
    "date_checked": null
  }
}
```

See `schema.json` for the machine-readable form of the import-stage schema.

## 4. Arena.ai relevance

The README schema is the **upper bound of what the catalog can represent today**.
Arena.ai's Integration Center schema is a **superset** that extends with
pricing, rate limits, security, and Arena.ai relevance.

Do not collapse the two: import-stage schema (this repo) is structurally
distinct from the enrichment-stage schema (Arena.ai).
