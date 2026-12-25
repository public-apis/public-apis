# High-Value Category Deep Dives — public-apis

**Verification date:** 2026-12-25
**Evidence classification:** VERIFIED (structural parse) + DOCUMENTED (upstream listing only) — NOT independently liveness-verified

This document deepens the per-category structural reports (generated in
`research/api-catalog/categories/*.md`) for the categories that matter most for
Arena.ai's Integration Center. It does NOT re-verify the APIs by calling them —
that would require credentials and is out of scope.

Legend:
- [RELEVANT] high Arena.ai value
- [USEFUL] moderate value
- [REFERENCE] catalog-only; low direct Arena.ai value

---

## 1. Machine Learning — [RELEVANT]

**File:** `categories/machine-learning.md` · 76 entries (100% HTTPS, 19 No-auth / 1 OAuth / 56 apiKey)

**Top entries:** Hugging Face, Cohere, OpenAI-compatible gateways (Eden AI, Groq, DeepAI), AI-model registries (AI Rate Card, AI Model Retirement Registry), ApexAI-style inference, Clarifai, Google Gemini.

**Why it matters for Arena.ai:** Directly maps to Arena.ai's FreeLLMAPI +
Model Manager — this is the category that defines the AI provider registry.
**Top opportunity:** import the registry as a source of candidate model
providers; classify providers by "OpenAI-compatible" vs not.

**Arena.ai relevance score: 5/5 — direct product surface.**

---

## 2. Development — [RELEVANT]

**File:** `categories/development.md` · 281 entries (the largest category)

**Top entries:** JSONPlaceholder, QR code services, mock data, dev utilities,
code formatters, linters, OpenAPI tooling.

**Why it matters:** Developer tools are the highest-volume adoption vector for
Arena.ai's future Integration Center — mock data, test data, generators are
universally useful.

**Arena.ai relevance score: 4/5.**

---

## 3. Security — [RELEVANT]

**File:** `categories/security.md` · 79 entries

**Top entries:** VirusTotal, URLhaus (see Anti-Malware), OAuth providers,
vulnerability scanners, CVE lookups.

**Why it matters:** Map Security APIs → Arena.ai's threat-model + cost-control
workstream (Phase I). Legitimate security-scan integrations.

**Arena.ai relevance score: 4/5.**

---

## 4. Authentication & Authorization — [RELEVANT]

**File:** `categories/authentication-authorization.md` · 8 entries

**Why it matters:** Auth is a foundational integration — OAuth flows, JWT
validation, SSO providers are required by Arena.ai's own identity layer.

**Arena.ai relevance score: 5/5 — direct product need.**

---

## 5. Cloud Storage & File Sharing — [USEFUL]

**File:** `categories/cloud-storage-file-sharing.md` · 21 entries

**Top entries:** Filestack, cloud storage providers.

**Why it matters:** Directly maps to Arena.ai's File Gallery integration
(Phase H).

**Arena.ai relevance score: 4/5.**

---

## 6. Documents & Productivity — [USEFUL]

**File:** `categories/documents-productivity.md` · 81 entries

**Why it matters:** File/document APIs map to Arena.ai's File Gallery.

**Arena.ai relevance score: 3/5.**

---

## 7. Search — [RELEVANT] (unnamed in catalog; tracked via News/Open Data/Geocoding)

Not a single category named "Search" exists; search capabilities appear in
News, Open Data, and Geocoding. For an AI-agent-heavy product, a search/web-
extraction API is a high-value integration. The closest MCP-server equivalents
(contextfetch, crawlbrulee, scrape.ly, unblockingapi) live in the MCP section
(see `mcp-catalog/`).

**Arena.ai relevance score: 5/5 for search integrations.**

---

## 8. Email — [USEFUL]

**File:** `categories/email.md` · 57 entries

**Why it matters:** Email verification (Mailboxlayer, ZeroBounce-style) maps
to Arena.ai's future user-notification system.

**Arena.ai relevance score: 3/5.**

---

## 9. Finance — [USEFUL]

**File:** `categories/finance.md` · 139 entries

**Top entries:** Stock/forex market data (Marketstack, Fixer), crypto, banking.

