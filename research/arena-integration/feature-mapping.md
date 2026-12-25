# Feature Mapping — Arena.ai Product Areas ↔ Integration Center

**Verification date:** 2026-12-25
**Evidence classification:** UNAVAILABLE — Arena.ai source not accessible
**Important:** Every feature below is marked INFERRED. The mission requires
Arena.ai compatibility analysis to distinguish VERIFIED (source code) from
documented (product owner) from INFERRED (available info) from UNKNOWN. Since
the Arena.ai application source is not accessible in this sandbox, ALL
feature mapping is INFERRED/UNKNOWN — no Arena.ai feature is claimed to exist.

---

## Product areas (per mission — NOT verified to exist)

| Mission-named area | Status in Arena.ai | Integration Center mapping |
|---|---|---|
| AI model usage and management | UNKNOWN | Model Manager → API provider registry (opp-011) |
| FreeLLMAPI integration | UNKNOWN (mentioned in mission as existing/planned) | Provider registry overlaps with opp-011 |
| Prompt Manager | UNKNOWN | Prompt Manager → integration-aware prompt templates (opp-012) |
| Prompt collections | UNKNOWN | Prompt Manager integration |
| Prompt covers and images | UNKNOWN | Not directly relevant |
| File Gallery | UNKNOWN | File Gallery → cloud-storage + processing (opp-013) |
| File categorization and filtering | UNKNOWN | Preserved by Integration Center; not a block |
| Appearance customization | UNKNOWN | Not directly relevant to Integration Center |
| GitHub connectivity | UNKNOWN (mentioned in mission) | GitHub → code intelligence (opp-014) |
| External service connectivity | UNKNOWN | Integration Center (the entire map) |
| Proxy configuration for selected services | UNKNOWN (mentioned in mission) | Proxy config → opp-015 |
| Multi-model capabilities | UNKNOWN | Model Manager → opp-011 |
| Future agent capabilities | UNKNOWN | Agent Tool Registry → opp-006 |
| A broad integration ecosystem | UNKNOWN | The Integration Center |

## Arena.ai-feature overlaps with the Integration Center

### Model Manager
- Locks model metadata (name, provider, compatibility), model selection,
  health, tool-calling compatibility.
- Arena.ai's Integration Center should import model-provider entries from the
  Machine Learning category of the public-apis catalog and treat the
  FreeLLMAPI provider registry as an integration of this catalog.
- Arena.ai's Model Manager is the **owner** of provider metadata; the
  Integration Center is the **consumer** for tool discovery.

**Arena.ai responsibility:** JSON registry per provider, health status,
compatibility flags.

### FreeLLMAPI
- **Separation of concerns:** FreeLLMAPI is a **provider registry** (model
  provider discovery). The Integration Center is a **connection & tool
  discovery** system. They overlap on provider metadata but solve different
  problems.
- Shared infrastructure: OAuth/API-key vault (opp-003) and the Integration
  Gateway (opp-007).
- The Integration Center must not replace FreeLLMAPI — it should be a new
  product area that consumes the FreeLLMAPI provider registry.

### Prompt Manager
- Prompt Manager is **not** the Integration Center — it is a prompt library.
- Prompt templates with external variables (opp-012) are the bridge:
  Arena.ai's Prompt Manager can reference tool outputs and API URLs.
- Saved API configurations can be attached to prompts.

### File Gallery
- File Gallery is the user file experience.
- Integration Center adds:
  - Cloud-storage adapters (opp-013).
  - File processing adapters (OCR, transcription, conversion).
- File Gallery's categorization/filtering/organization is preserved.

### GitHub connectivity
- GitHub API → repo discovery, issue analysis, PR analysis, commit summaries,
  code intelligence (opp-014).
- The GitHub MCP server (official, in the MCP section of the public-apis
  catalog) is a direct surface for this.

### Proxy and network configuration
- **Crucial, per mission spec:** some services require a proxy or VPN, others
  must connect directly. The Integration Center should make network behavior
  explicit and configurable (opp-015).
- Per-provider routing, per-integration proxy config, connection testing,
  failure handling — all required.
- Arena.ai's existing proxy config (if any) is an overlapping concern —
  see `research/arena-integration/backend-architecture.md`.

## Connection to Arena.ai features NOT mentioned but implied

| Implied area | Integration Center mapping |
|---|---|
| Settings | Integration Center settings live in user settings |
| Logging/Audit | Integration Center logs go to Arena.ai's observability pipeline |
| Notifications | Integration health alerts → Arena.ai notifications |

## Verification gaps — what must be confirmed

1. Does Arena.ai have a credential vault today?
2. Does Arena.ai have an OAuth service today?
3. Does Arena.ai have an HTTP client today?
4. Does Arena.ai have an MCP client (e.g., for Cursor or similar)?
5. Does Arena.ai have a workflow/automation engine?
6. Does Arena.ai have an AI agent tool system?
7. Does Arena.ai have an observability pipeline?

**Until these are confirmed, Arena.ai architectural recommendations are planning-level only.**
