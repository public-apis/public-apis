# API Design — Arena.ai Integration Center

**Verification date:** 2026-12-25
**Evidence classification:** INFERRED / PLANNING-LEVEL (Arena.ai source unavailable)

---

## 1. Design principles

- Every endpoint is user-scoped and authorization-checked.
- Every endpoint validates its input against a schema.
- Errors return the consistent envelope:
  `{success: false, error: {code, message, detail}, request_id}`.
- Successful responses return:
  `{success: true, data, metadata: {request_id, timestamp, version}}`.
- All endpoints versioned: `/v1/integrations/...`.

## 2. Endpoint groups

### 2.1 Marketplace (discovery)

| Method | Path | Purpose | Authorization |
|---|---|---|---|
| GET | `/v1/integrations` | List catalog (paged, filterable) | Logged in |
| GET | `/v1/integrations/:id` | Get entry detail | Logged in |
| GET | `/v1/integrations/category/:name` | List by category | Logged in |
| GET | `/v1/integrations/:id/health` | Get health status | Logged in |

### 2.2 Connection manager

| Method | Path | Purpose | Authorization |
|---|---|---|---|
| POST | `/v1/integrations/connections` | Create connection | Logged in |
| GET | `/v1/integrations/connections` | List user's connections | Logged in |
| GET | `/v1/integrations/connections/:id` | Get connection detail | Owner |
| PATCH | `/v1/integrations/connections/:id` | Edit connection | Owner |
| DELETE | `/v1/integrations/connections/:id` | Remove connection | Owner |
| POST | `/v1/integrations/connections/:id/test` | Test connection | Owner |
| POST | `/v1/integrations/connections/:id/reconnect` | Re-establish | Owner |

### 2.3 MCP Hub

| Method | Path | Purpose | Authorization |
|---|---|---|---|
| GET | `/v1/mcp/servers` | List MCP servers | Logged in |
| GET | `/v1/mcp/servers/:id` | Get server detail | Logged in |
| POST | `/v1/mcp/servers/:id/connect` | Connect and start server | Logged in |
| POST | `/v1/mcp/servers/:id/disconnect` | Disconnect server | Owner |
| GET | `/v1/mcp/servers/:id/tools` | List tools | Owner |
| PATCH | `/v1/mcp/servers/:id/tools/:toolId` | Enable/disable tool | Owner |
| GET | `/v1/mcp/servers/:id/health` | Server health | Owner |

### 2.4 API Playground

| Method | Path | Purpose | Authorization |
|---|---|---|---|
| POST | `/v1/integrations/play/request` | Send a request | Owner |
| GET | `/v1/integrations/play/history` | Recent requests | Owner |
| DELETE | `/v1/integrations/play/history/:id` | Delete history | Owner |

### 2.5 Tool Registry

| Method | Path | Purpose | Authorization |
|---|---|---|---|
| GET | `/v1/tools` | List available tools | Logged in |
| GET | `/v1/tools/:id` | Get tool detail | Logged in |
| POST | `/v1/tools/:id/execute` | Execute tool | Owner |
| GET | `/v1/tools/:id/permissions` | Tool permissions | Owner |
| PATCH | `/v1/tools/:id/permissions` | Update permissions | Owner |

### 2.6 Monitoring and analytics

| Method | Path | Purpose | Authorization |
|---|---|---|---|
| GET | `/v1/integrations/analytics/usage` | Usage over time | Owner |
| GET | `/v1/integrations/analytics/health` | Health summary | Owner |
| GET | `/v1/integrations/analytics/cost` | Cost estimates | Owner |

### 2.7 Proxy & network

| Method | Path | Purpose | Authorization |
|---|---|---|---|
| GET | `/v1/integrations/proxy` | Get proxy config | Owner |
| PATCH | `/v1/integrations/proxy` | Update proxy config | Owner |
| POST | `/v1/integrations/proxy/test` | Test proxy config | Owner |

### 2.8 Usage metering

| Method | Path | Purpose | Authorization |
|---|---|---|---|
| GET | `/v1/integrations/quota` | Get quota status | Owner |
| PATCH | `/v1/integrations/quota` | Update budget | Owner |

## 3. Request/response examples

### POST /v1/integrations/connections

**Request:**
```json
{
  "definition_id": "api-0001-ipstack",
  "type": "apiKey",
  "credentials": {"apiKey": "..."},
  "proxy_override": "direct"
}
```

**Response (201):**
```json
{
  "success": true,
  "data": {
    "id": "conn-001",
    "status": "active",
    "last_successful_request": null,
    "last_failure": null
  },
  "metadata": {"request_id": "req-abc123", "timestamp": "2026-12-25T00:00:00Z", "version": "1.0"}
}
```

### POST /v1/integrations/play/request

**Request:**
```json
{
  "connection_id": "conn-001",
  "method": "GET",
  "path": "/",
  "headers": {"Accept": "application/json"},
  "params": {"ip": "8.8.8.8"}
}
```

**Response (200):**
```json
{
  "success": true,
  "data": {
    "status_code": 200,
    "body": {"city": "Mountain View", "country": "United States"},
    "latency_ms": 124,
    "headers": {"content-type": "application/json"}
  },
  "metadata": {"request_id": "req-def456", "timestamp": "2026-12-25T00:00:01Z", "version": "1.0"}
}
```

## 4. Authorization rules

- All endpoints require a logged-in user.
- All object-scoped endpoints require ownership or workspace-membership.
- Administrative endpoints (budget, workspace connections) require workspace admin.

## 5. Security rules

- Secrets never in plain JSON.
- Credentials redacted in responses.
- Execution logs never contain secrets.
- OAuth tokens never sent to clients.

## 6. Versioning

- `/v1/` is the current version.
- Schema additions are non-breaking.
- Removed/renamed fields require a new major version.
