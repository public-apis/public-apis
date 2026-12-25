# Master Research Report — ARENA-PUBLIC-API-RESEARCH-001

**Date:** 2026-12-25
**Branch:** `arena/d62caac2-public-apis`
**Source:** https://github.com/public-apis/public-apis (read-only)
**Fork:** https://github.com/MrSalimzadeh/public-apis

---

## Table of contents

A. Repository findings
B. API ecosystem findings
C. MCP ecosystem findings
D. Arena.ai product opportunities
E. Integration Center architecture
F. Implementation roadmap
G. Decision matrix
H. Unresolved questions
I. Evidence and reproducibility

---

## A. Repository findings

### What the repository contains
The `public-apis` repository is a 3,417-line Markdown README plus Python validators (`scripts/validate/`), tests, three GitHub Actions workflows, and MIT license. It is an **index of ~2,813 free-tier APIs** across 51 categories plus 106 MCP servers, all listed as rows and not enriched with metadata.

### How it is structured
- `README.md` (the catalog)
- `scripts/` (validators + 2 unit-test files + `requirements.txt` + `github_pull_request.sh`)
- `.github/` (3 workflows + 2 issue/PR templates + 1 banner + sponsor logos)
- `CONTRIBUTING.md` (rules)
- `LICENSE` (MIT)
- `.gitignore`, `.gitattributes`

### How its catalog is maintained
- PR-based additions; format validator gate on push/PR; daily link-sweep cron.
- Validation checks: title syntax, description (capitalized, ≤100 chars, no trailing punctuation), auth set, HTTPS set, CORS set, alphabetical ordering, minimum 3 entries per category, Index membership.
- PR-time link check on added lines only; full-link check is daily cron.

### Its strengths
- Single artifact; minimal dependency surface; two-layer validation pattern; MCP section is conceptually separate.

### Its weaknesses
- Validator broken on live README (797 errors, 31 real alphabetical violations).
- Sequential link checker is unusable at scale.
- No structured catalog; no metadata; no health status.
- MCP section not validated.
- No releases, no tags.

