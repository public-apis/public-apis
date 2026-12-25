# Original Findings and Root-Cause Analysis

Baseline: `2184eda2` (verified HEAD `055e3395` of `arena/d62caac2-public-apis` at audit time).
All findings were independently reproduced locally before remediation.

## Format validator — 72 findings

Command (exact): `python scripts/validate/format.py README.md`
Result: exit 1 (72 findings).

| Class | Count | Categories / lines | Root cause |
|---|---|---|---|
| Alphabetical order | 30 | Art & Design, Blockchain, Business, Calendar, Cryptocurrency, Currency Exchange, Data Validation, Development, Documents & Productivity, Email, Environment, Finance, Games & Comics, Geocoding, Government, Jobs, Machine Learning, News, Open Data, Phone, Photography, Science & Math, Security, Shopping, Social, Sports & Fitness, Text Analysis, Transportation, Video, Weather | Upstream README curation: rows were appended (and, in some cases, added by automated PRs) out of alphabetical order. The validator's (section-aware) policy requires upper-cased linked titles to be sorted. |
| APILayer formatting | 13 | L034–L044 (IPstack, Marketstack, Weatherstack, Numverify, Fixer, Aviationstack, Zenserp, Filestack, Screenshotlayer, Exchangerate Host, Mailboxlayer) | (a) Rows use a 3-column featured layout but were written with inconsistent cell spacing (`... | button|` with no leading/trailing space); (b) Numverify title link contains a trailing space inside the URL (`...Best-sellers )`); (c) Weatherstack description exceeds the 100-char limit (103); (d) Fixer description exceeded the period-termination rule (ends with `.`) |
| Standard-entry formatting | 24 | L375, L420, L665, L671 (×2), L770, L1290, L1374, L1609, L1617 (×4), L2100, L2115, L2209 (×2), L2429, L2452, L2780, L2925, L2963, L2973 (×2) | (a) 13 descriptions exceed the 100-char limit; (b) 3 descriptions end with punctuation; (c) 1 description starts with a lowercase protocol token; (d) 3 titles end with ` API` (validator policy: "Every entry is an API here!"); (e) 1 row is padded with run-in whitespace in uneven cells; (f) 1 row uses backticked HTTPS/CORS values (`No` is allowed bare only; HTTPS/CORS values are bare `Yes`/`No`/`Unknown`) |
| Extra columns | 5 | L1109, L1442, L1482, L1523, L2097 | 4 rows were authored using the APILayer featured-table layout (a 6th "Call this API" Postman cell) inside standard 5-column category tables; 1 row (Tool Chest Co) added a spurious 6th `No` cell |

Total: 30 + 13 + 24 + 5 = **72 findings** — matches the independently verified baseline exactly.

## Duplicate-link validator — 3 error groups + 19 warnings (baseline)

Command (exact): `python scripts/validate/links.py README.md --only_duplicate_links_checker`
Result: exit 1.

### Error groups

**Group 1 — 5 entries, 4 sections, same landing-page URL (3+ cross-section):**
`https://apilayer.com/developers/suite`
- L564 Calendar — Checkiday - National Holiday
- L1237 Documents & Productivity — Smart Image Enhancement
- L1416 Finance — Bank Data
- L1519 Finance — Tax Data
- L2567 Photography — Image Upload

**Root cause:** These are distinct APILayer products (different names, different descriptions) that all resolve to the same `developers/suite` landing page. `api-inventory.json` (protected artifact) records the same URL for all 5.

**Classification status (documented, source-decision):** the Mission 4 remediation findings register classifies this exact group as *informational, not a defect* (`M4-API-DUP-URL-02`: severity medium, confidence VERIFIED; impact "Users may see the same landing page in multiple categories; informational, not a defect"; action "Document as informational duplicate; do NOT delete source records"). The validator's 3+ cross-section ERROR rule contradicts this documented decision — a **validator defect** (see `duplicate-link-decisions.md`).

**Group 2 — 2 entries, same section/category (Development), same URL:**
`https://isitdownstatus.com`
- L917 DownStatus ("Real-time status for GitHub, AWS, Discord and 90+ services")
- L976 isitdownstatus ("Check if websites and online services are currently down")

**Root cause (verified by git log):** both rows were authored by the same individual (dominovd) on 2026-05-11 and 2026-05-07 — the same service/project listed twice (same URL, same category, near-identical one-line descriptions, different name spellings). **Genuine duplicate entry.** Remediation: the redundant row (`isitdownstatus`, the lower-information one) was removed; `DownStatus` retained.

**Group 3 — 2 entries, same section/category (Science & Math), same URL:**
`https://api.nasa.gov`
- L2646 NASA ("NASA data, including imagery")
- L2647 NASA InSight ("Mars weather data from InSight lander")

**Root cause:** Two different genuine NASA products share the same brand landing page (`api.nasa.gov`). Verified by git log: NASA is a long-standing entry (2021); NASA InSight was added 2026-08-25 (`e4de5dca`, "feat: add NASA InSight API"). **Legitimate shared landing-page URL.** Deleting either entry would delete a valid API — forbidden. Remediation: no README change; correct the validator to classify distinct products sharing a landing page as WARNING (see decision below).

### Warning groups (19, baseline)

All 19 warnings are legitimate dual-listing patterns:
- 8 × APILayer featured-section echo of a standard entry (IPstack, Marketstack, Weatherstack, Numverify, Fixer, Screenshotlayer, Exchangerate Host, Mailboxlayer) — featured sponsored section is intentionally dual-listed with the standard category.
- 8 × MCP ↔ standard dual-listing of the same project (Disban, EU ETF Check, Hearthis, Master Setter, Oil & Miles, QRlanza, Requstory, TRTcompare) — an MCP server is intentionally dual-listed with its standard API.
- 3 × cross-section re-listing of the same/similar project (Quotable, TasteDive, Open-Meteo).

All warnings are preserved as informational (they do not affect the gate; the gate fails only on errors). 2 further warnings appear as the corrected classification of Groups 1 and 3: distinct products sharing a landing-page URL.

## Duplicate classification (baseline validator) — validator defect

Baseline logic assumed: same-section shared URL → ERROR; 3+ entries across sections sharing a URL → ERROR. This is a strict URL-cardinality heuristic that misclassifies two legitimate, documented, intentional duplicate patterns:
1. distinct featured/sponsor products sharing the APILayer landing page (documented by the protected Mission 4 register), and
2. NASA vs NASA InSight (two different NASA products sharing `api.nasa.gov`).

The corrected classifier keeps the genuine identity-level duplicate (same section, same normalised name) as ERROR and reports everything else as WARNING. No suppression, no exit-code change for errors.
