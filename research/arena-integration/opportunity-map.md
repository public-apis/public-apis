# Opportunity Map — Arena.ai Integration Center

**Verification date:** 2026-12-25
**Source:** `research/arena-integration/integration-opportunities.json` + mission spec
**Evidence classification:** INFERRED (opportunities are proposals — Arena.ai source unavailable)

---

## Methodology

Opportunities were derived by:
1. Mapping the public-apis catalog (51 categories + 106 MCP servers) to Arena.ai's existing product areas.
2. Mapping the mission's Phase J opportunity list (search, OCR, transcription, storage, etc.).
3. Scoring by user value, strategic value, technical feasibility, security complexity, and dependencies.

## Top 20 opportunities (P0 = foundation, P1 = high, P2 = medium)

### P0 — Foundation

| ID | Name | Value | Complexity | Stage |
|---|---|---|---|---|
| opp-003 | Secure credential storage + redaction | 5/5 | 4 | 1 |
| opp-001 | API Marketplace — searchable catalog | 5/5 | 3 | 1 |
| opp-002 | Connection Manager | 5/5 | 4 | 1 |
| opp-007 | Integration Gateway (per-provider adapters) | 5/5 | 5 | 1 |
| opp-011 | FreeLLMAPI provider registry | 5/5 | 3 | 1 |
| opp-005 | MCP Hub — MCP server discovery and management | 5/5 | 4 | 3 |
| opp-006 | Agent Tool Registry | 5/5 | 4 | 4 |

### P1 — High value

| ID | Name | Value | Complexity | Stage |
|---|---|---|---|---|
| opp-004 | API Playground | 4/5 | 3 | 2 |
| opp-013 | File Gallery cloud-storage integration | 4/5 | 4 | 2 |
| opp-014 | GitHub integration for code intelligence | 4/5 | 3 | 3 |
| opp-015 | Proxy configuration per integration | 4/5 | 3 | 1 |
| opp-016 | Web extraction and research assistant | 4/5 | 3 | 3 |
| opp-019 | External open-data research | 3/5 | 2 | 3 |
| opp-020 | Cost and usage controls | 4/5 | 3 | 2 |

### P2 — Medium value

| ID | Name | Value | Complexity | Stage |
|---|---|---|---|---|
| opp-008 | Workflow Builder | 4/5 | 5 | 5 |
| opp-009 | Monitoring and analytics dashboard | 4/5 | 3 | 6 |
| opp-010 | Integration Assistant | 4/5 | 4 | 6 |
| opp-012 | Prompt Manager integration-aware templates | 4/5 | 3 | 2 |
| opp-017 | Email verification and notification | 3/5 | 3 | 2 |
| opp-018 | Geolocation and weather context for agents | 2/5 | 2 | 4 |

## What Arena.ai can do that it cannot do today

| Capability | Today | With Integration Center |
|---|---|---|
| Discovering integrations | Manual research on README | In-app marketplace |
| Connecting services | Manual copy-paste of keys | Connection Manager with health |
| Testing APIs | Outside Arena.ai | API Playground |
| Using agents with external tools | Not possible | Agent Tool Registry + MCP Hub |
| Building multi-step pipelines | Not possible | Workflow Builder |
| Monitoring integrations | Not possible | Monitoring and analytics |
| Cost control | Not possible | Cost-tracking dashboard |
| AI-assisted integration setup | Not possible | Integration Assistant |

## Top 10 highest-leverage opportunities

1. **opp-001** API Marketplace — the catalog already exists in `public-apis`; import is the highest-leverage first step.
2. **opp-003** Credential storage — universal foundation.
3. **opp-007** Integration Gateway — multiplies every other opportunity.
4. **opp-011** FreeLLMAPI provider registry — directly maps to Arena.ai's strongest product surface.
5. **opp-005** MCP Hub — the MCP ecosystem is the strongest agent-tool lever.
6. **opp-006** Agent Tool Registry — Arena.ai's future agent product.
7. **opp-015** Proxy configuration — network flexibility.
8. **opp-004** API Playground — developer-confidence tool.
9. **opp-013** File Gallery integration — concrete existing product area to enhance.
10. **opp-002** Connection Manager — concrete existing UX the catalog needs.

## Top 10 opportunities that should be avoided (given low ROI / high risk)

1. **opp-018** Geolocation/weather context — low ROI, privacy concerns.
2. **opp-017** Email verification — personal data, low ROI for Arena.ai's core.
3. **opp-014** GitHub code intelligence — high ROI only if Arena.ai is a developer tool.
4. **opp-008** Workflow Builder — high complexity, low ROI for MVP.
5. **opp-010** Integration Assistant — high AI-risk, should be deferred until the Integration Center exists.
6. **opp-009** Monitoring — should not be built before the gateway + tool registry exist.
7. **opp-012** Prompt Manager templates — low ROI for Arena.ai's primary audience.
8. **opp-019** External open-data — good but not MVP.
9. **opp-020** Cost controls — necessary but premature.
10. **opp-016** Web extraction — high risk, should be pilot-scoped.

## Risks of the opportunity map itself

- **The map is not liveness-verified** — each opportunity assumes the listed APIs still work. Verification is a separate phase (see `verification-status.json` and Phase B/C).
- **Arena.ai-specific opportunities depend on Arena.ai source** — not available in this sandbox.
- **P0/P1/P2 are qualitative** — they are not measured by user demand or actual Arena.ai adoption.
