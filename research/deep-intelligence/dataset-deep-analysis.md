# Dataset Deep Analysis

**HEAD under audit:** `912c46d` | **Method:** structural parse of the README + independent re-derivation in `/tmp/audit-scratch` (both runs agree)
**Rules:** null is never anonymous; raw values preserved in `*_raw` fields; no endpoint is fabricated.

## 1. Counts (recomputed, not borrowed from prior reports)

| Field | Value |
|---|---|
| Total API entries | **2,813** (2,802 standard + 11 APILayer featured) |
| Unique API names | **2,786** (27 duplicate-named entries) |
| Standard categories (index) | **51** |
| Runtime bundle categories | **52** (51 + `cat-apilayer-apis`) |
| MCP entries | **106** |
| Unique MCP names | **106** (0 duplicates) |
| Inline auth values (API) | `No` 1,384 / `apiKey` 1,257 / `OAuth` 151 / `X-Mashape-Key` 7 / `User-Agent` 3 / null 11 |
| Inline HTTPS values | `Yes` 2,714 / `No` 88 / null 11 |
| Inline CORS values | `Yes` 1,311 / `No` 409 / `Unknown` 1,082 / null 11 |
| MCP auth | `No` 59 / `apiKey` 27 / `OAuth` 20 / null 0 |
| MCP transports (raw) | `stdio` 11 / `HTTP` 69 / `stdio, HTTP` 26 |

## 2. Category distribution (standard section)

| Category | Count | Category | Count | Category | Count |
|---|---|---|---|---|---|
| Development | 281 | Security | 79 | Animals | 26 |
| Government | 152 | Machine Learning | 76 | Vehicle | 26 |
| Finance | 139 | Social | 74 | Anime | 23 |
| Games & Comics | 132 | Business | 69 | Blockchain | 23 |
| Geocoding | 132 | Video | 68 | Entertainment | 22 |
| Cryptocurrency | 127 | Science & Math | 65 | Text Analysis | 22 |
| Open Data | 120 | Health | 60 | URL Shorteners | 22 |
| Transportation | 112 | Email | 57 | Cloud Storage & File Sharing | 21 |
| Sports & Fitness | 87 | Jobs | 52 | Data Validation | 21 |
| Documents & Productivity | 81 | Weather | 51 | Anti-Malware | 19 |
| (…) | … | Shopping | 46 | Dictionaries | 19 |
| (…) | … | Books | 45 | Phone | 13 |
| (…) | … | Photography | 45 | Tracking | 13 |
| (…) | … | Food & Drink | 44 | APILayer APIs | 11 |
| (…) | … | Music | 44 | Open Source Projects | 11 |
| (…) | … | Art & Design | 40 | Events | 9 |
| (…) | … | Test Data | 40 | Authentication & Authorization | 8 |
| (…) | … | Calendar | 37 | Programming | 7 |
| (…) | … | Currency Exchange | 36 | Continuous Integration | 6 |
| (…) | … | Environment | 36 | Patent | 6 |
| (…) | … | Personality | 30 | | |
| (…) | … | News | 28 | | |

(full per-category column counts are in `research/api-catalog/api-inventory.json` and the runtime bundle)

## 3. Duplicate analysis

### 3.1 Duplicate-named entries (27)

All 27 names appear in exactly two places in the catalog. Sample:

| Name | Count | Notes |
|---|---|---|
| IPstack | 2 | APILayer featured + standard |
| Marketstack | 2 | APILayer featured + standard |
| Weatherstack | 2 | APILayer featured + standard |
| Numverify | 2 | APILayer featured + standard |
| Fixer | 2 | APILayer featured + standard |
| Filestack | 2 | APILayer featured + standard |
| Cat Facts, Dog Facts | 2 | re-listed in two standard categories |
| URLhaus, Mapbox, Steam, SpaceX, Covid-19, SWAPI, Transport for Switzerland/The Netherlands, Non-Working Days, AnswerLine, JSONPlaceholder, TasteDive, Open-Meteo, Cloudmersive Validate, QR code, Screenshotlayer, JokeAPI, Open Government Mexico | 2 | same |

