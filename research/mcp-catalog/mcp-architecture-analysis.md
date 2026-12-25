# MCP Architecture Analysis — public-apis MCP Servers

**Verification date:** 2026-12-25
**Source:** `research/mcp-catalog/mcp-inventory.json` (structural parse) + official MCP docs (modelcontextprotocol.io)
**Evidence classification:** VERIFIED (inventory + official MCP docs) + INFERRED (Arena.ai application)

---

## 1. What MCP is (official, doc-verified)

MCP is a protocol that lets AI agents call APIs as tools. Official description:

> "Model Context Protocol servers let AI agents call APIs as tools. You install one into a client, Claude, Cursor, VS Code, instead of calling it from your own code."

Official transports (VERIFIED from modelcontextprotocol.io):
- **stdio** — newline-delimited JSON-RPC over a client-launched subprocess's standard streams.
- **Streamable HTTP** — each message is an HTTP POST to a single MCP endpoint; replies arrive as a JSON object or request-scoped SSE stream.
- Custom transports are allowed; servers MUST document connection establishment, framing, and cancellation.

**SSE is a legacy/deprecated transport** in newer protocol revisions — the official MCP spec (2026-07-28) defines stdio and Streamable HTTP as the standard bindings, with SSE as a legacy fallback. **Note:** the public-apis CONTRIBUTING.md still declares `SSE` as a valid transport value. This is stale and should not be treated as current best practice.

MCP entries and REST API entries are different shapes:
- MCP entries are **installed into a client** (stdio) or reached by HTTP — the catalog's `HTTP` transport value is NOT independently verified to be Streamable HTTP; per the 2026-07-28 MCP spec, Streamable HTTP is the standard remote binding. Treat `HTTP` as a close-but-unverified match.
- MCP entries do not have HTTPS/CORS columns (those apply to REST APIs).
- MCP entries have Install column with marketplace links.

## 2. Inventory statistics (VERIFIED structural parse, 2026-12-25)

| Metric | Value |
|---|---|
| Total MCP entries | 106 |
| Unique names | 106 |
| Authentication required | 47 of 106 (27 apiKey + 20 OAuth) |
| Explicitly anonymous (auth == "No") | 59 of 106 |
| Unknown (auth == null) | 0 of 106 |
| stdio transport | 11 (12%) |
| HTTP transport | 69 (65%) |
| stdio + HTTP | 26 (24%) |
| SSE | **0 entries** — none listed |
| Marketplace installs | Glama (82), npm (8), Cursor (5), MCP Registry (57), Anthropic Claude (7); 14 entries have no install link |

## 3. Entry structure (per-row)

Each MCP row has: Name (link) | Description | Auth | Transport | Install

There is **no column for the tool surface** (tools/resources/prompts) — Arena.ai
must discover tools at runtime from the server, not from the README.

## 4. Transport distribution and implications

| Transport | Count | Notes |
|---|---|---|
| stdio | 11 (12%) | Local subprocess — high-privilege surface |
| stdio + HTTP | 26 (24%) | Best-of-both; good for Arena.ai's mixed deployments |
| HTTP | 69 (65%) | Remote; lower local privilege |

**Key implication:** the majority of MCP servers (65%) are remote HTTP servers
(catalog value `HTTP`, not spec-verified Streamable HTTP), which are more
manageable for Arena.ai. The stdio-only subset (12% of entries — filesystem, git,
GitHub-adjacent Official-ish servers) requires a local subprocess and is the
highest-privilege surface.

## 5. Install field distribution

- **Glama** (82 entries) — the dominant directory. Glama is a curated MCP
  catalog; entries are flagged as "installed into a client."
- **npm** (8 entries) — official install path via npm.
- **Cursor** (5 entries) — install path via Cursor plugins.
- **MCP Registry** (57 entries) — the official `registry.modelcontextprotocol.io`.
- **Anthropic Claude directory** (7 entries).
- **No install link** — 14 entries (e.g. Filesystem, Git, BlockVectra).

Install/marketplace listings vary in quality; the Glama/MCP-Registry listings
do not guarantee quality. Arena.ai should verify each server's quality
independently.

## 6. Arena.ai integration shape

For Arena.ai, MCP has a structurally different role from REST APIs:
- MCP servers are **installed into Arena.ai clients** (or Arena.ai's own MCP
  client) — they are agent tools.
- MCP servers need a **runtime client** (stdio subprocess or Streamable HTTP).
- MCP servers need an **authentication context** (stdio env vars or HTTP OAuth).
- MCP servers are **not** "one URL to call" — they need a tool discovery step.

See `arena-mcp-opportunities.md` for the integration pattern.
