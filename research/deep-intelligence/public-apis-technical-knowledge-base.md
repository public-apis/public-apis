# Public APIs Technical Knowledge Base

**HEAD:** `912c46d` | **Mission:** ARENA-PUBLIC-API-DEEP-INTELLIGENCE-AND-ROOT-CAUSE-AUDIT-001
**Repo:** MrSalimzadeh/public-apis (upstream: public-apis/public-apis) | **Branch:** `arena/d62caac2-public-apis`

This is the single-document summary of the repository state as a "technical knowledge base," citing the audit artifacts.

## 1. What this repository is

- A hand-curated public API directory (Markdown-first), with structured catalogs in `research/`.
- The source of truth is the single `README.md` (~3,420 lines).
- The catalog lists **REST** APIs and **MCP** servers in one README, with two distinct sections.
- The runtime bundle + examples + schema are deterministic, checksum-verified derived artifacts.

## 2. What this repository is NOT

- Not a gateway, API proxy, or RPC registry.
- Not a service; no servers, no health checks, no auth flows, no credentials.
- Not provider of the listed APIs; it is an index.
- Not a live registry: 0 verified endpoints, 0 verified transports, 0 verified installs.

## 3. File inventory (non-research)

| Path | Purpose |
|---|---|
| `README.md` | The catalog; ~3,420 lines; API / MCP sections; index of 51 standard categories; license footer |
| `CONTRIBUTING.md` | Contributor guidance + MCP-section format |
| `LICENSE` | MIT |
| `.gitignore` / `.gitattributes` | Standard Python gitignore; line-ending policy |
| `.github/ISSUE_TEMPLATE.md` | Issue guidance |
| `.github/PULL_REQUEST_TEMPLATE.md` | PR guidance |
| `.github/workflows/*.yml` | 3 CI workflows (push+PR to master; cron daily) — `format`, `links`, `unittest` |
| `scripts/validate/format.py` | Structural validator — broken on current tree (F-001) |
| `scripts/validate/links.py` | Duplicate-link + live-link checker — broken on current tree (F-002) |
| `scripts/tests/` | 31 unit tests, all pass |
| `scripts/github_pull_request.sh` | PR-diff additions link validator |
| `scripts/requirements.txt` | 5 pins; stale (F-022) |
| `scripts/README.md` | Upstream validator docs |

## 4. Data model (current as of HEAD 912c46d)

### 4.1 API record

| Field | Type | Notes |
|---|---|---|
| `id` | string (`api-NNNN-slug`) | generated deterministically, unique |
| `name` | string | source string, may duplicate |
| `url` | string (http/https) | primary source link |
| `description` | string | source string |
| `section` | string | category name, or `APILayer APIs` |
| `category` | string | category or `APILayer APIs` |
| `auth` | string|null | `No` / `apiKey` / `OAuth` / `X-Mashape-Key` / `User-Agent` / null (APILayer) |
| `https` | string|null | `Yes` / `No` / null (APILayer) |
| `cors` | string|null | `Yes` / `No` / `Unknown` / null (APILayer) |
| `line` | int | README line number |
| `auth_raw` / `https_raw` / `cors_raw` | string|null | preserved source value |
| `call_this_api_url` | string|null | APILayer only (`Run In Postman` button URL) |

### 4.2 MCP record

| Field | Type | Notes |
|---|---|---|
| `id` | string (`mcp-NNNN-slug`) | unique |
| `name` | string | unique |
| `url` | string (http/https) | homepage/docs |
| `description` | string | source string |
| `auth` | string | `No` / `apiKey` / `OAuth` |
| `transport` | string | `stdio` / `HTTP` / `stdio, HTTP` (raw) |
| `install` | string | source-listed install hint, may be `–` |
| `install_urls` | list | distinct URLs listed |
| `line` | int | README line |

### 4.3 Runtime bundle record (normalized)

