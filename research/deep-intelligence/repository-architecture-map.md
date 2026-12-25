# Repository Architecture Map

**HEAD:** `912c46d` | **Branch:** `arena/d62caac2-public-apis` | **Master base:** `48c3fcf`

## 1. Repository tree (non-`research/` core)

```
.gitattributes                    # line-ending policy
.github/
  ISSUE_TEMPLATE.md               # issue guidance (suggestion: open a PR)
  PULL_REQUEST_TEMPLATE.md        # PR guidance
  assets/                         # 3 banners + sponsor logos (binary assets only)
  workflows/
    test_of_push_and_pull.yml     # push/PR to master: format.py + PR diff check
    test_of_validate_package.yml  # push/PR to master: unittest discover
    validate_links.yml            # cron daily + manual: links.py full validation
.gitignore                        # standard Python gitignore
CONTRIBUTING.md                   # contributor + MCP-section format
LICENSE                           # MIT
README.md                         # the catalog itself (~3,420 lines)
scripts/
  README.md                       # validator documentation
  github_pull_request.sh          # PR additions link validator (bash)
  requirements.txt                # 5 pins (stale)
  tests/
    test_validate_format.py       # 20 unit tests
    test_validate_links.py        # 11 unit tests
    __init__.py
  validate/
    __init__.py                   # exports format + links
    format.py                     # structural validator (5-column API layout)
    links.py                      # offline duplicate check + live link check
```

## 2. `research/` tree (session branch, committed by the 17 research commits)

```
research/
├── README.md                                   # mission narrative + layout map
├── progress/
│   ├── preflight-report.md                     # repo preflight + branch deviation
│   └── progress-ledger.md                      # running state
├── repository-analysis/
│   ├── repository-overview.md, architecture.md, file-inventory.md
│   ├── scripts-analysis.md, validation-analysis.md, ci-cd-analysis.md
│   ├── data-quality.md, schema-analysis.md, testing-report.md
│   ├── issues-and-prs.md, history-analysis.md, licensing-analysis.md
│   └── automation-opportunities.md
├── api-catalog/
│   ├── api-inventory.json / .csv                # 2,813 records, full structure
│   ├── verification-status.json                 # structural stats
│   ├── schema.json                              # import-stage record schema
│   ├── high-value-categories.md
│   └── categories/                              # 51 structural reports
├── mcp-catalog/
│   ├── mcp-inventory.json / .csv                # 106 records
│   └── (architecture/security/transport/deployment/opportunities markdown)
├── arena-integration/
│   ├── public-apis-runtime-bundle.json          # v2.0.0, 2,919 records, checksum a5057437…
│   ├── public-apis-runtime-bundle.schema.json   # Draft 2020-12, one authoritative schema
│   ├── runtime-bundle-examples.json             # 16 examples (13 real + 3 documented-absent)
│   ├── runtime-bundle-changelog.md
│   ├── runtime-bundle-data-normalization-report.md
│   ├── runtime-bundle-schema-reconciliation.md
│   ├── runtime-bundle-integration-guide.md
│   └── runtime-bundle-validation-report.md
├── scripts/
│   ├── extract_catalog.py                       # structural parser (no network)
│   ├── audit_research_data.py                   # structural audit (52 PASS / 3-4 WARN)
│   ├── test_schema_validation.py                # 7 schema tests
│   ├── generate_runtime_bundle.py               # deterministic bundle generator (--check)
│   ├── validate_runtime_bundle.py               # 53-check validator (jsonschema required)
│   └── generate_runtime_examples.py             # 16-example builder
├── security/                                    # threat analysis (historical report)
└── final-reports/
    ├── executive-summary.md, master-report.md
    ├── technical-recommendations.md, implementation-plan.md
```

## 3. Data flow (upstream → Arena.ai)

