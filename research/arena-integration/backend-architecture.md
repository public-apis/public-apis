# Backend Architecture — Arena.ai Integration Center

**Verification date:** 2026-12-25
**Evidence classification:** INFERRED / PLANNING-LEVEL (Arena.ai source unavailable)

---

## 1. Backend layers (proposed)

```
┌──────────────────────────────────────────────────────────────────┐
│  Arena.ai Backend                                                 │
│                                                                    │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐  │
│  │ Integration │ │ Credential  │ │ OAuth       │ │ Connection  │  │
│  │ Gateway     │ │ Service     │ │ Service     │ │ Service     │  │
│  └─────────────┘ └─────────────┘ └─────────────┘ └─────────────┘  │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐  │
│  │ Tool        │ │ Execution   │ │ Monitoring  │ │ Usage       │  │
│  │ Registry    │ │ Engine      │ │ Service     │ │ Metering    │  │
│  └─────────────┘ └─────────────┘ └─────────────┘ └─────────────┘  │
│  ┌─────────────┐ ┌─────────────┐                                  │
│  │ Permission  │ │ Proxy       │                                  │
│  │ Service     │ │ Service     │                                  │
│  └─────────────┘ └─────────────┘                                  │
└──────────────────────────────────────────────────────────────────┘
```

## 2. Services in detail

### 2.1 Integration Gateway
**Responsibilities:**
- Request routing to per-provider adapters.
- Credential injection (per-connection API keys / OAuth bearers).
- Response normalization (consistent envelope).
- Retry policy (e.g., 3 retries with exponential backoff on 5xx/timeouts).
- Timeout handling (configurable per provider, default 15 s).
- Rate limiting (per-user, per-provider; uses token bucket).
- Audit logging (request id, user, provider, latency, status, error class).
- Secret redaction in logs.
- Cost estimation (per-request cost if the provider reports it).

**Adapter model:**
- Interface: `execute(connection, input, context) -> response`.
- Provider-specific adapters: IPstack, Open-Meteo, etc. — one adapter per API.
- Registry: adapters registered in the Integration Center.

### 2.2 Credential Service
**Responsibilities:**
- Stores API keys + OAuth tokens encrypted at rest.
- Per-user isolation: `(user_id, connection_id) -> credentials`.
- Per-workspace isolation: `(workspace_id, connection_id) -> credentials`.
- Rotation support: tokens expire → refresh.
- Redaction: never logged.

**Storage:**
- Encrypted vault keyed by connection; never in plain text.
- Recommended: env-managed key; treat as security-critical.

### 2.3 OAuth Service
**Responsibilities:**
- OAuth authorization flow (authorization code + PKCE).
- Token refresh.
- Scope validation.
- Per-connection token storage.

**Caveat:** OAuth flows are provider-specific; the Integration Gateway normalizes
token storage but cannot normalize every provider's OAuth flow. Each adapter
implementation must handle its own provider.

### 2.4 Connection Service
**Responsibilities:**
- CRUD for `IntegrationConnection` (user-scoped).
- Health monitoring (last successful request, last failure, latency).
- Connection testing ("test connection" callable).
- Connection status transitions (active → paused → revoked).

### 2.5 Tool Registry
**Responsibilities:**
- Tool discovery (from MCP servers).
- Tool schemas (input/output validation).
- Tool enable/disable per-user.
- Per-tool permissions (read-only vs write).
- Execution logs.

### 2.6 Execution Engine
**Responsibilities:**
- Tool execution (calls into MCP runtime or adapters).
- Timeout handling.
- Retry policy.
- Audit logging.
- Execution history.

### 2.7 Monitoring Service
**Responsibilities:**
- Per-connection health tracking (latency, failure rate, quota, last seen).
- Usage metering (request count, tokens consumed, cost).
- Token expiration tracking.
- Error history.
- Cost estimation per provider.

### 2.8 Usage Metering
**Responsibilities:**
- Count requests per user/workspace.
- Track quotas.
- Cost estimation per provider.
- Budget configuration.
- Alerts.

### 2.9 Permission Service
**Responsibilities:**
- Per-user tool permission checks.
- Per-user connection permission checks.
- Per-user scope validation.
- Dangerous-action confirmation.

### 2.10 Proxy Service
**Responsibilities:**
- Proxy config per integration (global / per-provider / per-integration / direct).
- Proxy exclusions.
- Connection testing.
- Failure handling.

## 3. What this is NOT

- Not a new service in a new process (unless Arena.ai's existing architecture calls for it — TBD).
- Not a new database (unless Arena.ai's data layer calls for it — see `data-model.md`).
- Not an external gateway proxy service (although deploying one is a valid option).

## 4. Recommended deployment shape

**Option A (recommended for MVP):** Inside the Arena.ai backend — single
process, in-process services.
- Easier to deploy.
- Simpler to observe.
- Easier to keep secrets in the same runtime.

**Option B:** Standalone Integration Gateway service.
- Independent deploy/scale.
- Stronger isolation.
- More complex ops.

**Recommendation:** Option A for MVP. Option B only if Arena.ai's Integration
Center needs scale beyond the app's existing backend capacity.

## 5. Known gaps (must be verified against Arena.ai source)

- Arena.ai's data storage layer.
- Arena.ai's auth layer.
- Arena.ai's HTTP client.
- Arena.ai's MCP client support.
- Arena.ai's observability pipeline.

**None of these are currently verifiable.**
