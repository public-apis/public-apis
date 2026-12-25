# Final Consistency Report — ARENA-PUBLIC-API-FINAL-CONSISTENCY-001

**Mission ID:** ARENA-PUBLIC-API-FINAL-CONSISTENCY-001
**Date:** 2026-12-25
**Branch:** `arena/d62caac2-public-apis` (session branch — no new branch created, no master changes)
**Scope:** narrowly scoped final correction of the existing research repository. No Arena.ai implementation, no unrelated architectural proposals altered.

---

## 1. What this mission corrected

### 1.1 Auth classification — three explicit groups (replaces the two-group framing)

The pre-mission framing counted **null auth as anonymous**: a single "anonymous" bucket of 1,395 (`No` + null). This was wrong — the null rows are the 11 APILayer featured entries whose 3-column rows have no Auth column, and must not be counted as anonymous.

Correct, authoritative three-group classification:

| Group | API | MCP | Definition |
|---|---|---|---|
| **Authentication required** | 1,418 (50%) | 47 | `auth` is a recognized value other than `"No"`: apiKey 1,257 + OAuth 151 + X-Mashape-Key 7 + User-Agent 3 |
| **Explicitly anonymous** | 1,384 (49%) | 59 | `auth == "No"` |
| **Unknown** | 11 (0.4%) | 0 | `auth == null` — APILayer featured section; 3-column rows have no Auth column |

Checks: 1,418 + 1,384 + 11 = 2,813 (API); 47 + 59 + 0 = 106 (MCP). Exhaustive.

Field names were changed to make the distinction explicit:
- `verification-status.json` — `entries_authentication_required` / `entries_explicitly_anonymous` / `entries_unknown_auth` (was: `entries_with_auth` / `entries_anonymous`)
- `extract_catalog.py` — same three names, written from the inventory directly
- All reporting docs updated (see §2)

No statistic anywhere now counts null auth as anonymous.

### 1.2 JSON Schema — top-level `required` corrected

`research/api-catalog/schema.json` previously required record-level properties (`id`, `name`, …) at the inventory top level, which no inventory file can satisfy. Corrected:

- **Top-level `required`** (inventory object): `schema_version`, `generated_at`, `source`, `source_url`, `counts`, `categories`, `entries`, `duplicate_names`
- **Record-level `required`** (unchanged): `id`, `name`, `url`, `description`, `section`, `category`, `auth`, `https`, `cors`, `line` — preserved inside `entries.items.required`
- `title`/`description` updated to describe the inventory object
- Enums preserved: `auth` (`No` / `apiKey` / `OAuth` / `X-Mashape-Key` / `User-Agent` / null); `https` (`Yes`/`No`/null); `cors` (`Yes`/`No`/`Unknown`/null)

**Schema validation performed:** real Draft 2020-12 validation via `jsonschema` **4.26.0** (`/tmp/qa-testvenv/bin/python`). Full inventory (2,813 records) — **PASS**. Record-level validation — **PASS**.

### 1.3 Schema validation test suite — NEW

`research/scripts/test_schema_validation.py` — seven cases, all PASS:

| # | Case | Result |
|---|---|---|
| 1 | Valid inventory accepted (2,813 records) | ✓ |
| 2 | Missing top-level required field rejected | ✓ |
| 3 | Missing record required field rejected | ✓ |
| 4 | Invalid auth enum rejected | ✓ |
| 5 | Invalid https enum rejected | ✓ |
| 6 | Invalid cors enum rejected | ✓ |
| 7 | Null auth/https/cors accepted where permitted | ✓ |

Exit code 2 if jsonschema is unavailable (never pretends to validate).

### 1.4 Audit tool extended (`research/scripts/audit_research_data.py`)

- Top-level JSON Schema validity — real Draft 2020-12 (`Draft202012Validator`) when jsonschema is importable; honest structural-fallback WARN otherwise (never claims full validation without the library)
- Record JSON Schema validity — same validator; top-level vs record errors classified via `absolute_path[0] == 'entries'`
- Auth-group separation exhaustive (API + MCP): `required + anonymous + unknown == total`
- Anonymous-vs-unknown separation (null must never be counted as anonymous)
- `verification-status.json` cross-check now expects the three canonical names; stale legacy field names (`entries_anonymous`, `entries_with_auth`) emit a warning
- MCP auth-group checks (required 47 / anonymous 59 / unknown 0)
- JSON↔CSV consistency (unchanged, already read-only)