**No deduplication is enforced by CI or the validator.**

### 3.2 Exact-URL duplicate groups (8)

| URL | Count |
|---|---|
| `https://apilayer.com/developers/suite` | **5** (Calendar, Documents & Productivity, Finance, Open Data, Open Source Projects) |
| `https://ipstack.com/?utm_source=Github&...Best-sellers` | 2 |
| `https://marketstack.com/?utm_source=Github&...Best-sellers` | 2 |
| `https://weatherstack.com/?utm_source=Github&...Best-sellers` | 2 |
| `https://isitdownstatus.com` | 2 |
| `https://github.com/lukePeavey/quotable` | 2 |
| `https://tastedive.com/read/api` | 2 |
| `https://open-meteo.com/` | 2 |

**Why:** the APILayer Best-Sellers block reuses the same landing link as standard entries; several standard categories list the same project twice.

### 3.3 Duplicated `id` fields: **0**

IDs are generated deterministically from `(name, url)` (with `-2` suffix for repeated pairs) and are guaranteed unique by construction.

## 4. Anomaly catalog (findings-linked)

| # | Anomaly | Count | Finding |
|---|---|---|---|
| A1 | 88 records with HTTPS=No (mostly documentation/spec/portal rows) | 88 | F-005 |
| A2 | 11 records with null auth (APILayer featured) | 11 | F-008 |
| A3 | 27 duplicate-named records | 27 | F-006 |
| A4 | 8 exact-URL duplicate groups | 8 | F-007 |
| A5 | 69 raw MCP `HTTP` rows (unverifiable as Streamable HTTP) | 69 | F-010 |
| A6 | 14 MCP records with zero install links | 14 | F-011 |
| A7 | MCP install links = 0 across taxonomy (0/106) | 106 | F-011 (count) |
| A8 | 0 MCP records with tools_known | 106 | F-012 |
| A9 | no format.py coverage for MCP section | 106 | F-004 |

## 5. Categories by section

- **Standard categories (51)** — auth/HTTPS/CORS columns populated; alphabetical order expected by format.py (broken in current tree).
- **APILayer featured (1)** — 3-column layout (API | Description | Call this API, with Postman button); no auth/HTTPS/CORS; bundle maps it to `unknown` auth + `unknown_hold` execution readiness — by design.
- **MCP Servers section (not a category section)** — 5-column layout (Name | Description | Auth | Transport | Install); not understood by the format validator (F-004). 106 entries; 0 standard categories for them; bundle keeps `category_id = null`.

## 6. Null handling (see also F-008)

`null` is never anonymous. Specifically:

| Field | null handling | Count |
|---|---|---|
| `auth` (API) | `null` → unknown_hold | 11 |
| `auth` (MCP) | none (all 106 have `No`/`apiKey`/`OAuth`) | 0 |
| `https` (API) | `null` → propagates as `null` in bundle (`supports_https = null`) | 11 |
| `cors` (API) | `null` → propagates as `null` in bundle | 11 |
| `transport` (MCP) | never null; always one of `stdio`/`HTTP`/`stdio, HTTP` | 0 |
| `install_urls` (MCP) | may be empty list (14 entries) | 14 |

## 7. The MCP transport distribution — claim vs verified

| Raw value | Count | Mapped `claimed_transports` | `verified_transports` |
|---|---|---|---|
| `HTTP` | 69 | `[unknown]` | `[]` |
| `stdio` | 11 | `[stdio]` | `[]` |
| `stdio, HTTP` | 26 | `[stdio, unknown]` | `[]` |

**Total claim mass:** 37 `stdio` + 95 `unknown` (the HTTP column is never relabelled as Streamable HTTP).

## 8. Honestly stated coverage

- The dataset is structurally validated (parse + audit) — not live-validated.
- No third-party API, endpoint or MCP server has been called or launched in this audit.
- No HTTP request is made to any of the 2,813 URLs by this audit.
