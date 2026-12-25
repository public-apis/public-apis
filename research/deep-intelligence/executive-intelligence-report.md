# Executive Intelligence Report — Public APIs Repository Deep-Intelligence & Root-Cause Audit

**Mission ID:** ARENA-PUBLIC-API-DEEP-INTELLIGENCE-AND-ROOT-CAUSE-AUDIT-001
**Repository:** MrSalimzadeh/public-apis (upstream: `public-apis/public-apis`)
**Session branch:** `arena/d62caac2-public-apis`
**HEAD under audit:** `912c46d6fb4ef50320e2b4a897077e71cd78402e` (= remote tip `912c46d`)
**Base commit branched from master:** `48c3fcfbfcac7558b000a2aa9588c491b510220d` (squashed, 2026-12-21)
**Audit date:** 2026-12-25
**Classification:** Offline, evidence-driven audit — no third-party services were executed, no credentials were used, no MCP servers were installed.

---

## 1. Mission summary

This audit answers: *what is this repository actually telling us, how can Arena.ai safely use it, and where does the data break down.* It is a repository-wide, evidence-driven technical investigation plus a root-cause audit of the Public APIs repository. It does **not** request or deliver a change to the README, the API/MCP inventories, the runtime bundle, the runtime schema, or the Arena.ai repository.

The repository is a single hand-curated Markdown catalog (`README.md`, ~3,420 lines) of public APIs and MCP servers. It has no executable surface of its own: the closest "product" is the static README plus a set of structural research/validation artifacts under `research/`.

## 2. Headline statistics (recomputed from current source at HEAD 912c46d)

| Dimension | Value | Source |
|---|---|---|
| Total API records | **2,813** (2,802 standard + 11 APILayer featured) | recomputed from `research/api-catalog/api-inventory.json` |
| Unique API names | **2,786** (27 duplicate-named entries) | `verification-status.json` |
| Categories (standard index) | **51** | README Index / `extract_catalog.py` |
| Categories (runtime bundle) | **52** (51 + `cat-apilayer-apis`) | bundle |
| API auth required | **1,418** (apiKey 1,257 / OAuth 151 / X-Mashape-Key 7 / User-Agent 3) | structure |
| API explicitly anonymous | **1,384** (`No`) | structure |
| API unknown auth | **11** (all APILayer featured) | structure |
| API `supports_https = true` | **2,714** / false 88 / null 11 | structure |
| API CORS `Yes` | **1,311** / `No` 409 / `Unknown` 1,082 | structure |
| **MCP records** | **106** (47 required / 59 `No` / 0 unknown) | structure |
| MCP transport claims | **stdio 37 / unknown 95** (no Streamable HTTP claims, no SSE legacy claims) | bundle |
| MCP install-link coverage | 92/106 have links (0: 14, 1: 33, 2: 50, 3: 8, 4: 1) | structure |
| MCP records with tools known | **0 of 106** | structure |
| **Executable readiness (any)** | **0** of 2,813 | bundle — not a code, an honest gap |
| Endpoint definitions present | **0** of 2,813 (all `link_only`) | bundle |
| Database of duplicates | **27 duplicate names / 8 exact-URL duplicate groups** | structure |

## 3. Top findings (evidence-class VERIFIED unless noted)

| Severity | Finding | Summary |
|---|---|---|
| **Critical** | **F-001** — format validator fails on the current tree | `scripts/validate/format.py` exits 1 with 797 error lines on the current README.md (alphabetical-order, segment-spacing, MCP-format mis-parsing, APILayer 3-column rejection). |
| **Critical** | **F-009** — zero execution readiness | 0 of 2,813 records carry an endpoint definition or verified action; all 2,813 are `catalog_only` + `link_only`. |
| **High** | **F-002** — duplicate-link gate fails | `links.py --only_duplicate_links_checker` exits 1 with 6 duplicate link targets. |
| **High** | **F-004** — MCP section not understood | MCP rows cannot be validated by format.py; no MCP-specific gate exists. |
| **High** | **F-010** — MCP transports are claims only | 69 raw `HTTP` rows are never relabelled as Streamable HTTP; no record carries a verified transport. |
| **High** | **F-015** — CI scope | CI runs only on `master` (push + PR on master; daily link cron). The research directory and the session branch are unguarded. |
| **Medium** | F-003, F-006, F-007, F-008, F-011, F-012, F-021, F-022, F-024, F-026, F-028, F-025, F-005 | see findings-register.json |
| **Low** | F-013, F-014, F-023, F-027 | history/timeline limitations; bundle/Index drift (51 vs 52) |