**Arena.ai relevance score: 3/5 — useful for data-enriched agents, not core.**

---

## 10. Geocoding / Geolocation — [USEFUL]

**File:** `categories/geocoding.md` · 132 entries + Geocoding-style APIs in Weather/Transportation/Government

**Top entries:** Open-Meteo, ipstack-style geolocation, OpenStreetMap.

**Arena.ai relevance score: 3/5.**

---

## 11. Weather — [USEFUL]

**File:** `categories/weather.md` · 51 entries

**Top entries:** Open-Meteo, Visual Crossing, wttr.in, WeatherAPI.

**Arena.ai relevance score: 2/5.**

---

## 12. Government — [REFERENCE]

**File:** `categories/government.md` · 152 entries

**Why it matters:** Open-data access. For Arena.ai, government/open-data APIs
are reference material for AI-agent research capabilities.

**Arena.ai relevance score: 2/5.**

---

## 13. Open Data — [USEFUL]

**File:** `categories/open-data.md` · 120 entries

**Why it matters:** Open-data APIs are the bridge between Arena.ai and public
datasets.

**Arena.ai relevance score: 3/5.**

---

## 14. News — [USEFUL]

**File:** `categories/news.md` · 28 entries

**Why it matters:** News/market context for agents.

**Arena.ai relevance score: 2/5.**

---

## 15. Social — [USEFUL]

**File:** `categories/social.md` · 74 entries

**Why it matters:** Social-posting integrations map to Arena.ai's future
workflow builder.

**Arena.ai relevance score: 2/5 (user-consent complexity).**

---

## 16. MCP servers (the 106 entries in `research/mcp-catalog/`)

See `mcp-catalog/arena-mcp-opportunities.md`.

**Top MCP servers for Arena.ai:**
- IPstack MCP, Filestack MCP, ContextFetch, crawlbrulee, Scrape.ly, UnblockingAPI (web extraction)
- Transcript Dock, FindIP MCP, VesselAPI MCP (specialized)
- GitHub MCP server — listed in the upstream MCP section (GitHub-authored,
  `github.com/github/github-mcp-server`); not verified to work.

**Arena.ai relevance score: 5/5 — direct agent tool surface.**

---

## 17. Test Data — [USEFUL]

**File:** `categories/test-data.md` · 40 entries

**Why it matters:** Mock/test data map directly to Arena.ai's future
workflow/test tooling.

**Arena.ai relevance score: 3/5.**

---

## 18. Open Source Projects — [USEFUL]

**File:** `categories/open-source-projects.md` · 11 entries

**Why it matters:** Open-source projects with API-style interfaces are
candidates for self-hosting in Arena.ai.

**Arena.ai relevance score: 3/5.**

---

## 19. Anti-Malware / Malicious URLs — [USEFUL]

**File:** `categories/anti-malware.md` · 19 entries

**Why it matters:** URL-reputation checks map to Arena.ai's security
posture (Phase I).

**Arena.ai relevance score: 3/5.**

---

## 20. Environment / Agriculture / Weather — [REFERENCE]

**File:** `categories/environment.md` · 36 entries

**Arena.ai relevance score: 2/5.**

---

## Summary priority matrix (qualitative)

| Priority | Categories |
|---|---|
| 5 | Machine Learning, Authentication & Authorization, MCP Servers, Search-adjacent |
| 4 | Development, Security, Cloud Storage & File Sharing |
| 3 | Email, Documents & Productivity, Finance, Geocoding, Open Data, Test Data, Open Source Projects, Anti-Malware, Social |
| 2 | Weather, Government, News, Environment, Sports & Fitness, Music, Anime, Books |
| 1 | Animals, Anti-Malware (URL-reputation adjacent), Art & Design, Calendar, Continuous Integration, Cryptocurrency, Currency Exchange, Dictionaries, Entertainment, Events, Food & Drink, Games & Comics, Health, Jobs, Music, Patent, Personality, Phone, Photography, Programming, Science & Math, Shopping, Test Data, Text Analysis, Tracking, Transportation, URL Shorteners, Vehicle, Video, Weather (non-AI) |

The score is **qualitative Arena.ai relevance**, not a liveness/reliability
score.
