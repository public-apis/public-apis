# MCP Trust Model — Mission 4 Remediation

Scope: Workstream 2 (MCP trust model) + corresponding reconciliation (Workstream 6).
Historical analyzer: `mcp_risk_dimensions` in the frozen Mission 4 analyzer.
Remediated analyzer: same path, commit `e195f6e`.

## Defects fixed

### 2.1 — mixed stdio+HTTP claims misclassified as "no claimed network exposure"
**Defect**: `'network_access': 'none_claimed' if stdio_claimed and not http_claimed else 'network_claimed'` — a record claiming `['stdio', 'unknown']` (stdio + an unspecified generic HTTP claim from the source's "HTTP" prose) was classified as **no network**, because `'unknown'` was neither `streamable_http` nor `http_rest`.

**Fix** — explicit network-exposure state, claim-derived, with verification tracked separately:
- `none_claimed`: stdio-only claims
- `claimed_unspecified`: contains `unknown` (generic/unspecified network claim — the MCP inventory's `'stdio, HTTP' → ['stdio', 'unknown']` case)
- `streamable_http_claimed` / `sse_legacy_claimed` / `http_rest_claimed`: explicit claims (a claim is never upgraded into verified Streamable HTTP — a generic HTTP claim stays unclassified)
- mixed stdio+network (`mixed_stdio_network: true`) is flagged but never reported as "no network"
- `verified_independently: bool(verified_transports)` — tracked separately, never conflated with the claims

**Recalculated distribution**: claimed_unspecified **95** / none_claimed **11** (was: 106 untrusted-claimed with the network state hidden).

### 2.2 — missing/unknown authentication misclassified as `no_credentials_required`
**Defect**: `'requires_credentials' if auth not in ('No', None) else 'no_credentials_required'` — a record with a null authentication claim was reported as **no credentials required**, i.e. a fabricated safety claim.

**Fix**:
- `No` → `no_credentials_required` (source claim — explicitly unverified)
- known mechanisms (`apiKey`, `OAuth`, `X-Mashape-Key`, `User-Agent`) → `requires_credentials` (source claim — explicitly unverified; the inventory never records credential material)
- missing/unknown → **`unknown`** — never a safety claim
- `credential_exposure.verified = false` — source claims never present as independently verified behavior

**Recalculated distribution**: `no_credentials_required` **59** / `requires_credentials` **47** (both claim-derived, unverified).

### 2.3 — transport tokens not validated; verified/transport/trust could contradict
**Defect**: any string in `verified_transports` (e.g. `banana`) was accepted and could set `verified_compatibility = true`.

**Fix**: tokens validated against the explicit allowlist `{streamable_http, sse_legacy, stdio, http_rest, unknown}` (mirrors the runtime bundle schema enum):
- invalid claimed/verified tokens → reported per-record and rejected; never verified
- verified tokens that were never claimed → `verified_unclaimed_transports`, rejected (never verified)
- `verified_compatibility` is now `transport_trust == 'verified'`, which requires: non-empty valid verified transports + no invalid tokens + no unclaimed verified tokens — so the three fields (`verified_compatibility` / `verified_transports` / `transport_trust`) cannot contradict

### 2.4 — derived risk summaries: claims vs verification vs absence
**Defect**: absence of evidence was described as safety (e.g. "untrusted-claimed" without an explicit notion of what that means, and no distinction between source claims and independently verified behavior).

**Fix** — explicit, structured risk state per record:
- `risk_summary.overall`: `unverified_source_claim` (default; the whole dataset) | `contradicted_claims` (invalid/unclaimed verified evidence) | `verified`
- `risk_summary.source_claim`: `source_inventory` — never upgraded
- `risk_summary.verified_evidence`: `bool` (separate from claims)
- `publisher_trust`: `unknown` (no publisher identity recorded anywhere — never invented)
- `code_provenance`: `absent` (no signed package/repo evidence)
- `supply_chain`: `untrusted` (schema const `untrusted-source-metadata`) — never `trusted`
- **no MCP server is verified merely because the inventory lists it MCP-compatible**: `mcp_compatible_claimed` is a claim; `verified_compatibility` requires genuine evidence (none exists in this dataset — 0/106)

## What the corrected model still cannot say

- Whether any MCP server is reachable, carries working tools, or is safe to run.
- Whether `mcp_compatible: true` means anything beyond a source-recorded list.
- Any credential/trust state that no evidence supports — the fields above are claims with explicit unverified status, never recommendations.
