# Data Model — Arena.ai Integration Center

**Verification date:** 2026-12-25
**Evidence classification:** INFERRED / PLANNING-LEVEL

---

## 1. Entities (proposed — not assumed existing)

### 1.1 Core catalog entities

#### IntegrationProvider
- Unique name, official URL, pricing model, geo-restrictions, licensing.

#### IntegrationDefinition
- Unique id, provider id, category, subcategory, description, README source row,
  HTTPS support, CORS support, auth method, SDK info, last verified date.

#### IntegrationCategory
- Unique name, display order, parent category.

### 1.2 Connection entities

#### IntegrationConnection
- Unique id, user id (owner), provider id, status (active/paused/revoked),
  last successful request, last failure, latency, created, updated.
- Per-user and per-workspace isolation.

#### IntegrationCredential
- Unique id, connection id, type (apiKey/OAuth/basic/none),
  encrypted value, rotation date, expiry, status.
- Per-user encryption at rest.

#### OAuthGrant
- Unique id, connection id, access token, refresh token, scopes, issued,
  expires, refresh-token expiry.

### 1.3 Endpoint entities

#### APIEndpoint
- Unique id, definition id, path, method, parameters, response schema,
  documentation.
- Tracked but optional (some APIs don't have documented endpoints).

### 1.4 MCP entities

#### MCPServer
- Unique id, name, provider, transport (stdio/HTTP/SSE), auth method,
  installation method, install sources, description, last verified.

#### MCPTool
- Unique id, server id, name, description, input schema, output schema,
  deprecated.
- Discoverable, not hardcoded.

#### MCPPrompt
- Unique id, server id, name, description, input schema.

#### MCPResource
- Unique id, server id, name, URI template.

### 1.5 Execution entities

#### ToolDefinition
- Unique id, source (MCP/REST/custom), name, description, input schema,
  output schema, model compatibility, agent compatibility.

#### ToolPermission
- Unique id, tool id, user id (or workspace id), granularity (read/write/destructive),
  allowed.

#### IntegrationExecution
- Unique id, connection id, tool id, timestamp, latency, status, error,
  request id, response id.

#### IntegrationLog
- Unique id, execution id, level (info/warn/error), message, metadata.

#### AuditEvent
- Unique id, actor (user/system), action (connection create/revoke/test),
  resource, timestamp, metadata.

### 1.6 Usage entities

#### UsageRecord
- Unique id, user id, workspace id, connection id, tool id, timestamp,
  request count, tokens consumed, cost estimate, quota consumed.

#### ProviderQuota
- Unique id, provider id, quota type (requests/tokens/dollars),
  limit, current, resets.

#### IntegrationHealth
- Unique id, connection id, latency, success rate, error rate, last seen,
  quota status.

### 1.7 Workflow entities (Stage 5)

#### Workflow
- Unique id, user id, workspace id, name, description, status.

#### WorkflowNode
- Unique id, workflow id, type, position, config.

## 2. Relationships

```
IntegrationProvider (1) ─── (N) IntegrationDefinition
IntegrationDefinition (1) ─── (N) IntegrationConnection
IntegrationDefinition (1) ─── (N) APIEndpoint
IntegrationConnection (1) ─── (1) IntegrationCredential
IntegrationConnection (1) ─── (1) OAuthGrant (if OAuth)
IntegrationConnection (1) ─── (N) IntegrationExecution
IntegrationConnection (1) ─── (1) IntegrationHealth
IntegrationConnection (1) ─── (N) UsageRecord
MCPServer (1) ─── (N) MCPTool
MCPServer (1) ─── (N) MCPPrompt
MCPServer (1) ─── (N) MCPResource
ToolDefinition (1) ─── (N) ToolPermission
ToolDefinition (1) ─── (N) IntegrationExecution
Workflow (1) ─── (N) WorkflowNode (Stage 5)
```

## 3. Isolation model

- User-scoped: `(user_id, connection_id)` — users never see each other's connections.
- Workspace-scoped: `(workspace_id, connection_id)` — workspace members can share.
- Read-only catalog (IntegrationProvider/Definition) is global.

## 4. Retention

| Entity | Retention |
|---|---|
| IntegrationDefinition | Indefinite (matches upstream catalog liveness) |
| IntegrationConnection | Deleted on user/workspace deletion |
| IntegrationCredential | Deleted on connection deletion; logs redacted |
| OAuthGrant | Deleted on connection deletion; logs redacted |
| UsageRecord | 90 days (or a user-set retention) |
| IntegrationLog | 30 days |
| AuditEvent | 1 year (compliance) |
| IntegrationHealth | 90 days |

## 5. Indexes (proposed)

- `(user_id, status)` on IntegrationConnection — for Connection Manager list.
- `(workspace_id, status)` on IntegrationConnection — for workspace view.
- `(provider_id, last_verified)` on IntegrationDefinition — for catalog refresh.
- `(execution_id, timestamp)` on IntegrationLog — for audit queries.

## 6. What must be verified

- Arena.ai's existing data storage (Postgres/MySQL/MongoDB?).
- Arena.ai's existing auth model.
- Arena.ai's existing workspace model.
- Whether Integration Center is a new schema or extends the existing one.
