# Arena Glass AI × Public APIs — Integration Readiness & Handoff

**Mission:** ARENA-PUBLIC-API-ARENA-GLASS-INTEGRATION-PREP-001  
**Prepared:** 2026-12-25  
**Research source:** `MrSalimzadeh/arena-ai`, read-only branch `arena/68950e38-arena-ai`  
**Catalog source:** `MrSalimzadeh/public-apis`, research branch `arena/d62caac2-public-apis`, HEAD `c68ab5b63312ca94312ae235cf2a7ae6be484c1b`  
**Scope:** implementation preparation only. No files, branches, commits, settings, or deployments in `MrSalimzadeh/arena-ai` were changed.

---

## 1. Executive decision

Integrate Public APIs as a **local, read-only discovery catalog first**, not as an API execution engine. The current Arena Glass AI codebase is a Phase 1 Tauri 2 + React 19 + TypeScript + Vite desktop shell. Its Library and Conversations screens are placeholders; the Rust-owned SQLite database is initialized and versioned through schema version 2; AI inference, secure credential storage, local file access, and outbound network integration are explicitly planned rather than implemented.

The safe first deliverable is an **Integrations** area that can browse the bundled API and MCP metadata offline, filter/search it, inspect requirements and provenance, and let users create a local “saved/favourite” list only if/when a persistence contract is approved. It must not claim that an API is live, free, secure, or callable merely because it appears in the source catalog.

Do not start direct API calls, credential capture, MCP process spawning, or arbitrary HTTP proxying in this first catalog phase.

## 2. Arena Glass AI source audit — observed facts

Inspected the remote repository tree and source files on `arena/68950e38-arena-ai` (read-only):

| Area | Observed implementation | Consequence for Public APIs |
|---|---|---|
| Desktop/runtime | Tauri 2, React 19, TypeScript, Vite 7; Windows-first | Keep UI in React and native operations behind typed Rust commands |
| Navigation | `overview`, `workspace`, `library`, `settings` | Add a dedicated `integrations` feature/route; do not overload Library |
| Library | `src/features/library/LibraryView.tsx` is an EmptyState placeholder | Not a document-management or API-catalog implementation yet |
| Workspace | Placeholder; no conversation engine | Do not couple catalog discovery to chat/tool execution |
| Persistence | Rust-owned SQLite, migrations 0001 and 0002, schema version 2 | Any persistence addition requires a new immutable migration authored/reviewed by Agent 1 |
| Native bridge | Typed `NativeBridge`; Tauri invokes only through `TauriNativeBridge` | Add explicit commands and DTOs only; never expose generic SQL or generic command execution |
| Existing tables | `app_settings`, `workspaces`, `conversations`, `messages`, `documents`, `window_state`, `schema_migrations` | No API catalog, provider, connection, credential-reference, or MCP tables exist in observed schema v2 |
| Capabilities | `window-controls`, `sqlite-persistence` available; `local-filesystem`, `secure-storage`, `ai-inference` planned | Credential-dependent Connect must remain unavailable until secure storage is implemented |
| Network policy | Tauri CSP currently has `connect-src 'self'`; capability file grants core/window permissions only | No assumption of external HTTP access; network permission design must be explicit and narrowly scoped |
| Localization | English/Persian dictionaries and RTL support already exist | All new labels, statuses, empty states, filters, and errors need both locales |
| Tests | Vitest frontend suite; Rust tests run in Windows CI | Add frontend contract tests and Rust migration/command tests in the owning Arena repo |

**Important branch caveat:** the inspected Arena branch documentation reports a locally implemented but not yet Windows-CI-verified migration-history hardening diff. The remote branch tree is the only code state inspected here; do not treat statements about uncommitted local changes as remotely verified. Agent 1 owns reconciliation and all writes in that repository.

## 3. Catalog source facts and trust boundaries

The research snapshot contains:

- **2,813 API entries** across 51 indexed categories, including 11 APILayer featured rows.
- API authentication classification: 1,418 authentication-required, 1,384 explicitly anonymous (`auth == "No"`), 11 unknown (`auth == null`).
- **106 MCP entries**: 47 authentication-required, 59 explicitly anonymous, 0 unknown.
- The API inventory contains source-derived metadata: name, URL, description, section/category, auth, HTTPS, CORS, source line, stable extraction ID, and raw source fields where applicable.
- The MCP inventory contains name, URL, description, auth, transport label, installation text/URLs, source line, and stable extraction ID.

These are **structural facts about a README snapshot**, not live provider facts. In particular:

1. `auth == "No"` means the source row labels the API as requiring no auth; it does not guarantee no registration, rate limits, acceptable-use restrictions, or continued free access.
2. `auth == null` is unknown, not anonymous. Preserve this distinction in UI and data contracts.
3. `https == "Yes"` and `cors == "Yes"` are source claims, not live-tested guarantees.
4. MCP `HTTP` is not proof of Streamable HTTP protocol compatibility. Do not silently relabel it.
5. The 106 MCP rows have not been individually checked for liveness, safety, ownership, or tool behavior.
6. Duplicate names/URLs exist in the source catalog; do not use name or URL alone as a primary key.
7. Registry/marketplace counts in research documents may overlap and must not be summed as unique servers.

