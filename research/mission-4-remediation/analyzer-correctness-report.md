# Analyzer Correctness — Mission 4 Remediation

Scope: Workstreams 1 (analyzer correctness) and the corresponding items of 6 (reconciliation).
Historical analyzer: `research/scripts/mission4_intelligence_analyzer.py` (Mission 4, commit `231d32f7`, frozen in the audit package).
Remediated analyzer: same path, commit `e195f6e` (this remediation).

## Bug 1 — canonical_url dropped query parameters (contradicts documented policy)

**Defect**: the analyzer's `canonical_url` returned `{scheme}://{host}{path}` — silently discarding query parameters — while its own docstring claimed it "mirrors the documented rules in scripts/validate/links.py (normalize_url)". The documented policy (links.py) **preserves query parameters as meaningful distinctions** ("tracking parameters (utm_*) are NOT stripped, because the sponsored/featured README banner deliberately uses different campaign parameters").

**Fix**: the analyzer's canonicalization is now query-preserving, mirroring `normalize_url` (lowercase scheme/host, default-port strip, trailing-slash strip, fragment strip, query preserved) with one explicit, documented analyzer-only difference: a leading `www.` is stripped (for duplicate detection) and a missing scheme/netloc is **rejected** (→ `None`) rather than auto-prefixed — the analyzer is a strict validator, not a rewriter. Path case is preserved; only scheme/host are case-folded.

**Consequence (recalculated)**: duplicate docs_url groups fell from **15 → 14** (19 extra records → 17 extra records). The Aviationstack / apilayer aviationstack pair (`https://aviationstack.com/?utm_source=Github&utm_medium=Referral&utm_campaign=Public-apis-repo-Best-sellers` vs `https://aviationstack.com/`) was previously merged; it is now correctly distinct — the sponsored campaign URL is a different landing context.

**Classification (14 groups, 17 extra records, 2,813 records)**:
| Type | Groups | Records |
|---|---|---|
| NASA + NASA InSight (same category, `api.nasa.gov`) | 1 | 2 |
| APILayer sponsored landing page (`apilayer.com/developers/suite`) | 1 | 5 |
| Same project across two categories | 12 | 18 |
| Total | **14** | 25 |

## Bug 2 — quality scoring granted full credit for missing values

**Defect**: `duplicate_docs_url` and `duplicate_name` dimensions returned their full weight (10 / 5) whenever the underlying value was missing/malformed (no `canon` / no `name`), inflating the score of incomplete records.

**Fix**: a dimension whose underlying value is missing/malformed earns **0**, and the missing note records why. Quality methodology bumped to **v1.1.0** (explicit change log in the file header). The score is documented as metadata/evidence completeness — **never a security, trust, or safety rating**.

**Recalculated result**: mean 97.51 (unchanged — the three APILayer-min-scoring records gained +2 each, +6 over 2,813 records, below rounding), min **62** (was 60), max 100, distribution unchanged (60:11 / 80:81 / 90:1,070 / 100:1,651). Below 70: 11 (all APILayer unknown_hold records — structural missing-data, not defects).

## Bug 3 — readiness level 2 unreachable/misclassified

**Defect**: `readiness_class` computed `catalog_only` for `level in (1, 2)` — level 2 was always reported as `catalog_only`, making the documented class `documentation_backed` unreachable (dead code path).

**Fix**: explicit mapping (`READINESS_CLASS`) — level 2 → `documentation_backed`, level 3 → `endpoint_definition_backed`, and the framework's ordering is honored (7 > 6 > 5 > 4 > 3 > 2 > 1; blocked (8) orthogonal). Candidate levels 4/5/6 now legitimately outrank level 3 (previously an endpoint_definition silently outranked candidates).

## Bug 4 — endpoint-definition structure unvalidated; explicit behavior absent

**Defect**: any truthy value (arbitrary strings, dicts missing fields) was treated as `endpoint_definition_backed` (level 3). Behavior for no-definition / link-only docs / valid definition / malformed definition / contradictory evidence was undocumented.

