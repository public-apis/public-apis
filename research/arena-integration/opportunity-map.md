# Opportunity Map — Arena.ai Integration Center

**Verification date:** 2026-12-25
**Source:** `research/arena-integration/integration-opportunities.json` + mission spec
**Evidence classification:** INFERRED (opportunities are proposals — Arena.ai source unavailable)

---

## Methodology

Opportunities were derived by:
1. Mapping the public-apis catalog (51 categories + 106 MCP servers) to the mission-named Arena.ai product areas (none of which are verified to exist in Arena.ai).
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

## Capabilities enabled by the Integration Center (NOT verified to exist or not exist in Arena.ai today)

> Arena.ai source is unavailable in this sandbox — it is UNKNOWN whether Arena.ai
> already implements any of these capabilities. Nothing below asserts that a
> capability does not exist today. Rows marked "current-state unverified" are
> what the mission names as mission-named areas or what would be added by the
> Integration Center; NONE are verified.

| Capability | Current state (unverified) | With Integration Center (proposal) |
|---|---|---|
| Discovering integrations | Possibly manual research on README — UNVERIFIED | In-app marketplace |
| Connecting services | Possibly manual copy-paste of keys — UNVERIFIED | Connection Manager with health |
| Testing APIs | Possibly outside Arena.ai — UNVERIFIED | API Playground |
| Using agents with external tools | UNVERIFIED (unknown whether agents or MCP clients exist) | Agent Tool Registry + MCP Hub |
| Building multi-step pipelines | UNVERIFIED | Workflow Builder |
| Monitoring integrations | UNVERIFIED | Monitoring and analytics |
| Cost control | UNVERIFIED | Cost-tracking dashboard |
| AI-assisted integration setup | UNVERIFIED | Integration Assistant |

## Top 10 highest-leverage opportunities

1. **opp-001** API Marketplace — the catalog already exists in `public-apis`; import is the highest-leverage first step.
2. **opp-003** Credential storage — universal foundation.
3. **opp-007** Integration Gateway — multiplies every other opportunity.
4. **opp-011** FreeLLMAPI provider registry — directly maps to the mission-named FreeLLMAPI surface (unverified).
5. **opp-005** MCP Hub — the MCP ecosystem is the strongest agent-tool lever.
6. **opp-006** Agent Tool Registry — the mission-named future agent surface (unverified).
7. **opp-015** Proxy configuration — network flexibility.
8. **opp-004** API Playground — developer-confidence tool.
9. **opp-013** File Gallery integration — mission-named product area (unverified) to enhance.
10. **opp-002** Connection Manager — concrete UX the catalog needs (unverified).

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
- **Arena.ai-specific opportunities depend on Arena.ai source** — not available in this sandbox; every Arena.ai capability assumption is UNVERIFIED.
- **P0/P1/P2 are qualitative** — they are not measured by user demand or actual Arena.ai adoption.
- **No Arena.ai feature is asserted to exist or not exist** — mission-named areas are cited as mission-named areas, not as verified capabilities.