The source is a discovery index, not an endorsement, availability SLA, security review, or runtime manifest.

## 4. Recommended product shape

Add a top-level **Integrations** destination, separate from Library:

### Catalog (Phase A — offline, read-only)
- Search by name and description.
- Filter by category, auth class, HTTPS source flag, CORS source flag, and entry kind (API / MCP).
- API detail panel: name, description, canonical source URL, category, source auth/HTTPS/CORS values, provenance and “not live-verified” status.
- MCP detail panel: name, description, URL, auth label, original transport label, install references, and “not live-verified” status.
- Show explicit “Unknown” when auth/HTTPS/CORS is null; never coerce null to “No”.
- Display duplicate warnings without merging records automatically.
- Provide source snapshot date and upstream attribution.

### Saved items (Phase B — after persistence contract)
- Save/favourite catalog records by stable catalog ID.
- Persist user annotations/tags only if Agent 1 approves the table/migration and DTO design.
- Keep source metadata separate from user-owned state so catalog refreshes cannot erase user data.

### Connections (Phase C — after secure storage + network architecture)
- Provider connection records and credential references; never plaintext secrets in SQLite, JSON, localStorage, logs, or diagnostics.
- “Connect” remains disabled until Windows Credential Manager integration and explicit outbound network policy are implemented.
- Do not use the catalog auth field as a complete auth flow definition; OAuth/API-key setup requires provider-specific reviewed metadata.

### MCP runtime (Phase D — separate security project)
- Catalog discovery only at first.
- No automatic installation, command execution, stdio process spawning, remote MCP connection, or tool exposure in Phase A/B.
- Require explicit user consent, server provenance, transport validation, permission scopes, process/network isolation, and per-server review before runtime enablement.

## 5. Data and identity contract

Use the extractor's stable `id` as the catalog record identity, scoped by catalog kind:

- API: `api-...`
- MCP: `mcp-...`

Never key on display name. Names and URLs can duplicate or change. Keep the upstream URL as a navigational reference, not a trusted execution target.

Recommended UI/domain types (illustrative contract; Agent 1 must adapt to current code conventions):

```ts
type CatalogAuth = 'No' | 'apiKey' | 'OAuth' | 'X-Mashape-Key' | 'User-Agent' | null;
type CatalogHttps = 'Yes' | 'No' | null;
type CatalogCors = 'Yes' | 'No' | 'Unknown' | null;

interface ApiCatalogEntry {
  id: string;
  name: string;
  url: string;
  description: string;
  section: string;
  category: string;
  auth: CatalogAuth;
  https: CatalogHttps;
  cors: CatalogCors;
  line: number;
  sectionKind?: 'standard' | 'apilayer';
  verification: 'source-listed-unverified';
}

interface McpCatalogEntry {
  id: string;
  name: string;
  url: string;
  description: string;
  auth: CatalogAuth;
  transport: string; // Preserve original source label verbatim.
  installUrls: string[];
  line: number;
  verification: 'source-listed-unverified';
}
```

The JSON Schema companion in this directory defines a proposed versioned bundle envelope. It is not a replacement for the existing source inventory schema.

## 6. Recommended architecture mapping

| Concern | Arena Glass AI ownership | Proposed integration responsibility |
|---|---|---|
| Catalog bundle | Frontend static asset initially | Import a versioned, generated JSON bundle; validate it before build/release |
| UI | `src/features/integrations/` (new) | Search/filter/list/detail components; no direct Tauri calls |
| Domain types | `src/features/integrations/types.ts` or shared domain folder | Typed API/MCP catalog DTOs |
| Data access | New explicit service boundary | Read-only catalog repository; local static bundle for Phase A |
| Persistence | Rust SQLite only, after Agent 1 approval | Future saved items/connections tables; do not write DB from React |
| Native bridge | `src/platform/types.ts` + `src/platform/tauri/TauriNativeBridge.ts` | Explicit typed commands only if persisted state is introduced |
| Rust backend | `src-tauri/src/commands/` and DB modules | Future catalog metadata/saved-item commands; no generic SQL |
| Localization | `src/services/i18n/locales/en.ts`, `fa.ts` | Full parity, RTL-safe copy |
| Capabilities/security | Tauri CSP + capability file + Rust services | No external network or secret access in Phase A |

### Persistence proposal — not an instruction to apply

For a later phase, consider separate tables rather than embedding a 2,813-row catalog into `app_settings`:

- `api_catalog_entries`: source ID, name, URL, description, category, auth, HTTPS, CORS, source revision/provenance.
- `mcp_catalog_entries`: source ID, name, URL, description, auth, original transport, provenance.
- `saved_catalog_items`: user-owned saved/favourite state, keyed by catalog kind + source ID.
- `api_connections`: provider/account metadata and opaque credential reference only; no secret values.
- `catalog_sync_state`: source revision, import timestamp, checksum.

Do not create these tables until Agent 1 reviews schema ownership, indexing, migration integrity, import/refresh semantics, and backup implications. A bundled read-only JSON asset avoids adding a database migration for the first UI milestone.