| Field | Meaning |
|---|---|
| `catalog_id` | deterministic ID (same as source `id`) |
| `auth_class` | `required` / `explicitly_anonymous` / `unknown` |
| `auth_mechanism` | `No` / `apiKey` / `OAuth` / `X-Mashape-Key` / `User-Agent` / null |
| `execution_readiness` | `catalog_only` / `unknown_hold` / `executable` (always former two today) |
| `endpoint_spec_availability` | `link_only` / `verified_definition` / `none` (always former) |
| `supports_https` | `true` / `false` / `null` |
| `cors_note` | `Yes` / `No` / `Unknown` / `null` |
| `claimed_transports` | `[stdio]` / `[unknown]` / `[stdio, unknown]` |
| `verified_transports` | `[]` (never verified) |
| `install_metadata` | `install_urls` + `install_hint` + `trust_level = untrusted-source-metadata` |
| `tools_known` | `[]` (never populated) |
| `provenance` | `source_id`, `source_line`, `source_url`, `source_section`, `section_kind`, `raw` |
| `verification_status` | always `source-listed-unverified` |
| `confidence` | always `high` |
| `provider_id` / `provider_name` | both null (never set) |
| `license` / `rate_limit` / `pricing_note` | all null |
| `auth_template` / `api_url` / `homepage_url` / `endpoint_definition` | all null |

### 4.4 Bundle envelope

```
bundle_version         = 2.0.0
catalog_version        = 1.0.0
generated_at           = 2026-12-25T16:49:16Z (excluded from checksum)
bundle_checksum_sha256 = a5057437c2b6027b…   (canonical payload SHA-256)
entry_count            = 2,919
source { repository, ref, commit, source_url, snapshot_date, source_schema_version, artifacts { api_inventory_sha256, mcp_inventory_sha256 } }
statistics { api, mcp, totals }
categories (52)
apis (2,813)
mcp_servers (106)
```

## 5. Invariants

1. **No file in `research/` is modified by this audit.**
2. **The bundle reproduces byte-identically** (modulo `generated_at`).
3. **No fabricated endpoints, transports, auth templates, credentials, or pricing.**
4. **Null auth is never anonymous.** 11 APILayer records are `unknown`.
5. **REST HTTP is never relabelled as MCP Streamable HTTP.**
6. **The 52 categories in the bundle = 51 index categories + cat-apilayer-apis**.
7. **No tag/release exists.**

## 6. Commands (full audit)

```
# baseline
git status; git rev-parse HEAD

# verification
/tmp/qa-testvenv/bin/python research/scripts/validate_runtime_bundle.py
python3 research/scripts/generate_runtime_bundle.py --check
/tmp/qa-testvenv/bin/python research/scripts/test_schema_validation.py
/tmp/qa-testvenv/bin/python research/scripts/audit_research_data.py
cd scripts && /tmp/qa-testvenv/bin/python -m unittest discover tests/

# independent re-derivation
mkdir -p /tmp/audit-scratch
cp research/scripts/extract_catalog.py README.md /tmp/audit-scratch/
cd /tmp/audit-scratch && python3 extract_catalog.py README.md
python3 research/scripts/generate_runtime_bundle.py --output /tmp/audit-scratch/bundle.json
```

## 7. Quick reference — how to use this audit

- **Findings register (`findings-register.json`)** — machine-readable, 28 findings with stable IDs.
- **Manifest (`investigation-manifest.json`)** — exact commands, timestamps, results, external sources.
- **Executive report** — the one-page summary.
- **Archaeology** — what the history says (squash, day-stamped commits).
- **Architecture map** — current data flow + scripts.
- **Dataset deep analysis** — authoritative stats + anomaly catalog.
- **Auth/Execution** — honest framing for auth + execution-readiness.
- **Pricing/Licensing** — what is and isn't present.
- **MCP analysis** — transport claims, mapped to the official spec.
- **Data quality root causes** — the 6 root causes behind why this catalog is "documentation-grade".
- **Tooling & tests** — exact test commands and results.
- **Security & trust** — secrets scan, supply-chain notes, trust labels.
- **Arena.ai capability matrix** — safe integration states.
- **Runtime bundle audit** — independent regeneration + validation.
- **Unknowns & backlog** — what is not known + 15 prioritized corrective missions.

## 8. Known limitations

- No upstream history.
- No live execution.
- No upstream CI run.
- 28 findings are 25 VERIFIED / 2 STRONGLY_SUPPORTED / 1 INFERRED — none of the findings is from a live third-party call.
