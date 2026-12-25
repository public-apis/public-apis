# Unknowns & Research Backlog

**Purpose:** honestly document what cannot be resolved from this repository's data, and what a corrective mission should do.

## Part A — Known-unknowns (could not be resolved)

| ID | Unknown | Why it cannot be resolved here |
|---|---|---|
| U-01 | Upstream full history (PR review trail, contributor trail, tags) | squashed master; no upstream clone in this sandbox |
| U-02 | README alphabetical ordering is currently broken in CI | no CI run available; only the local validator result is known |
| U-03 | Exact credential placement (auth_template) per record | none documented anywhere in the source |
| U-04 | Per-API license | none in the source; the only license is the repository's MIT on the catalog itself |
| U-05 | Per-API pricing | none in the source |
| U-06 | Per-API rate limits / quotas | none in the source |
| U-07 | Per-API availability / health | none in the source; no live call made in this audit |
| U-08 | MCP transport contract (exact MCP endpoint URL, Origin validation, SSE vs JSON response) | none in the source |
| U-09 | MCP tool list | none in the source (`tools_known` = [] everywhere) |
| U-10 | MCP protocol version (e.g., 2025-03-26) | none in the source |
| U-11 | MCP OAuth profile (RFC 9728) | none in the source |
| U-12 | APILayer featured records: any of auth/https/cors | none in the source |
| U-13 | Whether any MCP server in the 106 is actually maintained, installed, or installable | no network calls, no server launches |
| U-14 | 88 `HTTPS=No` rows — to what extent they are callable vs documentation | spot-checked (STRONGLY_SUPPORTED), not full-classification |
| U-15 | Stale pins — whether they have active known advisories | no CVE database access; INFERRED only |
| U-16 | Upstream CI status on master (before this mission) | no upstream CI run is available from this checkout |
| U-17 | git tag/releases — are none published upstream? | `git tag` + `gh release list` empty locally; gh state unverifable here |

## Part B — Backlog (recommended corrective missions, ordered by priority)

| # | Mission | Why | Scope |
|---|---|---|---|
| B-01 | Section-aware format validator | format.py fails on current tree (797 errors) | `scripts/validate/format.py` |
| B-02 | Full-README duplicate-link check | 6 duplicate links + missing pre-Index coverage | `scripts/validate/links.py` |
| B-03 | CI on the session branch | research/ is unguarded; 28+ findings; no CI | `.github/workflows/` (new) |
| B-04 | APILayer section format check | no section-aware layout; 3-column layout rejected | `scripts/validate/` + new |
| B-05 | MCP section validator | no MCP-specific validation | new `scripts/validate/mcp.py` or similar |
| B-06 | Resolve duplicate URLs and duplicate names | 6 duplicate links; 27 duplicate-named entries | README.md + archive of duplicates |
| B-07 | Resolve or classify the 88 `HTTPS=No` rows | many are documentation rows | README.md / inventory |
| B-08 | Add `provider_id`/`provider_name` to record | no provider attribution | normalizer / schema |
| B-09 | Add `tools_known` per MCP record | none known | manual registry curation |
| B-10 | Add `auth_template` per record | none documented | manual curation |
| B-11 | Add OAuth profile metadata per Streamable-HTTP record | none documented | manual curation |
| B-12 | Add health-signal integration | none exists | out-of-repo service |
| B-13 | Bump stale `requirements.txt` pins | stale pins (certifi 2021.10.8 etc.) | `scripts/requirements.txt` |
| B-14 | Add unit tests for research scripts | research scripts are untested | `research/scripts/` |
| B-15 | Add a SLSA/provenance story | no signing, no releases | CI / release |

**B-01 through B-03 are the highest-leverage corrective missions; B-07 and B-13 are moderate.**

## Part C — Decisions made in this audit

- No dataset files were modified.
- No inventory was modified.
- No runtime bundle / schema / examples were modified.
- No Arena.ai repository was touched.
- The 16-example file and 53-check validator were re-verified against the committed bundle but not re-generated.