## 7. Implementation sequence and acceptance gates

### A0 — Agent 1 handoff (no code changes by this mission)
- Share this document and the companion bundle schema with Agent 1.
- Confirm the target Arena branch/HEAD and reconcile the reported uncommitted migration work.
- Agent 1 decides whether the new route belongs in the current navigation release.

### A1 — Offline catalog browser
- Generate a deterministic versioned bundle from the API and MCP inventories.
- Bundle it as a static application asset; no startup network fetch.
- Add an Integrations route and search/filter/detail views.
- Preserve null/unknown values and duplicate identities.
- Add English/Persian translations and RTL checks.
- No database migration, secrets, HTTP calls, MCP runtime, or API invocation.

**Acceptance:** app opens offline; all 2,813 API + 106 MCP records load; search and filters are deterministic; source provenance is visible; no secrets/network access; typecheck, frontend tests, and Windows build pass.

### A2 — Saved/favourite catalog items
- Only after Agent 1 approves a schema migration and typed Rust commands.
- Persist user state separately from upstream metadata.
- Add migration rollback/recovery tests and backup considerations.

**Acceptance:** saved items survive restart; catalog refresh does not erase user state; no generic SQL IPC.

### A3 — API connection framework
- Implement secure credential storage first (Windows Credential Manager).
- Add provider-specific auth configuration and outbound request policy.
- Define timeouts, redirects, DNS/private-IP protections, response size caps, rate limits, audit-safe logging, and cancellation.
- Add explicit user confirmation before transmitting user data to a provider.

**Acceptance:** secrets never appear in SQLite/localStorage/logs; outbound destinations are validated; tests cover malicious URLs, redirects, oversized responses, timeout, cancellation, and credential failure.

### A4 — MCP runtime
- Separate threat model and implementation plan.
- Validate Streamable HTTP vs stdio support explicitly.
- Require per-server consent and capability/permission model.
- No execution of arbitrary catalog links or installation instructions.

## 8. Required tests for Phase A

1. Bundle schema validation and version compatibility.
2. Exact counts: API 2,813 and MCP 106 for the pinned snapshot.
3. Auth groups: API 1,418 / 1,384 / 11; MCP 47 / 59 / 0.
4. Null auth remains Unknown in filters and detail views.
5. Stable IDs are unique within each catalog kind; duplicate names/URLs remain representable.
6. Search is case-insensitive and handles Persian/English UI without corrupting source values.
7. Filter combinations are composable and resettable.
8. No runtime network calls occur while browsing the catalog.
9. UI displays “source-listed, not live-verified”.
10. English/Persian key parity and RTL layout tests.

## 9. Agent ownership and hard boundary

**Agent 2 / integration research boundary:**
- May read `MrSalimzadeh/arena-ai`.
- May write only to the Public APIs research fork and its dedicated research branch.
- Must not create branches, commits, tags, releases, issues, PRs, workflow changes, or code edits in `MrSalimzadeh/arena-ai`.
- Must not alter the Arena deployment/site or production configuration.
- Must not change Arena code while Agent 1 is responsible for that repository.

**Agent 1 ownership:**
- All implementation, migration, CI, branch, and deployment changes in `MrSalimzadeh/arena-ai`.
- Agent 1 should treat this handoff as a proposal grounded in the inspected source snapshot, not as authorization to merge unreviewed code.

## 10. Open questions for Agent 1 (resolve before Phase A coding)

1. Should the destination be named “Integrations” or “API Catalog” in the product navigation?
2. Should the catalog bundle ship inside the installer or be a separately refreshable signed data package?
3. Is the first release API-only, or API + MCP discovery with MCP execution explicitly disabled?
4. Should saved items be part of the first release, or wait until the persistence migration is ready?
5. What source update cadence and pinned snapshot policy should releases use?

## 11. Evidence references

Arena Glass AI files inspected (read-only):
- `ARCHITECTURE.md`
- `IMPLEMENTATION_STATUS.md`
- `ROADMAP.md`
- `package.json`
- `src/App.tsx`
- `src/app/navigation/navigation.ts`
- `src/features/library/LibraryView.tsx`
- `src/features/workspace/WorkspaceView.tsx`
- `src/services/persistence/model.ts`
- `src/services/persistence/schema.ts`
- `src/platform/types.ts`
- `src/platform/tauri/TauriNativeBridge.ts`
- `src/platform/capabilities.ts`
- `src-tauri/src/main.rs`
- `src-tauri/src/state.rs`
- `src-tauri/src/commands/database.rs`
- `src-tauri/src/commands/platform.rs`
- `src-tauri/src/db/paths.rs`
- `src-tauri/migrations/0001_init.sql`
- `src-tauri/tauri.conf.json`
- `src-tauri/capabilities/default.json`
- `TESTING.md`

Public APIs files inspected:
- `research/api-catalog/api-inventory.json`
- `research/api-catalog/schema.json`
- `research/api-catalog/verification-status.json`
- `research/mcp-catalog/mcp-inventory.json`
- `research/final-reports/master-report.md`
- `research/final-reports/final-consistency-report.md`

