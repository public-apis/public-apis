# Frontend Architecture — Arena.ai Integration Center

**Verification date:** 2026-12-25
**Evidence classification:** INFERRED / PLANNING-LEVEL

---

## 1. Page structure

```
/integrations                  ← Integration Center dashboard
/integrations/marketplace      ← API Marketplace
/integrations/mcp              ← MCP Hub
/integrations/connections      ← Connection Manager
/integrations/play             ← API Playground
/integrations/tools            ← Agent Tool Registry
/integrations/monitor          ← Monitoring & analytics
/integrations/settings         ← Proxy / network config
/integrations/:id              ← Integration details
```

## 2. Components

### 2.1 Dashboard (`/integrations`)
- Overview of connections + health
- Recently connected
- Recommended integrations
- Health summary (failure rates, quota)
- Quick-add actions

### 2.2 API Marketplace (`/integrations/marketplace`)
- Search + filters (category, auth, protocol, security, price)
- Favorites
- Documentation preview (link to provider docs)
- Health indicators (last-verified, last-successful)
- "Add connection" CTA

### 2.3 MCP Hub (`/integrations/mcp`)
- Search + filter (transport, auth, marketplace)
- Health indicators
- "Connect" CTA (per-transport)
- Tool list on selection
- Security assessment badge (personal data, destructive, SSRF-sensitive)

### 2.4 Connection Manager (`/integrations/connections`)
- List of user connections
- Per-connection: status, last success, latency, tokens remaining
- Test button
- Edit (proxy, credentials)
- Remove

### 2.5 API Playground (`/integrations/play`)
- Method dropdown (GET/POST/PATCH/DELETE)
- Path + query parameters
- Headers + body
- Auth dropdown
- Response viewer + status code + latency
- Request history sidebar
- Code snippet generator (curl, Python, JavaScript)

### 2.6 Agent Tool Registry (`/integrations/tools`)
- Tool list (from MCP servers + REST tools)
- Per-tool: permissions, last used, health
- Enable/disable per user
- Execution logs

### 2.7 Monitoring (`/integrations/monitor`)
- Per-connection usage chart
- Cost estimates
- Failure rate timeline
- Token expiration timeline

### 2.8 Settings (`/integrations/settings`)
- Global proxy
- Per-integration proxy override
- Direct mode
- Connection testing

## 3. Design principles

- **Every screen is user-scoped.** No screen shows another user's data.
- **Sensitive data never appears in the UI.** API keys, OAuth tokens, secret values are never returned to clients.
- **Health is visible.** Every screen showing a connection surfaces health + age.
- **Errors are concrete.** Errors show a code + a fix + a link to the relevant doc.
- **Progressive disclosure.** The dashboard shows the top 3 + health; details are one click away.
- **Consent screens for destructive actions.** "Send email" requires a confirmation dialog.

## 4. Component hierarchy

```
IntegrationCenter
├── Sidebar (sections)
├── Dashboard
├── Marketplace
│   ├── SearchBar
│   ├── Filters (category, auth, protocol, price, security)
│   └── EntryCard
├── MCPHub
│   ├── SearchBar
│   ├── TransportBadge
│   ├── SecurityBadge
│   └── EntryCard
├── ConnectionManager
│   ├── ConnectionList
│   └── ConnectionDetail
├── Playground
│   ├── RequestBuilder
│   └── ResponseViewer
├── ToolRegistry
│   └── ToolList + ToolDetail
├── Monitoring
│   └── Charts
└── Settings
```

## 5. Backend API usage

Each section consumes `/v1/integrations/...` and `/v1/mcp/...` endpoints
(see `api-design.md`). The frontend does not call external APIs directly —
the Arena.ai backend (Integration Gateway) does. This preserves secrets and
enables per-user credential isolation.

## 6. Known gaps

- No Arena.ai design system has been inspected in this sandbox. The proposed
  design must be reviewed against the real Arena.ai component library.
- Mobile responsiveness is unspecified.
- Accessibility (WCAG) requirements are unspecified.

See `integration-center-architecture.md` for the higher-level component map.
