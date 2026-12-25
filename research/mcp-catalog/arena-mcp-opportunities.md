# MCP Opportunities for Arena.ai

**Verification date:** 2026-12-25
**Evidence classification:** INFERRED — qualitative curation, NOT liveness-verified
**Important:** This document ranks **categories and servers by fit**, not
verified quality or security. No individual MCP server has been inspected,
tested, or confirmed to work. Suitability ratings are planning guesses.

---

## 1. What MCP means for Arena.ai

MCP servers let AI agents call APIs as tools **without** Arena.ai having to
write adapter code. This is a major lever for Arena.ai's future agent
capability:

- **Agent tool registry** — Arena.ai could expose the 106 MCP servers as
  available agent tools.
- **FreeLLMAPI integration** — the MCP catalog can be a candidate source for
  FreeLLMAPI's "free/low-cost provider" registry (separate concern; see Phase H).
- **Integration Center MCP Hub** — a dedicated UI for MCP discovery,
  configuration, permission management, and health monitoring.

## 2. Priority MCP servers for Arena.ai (qualitative — NOT liveness-verified — no per-server audit was performed)

### High priority — directly useful for agent capabilities

| MCP server | Why | Arena.ai suitability |
|---|---|---|
| ContextFetch | Web search + page-as-Markdown for agents | High — no auth needed, public |
| crawlbrulee | EU-native web scraping to markdown | High — apiKey, focused |
| GitHub MCP | Read/write repos, PRs, issues | High — OAuth/GitHub |
| Filesystem | Read/write local files | Medium — only sandboxed |
| Git | Read/search/edit local git repos | Medium — sandboxed |
| Filestack MCP | Upload/transform/OCR/convert/sign files | High — File Gallery integration |
| IPstack MCP | IP geolocation / threat lookup | Medium — apiKey, useful for analytics |
| Transcript Dock | Transcribe videos (YouTube/TikTok/IG) | High — File Gallery integration |
| UnblockingAPI | Fetch pages that block bots | Medium — apiKey, web extraction |
| scrape.ly | Search 500+ ready-made scrapers | Medium — OAuth, web extraction |

### Medium priority — specialized use cases

| MCP server | Why | Arena.ai suitability |
|---|---|---|
| 12happy | Uptime monitoring | Low — internal ops |
| Data and APIs | Search 125+ data APIs | Medium — useful as discovery layer |
| Agent Nexus | Find agent-callable APIs | Medium — meta-discovery |
| VesselAPI MCP | Vessel search/positions/ETAs | Low — niche |
| Site-Shot | Website screenshots | Medium — File Gallery integration |
| EU Nordic Open Data | EU tenders/sanctions/VAT/ECB FX | Low — niche |
| BlockVectra | Blockchain RPC/indexed data | Low — niche |

### Low priority / not recommended for default deployment

| MCP server | Why | Arena.ai suitability |
|---|---|---|
| Filesystem | High privilege, untrusted input | NO — sandboxed only |
| Git | High privilege, untrusted input | NO — sandboxed only |
| aamio / Agent Nexus / Disban | Niche or personal-data adjacent | Careful |
| Personal-data servers (XposedOrNot, FindIP, ZeroBounce, Disban) | Personal data | Careful — consent flows |
| Social-media posting servers (ShortSync, ShapelessAI, SocialTap) | External side effects | Careful — explicit user consent |

## 3. Arena.ai MCP integration plan

### Stage 1 — Discovery
- Import the 106 MCP entries into Arena.ai's structured catalog
  (`research/mcp-catalog/mcp-inventory.json`) — the catalog's generic `HTTP`
  transport value is NOT spec-verified Streamable HTTP; verify per server.
- Classify each as: stdio, HTTP, or stdio+HTTP; auth required (No/apiKey/OAuth);
  personal data (Yes/No); destructive (Yes/No).

### Stage 2 — Read-only pilot
- Add a small MCP Hub UI: browse 106 servers, verify transport support, see auth
  required, check health.
- Pilot with no side effects: web extraction, search, research.

### Stage 3 — Write-capable with user consent
- Gate destructive servers (filesystem, Git, email sending) behind per-user
  consent.
- Audit logging for every tool call.

### Stage 4 — Multi-user production
- Per-user credentials for each server; per-workspace tool allowlists.
- Strict SSRF prevention (host allowlist + private-IP block) for web-extraction servers.

## 4. What must NOT be done

- Do not enable stdio servers in untrusted multi-user deployments without
  sandboxing.
- Do not pass personal data to MCP servers without explicit user consent.
- Do not expose write-capable tools (filesystem write, Git edit, send email)
  to untrusted models without user confirmation.
- Do not assume a marketplace listing means "secure" — verify each server
  independently.
- Do not bypass the per-tool permission gate.