### Engineering limitations
- Validator bugs are tracked (issue #10623 duplicate headings, #10556 timeout conflation, #10557 dead branch).
- Alphabetical-order violations exist in 31 of 51 categories.
- Open issues are mostly junk (3,940 open, only ~3 real).

### Future potential
- With Arena.ai's Integration Center: most valuable "discovery source" for Arena.ai's catalog.

## B. API ecosystem findings

### Catalog statistics (VERIFIED structural parse)
| Metric | Value |
|---|---|
| Total API rows | 2,813 (2,802 standard + 11 APILayer featured) |
| Unique names | 2,786 |
| Categories | 51 (+ APILayer featured) |
| Duplicate-named entries | 27 |
| MCP servers | 106 |
| Unique MCP names | 106 |
| Auth required | 1,418 (50%) |
| Anonymous | 1,395 (50%) |
| HTTPS support | 96% |
| CORS support | 46% yes / 37% unknown / 15% no |

### Category distribution (top 10 by size)
Development (281), Finance (139), Government (152), Geocoding (132), Cryptocurrency (127), Games & Comics (132), Open Data (120), Transportation (112), APILayer featured (11), Sports & Fitness (87)

### Most valuable APIs
- Model providers: Hugging Face, Cohere, OpenAI-compatible gateways
- Search/extraction: Open-Meteo, ipstack
- Auth: OAuth providers, JWT validators
- Cloud storage: Filestack, cloud storage providers

### Best genuinely accessible options
- Anonymous (No auth): 1,395 entries (weather, open-data, dev utilities)
- apiKey: 1,418 entries (need key)
- OAuth: N/A in catalog (mostly listed in `Auth` field as apiKey/No)

### High-value integrations
- FreeLLMAPI registry (from Machine Learning category)
- API Marketplace (from the catalog)
- Connection Manager (from the catalog)
- File Gallery integration (Cloud Storage category)

### Reliability concerns
- Catalog drift (daily changes)
- Live liveness unverified for all entries
- Duplicate-named entries; 27 categories with alphabetical violations

### Pricing and quota concerns
- Catalog does NOT contain pricing, quotas, or rate limits — Arena.ai must verify per-entry.
- Scoring "free" by name is wrong; "free" is wrong by proxy of the upstream catalog description. Verify each.

### Security findings
- Personal-data APIs (XposedOrNot, breaches) — flag.
- Web-extraction APIs — SSRF risk.
- File-upload APIs — content-scan risk.

## C. MCP ecosystem findings

### Catalog statistics (VERIFIED structural parse)
| Metric | Value |
|---|---|
| Total MCP entries | 106 |
| Unique names | 106 |
| Anonymous | 59 (56%) |
| apiKey | 27 (25%) |
| OAuth | 20 (19%) |
| stdio only | 11 (10%) |
| stdio + HTTP | 26 (25%) |
| HTTP only | 69 (65%) |
| SSE | 0 (legacy) |

### Transport analysis
- stdio: highest privilege; requires sandboxing; 10% of entries.
- HTTP: preferred for multi-user; 65% of entries.
- stdio+HTTP: 25% — best-of-both.

### Most promising MCP servers for Arena.ai
1. ContextFetch (web search/Markdown) — 65% of HTTP, no auth
2. crawlbrulee (EU web scraping) — apiKey
3. GitHub MCP — OAuth; repo intelligence
4. Filestack MCP — apiKey; File Gallery
5. Transcript Dock — OAuth; File Gallery + transcription
6. IPstack MCP — apiKey; geolocation
7. UnblockingAPI — apiKey; web extraction
8. Site-Shot — apiKey; screenshots

### Deployment models
- stdio: local subprocess; sandboxed (env isolation, cwd restriction, resource limits)
- HTTP: remote; direct deployment

### Security risks
- Supply chain (volunteer publications)
- SSRF (web extraction)
- Personal data (breaches, email lookups)
- Prompt injection (untrusted tool output)
- Arbitrary code execution (filesystem, Git)

### Integration opportunities
- Stage 3: MCP Hub (catalog + connection + permissions)
- Stage 4: Agent Tool Registry + execution

## D. Arena.ai product opportunities

20 opportunities in `integration-opportunities.json` — see `opportunity-map.md`.

### Features that can be added
- API Marketplace, MCP Hub, Connection Manager, API Playground, Integration Gateway, Agent Tool Registry, Monitoring, Proxy config, FreeLLMAPI registry.

### Existing features that can be enhanced
- FreeLLMAPI: import into Integration Gateway.
- Prompt Manager: integration-aware templates.
- File Gallery: cloud storage + processing.
- GitHub: code intelligence.
- Proxy: per-integration config.

### New product modules
- Integration Center (the main new module)

### Internal improvements
- Catalog import pipeline
- Credential vault
- MCP runtime
- Agent runner

## E. Integration Center architecture

See `integration-center-architecture.md`, `backend-architecture.md`,
`frontend-architecture.md`, `data-model.md`, `api-design.md`.

**Bottom line:** 10 components, 8 endpoint groups, 17 entities, 10 backend
services, 9 frontend pages, 6 stages of roadmap.

## F. Implementation roadmap

See `implementation-roadmap.md`.
- Stage 1: Foundation (weeks 1-6)
- Stage 2: API Experience (weeks 7-10)
- Stage 3: MCP Foundation (weeks 11-18)
- Stage 4: Agent Tool Ecosystem (weeks 19-26)
- Stage 5: Workflow Builder (weeks 27-42, deferred)
- Stage 6: Monitoring & Intelligence (weeks 43-50)

## G. Decision matrix

For every major proposed feature: see `priority-matrix.csv` and
`executive-summary.md`.

| Feature | Value | Feasibility | Security | Complexity | Priority |
|---|---|---|---|---|---|
| Marketplace | 5/5 | High | Medium | 3 | P0 |
| Credential storage | 5/5 | Medium | High | 4 | P0 |
| Integration Gateway | 5/5 | Medium | High | 5 | P0 |
| Connection Manager | 5/5 | High | Medium | 4 | P0 |
| MCP Hub | 5/5 | Medium | High | 4 | P0 |
| FreeLLMAPI registry | 5/5 | High | Low | 3 | P0 |
| Agent Tool Registry | 5/5 | Medium | High | 4 | P0 |
| API Playground | 4/5 | High | Low | 3 | P1 |
| Workflow Builder | 4/5 | Low | Medium | 5 | P2 |
| Monitoring | 4/5 | Medium | Medium | 3 | P2 |
| Integration Assistant | 4/5 | Medium | High | 4 | P2 |

## H. Unresolved questions

1. Is the Arena.ai source code accessible? — **No**
2. Does Arena.ai have a credential vault? — Unverified
3. Does Arena.ai have an MCP client? — Unverified
4. What is Arena.ai's data storage layer? — Unverified
5. What is Arena.ai's OAuth service? — Unverified
6. What is Arena.ai's observability pipeline? — Unverified

## I. Evidence and reproducibility

- Upstream repository: https://github.com/public-apis/public-apis
- Fork: https://github.com/MrSalimzadeh/public-apis
- Commits: 48c3fcf (upstream HEAD) / this session's research commits
- Test command: `cd scripts && python -m unittest discover tests/ --verbose` — 31 tests, 0 failures
- Test command: `python scripts/validate/format.py README.md` — exit 1, 797 errors
- Test command: `python scripts/validate/links.py README.md --only_duplicate_links_checker` — exit 1 (duplicates)
- Data: research/api-catalog/api-inventory.{json,csv} (2,813 entries); research/mcp-catalog/mcp-inventory.{json,csv} (106 entries)
- Known limitations: No Arena.ai source; shallow local clone; no live API calls performed.
