# Arena.ai Integration Center — Architecture

**Verification date:** 2026-12-25
**Evidence classification:** INFERRED / PLANNING-LEVEL (Arena.ai source unavailable)

---

## 1. Position in Arena.ai

The Integration Center is a **new independent product area**, not a feature flag
inside the Model Manager or Prompt Manager. It is the unified entry point for:
- Discover (API Marketplace)
- Connect (Connection Manager)
- Manage (Health + permissions)
- Test (API Playground)
- Use (Agent Tool Registry + Workflow Builder)
- Monitor (Analytics + cost control)

**Explicit separation of concerns:**
- FreeLLMAPI = **provider registry** (which models are available).
- Integration Center = **connection & tool discovery + execution** (how users and agents access external services).
- Shared infrastructure: credential vault, OAuth service, HTTP client, MCP runtime.

## 2. Component map

```
┌──────────────────────────────────────────────────────────────────────┐
│                      Arena.ai Integration Center                      │
│                                                                        │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐    │
│  │   API Marketplace │  │    MCP Hub       │  │ Connection Mgr   │    │
│  │  (catalog)        │  │  (MCP discovery) │  │ (per-user)       │    │
│  └──────────────────┘  └──────────────────┘  └──────────────────┘    │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐    │
│  │   API Playground  │  │ Agent Tool Registry│ │ Workflow Builder │   │
│  │  (tester)         │  │ (tools available  │ │ (pipelines)      │    │
│  │                   │  │  to agents)       │ │                  │    │
│  └──────────────────┘  └──────────────────┘  └──────────────────┘    │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐    │
│  │ Monitoring        │  │ Integration      │  │ Proxy/Network    │    │
│  │ (usage/health)    │  │ Assistant        │  │ config           │    │
│  └──────────────────┘  └──────────────────┘  └──────────────────┘    │
└──────────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌──────────────────────────────────────────────────────────────────────┐
│                      Integration Gateway (backend)                    │
│   router · auth injection · response normalization · rate limiting   │
│   · retries · error normalization · audit logging · secret redaction │
└──────────────────────────────────────────────────────────────────────┘
                              │
              ┌───────────────┼────────────────────┐
              ▼               ▼                    ▼
   ┌─────────────┐   ┌────────────────┐   ┌──────────────────┐
   │ REST adapter │   │  MCP runtime   │   │  Provider registry│
   │ (per-API)    │   │ (per-server)   │   │ (FreeLLMAPI +    │
   │              │   │ stdio / HTTP   │   │  MCP catalog)    │
   └─────────────┘   └────────────────┘   └──────────────────┘
```

## 3. Ten components

### 3.1 API Marketplace (discovery)
- **Capabilities:** Categories, subcategories, search, filters (free/freemium/
  paid, auth required, protocol, difficulty, security indicators), favorites,
  recently viewed, documentation preview, provider info, health status.
- **Data source:** the public-apis catalog (imported), enriched with
  per-entry metadata. NOT a live call.
- **Relation to FreeLLMAPI:** the catalog feeds the provider registry; the
  marketplace shows generic APIs, including model providers.

### 3.2 MCP Hub (discovery + management)
- **Capabilities:** MCP catalog, search, transport compatibility, install
  info, connection management, permission management, tool discovery, tool
  enable/disable, resources, prompts, health, logs, security assessment,
  connection testing, user/workspace-level connections.
- **Data source:** the 106-entry MCP catalog in `research/mcp-catalog/`.
- **Key distinction:** MCP entries are installed into Arena.ai's own client
  (stdio) or reached via Streamable HTTP — different from REST APIs.

### 3.3 Connection Manager
- **Capabilities:** Add/remove/reconnect connections, OAuth authorization,
  API-key config, credential status, token expiration, refresh-token mgmt,
  permission scopes, connection health, last successful request, usage stats,
  per-user and per-workspace isolation.

### 3.4 API Playground
- **Capabilities:** HTTP methods, headers, query params, request body, auth,
  endpoint testing, response viewer, JSON formatting, status codes, execution
  time, error inspection, request history, saved requests, code snippets.

### 3.5 Integration Gateway
- **Capabilities:** API request routing, authentication, credential injection,
  request validation, response normalization, rate limiting, quota management,
  retry policies, timeout handling, error normalization, audit logging, secret
  redaction, usage tracking, provider-specific adapters.
- **Boundary:** Gateway is a backend component; the Integration Center is the UI.

### 3.6 Agent Tool Registry
- **Capabilities:** Tool discovery, tool schemas, input/output validation,
  enable/disable, user consent, dangerous-action confirmation, execution logs,
  model compatibility, agent compatibility.

### 3.7 Workflow Builder
- **Capabilities:** AI models + external APIs + MCP servers + user files +
  prompts + conditional logic + data transformation + scheduling + triggers +
  notifications.
- **Boundary:** Workflow Builder is the most complex component; defer to Phase
  Stage 5. MVP excludes it.

### 3.8 Monitoring and Analytics
- **Capabilities:** API usage, request counts, response times, failure rates,
  quotas, cost estimates, provider health, token expiration, connection status,
  error history, per-user and per-workspace usage.

### 3.9 Integration Assistant
- **Capabilities:** AI-guided API discovery, comparison, auth help, connection
  configuration, request examples, error diagnosis, integration suggestions,
  workflow creation.
- **Boundary:** AI-generated actions that expose data or change state require
  user confirmation.

### 3.10 Proxy & Network Configuration
- **Capabilities:** Global proxy, per-integration proxy, direct mode, proxy
  inheritance, exclusions, per-provider routing, connection testing, failure handling.

## 4. Why a central Integration Gateway?

- It is the only place to enforce **auth + rate limits + retries + audit**.
- It enables **response normalization** — all adapters return a consistent
  `{success, data, error, metadata}` envelope.
- It is the only place to enforce **per-user + per-workspace isolation**.
- It is the seam where **cost estimation** lives.

## 5. What the Integration Center is NOT

- Not a model provider (FreeLLMAPI).
- Not a workflow engine (Phase 5).
- Not an analytics pipeline (Monitoring is observability, not a separate
  product).
- Not a public-facing app — it is a Arena.ai internal product area.

## 6. Arena.ai MVP scope

**Stage 1 MVP** (Stage 1–2 of the roadmap):
- API Marketplace (discovery, search, filters)
- Connection Manager (add/remove/test)
- Secure credential storage
- API Playground
- Proxy configuration
- Basic health signals

**Deferred** (Stage 4–6):
- MCP Hub (Stage 3), Agent Tool Registry (Stage 4), Workflow Builder (Stage 5),
  Monitoring (Stage 6), Integration Assistant (Stage 6).