**Result (actual, on this mission's final run):** `Tally: PASS=52 WARN=3 FAIL=0`; `--test` mode — `SELF-TESTS PASSED`. The 3 WARNs are expected and never auto-corrected: 27 duplicate-named entries, 8 duplicate URLs, 14 no-install MCP entries.

---

## 2. Documents updated

| Document | Change |
|---|---|
| `final-reports/master-report.md` | Auth table: authentication required 1,418 / explicitly anonymous 1,384 / unknown 11; MCP row: 59 explicitly anonymous / 47 required / 0 unknown |
| `final-reports/executive-summary.md` | Auth distribution §B: three-group split (was 1,418/1,395); MCP §C: 59 explicitly anonymous / 0 unknown |
| `final-reports/quality-audit-report.md` | §6 audit-tool section: three-group checks, real validation, updated tally; §7 test table: 7/7 schema tests + PASS=52; §4/§9 statistics tables: three-group split; §5 blanket claim **scoped honestly** (arena-integration docs NOT reconciled for those files — see §4); §10/§11: this mission's commit row + corrections |
| `repository-analysis/data-quality.md` | Auth line: three-group split (was "1,395 anonymous") |
| `mcp-catalog/mcp-architecture-analysis.md` | Auth table: authentication required / explicitly anonymous / unknown (0) |
| `api-catalog/verification-status.json` | Regenerated — three-group fields |
| `api-catalog/api-inventory.json`, `mcp-inventory.json` | Regenerated (timestamp bump only; no content change) |
| `scripts/extract_catalog.py` | Verification-status writer: three-group auth computation |

Docs with no auth statistics (high-value-categories, preflight-report, progress/*) were checked and left untouched.

---

## 3. Tests and validation — actual results

| Check | Command | Exit | Result |
|---|---|---|---|
| Unit tests | `cd scripts && /tmp/qa-testvenv/bin/python -m unittest discover tests/` | 0 | **Ran 31 tests — OK** |
| Schema tests (NEW) | `/tmp/qa-testvenv/bin/python research/scripts/test_schema_validation.py` | 0 | **7/7 PASS** |
| Audit self-tests | `/tmp/qa-testvenv/bin/python research/scripts/audit_research_data.py --test` | 0 | **SELF-TESTS PASSED** |
| Audit full run | `/tmp/qa-testvenv/bin/python research/scripts/audit_research_data.py` | 0 | **PASS=52 WARN=3 FAIL=0** (real Draft 2020-12 validation) |

Prior QA-mission tests remain green: unit tests 31/31; format/link checkers documented as upstream defects (797 errors / 6 duplicate host-level URLs).

---

## 4. Verified / Corrected / Unknown / Deferred

### VERIFIED (structural, this mission)
- Three-group auth accounting (API 1,418/1,384/11; MCP 47/59/0) — real Draft 2020-12 validation against the live inventory
- `schema.json` top-level required — inventory object (2,813 records validate)
- `verification-status.json` — three-group fields match computed inventory
- All tests listed in §3 pass
- Docs statistics internally consistent (grep-verified, see §2)

### CORRECTED (this mission)
- `schema.json` top-level required fields
- `verification-status.json` auth fields (legacy two-group names removed)
- 6 documents reporting auth statistics (master-report, executive-summary, data-quality, quality-audit-report, mcp-architecture-analysis, verification-status.json)
- `extract_catalog.py` — three-group auth computation
- `audit_research_data.py` — three-group + real-validation checks

### UNKNOWN / UNVERIFIED
- **Arena.ai feature existence/absence** — no source access; all claims remain planning-level/inferred. No absolute non-existence claims remain **only** in `opportunity-map.md` and `feature-mapping.md`.
- **arena-integration docs beyond opportunity-map/feature-mapping** (implementation-plan, integration-center-architecture, api-design, backend-architecture, frontend-architecture, data-model, etc.) — **NOT reconciled in this audit**. The quality-audit-report's earlier blanket "no absolute Arena.ai claims remain" wording was scoped honestly: that claim does NOT cover those files. They are UNVERIFIED and must not be cited as verified.
- **MCP server liveness/security** — no per-server verification; all ratings are category-level, non-per-server. DEFERRED.
- **MCP transport `HTTP`** — catalog value is NOT independently verified as Streamable HTTP; no liveness claim.
- **Per-provider licensing** — deferred; per-provider review DEFERRED.

### DEFERRED
- Per-server MCP liveness/security (no sandbox, no credentials)
- Arena.ai source verification (no access)
- Live API liveness (no network calls to third parties — mission constraint)
- Re-import cadence (timestamp drift is expected)

---

## 5. Guardrails respected

- Branch: only `arena/d62caac2-public-apis` — no new branch, master untouched
- Changes confined to `research/` — no upstream `README.md` edits
- No Arena.ai implementation started
- No unrelated architectural proposals altered
- No files deleted; no prior commits rewritten; new commits only
- No network calls to third-party APIs; no secrets
- Arena.ai claims never asserted as existing or non-existing

## 6. Bottom line

Null auth is no longer counted as anonymous — the three-group split (1,418 authentication required / 1,384 explicitly anonymous / 11 unknown for the API; 47/59/0 for MCP) is the canonical classification across every report. `schema.json` is structurally correct for the inventory object and validates against the real inventory under a real Draft 2020-12 validator (jsonschema 4.26.0). Tests pass (31 unit + 7 schema + 1 audit self-test suite + full audit run). The remaining honest gaps — Arena.ai source access, MCP per-server liveness, arena-integration docs beyond opportunity-map/feature-mapping — are documented as UNKNOWN/DEFERRED, not filled in.