```
README.md (the source of truth)
        │
        ├─→ scripts/validate/format.py        (structural validator; broken on current tree)
        ├─→ scripts/validate/links.py          (offline dup + live checker; both gates fail)
        │
        ▼
research/scripts/extract_catalog.py
        │
        ▼
research/api-catalog/api-inventory.json  +  api-inventory.csv  + verification-status.json
research/mcp-catalog/mcp-inventory.json  +  mcp-inventory.csv
        │
        ├─→ research/scripts/audit_research_data.py     (PASS=52, WARN=3/4, FAIL=0)
        │
        └─→ research/scripts/generate_runtime_bundle.py
                   │   (canonical_json + sha256 checksum; --check verifies reproduction)
                   ▼
research/arena-integration/public-apis-runtime-bundle.json
research/arena-integration/public-apis-runtime-bundle.schema.json
        │
        ├─→ research/scripts/validate_runtime_bundle.py   (53/53 checks, real jsonschema 4.26.0)
        ├─→ research/scripts/generate_runtime_examples.py (16 examples, all 16 resolve)
        │
        ▼
research/deep-intelligence/                        (THIS mission's audit; 16 deliverables)
```

## 4. Dependency graph

```
git ─┬── README.md ─────────────────────────────┐
     │                                          ├──→ extract_catalog.py ─┬─→ api-inventory.json
     │                                          │                         ├─→ api-inventory.csv
     │                                          │                         ├─→ mcp-inventory.json
     │                                          │                         ├─→ mcp-inventory.csv
     │                                          │                         └─→ verification-status.json
     │                                          │
     │                                          ├──→ audit_research_data.py  (structural audit)
     │                                          │
     │                                          ├──→ generate_runtime_bundle.py
     │                                          │       │  (--check = committed vs fresh)
     │                                          │       ▼
     │                                          │  public-apis-runtime-bundle.json (checksum)
     │                                          │       │
     │                                          │       ├──→ validate_runtime_bundle.py  (53 checks)
     │                                          │       └──→ generate_runtime_examples.py (16 examples)
     │                                          │
     ├── scripts/validate/format.py ─→ CI ─ FAILS on current tree (exit 1, 797 errors)
     ├── scripts/validate/links.py   ─→ CI ─ FAILS online/offline on current tree
     └── scripts/tests/ + scripts/validate/ → CI unit tests (31/31 PASS)
```

## 5. Components and their role in Arena.ai integration

| Component | Role | Arena.ai relevance |
|---|---|---|
| `README.md` | the catalog | source of truth for discovery/reference, not for execution |
| `research/api-catalog/api-inventory.json` | 2,813 structured records | discovery + reference |
| `research/mcp-catalog/mcp-inventory.json` | 106 structured records | discovery + reference for MCP-adjacent features |
| `research/arena-integration/public-apis-runtime-bundle.json` | 2,919-record normalized bundle | the only bundle Arena.ai can safely consume today |
| `research/arena-integration/public-apis-runtime-bundle.schema.json` | Draft 2020-12 contract | Arena.ai validation gate |
| `research/arena-integration/runtime-bundle-examples.json` | 16 examples (3 documented-absent) | schema/examples consumer |
| `research/scripts/extract_catalog.py` | structural parser | regeneration tool (not to be modified) |
| `research/scripts/generate_runtime_bundle.py` | deterministic generator | regeneration tool (not to be modified) |
| `research/scripts/validate_runtime_bundle.py` | 53-check validator | Arena.ai gate |
| `scripts/validate/format.py` | upstream structural validator | known-broken on current tree (F-001) |
| `scripts/validate/links.py` | duplicate + live-link gate | known-broken on current tree (F-002) |
| `.github/workflows/` | CI | not present on the session branch (F-015) |

## 6. What is missing

There is no Arena.ai-facing "service" in this repository. No HTTP server, no API gateway, no MCP client, no credential storage, no rate limit policy, no license metadata, no health signal, no verified endpoint definition. All of those are honestly absent — and every claim in this audit respects that.
