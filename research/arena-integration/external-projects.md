# External Projects — detailed reference

**Verification date:** 2026-12-25
**Evidence classification:** DOCUMENTED + INFERRED

---

## 1. MCP (Model Context Protocol)

- **Purpose:** Let AI agents call APIs as tools via a standard protocol.
- **Architecture:** stdio / Streamable HTTP / legacy SSE; JSON-RPC;
  initialize handshake; tool discovery.
- **Licensing:** Apache 2.0 (official spec).
- **Official repo:** https://github.com/modelcontextprotocol/servers
- **Official docs:** https://modelcontextprotocol.io
- **Arena.ai fit:** **Adopt** — primary agent-tool transport.

## 2. Glama (MCP directory)

- **Purpose:** Curated MCP server catalog.
- **Architecture:** Web-based directory + MCP registry mirror.
- **Licensing:** Closed.
- **Repo:** https://github.com/glama/glama
- **Arena.ai fit:** Read from Glama; verify per-server.

## 3. MCP Registry (official)

- **Purpose:** Official MCP server registry (registry.modelcontextprotocol.io).
- **Architecture:** Public registry; install-time.
- **Licensing:** Varies per server.
- **Arena.ai fit:** Official source for MCP install info; treat as read-only.

## 4. OpenAPI

- **Purpose:** API documentation standard.
- **Architecture:** YAML/JSON; tooling ecosystem.
- **Licensing:** OpenAPI Specification License.
- **Arena.ai fit:** Adopt as the documentation format for the Marketplace.

## 5. Postman

- **Purpose:** API testing + collections.
- **Architecture:** SaaS + desktop.
- **Licensing:** Closed.
- **Arena.ai fit:** Reference; not adoption.

## 6. Insomnia

- **Purpose:** Open-source API client.
- **Licensing:** MIT-style.
- **Arena.ai fit:** Reference UI/UX.

## 7. n8n

- **Purpose:** Workflow automation (open-source).
- **Architecture:** Node-based; web UI; self-hosted.
- **Licensing:** Fair-code (Fair Source 0.9).
- **Arena.ai fit:** Learn workflow-engine patterns; don't copy.

## 8. Node-RED

- **Purpose:** Flow-based automation (open-source).
- **Licensing:** Apache 2.0.
- **Arena.ai fit:** Learn flow-UX patterns.

## 9. LangChain

- **Purpose:** Agent orchestration framework.
- **Licensing:** MIT.
- **Arena.ai fit:** Learn agent-abstraction patterns; not adoption.

## 10. LlamaIndex

- **Purpose:** RAG + document frameworks.
- **Licensing:** MIT/LlamaIndex License.
- **Arena.ai fit:** Learn retrieval patterns; not adoption.

## 11. Pipedream

- **Purpose:** Workflow automation (serverless).
- **Licensing:** Closed.
- **Arena.ai fit:** Avoid for internal integration.

## 12. Zapier

- **Purpose:** Workflow automation (SaaS).
- **Licensing:** Closed.
- **Arena.ai fit:** Avoid for internal integration.

## 13. Per-project Arena.ai verdict

| Project | Adopt? |
|---|---|
| MCP | YES |
| MCP Registry | YES (read-only) |
| Glama | Read-only reference |
| OpenAPI | YES (format) |
| Postman | Learn |
| Insomnia | Learn |
| n8n | Learn |
| Node-RED | Learn |
| LangChain | Learn |
| LlamaIndex | Learn |
| Pipedream | Avoid |
| Zapier | Avoid |
