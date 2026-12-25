# Data Quality Analysis — public-apis

**Verification date:** 2026-12-25
**Evidence classification:** VERIFIED (structural parse + validator run)

---

## 1. Catalog-wide stats (structural parse, no network calls)

| Metric | Value |
|---|---|
| API rows (total) | 2,813 |
| — standard category rows | 2,802 |
| — APILayer featured rows | 11 |
| Unique API names | 2,786 |
| Duplicate-named entries | 27 names (see below) |
| Categories (Index) | 51 |
| Categories in README (### headers) | 51 + APILayer featured = 52 |
| MCP rows | 106 |
| Unique MCP names | 106 |

Breakdown (from `verification-status.json`):
- Auth: 1,418 authentication required (`apiKey` 1,257 + `OAuth` 151 + `X-Mashape-Key` 7 + `User-Agent` 3) / 1,384 explicitly anonymous (`No`) / 11 unknown (`null` — the 11 APILayer featured entries, whose 3-column rows have no Auth column). Anonymous and unknown are explicitly separated.
- HTTPS: 2,714 Yes vs 88 No vs 11 null (APILayer)
- CORS: 1,311 Yes vs 409 No vs 1,082 Unknown vs 11 null
- HTTPS=No: 88 entries (e.g. HTTP-only APIs)

## 2. Duplicate entries (27 names appearing in more than one row)

Most duplicates are **APILayer-featured rows duplicated in their main
categories** (IPstack, Marketstack, Weatherstack, Numverify, Fixer, Filestack,
Screenshotlayer). The rest are same-name/different-URL collisions:

- e.g. "Cat Facts" (Animals: `theaxolotlapi.netlify.app` vs `catfact.ninja`)
- "Open-Meteo" (Environment vs Weather — same root domain)
- "JSONPlaceholder" (Development vs Test Data — same service, two rows)

**Consequence:** "unique APIs" ≠ row count. 2,813 rows ≠ 2,813 distinct services.

## 3. Known data-quality issues in the current README (VERIFIED by running the validator)

`scripts/validate/format.py README.md` exits **1** with **797 error messages**:
- **766 are spurious**: the validator treats the MCP Servers section and the
  APILayer featured section as the main API table
  (`entry does not have all the required columns (have 3, need 5)`,
  `Title syntax should be...`, `auth value is not enclosed with backticks`,
  `Transport is not a valid HTTPS option`, etc.).
- **31 are `not alphabetical order` errors** in 31 of 51 categories — these are
  REAL (e.g. "Art & Design" has `TEXT-TILL-KLADDESIGN` after `UPRES`, and
  entries with accented characters sort differently).

This means **the upstream PR gate is broken on the current README** — every
push to master should be failing the `format.py` step. This matches the
"action_required"/"failure" CI outcomes seen on 2026-12-25.

## 4. Structural limitations

1. **No structured data.** No JSON/CSV/database; everything is Markdown tables.
2. **No per-API metadata.** No pricing, rate limits, quotas, SDK, versions,
   status URL, security/privacy info.
3. **No endpoints.** Only the root URL; the endpoint surface is never recorded.
4. **No health status.** Links are reachability-checked daily; the API's actual
   behavior is never verified.
5. **No versioning of the catalog.** The README is the only artifact; its
   "version" is `HEAD`.
6. **No per-API freshness date.** Every entry looks equally verified.
7. **No duplicate detection for URLs.** The duplicate-link checker is exact-match;
   `http://jsonplaceholder.typicode.com` vs `https://jsonplaceholder.typicode.com`
   is invisible.
8. **No sorting/indexing index.** The Index is a flat list of 51 categories.
9. **No MCP-server validation.** 106 MCP entries go through no format check.
10. **No MCP safety/security classification.** No per-tool risk assessment.

## 5. Data-quality issues tolerated by the project

- Alphabetical-order violations go undetected by CI (because format.py fails on
  the MCP section, the alphabetical check never gets a clean pass).
- Duplicate-name entries (e.g. same root in two categories) are tolerated.
- 3,400+ line monolith README — humans cannot review a single PR's effect
  without reading the diff.

## 6. Arena.ai implications

Arena.ai's Integration Center must not depend on this data directly:
- The 2,800+ row README is a **discovery source**, not a runtime source.
- Import → enrich → verify → catalog in a structured form (see `schema.json`).
- Track liveness separately; do not claim an API is "working" because its URL
  returns 200.
- Re-import on a schedule; do not assume the catalog is current.

See `schema-analysis.md` and `api-inventory.json`.
