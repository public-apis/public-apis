# Arena.ai Integration Capability Matrix

**HEAD:** `912c46d` | **Branch:** `arena/d62caac2-public-apis` | **Mission:** ARENA-PUBLIC-API-DEEP-INTELLIGENCE-AND-ROOT-CAUSE-AUDIT-001

This matrix states what Arena.ai can safely consume from this repository, today, and what it cannot. **"offline-discovery"** means "present in this audit's reasoning and documentation — no live integration is performed."

## 1. Integration areas

| Integration area | Ready? | Status | Evidence |
|---|---|---|---|
| Discovery / browsing by category | ✅ Yes | METADATA_ONLY | 52 categories, 2,813 API records |
| Discovery / MCP browsing | ✅ Yes | METADATA_ONLY | 106 MCP records, transports + install links (source-listed) |
| Runtime adapter (consume bundle) | ✅ Yes | METADATA_ONLY | 53/53 validator checks; checksum-verified |
| Schema-driven record validation | ✅ Yes | METADATA_ONLY | Draft 2020-12 schema; 7/7 schema tests |
| Example/seed data for UI | ✅ Yes | METADATA_ONLY | 16 examples (13 real + 3 documented-absent) |
| Per-category discovery (APILayer featured = separate) | ✅ Yes | METADATA_ONLY | 11 records, unknown auth |
| Per-record execution / call | ❌ **NO** | UNAVAILABLE — no endpoints documented | 0/2813 with endpoint definition |
| Per-record health signal | ❌ **NO** | UNAVAILABLE — no latency/availability/uptime | 0 records with such fields |
| Per-record rate limit | ❌ **NO** | UNAVAILABLE — no rate-limit metadata | 0 records with such fields |
| Per-record pricing/license | ❌ **NO** | UNAVAILABLE — no licensing/pricing | 0 records with such fields |
| Per-record provider/owner | ❌ **NO** | UNAVAILABLE — provider_id null everywhere | 0 records with provider_id |
| Per-record OAuth/credential placement | ❌ **NO** | UNAVAILABLE — no documented credential placement | 0 records with auth_template |
| Per-record MCP tool list | ❌ **NO** | UNAVAILABLE — tools_known empty | 0 records with tools_known |
| Per-record verified transport | ❌ **NO** | UNAVAILABLE — no verification | 0 records with verified_transports |
| Per-record verified install | ❌ **NO** | UNAVAILABLE — trust = untrusted-source-metadata | 0 records with verified install |
| Per-record MCP protocol version | ❌ **NO** | UNAVAILABLE | 0 records with protocol_version |
| Per-record OAuth profile (RFC 9728) | ❌ **NO** | UNAVAILABLE | 0 records with oauth_profile |
| Authoritative discovery of live APIs | ❌ **NO** | UNAVAILABLE — source-listed only | all records `source-listed-unverified` |
| Authoritative current health of APIs | ❌ **NO** | UNAVAILABLE — no health signal in this repo | none |
| Full-text safe dedup | ✅ Yes with caveat | METADATA_ONLY | 27 duplicate names + 8 URL groups; no enforcement in CI |

## 2. Recommended Arena.ai integrations (offline)

| Integration | Source artifact | Trust | Notes |
|---|---|---|---|
| Browse catalog by category | `research/arena-integration/public-apis-runtime-bundle.json` | high (checksum-verified) | Render `auth_class`/`execution_readiness` honestly |
| Browse APILayer featured (separate) | same bundle, `cat-apilayer-apis` | high | Distinct section; render unknown_hold |
| Browse MCP catalog | same bundle (`mcp_servers`) | high on metadata; transports unchanged | Mark install metadata as untrusted |
| MCP install links (selectively) | same bundle (`install_metadata`) | **untrusted-source-metadata** | Always render with trust label |
| Schema validation | same bundle + `public-apis-runtime-bundle.schema.json` | high | 53/53 checks |
| Example seed data | `runtime-bundle-examples.json` | high | 3 documented-absent classifications stay absent |
| Discovery by constraint (no key, no auth) | bundle (`auth_class == explicitly_anonymous`) | high | Filter by source |
| Discovery by constraint (HTTPS) | bundle (`supports_https == true`) | high | Filter by source |

## 3. What is NOT safe to claim in Arena.ai

Do not claim, present, or display:

- "Executable" / "callable" / "ready-to-call" — **0 records qualify**
- "Live" / "verified" / "healthy" — **0 records are verified**
- "Streamable HTTP" transport — **0 records claim it**
- "SSE" — **0 records claim it**
- "Pricing" / "Licensed" / "Rate limited" — **0 records carry these**
- "Provider" / "Official MCP listing" — **0 records carry provider_id**

## 4. Suggested Arena.ai integration states

| State | Meaning | Arena.ai behavior |
|---|---|---|
| METADATA_ONLY | bundle data is reference; not execution | browse/render/filter |
| UNAVAILABLE | Arena.ai must not pretend | surface as not-supported; show upstream link instead |
| VERIFIED | not present in this data | never display for this repo |

## 5. Read-only consumers, by purpose

- **Public APIs browser**: catalog + categories + auth/HTTPS/CORS labels.
- **MCP catalog browser**: names, descriptions, auth, install links, and **explicitly-labeled** transport claims.
- **Runtime adapter**: consume the bundle, validate against the schema, the 53-check validator, and the checksum.
- **Static UI**: examples (all 16, including 3 documented-absent classifications).

**Readiness: this repository is suitable for METADATA_ONLY integration. It is NOT suitable for execution, tool-calling, credential automation, or health-signal dashboards.**