## 4. Root causes — why this catalog is "documentation-grade", not "execution-grade"

1. **Hand-curated single-file source.** `README.md` is both the catalog and the product surface. There is no schema for content beyond the structural format rules in `format.py`, and that validator is in fact broken for the current tree (F-001).
2. **No machine-checkable auth/endpoint data.** The README records existence ("is this an API?") and a category, but not an endpoint, a tool list, a rate limit, a license, or a credential placement. The runtime bundle is an honest snapshot of that state, not a runtime contract (F-009).
3. **MCP entries are source-listed only.** Transports are unverified claims; 14 entries have no install links at all; no record documents tools, protocol version, or OAuth profile (F-010, F-011, F-012).
4. **Duplicates and drift are tolerated by the tooling.** The offline push-gate duplicate check and the validator both fail on the current tree, but no branch-level CI guards the session branch. It is possible the current tree would be rejected by the gates, which is exactly the state root-cause analysis finds.
5. **History is squashed.** Master is a single commit, 0 tags/releases; the research history is 17 commits all on 2026-12-25 — no upstream review provenance (F-013, F-014).

## 5. What Arena.ai can safely consume today

- The runtime bundle (`research/arena-integration/public-apis-runtime-bundle.json`) — 2,919 records with structured metadata, validated against the schema (Draft 2020-12, jsonschema 4.26.0, 53/53 checks) and checksum-reproducible from the current source snapshot.
- The 16-record examples file (13 real + 3 documented-absent classifications).
- The inventories/categories as **discovery/reference metadata only**.

What it **cannot** safely do from this data alone:

- Claim an API is executable or live.
- Treat a record as documented-endpoint (none are — `endpoint_definition=null` everywhere).
- Claim a transport type for any MCP server (claims are `stdio` or `unknown`; nothing verified; nothing claims Streamable HTTP).
- Claim pricing, licenses, rate limits, or availability.
- Treat the 11 APILayer featured records as credentials-bearing.

## 6. Top recommendations (for the follow-up mission)

1. **Corrective mission — format validator:** either extend `format.py` to handle the MCP section and the APILayer 3-column section, or scope it to standard API rows only and add a dedicated MCP section check.
2. **Corrective mission — CI on the session branch:** add a `arena/d62caac2-public-apis` CI workflow running format validator, link-duplicate gate, unit tests, schema validation, and the runtime validator.
3. **Corrective mission — duplicate resolution:** clean up the 6 duplicate URLs / 27 duplicate names, or document their intended dual-listing.
4. **Corrective mission — MCP tooling:** add an MCP-specific section validator + install-link coverage gate; do not invent transports.
5. **Do not silently fix** any of the above inside this audit.

## 7. Limitations, honestly stated

- No live execution of any third-party service.
- No upstream history beyond the squashed commit.
- The 88 `HTTPS=No` rows are spot-checked, not fully classified.
- CI workflows are not proven to run green upstream; only local runs are verified.
- No CVE/advisory mapping for stale pins — unverified.
- No provider/owner modeling.

See `research/deep-intelligence/` for the full investigation: `repository-archaeology-and-timeline.md`, `repository-architecture-map.md`, `dataset-deep-analysis.md`, `authentication-and-execution-analysis.md`, `pricing-licensing-and-operational-analysis.md`, `mcp-protocol-and-transport-analysis.md`, `data-quality-root-cause-report.md`, `tooling-and-test-architecture.md`, `security-and-trust-analysis.md`, `arena-integration-capability-matrix.md`, `runtime-bundle-independent-audit.md`, `unknowns-and-research-backlog.md`, `public-apis-technical-knowledge-base.md`, `findings-register.json`, `investigation-manifest.json`.