**Fix**: `validate_endpoint_definition` — valid = object with non-empty string `method` + non-empty `path` (starting with `/`). Arbitrary strings rejected; dicts missing fields rejected. Explicit behavior:
- **no definition** → fall through (no level 3)
- **link-only docs** → no special handling (docs remain candidate evidence; docs_url is well-formed → level 2/4/5/6 candidates)
- **valid definition** → level 3 (not verified) — but a definition contradicting `endpoint_spec_availability == 'none'/'link_only'` is rejected as evidence and recorded in `contradictions` (level falls to 2 in that case)
- **malformed definition** → rejected as evidence, recorded in `quality_missing_notes`; never level 3
- **verified execution evidence** → see Bug 5
- **contradictory evidence** → `verification_status == 'source-listed-unverified'` + `verified_at` set is rejected; `endpoint_definition` valid + spec 'none'/'link_only' is flagged

## Bug 5 — level 7 documentation/path unsound

**Defect**: level 7 existed in the framework (and the dead `readiness_class` mapping) but could not be reached in the documented model; nothing documented what genuine execution evidence means.

**Fix**: level 7 is documented as **reachable only via genuine independently supported execution evidence**: `verified_at` non-null and parseable + `execution_readiness` in the executable set + `verification_status` not `source-listed-unverified` (a timestamp under an explicit "unverified" label is contradictory evidence and is rejected). No record in this dataset satisfies this — **level 7 remains 0/2,813 (honest)**. Synthetic tests prove the path is reachable in principle; the CLI baseline remains blocked (schema const).

## Bug 6 — evidence-state keys not deterministic/documented at zero

**Defect**: `endpoint_definition_backed` was incremented into a Counter that was never part of the documented 8-state set, leaking an undocumented key; the `unknown` state for MCP used `untrusted-claimed` semantics with an implicit, undocumented definition.

**Fix**: the documented 8 states are initialized with zeroes and are always present: `source_listed`, `documented` (level 2–6 / install URLs), `structurally_validated`, `externally_verified`, `execution_verified`, `unknown`, `deprecated`, `unavailable`. API: `documented` = readiness level 2–6; MCP: `documented` = install URLs present; `unknown` = level 8 (API) / `transport_trust == 'untrusted-claimed'` (MCP). All keys present at zero (verified by test).

## Bug 7 — exit-code contract undocumented and unimplemented

**Defect**: the docstring documented exit codes 0/2/3, but the code only emitted 0 and 2 (missing/unreadable/malformed bundle → 2); the 3 path was never reachable, and no shape/contract validation existed at all.

**Fix**: `validate_bundle` — a controlled, actionable schema-shape validator (entry_count consistency, duplicate catalog_ids, unknown category references, enum/type/pattern checks, provenance field types, transport allowlist, install metadata, non-object records, list types) running between loading and analysis. Contract:
- **0** — tool ran; findings reported
- **2** — bundle unreadable or malformed (missing file, invalid JSON, non-object root, required keys absent, apis/mcp_servers not arrays)
- **3** — bundle fails schema-shape validation (any controlled issue; messages include location + reason — no tracebacks)

## Recalculated headline numbers

| Measure | Mission 4 (historical) | Remediated | Δ |
|---|---|---|---|
| Duplicate docs_url groups | 15 (19 extra) | **14** (17 extra) | −1 (query preservation) |
| Duplicate name groups | 27 | 27 | 0 |
| Findings (analyzer) | 43 | **42** | −1 |
| Quality mean / min / max | 97.51 / 60 / 100 | 97.51 / **62** / 100 | min +2 |
| Readiness distribution | 4:1384 5:1267 6:151 8:11 | same | 0 |
| Evidence states (API) | documented 2802 / unknown 11 / etc. | same (2802 / 11 / all keys present) | restated |

## Tests

Analyzer test suite: 38 historical tests (3 encoding buggy behavior were corrected to documented behavior — test_query_dropped → test_query_preserved, duplicate-detection re-based, endpoint-definition ordering) + 47 new adversarial tests (query/fragment/www/port/case/missing-scheme, level 2 class mapping, endpoint-definition validation, level 7 reachability + rejection, contradiction cases, MCP allowlist/contradiction, entry_count/duplicate-id/adjacency failures across the whole 0/2/3 contract). Full suite: **172/172 OK** (87 existing + 85 analyzer).
