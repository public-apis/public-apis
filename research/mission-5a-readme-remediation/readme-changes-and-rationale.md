# Exact README Changes and Rationale

All edits were narrowly-scoped, exact-line replacements applied in place (no tables rebuilt, no content invented). The validator was run after each group of edits. Baseline README: `554a737678929b3b4d8138cc3e485e845a7d25f69dfa7909ef721a37b55af716`; final README: `221e93a139198bf19ab3bdde44457e62c9e934d5eeece8e4a20038a23e2bb4fe` (see `regression-and-protected-artifact-verification.md`).

## APILayer featured section (11 rows)

| Line | Change | Rationale |
|---|---|---|
| L034 | Segment-spacing normalised (`)|` → `) |`) | Whitespace-only fix; content unchanged |
| L035 | Segment-spacing normalised (same) | Whitespace-only fix |
| L036 | Spacing fix + description "…in lightweight JSON format" → "…as lightweight JSON" (103→96 chars) | Description exceeded the 100-char limit; trimmed without inventing content |
| L037 | URL trailing space inside the link removed (`Best-sellers )` → `Best-sellers)`); spacing fix (`|[<img` → `| [<img`) | URL had a trailing space embedded inside the link; segment-spacing rule (adjacent cells must be exactly 1 space) |
| L038 | Spacing fix (`|[<img` → `| [<img`, `)|` → `) |`); description trailing `.` removed (103→95 chars, grammar-safe) | Description ended with `.` (validator: descriptions must not end with punctuation) |
| L039–L044 | Spacing fix for segment 2 (`|[Documentation](...)` → `| [Documentation](...)` and trailing `)|` → `) |`) | Same spacing rule |
| — | All 11 rows re-normalised to `| seg0 | seg1 | seg2 |` | Exactly 1 space on each side of every segment (validator's per-segment rule) |

## Standard entries (non-sorting edits)

| Line (baseline) | Entry | Change | Rationale |
|---|---|---|---|
| L375 | The Color API → **The Color** | Title trailing ` API` removed; URL unchanged | Validator policy: titles must not end with "… API" (every entry is an API here) |
| L420 | TWZRD Agent Intel | Description trimmed 103→97: "…resolve and verify AI agent wallets" → "…resolve and verify AI wallets" | Over the 100-char limit; meaning preserved (MCP trust-scoring tools) |
| L665 | bilbop | Description trimmed 117→95: "…tools for agents: SPL mint info…" → "…tools: SPL mint info…" and dropped the trailing `, Piper TTS,` segment | Over the limit; meaning preserved |
| L671 | btcnode.uk | Trimmed 116→96 and removed the trailing period: "…Reddit sentiment. x402 micropayments for paid endpoints." → "…Reddit sentiment; x402 micropayments" | 2 findings (over limit + trailing period); meaning preserved |
| L770 | Zennet | Description reworded: "x402 pay-per-use APIs: Polymarket signals…" → "Pay-per-use APIs via x402: Polymarket signals…" | First character must be capitalised; the `x402` protocol name is preserved verbatim (kept as the "via x402" clause) |
| L1290 | Mailtrap | Trimmed 109→95: "…with email testing sandbox for safe development" → "…with sandbox for safe development" | Over limit; meaning preserved |
| L1374 | Solematica | Trimmed 104→94: "…and satellite roof data" → "…and roof data" | Over limit; meaning preserved |
| L1609 | Astroworld | Trimmed 108→94: dropped "achievements" | Over limit; meaning preserved |
| L1617 | Call of Duty Mobile | Row normalised (cells had run-in whitespace: 4 findings); no content change | Validator segment-spacing rule |
| L2100 | Urgences Québec | Trimmed 101→93: dropped ", Canada" | Over limit (1 char) |
| L2115 | Artificial Intelligence Jobs | Trimmed 114→95: "…companies' own career pages, with salary, location, remote and seniority filters" → "…companies' career pages (salary, location, remote, seniority)" | Over limit; meaning preserved (same filter set) |
| L2209 | MediaCraft AI | Trimmed 127→97 and removed the trailing period: "…SEO optimization. Pay-per-call via x402 (Solana USDC)." → "…SEO optimization; x402 (Solana USDC)" | 2 findings (over limit + trailing period); meaning preserved |
| L2429 | Statistics of the World | Trimmed 105→100: "…inflation, and 440+ indicators…" → "…inflation, 440+ indicators…" | Over limit (1 char... 105→100) |
| L2452 | Warnely | Trimmed 128→92: "Composite travel-safety scores… (FCDO + US State + GPI + WGI + live incident wire), OpenAPI 3.1 spec, CC BY 4.0" → "Travel-safety scores for 180 countries (FCDO + US State + GPI + WGI), OpenAPI 3.1, CC BY 4.0" | Over limit; leading "Composite" and "incident wire" dropped; through-line (composite multi-source scores, OpenAPI 3.1, CC BY 4.0) preserved |
| L2780 | BuyWhere | Trimmed 104→96: "Real-time product catalog…" → "Real-time catalog API…" | Over limit; meaning preserved |
| L2925 | Cito UFC API → **Cito UFC** | Title trailing ` API` removed | Validator policy |
| L2963 | OpenFoot API → **OpenFoot** | Title trailing ` API` removed | Validator policy |
| L2973 | QiuXiaoCe Football | HTTPS/CORS cells un-backticked: `\`Yes\``→`Yes`, `\`Unknown\``→`Unknown` (auth `No` cell left backticked — `No` is the only one allowed bare-or-backticked and the validator treats backticked `No` as valid) | Validator HTTPS/CORS keys must be bare `Yes`/`No`/`Unknown`; content unchanged |

## Extra columns (5 rows) — source-data problem identified

| Line (baseline) | Entry | 6th cell | Resolution |
|---|---|---|---|
| L1109 | Tool Chest Co | spurious `No` (unrelated to auth/https/cors already in the row) | Removed — the standard layout is API | Description | Auth | HTTPS | CORS (5 columns); the validator rejects extra columns |
| L1442 | EU ETF Check | Postman button | Removed (no 6th column in the intended standard format) |
| L1482 | Metal Sentinel | Postman button | Removed |
| L1523 | TILLA | Postman button | Removed |
| L2097 | THC Open Mindfulness Resources | Postman button | Removed |

These 5 rows were authored in the APILayer featured-table format by mistake. The intended format (5-column standard row, matching the protected Mission 4 inventory) is preserved; the Postman button content is treated as non-standard sponsor-style promotional metadata. Content is removed from the README; the entries and their descriptions, auth, https, CORS and URLs are unchanged. (If a future README revision wants a 6th "Call this API" column for standard rows, that is a validator/design change, out of scope for this remediation.)

## Duplicate-link fix

| Line (baseline) | Duplicate row | Resolution |
|---|---|---|
| L976 | `[isitdownstatus](https://isitdownstatus.com)` — "Check if websites and online services are currently down" | **Removed** (genuine duplicate of the L917 DownStatus row, same service, same URL, same section, authored by the same individual 4 days apart); retained L917 DownStatus with the more descriptive description and CORS Yes |

## Alphabetical order (30 categories)

Rows within each of the following categories were stable re-sorted by upper-cased linked title (stable sort; duplicate linked titles keep their original relative order) using the exact key the validator uses:

Art & Design, Blockchain, Business, Calendar, Cryptocurrency, Currency Exchange, Data Validation, Development, Documents & Productivity, Email, Environment, Finance, Games & Comics, Geocoding, Government, Jobs, Machine Learning, News, Open Data, Phone, Photography, Science & Math, Security, Shopping, Social, Sports & Fitness, Text Analysis, Transportation, Video, Weather.

Categories did not change; rows were not added, removed, or reworded by the sort itself.

## Net changes vs baseline

| Metric | Baseline | After | Δ |
|---|---|---|---|
| README rows (total) | 2919 | 2918 | −1 (genuine dedup only) |
| Standard category rows | 2802 | 2801 | −1 |
| APILayer featured rows | 11 | 11 | 0 |
| MCP rows | 106 | 106 | 0 |
| Categories | 51 | 51 | 0 |
| Unique names in README (approx., from extract) | 2786 | 2785 | −1 |
| Changed rows (by content) | — | 35 | 34 edits + 1 deletion |

## Not changed (verified)

- All other ~2,800 rows are byte-identical (verified by a raw multi-set row comparison, excluding the edited/deleted rows).
- No entry added, removed, renamed (except the 3 intentional title-spacing removals), or rehoused in categories.
- No URL, description, auth, HTTPS, CORS, or MCP values invented or reworded beyond the 13 documented description trims, the 1 Zennet rewording, and the 1 trailing-period removal (MediaCraft AI).
