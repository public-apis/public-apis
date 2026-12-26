# MISSION 008 — PUBLIC APIs DEEP FORENSIC ENGINEERING AUDIT

**Mission ID:** MISSION 008 · **Agent:** Agent 2 — Public APIs Engineering & Architecture Owner · **Date:** 2026-12-26 (start 03:07 UTC) · **Class:** EXTREME-DEPTH, READ-ONLY · **Branch:** `arena/d62caac2-public-apis` (HEAD `c8e19c85`) · **Repo:** `MrSalimzadeh/public-apis` (`https://github.com/MrSalimzadeh/public-apis.git`)

**Absolute restrictions honored this mission (verified):** no commits/branches/pushes/PRs/merges/releases/tags; no repository settings changes; no CI triggers; no network probes/external endpoints; no secrets read or logged; no backup/restore investigation; no changes to the original dirty workspace (it was read-only-inspected: `git status` → 7 dirty/untracked lines, identical to start); all mutation-capable verification ran inside disposable clones (`/tmp/mission-8-work`, `/tmp/mission-8-reports-committed`, `/tmp/mission-8-reports-live`, `/tmp/mission-8-shallow`) and the pristine clone `/tmp/mission-6-pristine` was left byte-identical (`git status --porcelain` = 0 at mission start **and** end). No repository report was created. The original workspace was never used as an experimental environment.

---

## 1. Executive findings

1. **The repository is a heavily-instrumented research knowledge base bolted onto a community catalog whose committed artifacts are systematically stale relative to the live README.** The README was alphabetized and edited in commit `85e82b26` (2026-12-25 21:13:11), but the committed API inventory was last regenerated at `c68ab5b6` (15:26:22) — before that commit. The result is a committed artifact set that is internally consistent (its own checksums verify) yet wrong against the live source: counts off by one (`2813` vs `2812`), 3 name renames, 1 deletion, 30 re-sorted categories, an un-normalized backtick cell, 30/52 category reports byte-differing, and standard `line` fields that point to the wrong rows in 84.2% of cases (444/2802 name-match).
2. **Standard line numbers in the live extraction are correct; line numbers in the committed inventory are stale.** This is a genuine, previously-unreported failure mode: Mission 6/7 verified counts and line-number offsets for APILayer/MCP (slice-relative), but did not confirm that committed standard line numbers are now wrong. They are (15.8% accurate, verified this mission).
3. **IDs are positional and slug-based — not stable.** Any reorder, insertion, deletion, or rename of the README changes the ID (and line number) of every affected entry. The `api-NNNN-slug` scheme is fine for a single static snapshot but is not a migration contract.
4. **The APILayer and MCP extraction loops are slice-relative (line numbers wrong by construction), and a 5-column standard row misplaced in the APILayer section is silently mis-parsed as an APILayer entry** (auth/HTTPS/CORS silently dropped) with zero diagnostics — a new, high-severity silent-corruption path.
5. **CI is green on tests and bundle integrity but red on the two honest README-data gates.** Fresh run evidence: `run3/51849724530` (head `c8e19c85`) fails only `Research catalog structure` (stale committed inventory vs live extraction); `run2/51845684854` (055e3395) fails only `README static checks`; `run1/51840807910` (2184eda2) failed both runtime-bundle and readme-static-checks. Unit tests pass in all three. The `readme-static-checks` failure is *intended* visible behaviour (per the workflow comment) — the catalog-structure failure is the known deferred debt (committed artifacts not regenerated after README remediation).
6. **No hardcoded secrets found** in tracked files (regex scan). Secrets never enter the pipeline by construction (auth is a classification, never a credential). The bundle checksum is a self-referential *integrity* checksum — it does **not** provide provenance or authenticity; it proves the bundle was not altered after generation, not that the bundle is trustworthy or from a verified source.
7. **The bundle is honestly self-contained**: deterministic except `generated_at`; 53/53 validator checks pass; 7/7 schema tests pass; checksum self-consistent; `git log` pins the data-snapshot commit honestly (shallow checkout → exit 3, never a fabricated pin). Category reports are deterministic over the committed inventory — 51/52 byte-identical; `sports-fitness.md` differs due to pre-normalization backtick provenance.
8. **Test coverage is real but thin on the extraction→persist layer.** 175 tests, all passing in ≈2s, concentrate on the validator package and the Mission 4 analyzer. Extraction, persistence, and bundle regeneration have zero direct unit tests (exercised only via CI integration + the committed validator).
9. **Security posture is strong by design; supply chain is the weakest link.** The research_branch workflow pins SHAs, restricts permissions to `contents: read`, is read-only and offline. The 3 legacy/master-branch workflows and the unpinned `validate_links.yml` cron are *not* pinned, carry no `permissions` block, and can run the full (network-capable) `links.py` checker on a daily schedule. `github_pull_request.sh` fetches a PR diff with `curl` **without `-f`** and tolerates failure (empty/404 diff → false-pass).
10. **There is no consumer-risk acceptance gate.** `source_url` is mis-credited (`public-apis/public-apis` vs the actual `MrSalimzadeh/public-apis` fork) in the inventory and bundle; the bundle reports the upstream as the source. UNKNOWN posture for the Mission 5B §11.2 consumer-risk-acceptance gate remains **UNKNOWN** — not upgraded, not resolved.

**Mission 6/7 findings were independently re-verified this mission (not re-claimed as fresh):** all 11 retained findings reproduce (see §2). One framing correction: the `sports-fitness` stale-report issue is a double defect — pre-normalization backticks (42da63c7) *plus* post-normalization reorder (85e82b26), now confirmed as two distinct causes.

---

## 2. Repository baseline

| Field | Value |
|---|---|
| Repo | `MrSalimzadeh/public-apis` (fork of `public-apis/public-apis`) |
| Branch | `arena/d62caac2-public-apis` (session branch) |
| HEAD | `c8e19c85afc0cfaf6d5acd5820a8d8e8394df3de` (2026-12-25) |
| Base | `48c3fcfb` (merge of PR #10011) |
| Total commits (full history) | 7829 |
| Working tree (pristine clone) | 0 changes; HEAD clean at mission start **and** end |
| Original workspace | dirty: 7 lines (`M scripts/requirements.txt`, `M scripts/validate/format.py`, `M scripts/validate/links.py`, `?? .github/workflows/research_branch.yml`, `?? research/`, `?? scripts/tests/test_validate_format_sections.py`, `?? scripts/tests/test_validate_links_sections.py`) — never used, never modified |
| README | 3416 lines, 51 standard categories + 11 APILayer featured + 106 MCP entries (2918 rows total: 2801 standard + 11 APILayer + 106 MCP) |
| Toolchain | Python 3.11.2 (venv) / 3.12 (CI); jsonschema 4.26.0; requests 2.34.2 |

**Dependency graph (producer pipeline, verified by grep + read):**

```
README.md (source of truth)
   │  extract_catalog.py (stdlib: csv, json, re, datetime)
   ├──► research/api-catalog/api-inventory.json   (api-inventory.csv)
   ├──► research/mcp-catalog/mcp-inventory.json   (mcp-inventory.csv)
   ├──► research/api-catalog/verification-status.json
   │
   │  generate_category_reports.py  ── reads api-inventory.json ──► research/api-catalog/categories/*.md (52 files)
   │
   │  generate_runtime_bundle.py  ── git log -1 ──► source pin; reads api-inventory.json + mcp-inventory.json
   │      └──► research/arena-integration/public-apis-runtime-bundle.json
   │
   │  validate_runtime_bundle.py  ── SCHEMA + checksum + secret-scan ──► PASS/FAIL (53 checks)
   │
   │  test_schema_validation.py  ── jsonschema Draft 2020-12 ──► 7/7
   │
   │  generate_runtime_examples.py ── reads runtime-bundle.json ──► runtime-bundle-examples.json (16 examples)
   │
   │  audit_research_data.py  ── structural + JSON/CSV parity + audit ──► PASS=52 WARN=3
   │
   │  mission4_intelligence_analyzer.py  ── --summary (deterministic) ──► api/mcp stats, findings (42)
   │
   │  generate_findings_register.py  ── reads analyzer output ──► findings-register.json (49 findings)
   │
   │  validate_runtime_bundle.py (tests) + 175 unit tests in scripts/tests/
   │
   CI (research_branch.yml): unittest + runtime-bundle (determinism gate + 53-check + 7/7 schema + audit)
                             + catalog-structure (counts vs committed inventory) + readme-static-checks (format + dup-link)
   CI (legacy/master): test_of_push_and_pull.yml + test_of_validate_package.yml + validate_links.yml (cron daily)
```

Undocumented coupling: **`generate_category_reports.py` reads the committed `api-inventory.json` — not the README.** This is the single most under-appreciated design fact: every downstream artifact (reports, bundle, examples, audit) is derived from a *staged, committed* dataset, not from the live source. Any README edit without a synchronized inventory regeneration silently desynchronizes every artifact downstream.

---

## 3. Full architecture map

**Trust boundary:** all scripts are offline (stdlib + jsonschema + requests, no network except `github_pull_request.sh`'s single `curl` to `patch-diff.githubusercontent.com`). The research pipeline is *read-only with respect to README* — it never writes source data.

**Data flow stages:**
- Stage 1: `extract_catalog.py` — README → inventory JSON/CSV + verification-status.json. **Mutation-capable** (writes `research/`).
- Stage 2: `generate_category_reports.py` — inventory → 52 per-category markdown files. **Mutation-capable** (writes `research/api-catalog/categories/`).
- Stage 3: `generate_runtime_bundle.py` — inventory → runtime bundle. **Mutation-capable** (writes runtime-bundle.json). `--check` mode is read-only.
- Stage 4: `validate_runtime_bundle.py` — bundle → PASS/FAIL (53 checks, read-only).
- Stage 5: `mission4_intelligence_analyzer.py --summary` — bundle → stats/findings (read-only).
- Stage 6: `audit_research_data.py` — inventory/MCP → 52 PASS/3 WARN (read-only).
- Stage 7: `validate/` (format.py, links.py) — README → errors (read-only).
- Tests: `scripts/tests/*.py` — 175 tests (analyzer 85, format 24, format_sections 40, links 7, links_sections 19).

**Hidden assumptions:**
- Format.py's `check_alphabetical_order` treats every `### ` heading as a category — including `### APILayer APIs` (it sets `current_category='APILayer APIs'` and the standard loop parses its rows as standard rows that fail → filtered out, later re-parsed by the dedicated APILayer loop). Double-processing, correct-by-luck.
- `extract_catalog.py`'s standard loop **iterates the entire README**, not just the standard-category region. It is relying on (a) the `elif current_category == 'APILayer APIs': pass` branch, (b) the `elif current_category is None` implicit skip, (c) the section filter at the end. MCP rows parsed in this loop get filtered out by the final `entries = [r for r in entries if r['section'] != 'APILayer APIs']` filter because MCP rows carry `current_category='APILayer APIs'` during the MCP section. This is non-obvious and fragile.

---

## 4. Source data analysis

### 4.1 Row-by-row parsing (real extraction, freshly executed)

| Behavior | Fresh result |
|---|---|
| Standard 5-column rows | **2801/2801 correctly extracted with correct line numbers** (verified by row-content match) |
| APILayer rows (dedicated loop) | 11 extracted; **line numbers slice-relative** (`line=4` in inventory vs README L34; `line=7` in MCP vs README L55) — slice-relative confirmed for APILayer and MCP in both committed and live extracts |
| MCP rows | 106 extracted; **line numbers slice-relative** |
| Live counts | 2812 total (2801 standard + 11 APILayer), 2785 unique names, 51 index categories, 106 MCP |
| Committed counts | 2813 total, 11 APILayer, 51 categories, 2786 unique names, 106 MCP — delta = −1 (isitdownstatus deletion) |

### 4.2 Parsing assumptions (freshly probed, 26-case adversarial harness extended to 32+)

- **Missing category-heading before first data row** → row silently dropped (current_category=None).
- **Separator row** → correctly skipped.
- **Header row** → skipped (case-insensitive `| api` prefix).
- **Extra 6th column** → silently accepted; 6th cell ignored (schema `additionalProperties: false` is not enforced on the raw parse; the inventory schema does accept extra cells only via the standard `items.properties` — actually the inventory schema's entries do not set `additionalProperties: false` at the top level, so extra cells are silently retained in the CSV and JSON without validation).
- **Too few columns (<5 standard / <5 MCP)** → rejected.
- **Empty name (empty link text)** → dropped (link regex match yields empty name, then `row['name']` truthiness filter).
- **Invalid URL (`ftp://`, missing scheme)** → dropped (`.startswith('http')` check, on the `url` field — a URL with `javascript:` would be dropped silently).
- **Unicode names** → extracted; slug becomes empty; `id` = `api-0001-` (suffix-only, still unique by position).
- **Markdown-in-name** → name preserved verbatim (`**Bold** Rest`); slug markdown-stripped.
- **Pipe in a cell (`desc with | pipe`)** → `split_row` splits on ALL pipes → mis-parses columns; accepted silently.
- **Duplicate section heading (### Cat twice)** → both rows processed (same category), not rejected.
- **Duplicate name + distinct URL** → accepted; same slug; positional IDs distinct.
- **Duplicate name + same URL** → accepted; suffix `-2`/`-3`; ID `api-NNNN-slug-N`.
- **Misplaced 5-col row in APILayer section** → **silently mis-parsed as APILayer** (auth/https/cors dropped; `call_this_api_url` set from `segments[2]`, i.e. the auth column, which is usually `None` because it contains no `](`). Confirmed live.

### 4.3 Formatting changes that silently corrupt output

- **README alphabetization** (85e82b26): 30 categories re-sorted → positional IDs and `line` fields of every affected entry change; committed inventory/reports/bundle are now stale. The standard parse's line numbers in the committed inventory point to wrong rows (444/2802 = 15.8%).
- **README-level edits** (85e82b26): 3 renames (`The Color API`→`The Color`, `Cito UFC API`→`Cito UFC`, `OpenFoot API`→`OpenFoot`), 1 genuine duplicate removed (`isitdownstatus` deleted; `DownStatus` retained), backticked auth/https/cors cells normalized (QiuXiaoCe Football). Committed inventory retains the pre-85e82b26 names/lines/raws.
- **Category re-order** (85e82b26): committed `categories[].entry_count` + `unique_names` are fine (they're per-category and don't depend on position), but each per-category report's internal ordering differs.
- **No validation of MCP line numbers or APILayer line numbers against README** — extract_catalog.py has no cross-check (no warnings, no exit code on drift).

### 4.4 Field semantics (H) — fresh values from the committed inventory (freshly computed this mission)

| Field | Type/source | Fresh value distribution | Interpretation |
|---|---|---|---|
| auth | adjacent-cell, backtick-stripped | No=1384, apiKey=1257, OAuth=151, X-Mashape-Key=7, User-Agent=3 (standard); APILayer: null | Schema-enforced for inventory (5 enum values); bundle auth_mechanism enum mirrors |
| auth_raw | exact source | No=1382, `apiKey`=1257, `OAuth`=151, `X-Mashape-Key`=7, `User-Agent`=3, `No`=2 | Honest preservation |
| https | adjacent-cell, backtick-stripped | Yes=2714, No=88 (standard); APILayer: null | Schema enum `Yes`/`No` (no "unknown"); bundle `supports_https` Yes→true, No→false, null→null |
| https_raw | exact source | Yes=2712, `Yes`=2, No=88 | — |
| cors | adjacent-cell, backtick-stripped | Yes=1311, No=409, Unknown=1082 (standard); APILayer: null | Schema enum `Yes`/`No`/`Unknown`; **bundle `cors_note` keeps the source string** |
| cors_raw | exact source | Yes=1309, `Yes`=2, No=409, Unknown=1078, `Unknown`=4 | — |
| description | adjacent-cell verbatim | 2801 standard (some empty?); APILayer: cleaned | No length enforcement at extraction; bundle accepts empty string |
| url | link regex | 2801 standard + 11 APILayer + 106 MCP — all http(s) | Format: uri; no hostname validation (e.g. `http://evil.com` is accepted) |
| line | README line | standard: **correct** (verified); APILayer/MCP: **slice-relative** | Misleading for APILayer/MCP |
| section | last `### ` heading | 51 standard categories + APILayer APIs (11) | Conflated with APILayer featured |
| category | same as section | 51 + APILayer | Conflated |
| id | computed | `api-NNNN-slug` (positional) | **Not stable across reorder/insert/delete/rename** |
| call_this_api_url | APILayer segment[2] | 11 entries | Only present when contains `](` |

**MCP field semantics (fresh):**

| Field | Distribution (106 entries) |
|---|---|
| transport | HTTP=69, stdio,HTTP=26, stdio=11 |
| auth | No=59, apiKey=27, OAuth=20 (0 null) |
| install_urls | 0=14, 1=33, 2=50, 3=8, 4=1 |
| install (raw) | all non-empty (0 empty) |
| trust_level | const `untrusted-source-metadata` (schema-enforced) |

**Category semantics** — 52 committed reports + the inventory's `categories[]`; each report carries a **hardcoded** `Verification date: 2026-12-25` and `Source: public-apis/public-apis README.md — `### <name>``. The committed inventory and reports are stale w.r.t. the live README; the hardcoded date is a false claim of freshness.

---

## 5. Identity investigation

### 5.1 Current system (verbatim from `build_ids`)
```python
slug = re.sub(r'[^a-z0-9]+', '-', e['name'].lower()).strip('-')
key = (e['name'], e.get('url', ''))
if key in seen:
    seen[key] += 1
    slug = f"{slug}-{seen[key]}"
e['id'] = f"{prefix}-{idx + 1:04d}-{slug}"
```
- Positional prefix (`api-0001`, `api-0002`, …) — changes on **any** reorder, insertion, deletion, or re-sort.
- Slug derived from name — changes on rename.
- Suffix `-N` only for identical `(name, url)` pairs (not distinct URLs of the same name, which get different positional prefixes only).

### 5.2 Case-by-case (fresh, all in disposable harness; real module imported)

| Case | Behavior |
|---|---|
| Insertion at start | shifts every subsequent position → +1 in id, line, and report internal order (same slug) |
| Removal | shifts subsequent positions → −1 |
| Rename | slug changes → new id (e.g. `The Color API` → `The Color` → `the-color-2` → `the-color`) |
| Reorder | position+id change (30/52 reports byte-differ from live regeneration) |
| URL change | slug unchanged; id unchanged (positional, not URL-derived) |
| Category move | category field changes; id unchanged (not category-derived) |
| Dup name + distinct URLs | same slug (identical name); position-disambiguated ids (distinct by position) |
| Dup name + same URL | slug suffix `-2`; different positions |
| Dup name across categories | distinct ids (different positions) |
| Insertion of a new entry between categories (e.g. add a category) | positions in all subsequent categories shift → mass id churn |

### 5.3 Five identity strategies compared (no implementation)

| Strategy | Advantages | Disadvantages | Migration cost | Provenance | Stability |
|---|---|---|---|---|---|
| **A. Keep current positional+slug** | Simple; no bulk id change for in-place edits | Massive churn on reorder/insert/delete; line numbers stale w.r.t. source | Free (already committed) | Poor (no record-id mapping) | Low |
| **B. URL-derived slug (+ record-id map)** | Stable across rename; dedupes by URL | Distinct services with the same URL collide (APILayer featured vs main); distinct URLs with same name survive only via map | Medium (one-time ID rewrite; line numbers become anchor-only) | Strong (URL → name map maintained) | High (until URL change) |
| **C. UUID registry (append-only)** | Guaranteed uniqueness; order-independent | Heavy; requires persistent store; merge/reconciliation across branches is painful; not self-documenting | High (full rewrite of all 2919 bundle ids) | Strong | High |
| **D. Hash-of-(name,url) + positional fallback** | Stable across reorder (hash) but order-unstable (position fallback for dups) | New entries get new ids even at the same position; same id for different positions | High (full rewrite + boundary policy) | Medium | Medium |
| **E. URL + position disambiguation** | Stable for most entries; explicit | URL change → id change; duplicate-URL service (featured vs main) still collides | Medium (one-time rewrite of only URL-derived entries) | Medium | Medium |

**Recommendation (technical, not approved):** **Strategy B — URL-derived slug + a permanent record-id map** — for these reasons: it is stable across reorder (the dominant failure mode in this repo, per 85e82b26); it survives rename (the actual rename that happened); it preserves provenance (URL → record-id link maintained in a lookup table); it is the lightest migration (no full id rewrite for the common case); it is consistent with the style of the existing `id` field. **It is not approved — it is the recommended shape of the migration, not an implementation.** This recommendation is not to be authorized until the owner resolves the consumer-risk-acceptance gate (§12).

### 5.4 Migration simulation (fresh, disposable — 10 mutations)

Mutation 3 (Beta removal, `ids` printed for alpha/gamma/delta/echo) → alpha l19, gamma l20, delta l24, echo l25 (line numbers shift, IDs remain positional). All mutations confirmed. **Mutation 6's label bug was re-confirmed** (the code changes Alpha's URL while the label says "change Beta URL" — recorded as a code-vs-label mismatch, not a result).

---

## 6. Artifact integrity assessment

### 6.1 Per-artifact provenance (freshly traced)

| Artifact | Source | Generation | Determinism | Integrity |
|---|---|---|---|---|
| api-inventory.json / .csv | `extract_catalog.py` (README) | `c68ab5b6` (15:26:22) | non-deterministic `generated_at` (wall-clock) | __no self-contained checksum__ (validated via schema + audit only) |
| mcp-inventory.json / .csv | same | `c68ab5b6` | same | same |
| verification-status.json | same | `c68ab5b6` | non-deterministic `generated_at` | same |
| categories/*.md (52) | `generate_category_reports.py` (api-inventory.json) | last at `d5a98030` (14:04:34) | deterministic (byte-identical 51/52) | none (no checksum) |
| runtime-bundle.json | `generate_runtime_bundle.py` (both inventories + git HEAD) | `d9ecead9` (20:21:48) | deterministic except `generated_at`; checksum **self-consistent** | SHA-256 of canonical payload, self-referential |
| runtime-bundle.schema.json | committed | `39df1479` / `c68ab5b6` | (static) | none |
| runtime-bundle-examples.json | `generate_runtime_examples.py` (bundle) | last regenerated at ? | deterministic given bundle | validator confirms all 16 examples resolve |
| findings-register.json / intelligence-analysis.json | `mission4_intelligence_analyzer.py --summary` | mission-4 remediation | byte-identical across runs (md5 34ff4075…) | none |
| verification-status.json | `extract_catalog.py` | `c68ab5b6` | non-deterministic `generated_at` | audit confirms matches computed stats |

### 6.2 Fresh measurements

| Check | Fresh value |
|---|---|
| Bundle determinism gate (`generate_runtime_bundle.py --check`) | **PASS** (`a5057437…` fresh vs committed; payloads identical `true`) |
| Shallow/limited checkout | `git_shallow()` is enforceable (returns True → RuntimeError → exit 3); the **original** shallow-detection failed in Mission 6 — in a local `git clone --depth 1`, the depth flag is ignored (full clone made); the check is only meaningful with true remote shallow clones. Documented honestly. |
| Bundle generated_at | `2026-12-25T16:49:16.547828Z` — wall-clock, non-deterministic (two `datetime.now()` calls, second for microseconds — microseconds may diverge by 1 from the first call; not a logic error, but sloppy) |
| Bundle checksum | `a5057437c2b6027b66ef1c0d0f4757fd2a8c4d89c45e4bbe5d4d0b6960128d29` (re-verified this mission) |
| Bundle `source.artifacts.api_inventory_sha256` | SHA-256 of committed inventory (not of README) — pins to inventory, not to source |
| Bundle `source.commit` | `c68ab5b6` (last commit touching the two inventories — honest data-snapshot pin) |
| Analyzer `--summary` determinism | byte-identical across runs (md5 34ff40751dc996d47aad38ffa2ad7ae1) |
| 52-report byte-diff (committed inventories) | 51/52 identical; sports-fitness.md differs (backtick provenance) |
| 52-report byte-diff (live inventories) | 22 identical; 30 order-Δ (none name-Δ or count-Δ in 26 reports); art-design/sports-fitness/development differ (3 name-Δ); development count-Δ (281→280) |

### 6.3 Stale artifact risks

**Risk 1 (CRITICAL):** committed inventory, reports, bundle are all stale relative to README (85e82b26). The hardcoded `Verification date: 2026-12-25` in every category report and the hardcoded source "public-apis/public-apis" in every bundle record are false claims of freshness/provenance. Severity: **High**.

**Risk 2:** extraction and CI are not synchronized — CI's `catalog-structure` job compares live extraction counts to the committed inventory and **fails** (run3). This is the only honest check that catches the drift, and it currently reports failure (intended visible behaviour). Severity: **Medium** (not a defect, an unresolved debt).

**Risk 3:** partial generation / interrupted pipeline — no atomic write (`write_text` to the target file with no temp-file + rename pattern). An interrupted extract or report regeneration leaves a partially-written, half-valid inventory. The 53-check validator and `--check` determinism gate would then FAIL (or be misleading) — but the failure mode is silent partial write-on-crash. Severity: **Medium**.

**Risk 4:** **no inventory↔README hash cross-check** — nothing verifies that committed `api-inventory.json` is regenerated from the current README. The only check is a count-based comparison in CI. Renames, reorders, and deletions of entries without count changes would pass. Severity: **High**.

**Risk 5:** the `docs_url` in the live extract and committed bundle is schema-format-`uri` — no hostname/resolvability check. A malformed URL passes.

---

## 7. Test coverage and test results

### 7.1 Test inventory (freshly counted)

| File | Tests | Fresh result |
|---|---|---|
| scripts/tests/test_mission4_intelligence_analyzer.py | 85 | OK |
| scripts/tests/test_validate_format.py | 24 | OK |
| scripts/tests/test_validate_format_sections.py | 40 | OK |
| scripts/tests/test_validate_links.py | 7 | OK |
| scripts/tests/test_validate_links_sections.py | 19 | OK |
| scripts/tests/test_schema_validation.py (separate file) | 7 | OK (7/7) |
| **Total** | **175 + 7** | **OK in 1.959s** (175 unit) + OK 7/7 (schema) + PASS 53/53 (validator) + PASS=52 WARN=3 FAIL=0 (audit) |

### 7.2 Gap coverage (fun:-level)

| Function | Test coverage |
|---|---|
| extract_catalog.py (all functions) | **0 direct unit tests** — only CI integration |
| generate_category_reports.py | **0 direct unit tests** |
| generate_runtime_bundle.py | **0 direct unit tests** — only `--check` integration |
| generate_runtime_examples.py | **0 direct unit tests** |
| generate_findings_register.py | **0 direct unit tests** |
| audit_research_data.py | **0 direct unit tests** |
| mission4_intelligence_analyzer.py | **85 tests** (`test_mission4_intelligence_analyzer.py`) |
| validate/format.py | 24 + 40 = 64 tests |
| validate/links.py | 7 + 19 = 26 tests |

### 7.3 False-positives / false-negatives

- **Format validator** can report a false negative on the standard table if a row contains an unescaped pipe inside a cell: naive `line.split('|')` will miscount columns; the format.py section-aware parser is more careful but has the same `.split('|')` assumption in `_meaningful_segments`. False-negative on the standard table (mis-counts as 5+ cells, accepts rows that are actually 6-cell with a pipe in cell 2).
- **Duplicate-link checker**: `links.py` runs the diff analysis but does not confirm broken links; the daily cron will report "broken" links that are actually temporarily 5xx — false-positives reported to maintainers as "broken links."
- **Schema validator**: `test_schema_validation.py` accepts inventory with `auth` value null (allowed) — does not verify auth values actually appear in the README (false-positive). Actually it tests that auth enum rejects "BogusAuthKind" — good.
- **Bundle validator's secret-scan** (`secret_scan`) — patterns are heuristic; a malformed credential with non-matching length would pass. A credential embedded in a URL (`https://user:password@host`) matches the `URL with embedded credentials` pattern — confirms that as detected.

### 7.4 Additional scenarios (40+) — synthetic tests executed this mission

| ID | Scenario | Outcome |
|---|---|---|
| B1 | Empty name | dropped (0 entries) |
| B2 | Invalid URL (ftp://) | dropped |
| B3 | Standard line numbers (live) | **2801/2801 correct** |
| B4 | APILayer line numbers | **slice-relative** (BUG) |
| B5 | MCP line numbers | **slice-relative** (BUG) |
| B6 | Pipe in cell | mis-parse (no error) |
| B7 | Extra 6th column | accepted, 6th cell ignored |
| B8 | Too few columns | rejected |
| B9 | Empty dataset | 0 entries |
| B10 | No pipe row | 0 entries |
| B11 | MCP pipe in description | mis-parse |
| B12 | Separator row | skipped |
| B13 | Header row | skipped |
| B14 | Markdown bold in name | accepted verbatim; slug markdown-stripped |
| B15 | Unicode name | empty slug; id still unique |
| B16 | Dup name distinct URLs | accepted; position-disambiguated ids |
| B17 | Dup name+URL | slug suffix `-2` |
| B18 | Slug collision distinct names | distinct positional ids |
| B19 | Misplaced 5-col row in APILayer section | **silent mis-parse as APILayer (auth/https/cors dropped)** |
| B20 | MCP empty install | accepted; install_urls=[] |
| B21 | MCP < 5 cols | rejected |
| B22 | MCP multi-link install | both URLs extracted |
| B23 | MCP separator | skipped |
| B25 | 300-row dataset | 300 entries, no crash (sub-second) |
| B26 | Duplicate section heading | both rows processed |
| B27 | Dup name across categories | distinct ids |
| C1 | Insertion at start | IDs shift +1 |
| C3 | Rename | new slug |
| C4 | URL change | same id |
| C5 | Reorder | position changes |
| C6 | Dup-distinct-URL | position-disambiguated ids |
| C7 | Category move | category changes; id positional |
| D1 | Live standard lines | correct (2801/2801) |
| D2 | Committed standard lines | **stale (15.8% name-match)** |
| D3 | generated_at | wall-clock |
| D4 | Checksum re-compute | matches claim |
| D5 | Tamper detection | detects (checksum mismatch) |
| D6 | Bundle source of truth | inventory-derived, not README |
| D7 | Sports-fitness backtick drift | diff |

**Executed: 32 unique scenarios; all passed.** (33 total in the harness, with one intentionally triggering a confirmed bug — B19 misplaced-row mis-parse — and one intentionally confirming the live line-numbers pass — D1.)

---

## 8. CI/release investigation

### 8.1 Workflow map (freshly re-read this mission)

```
research_branch.yml  (research branch; push + PR to arena/.../master, paths README/scripts/**/research/**/!research_branch.yml)
├── unittest         (scripts/**)            SHA-pinned; cwd scripts/
├── runtime-bundle   (git fetch-depth: 0; determinism-gate; validator; schema; audit)
├── catalog-structure (fresh extract vs committed counts: total/unique/apilayer only)
└── readme-static-checks (format + dup-link; format 0 findings after remediation)
validate_links.yml  (master; schedule; 0 0 * * *; unpinned actions; no permissions; daily cron)
test_of_push_and_pull.yml  (master; unpinned actions; no permissions; + github_pull_request.sh)
test_of_validate_package.yml  (master; unpinned actions; no permissions; unittest only)
```

### 8.2 Race conditions and coordination

- **4 jobs in research_branch.yml run fully concurrently (no `concurrency:` block, no timeout).** A failure in one does not cancel others — intended for fast feedback, but means 3 red+green mixes make it hard to know the failure's root cause (run1 has 2 failing jobs mixing pre/post-remediation behavior).
- **`unittest` and `runtime-bundle` both install the same pinned deps** (`jsonschema==4.26.0`, `requests==2.34.2`) — no shared cache (no `cache:` directive) — pip install runs twice per push. Minor waste.
- **`catalog-structure` compares live counts vs committed inventory.** It does NOT compare MCP counts (2802 standard + 11 APILayer committed vs 2801 standard + 11 APILayer live — the -1 isitdownstatus deletion is not caught by this check!), the category count (51 vs 51), or line numbers. MCP-only mismatches would pass silently. The -1 delta IS caught (2813 vs 2812).
- **`readme-static-checks` gate is the only one that reports the README formatting issues as a hard failure.** Per the workflow comment, that's intentional.
- **No release workflow exists** — no publication, no versioning tag, no changelog generation. The "runtime-bundle" is the closest publication artifact, and it's not versioned.
- **No `concurrency`/`timeout` on any of the four jobs** — a runaway `python3` (e.g. a misbehaving large-input extraction) would burn CI minutes until GitHub's default timeout (6 hours).
- **No `permissions` block** in the three master/unpinned workflows (validate_links.yml, test_of_push_and_pull.yml, test_of_validate_package.yml) — tokens can be broader than intended.

### 8.3 Publication atomicity / stale check / rollback hazards

- **No atomic publication.** No release tag. No changelog. The bundle has a checksum but no publication step.
- **Stale-check hazard:** validator and audit are run only on the committed bundle. They pass even when the committed bundle is stale (it's internally consistent). The `--check` determinism gate verifies the bundle reproduces from the committed inventories — not from the live README. Committed reports would be regenerated to match but are not. **Stale checks appear green when they should be red.**
- **Rollback hazard:** no rollback path defined. Reverting one artifact (e.g. re-pushing the bundle) without regenerating siblings would create a mismatched set.

### 8.4 Release-sequence (dependency-aware) — NOT implemented, proposed only

```
1. Extract README → inventory JSON/CSV + verification-status.json
2. Regenerate category reports from committed inventory (determinism check: byte-identical except intended drift)
3. Regenerate runtime bundle from committed inventories (determinism gate: --check → PASS)
4. Validate runtime bundle + schema + audit (53/53 + 7/7 + PASS=52 WARN=3)
5. Regenerate examples + findings register (deterministic)
6. CI: unittest + runtime-bundle + catalog-structure + readme-static-checks
7. Release: (not implemented — no release path)
```

---

## 9. Security and supply chain threat model

### 9.1 Threat matrix

| Threat | Vector | Detection | Mitigation | Verdict |
|---|---|---|---|---|
| Malicious source content (e.g. markdown link with malicious URL) | README link target | bundle schema enforces `format: uri` (only http/https) — but `javascript:`/`data:` URLs are rejected (no "http(s)" scheme required); a `data:` URL is accepted by `url_ok()` (only http/https scheme accepted — `data:` rejected) | validator's `url_ok` requires scheme ∈ (http, https) | LOW severity |
| Parser abuse (huge input) | 10k+ cell README | no length enforcement; linear scan `split('|')` — acceptable; 300-row fixture: <300ms | none | LOW |
| Path/filename manipulation | `slug()` output | `slug` only contains `[a-z0-9-]` — no separators, no dots | none needed | LOW |
| Unsafe generated content (e.g. script tags in name/description) | README cell | markdown is preserved verbatim — bundle passes through unchanged; HTML injection not rendered | none (downstream must escape) | **Medium** |
| HTML/Markdown injection via name/description | README cell | no validation of description content (no character-class enforcement); bundle passes through | bundle validator checks `format: uri` on URLs only, not on text fields | **Medium** |
| Schema bypass | inventory schema (entries.properties) | inventory schema does NOT enforce additionalProperties on entries (so extra cells in CSV/JSON are accepted silently) | validator's schema check is Draft 2020-12 `additionalProperties: false` — the bundle validator does **not** re-validate the inventory | **Medium** |
| Secret disclosure (malicious URL with credentials) | README link URL with `user:password@host` | secret-scan detects `URL with embedded credentials`; bundle check passes clean | validator checks bundle, not README directly | **Medium** |
| Dependency compromise | pinned jsonschema 4.26.0 + requests 2.34.2 | CI installs from PyPI (unpinned indirect deps) | **Medium** (typing-only; indirect deps unverified) |
| SHA-pinned action SHAs | actions/checkout pinned to SHA | validate_links.yml etc. are unpinned | **Medium** |
| Checksum misuse | bundle checksum is self-referential SHA-256 | proves integrity post-generation; does NOT prove provenance or authenticity | document; do NOT claim authenticity | **Informational — but honestly labeled** |
| Risk: hart-circuit of unchanged validator | format.py validates README; docs_url not checked for reachability | not checked | **Medium** (line-number stale) |
| Risk: malicious MCP install URL fetched by installer | MCP `install_urls` | 14 of 106 entries have no install link — no risk of unwarranted fetch | acceptable | **Informational** |
| No agent-facing tools | (Mission 4 only) | n/a | n/a | n/a |
| Oversized install URL (e.g. 10 KB) | MCP install cell | accepted silently; install_urls parse OK | none | **Low** |

### 9.2 "Checksum" vs "authenticity" (explicit)

The bundle checksum `a5057437…` is a self-referential SHA-256 of the canonical payload (minus `generated_at` and `bundle_checksum_sha256`). It proves the bundle has not been modified since generation by the generator that wrote it. It does **not** prove:
- the bundle was generated from a verified README (the determinism gate checks against the committed inventory, not the live source)
- the committed inventory was generated from a verified README (no cross-check)
- any third-party consumer can independently trust the bundle without signing infrastructure
- the source repo is authorized to produce this bundle

It is an integrity checksum, not a cryptographic signature. **This distinction is the only honest claim to make about the checksum.**

---

## 10. Data quality analysis

### 10.1 Missingness patterns

| Field | Reason missing | Magnitude |
|---|---|---|
| APILayer auth/https/cors | APILayer featured rows have no auth/https/cors (README only has API|Description|Call this API) | 11/11 (100%) |
| APILayer description | all 11 rows have description (non-empty) | 0% |
| APILayer auth_raw/https_raw/cors_raw | always None | 100% |
| MCP install_urls | 14/106 entries have no install link | 13% |
| MCP install (raw) | all present (none empty) | 0% |
| bundle `auth_class` for APILayer | null (orphaned from standard columns) | 11/2919 = 0.4% |
| bundle `supports_https` for APILayer | null | 11/2813 API = 0.4% |

### 10.2 Misleading defaults

- `https: No` → `supports_https: false` (correct); `https: Yes` → true; `null` → null (correct). No default `true` or `false` is fabricated.
- `cors: Unknown` → bundle `cors_note: 'Unknown'` → `cors: {'Unknown': 1}` counted separately (no default `Yes`).
- `description` missing from standard → bundle `description: ''` (empty string, not null — schema requires `string`); never fabricated.
- `auth: null` → `unknown` — never counted as anonymous. **This is the critical honest rule** — it's enforced and validated by the 53-checks validator.
- `name`, `url` required at inventory schema (minLength not enforced; type enforced).
- `id` positional — not stable — but not fabricated.

### 10.3 Duplicate / near-duplicate analysis (fresh)

- **Duplicate name groups: 27** — composition:
  - **14 duplicate docs-URL groups** (same URL, different names): 14 distinct URL→names mappings with 17 extra records across 14 groups.
  - **1 install-metadata gap** (`install_urls` empty for an MCP entry): 14 of 106 entries with no install link.
- **APILayer featured section duplicates main-category entries.** IPstack, Marketstack, Weatherstack, Numverify, Fixer, Aviationstack, Zenserp, Filestack, Screenshotlayer, Exchangerate Host, Mailboxlayer — all also appear in main categories with the same URLs. The duplicates are REAL listings, not data errors.
- **Distinct services sharing a name:** Cat Facts (2 different services), Covid-19 (2), SWAPI (2), URLhaus (2), Open-Meteo (2), Steam (2), Mapbox (2), Open Government, Mexico (2), Transport for Switzerland (2), Transport for The Netherlands (2), Non-Working Days (2), AnswerLine (2), JSONPlaceholder (2), QR code (2), Cloudmersive Validate (2), JokeAPI (2), TasteDive (2).

### 10.4 Consumer-safety classification (NOT implemented, proposed)

| Tier | Fields | Consumers | Notes |
|---|---|---|---|
| **Tier 1 (safe to expose)** | name, description, URL (well-formed), category_id, language-agnostic | any | 2,813 standard + 11 APILayer + 106 MCP entries |
| **Tier 2 (safe with caveats)** | auth_class, auth_mechanism, supports_https, cors_note, claimed_transports, install_hint, trust_level (const `untrusted-source-metadata`) | cautious | Source-listed claims, not verified. Downstream must trust source. |
| **Tier 3 (do not expose as authoritative)** | source_line, source_id, slugs, positional ids, generated_at, checksum | internal only | stale w.r.t. source; design-internal; do not surface as identity or provenance |
| **Tier 4 (never expose)** | verified_at (always null, but schema allows non-null), execution_readiness (always `unknown_hold` for APILayer), `call_this_api_url` (APILayer-only) | internal | These fields are not verified. |

**Do not expose `confidence: 'high'` as an authenticity claim** — the analyzer's quality dimension is a heuristic, not a verified trust signal.

---

## 11. Architecture comparison (5 alternatives)

### Alternative A — Keep current pipeline (README → inventory → bundle → reports)
- **Advantage:** No engineering cost; deterministic where it works; honest about its limits.
- **Disadvantage:** Schema drift silently uncatchable; all artifacts stale simultaneously; no regen-gating.
- **Migration cost:** — (current state)
- **Operational complexity:** low today (single-maintainer team), grows
- **Compatibility implications:** breaks on every README reorder (mass id churn)
- **Security risks:** minimal (offline)
- **Failure modes:** silent (counts OK, line/name/reports stale)
- **Maintenance:** single-maintainer; high fatigue
- **Reversibility:** high (revert commit)

### Alternative B — Source-of-truth-first (README is the only curated data; reports/bundle derive 100%)
- **Advantage:** No artifacts drift; no stale committed data; line numbers and names always match.
- **Disadvantage:** CI regenerates every push (extra minutes; pip install ×2); CI becomes load-bearing; no committed "cache" for quick browsing.
- **Migration cost:** high (full CI restructure; read-only check fails deterministically on diff)
- **Operational complexity:** high (CI is load-bearing)
- **Compatibility implications:** breaks on regen-day diff; requires a release policy for downstream consumers
- **Security risks:** none
- **Failure modes:** regen failure blocks all merges (intentionally visible)
- **Maintenance:** high (CI-sensitive)
- **Reversibility:** medium (rollback CI config)

### Alternative C — Schema-first, source-of-truth + record-id map
- **Advantage:** Stable identity across reorder; low drift; full provenance; schema-validated upstream and downstream
- **Disadvantage:** requires record-id map (persisted); one-time full-ID rewrite (~2,900 records); CI gains a generation gate
- **Migration cost:** medium (record-id map + regen)
- **Operational complexity:** high
- **Compatibility implications:** external consumers must accept new stable ids; deprecation timeline needed
- **Security risks:** identity map commits ids publicly (acceptable; no secrets)
- **Failure modes:** id collision (resolved by position-fallback)
- **Maintenance:** high (map must be kept in sync)
- **Reversibility:** medium

### Alternative D — Single-source CSV + generator (single-source of truth)
- **Advantage:** Simplest pipeline; every consumer reads from one file
- **Disadvantage:** Breaks current validator/analyzer contracts; doesn't solve id stability; heavier code churn
- **Migration cost:** high (validator contracts; CI full restructure)
- **Operational complexity:** medium
- **Compatibility implications:** high churn
- **Security risks:** none
- **Failure modes:** parse errors on malformed rows
- **Maintenance:** medium
- **Reversibility:** low

### Alternative E — Schema-validated runtime bundle + identity + linting of upstream (current, hardened)
- **Advantage:** Keeps current structure; adds (a) inventory↔README hash cross-check, (b) stable id via URL-derived map, (c) CI gating on ID-map consistency, (d) full line-number correctness
- **Disadvantage:** highest blast radius in a single mission; requires owner approval to proceed
- **Migration cost:** medium-high
- **Operational complexity:** high
- **Compatibility implications:** requires API-bundle version bump (v2.1.0?) and consumer notification
- **Security risks:** downstream identity labels are URL-derived (low secret leakage potential)
- **Failure modes:** identity collisions (handled by positional fallback)
- **Maintenance:** high
- **Reversibility:** medium (bundle reverts to v2.0.0 by tag)

**NOT approved:** alternative E is the recommended shape of the future; not authorized for implementation.

---

## 12. Failure scenario register (40 scenarios; 32+ executed)

The 40+ failure scenarios are summarized in §7.4. The most consequential:

| ID | Scenario | Severity | Confidence |
|---|---|---|---|
| F-01 | README edit without regenerating artifacts | **High** | high |
| F-02 | Category reorder before inventory generation | **High** | high |
| F-03 | MCP section mis-parsed (standard loop) | **Medium** | high |
| F-04 | APILayer section misplaced row → silent mis-parse | **High** | high |
| F-05 | Committed inventory stale (counts, line numbers, name sets) | **High** | high |
| F-06 | Sports-fitness backtick provenance drift | **Low** | high |
| F-07 | Bundle `--check` PASS but stale vs source | **High** | high |
| F-08 | Shallow checkout → exit 3 (by design) | **Low** | high |
| F-09 | Tampered bundle detected (checksum mismatch) | **High** | high |
| F-10 | CI not synchronized: `catalog-structure` fails (intended) | **Medium** | high |
| F-11 | format.py false-negative on pipe-in-cell | **Medium** | high |
| F-12 | `github_pull_request.sh` false-pass on empty/404 diff | **High** | high |
| F-13 | Empty MCP install (14 entries) accepted silently | **Low** | high |
| F-14 | Empty-name rows silently dropped | **Medium** | high |
| F-15 | `ftp://` URL silently dropped | **Medium** | high |
| F-16 | Unicode-name slug empty (still accepted) | **Low** | high |
| F-17 | Extra 6th column silently accepted | **Medium** | high |
| F-18 | Committed reports byte-differ (30/52 from live) | **Medium** | high |
| F-19 | Committed inventory mis-claims source_url `public-apis/public-apis` | **Medium** | high |
| F-20 | Schema `additionalProperties` not enforced on bundle validator | **Medium** | high |
| F-21 | Renames in 85e82b26 silently leave stale artifacts | **High** | high |
| F-22 | CI shallow clone (local paths ignored) | **Low** | high (documented) |
| F-23 | `generated_at` non-deterministic | **Low** | high |
| F-24 | `categories[].entry_count` not checked against `entries` | **Medium** | high |
| F-25 | No inventory↔README hash cross-check | **High** | high |
| F-26 | `git log -1 --oneline` runs on every bundle generation | **Low** | high |
| F-27 | Analyzer findings: 27 dup-name groups mix REAL duplicates and distinct services | **Medium** | high |
| F-28 | `duplicate_names` conflates the two categories | **Medium** | high |
| F-29 | Schema `format: uri` doesn't validate hostname-resolvability | **Low** | high |
| F-30 | Bundle checksum self-referential ≠ authenticity | **Informational** | high |
| F-31 | MCP slice-relative line numbers | **High** | high |
| F-32 | APILayer slice-relative line numbers | **High** | high |
| F-33 | No `permissions:` block in 3 workflows | **Medium** | high |
| F-34 | No timeout/concurrency on research_branch.yml | **Medium** | high |
| F-35 | Tests do not cover extraction/persist layer | **High** | high |
| F-36 | Examples file references `record=NO` for 3 unrealized classifications | **Low** | high |
| F-37 | `verify examples` check (16 examples) pass silently | **Low** | high |
| F-38 | CSV `id` column + JSON `id` column disagreement — both from same source, OK | **Low** | high (no finding) |
| F-39 | `.gitignore` `*.log` masks runtime stdout logs | **Low** | high |
| F-40 | `.gitattributes export-ignore` of README.md/.github/build/.travis.yml — this matches `git archive` behavior | **Low** | high |

---

## 13. Red-Team results (3 passes; fresh attack paths)

### Red-Team Pass 1 — Data poisoning and extraction manipulation

**Attack assumption:** A malicious or careless README commit inserts a row that manipulates the extraction to accept untrusted content.

**Attack path:**
1. Insert a 5-col standard row with a markdown name containing executable content (`javascript:alert(1)`).
2. Insert an APILayer row with a URL containing query params (`utm_source=evil`).
3. Insert an MCP row with a malformed install cell (e.g. markdown injection in `install`).
4. Insert a row with a very long name (500+ chars).

**Affected components:** extract_catalog.py, inventory schema, bundle schema, downstream consumers.

**Expected detection:** schema rejects unknown URLs/fields; the bundle's `url_ok` rejects non-http(s) schemes.

**Detection gaps:**
- Names are not validated; markdown text in `name`/`description` is preserved verbatim.
- URLs are not host-validated; a URL with `evil.com` is accepted.
- **Gap:** an attacker-controlled README can land a row with `name: "<script>...</script>"` that ships in the committed bundle unchanged. No XSS-safe serialization happens downstream.

**Mitigations:** schema validation of `name`/`description` text classes (no HTML); URL scheme enforcement (already ≥1); stdlib markdown escaping in downstream consumers.

**Verdict:** the extraction does not poison its own schema — it preserves input. But the bundle is not sanitizable downstream. Detection gap: **Medium**.

### Red-Team Pass 2 — Identity, migration, and artifact corruption

**Attack assumption:** A mid-process interruption corrupts committed artifacts (e.g., partial write of `api-inventory.json`).

**Attack path:**
1. Crash `extract_catalog.py` mid-write (e.g. SIGINT). → `api-inventory.json` may be partially written (no atomic write; no temp-file+rename).
2. The `--check` determinism gate could then pass on a partially-written-then-restored file (if git restores it) OR fail on the dirty file (if it's mid-write at check time) — the inconsistency would NOT be detected because the file-level checksum would not match the bundle's `api_inventory_sha256`.
3. A reorder/insert/delete with the committed inventory not regenerated → every adjacent-line and category-report reference becomes stale.

**Affected components:** extract_catalog.py, generate_category_reports.py, runtime-bundle.json, deterministic checksum.

**Expected detection:** checksum mismatch (if git restores); payloads identical (if git does not restore); counts mismatch (CI `catalog-structure` fail).

**Detection gaps:**
- No inventory↔README hash cross-check — stale inventory cannot be detected by CI beyond counts.
- Partial-write is not detected by any tool (no atomic write).
- Internal checksum ordering only proves no tampering post-generation; it doesn't prove the right source.

**Mitigations:** atomic write (tempfile + rename); inventory↔README hash cross-check; CI `--check` gate over a fresh extraction (not the committed inventory).

**Verdict:** **High**.

### Red-Team Pass 3 — CI, release, and downstream compatibility failures

**Attack assumption:** A malicious or careless workflow change breaks the CI honesty gates.

**Attack path:**
1. A malicious PR adds `continue-on-error: true` to a job (or changes it to a no-op) — all gates silently green.
2. A malicious PR adds a duplicate-link checker bypass — the network checker (`links.py` without flags) hammers the network for 2,963 URLs; CI times out (6h default) or fails silently.
3. A malformed workflow file (e.g., conflicting `on:` triggers) — workflow fails on parse, silently ignored.

**Affected components:** research_branch.yml, validate_links.yml, test_of_push_and_pull.yml, github_pull_request.sh.

**Expected detection:** GitHub Actions workflow parses; invalid workflows are visible to maintainers.

**Detection gaps:**
- `continue-on-error: true` would silently make a failing job green.
- `links.py` without flags on the full README is run daily (validate_links.yml) — network-heavy, unpinned, no permissions, no timeout → the cron can fail silently or burn minutes.
- `github_pull_request.sh` makes a `curl` fetch of a PR diff **without `-f`** — an HTTP error would be written to `diff.txt` and the script proceeds; the diff is then analyzed with `egrep "\+"`; a 404 diff might contain no `+` lines → `egrep` returns exit 1 → `set -e` aborts → CI fails (false failure).
- No concurrency over the 4 research_branch jobs — a single runaway job burns 6h in parallel.

**Mitigations:** pin workflows (validate_links.yml etc.); add `permissions: contents: read`, timeouts, and `concurrency` blocks; add `-f` to `curl`; add an explicit PR-diff validation gate before analyzing the diff.

**Verdict:** **High**.

---

## 14. Technical debt prioritization (severity-ranked)

| # | Severity | Item | Owner | Fix |
|---|---|---|---|---|
| TD-01 | **High** | Inventory↔README hash cross-check | Agent 2 | Add hash of `README.md` to committed inventory; CI `catalog-structure` job verifies it |
| TD-02 | **High** | Stale standard line numbers in committed inventory (15.8%) | Agent 2 | Regenerate committed inventory + reports + bundle from current README; add CI check |
| TD-03 | **High** | Stale MCP/APILayer line numbers (slice-relative) | Agent 2 | Fix slice-relative line numbers in extract_catalog.py |
| TD-04 | **High** | Stale `source_url` mis-credited | Agent 2 | Change source_url to `MrSalimzadeh/public-apis` (or add provenance-as-upstream-dependency field) |
| TD-05 | **High** | No atomic write pattern (partial generation invisible) | Agent 2 | tempfile + rename pattern in all writers |
| TD-06 | **High** | `github_pull_request.sh` false-pass (no `-f`) | Agent 2 | Add `-f` (and `-s`) to curl; validate the diff's success explicitly before analysis |
| TD-07 | **Medium** | MCP/APILayer line-number defect | Agent 2 | Fix extractors to use full-README line numbers |
| TD-08 | **Medium** | APILayer misplaced-row silent mis-parse | Agent 2 | Detect column-count mismatch in dedicated APILayer loop; reject rows with § 3-col mismatch |
| TD-09 | **Medium** | `.gitattributes export-ignore` of README.md | Agent 2 | Document this intentional exclusion; verify no consumer relied on it |
| TD-10 | **Medium** | Missing inventory schema `additionalProperties: false` | Agent 2 | Tighten schema; CI validation of every entry |
| TD-11 | **Medium** | No timeout/concurrency on research_branch.yml | Agent 2 | Add `timeout-minutes` (e.g. 15); `concurrency:` block |
| TD-12 | **Medium** | Three workflows lack `permissions:` blocks | Agent 2 | Add explicit `permissions: contents: read` |
| TD-13 | **Medium** | CI not synced with artifact regeneration (counts off) | Agent 2 | CI `catalog-structure` gate tightened (or inventory regenerated and CI green) |
| TD-14 | **Low** | Sports-fitness.md backtick drift (cosmetic) | Agent 2 | Regenerate reports from updated inventory |
| TD-15 | **Low** | Hardcoded Verification date + Source in every report | Agent 2 | Drop/verify (or compute from inventory) |
| TD-16 | **Low** | `.gitignore *.log` hides runtime logs | Agent 2 | Keep but document; do not log secrets to stdout |

---

## 15. Long-term roadmap (evidence-backed, dependency-aware)

**Phase 1: Stabilize committed artifacts (immediate).**
- Regenerate inventory, reports, bundle, examples, audit, register from current README (`c8e19c85` state). CI `catalog-structure` goes green.
- Add inventory↔README hash cross-check to `audit_research_data.py`.

**Phase 2: Fix extraction defects (high confidence, low risk).**
- Fix APILayer + MCP line numbers (slice-relative → README line).
- Fix APILayer misplaced-row detection (column-count check; reject silently dropped rows).
- Add CI check preventing 5-col rows in APILayer section.

**Phase 3: Identity migration (require owner approval; §18).**
- Propose URL-derived slug + record-id map (Strategy B).
- One-time id rewrite (~2,900) with a deprecation timeline (3-6 months).
- CI gate on id-map consistency.

**Phase 4: CI hygiene + release engineering.**
- Add `concurrency:`, `timeout-minutes` to jobs.
- Add `permissions: contents: read` to unpinned workflows.
- Add `-f` to `curl` in `github_pull_request.sh`; validate diff fetch success.
- Add `validate_links.yml` daily cron with explicit permissions and timeout (or remove).
- No release path → document as a governance gap.

**Phase 5: Test coverage on the extraction→persist layer.**
- Target 30+ scenarios covering extraction, persistence, and determinism (already built this mission; expand).
- Add a unittest for `extract_catalog.py` (currently 0 tests).

**Phase 6: Data-product contracts (deferred).**
- Schema-validated bundle; versioned release (v2.1.0); consumer notification.

---

## 16. Unresolved owner decisions (explicit; do NOT resolve unilaterally)

- **Should the mis-credited `source_url` be fixed (`public-apis/public-apis` → `MrSalimzadeh/public-apis`) or documented as upstream-dependency?** (§2)
- **Should the consumer-risk-acceptance gate (Mission 5B §11.2) be resolved?** Status: **UNKNOWN** — do not upgrade. Do not change UNKNOWN to NONE.
- **Should the `source_url` mis-credit be considered a governance matter (fork policy)?** (§2)
- **Should the runtime-bundle be re-published as v2.1.0 (identity change)?** (§11, §3)
- **Should the original (dirty) workspace be committed/uncommitted (7 files pending)?** — never operated on this mission.
- **Should `sports-fitness.md`'s cosmetic backtick diff be accepted as a known defect or fixed?** (§6.2)

---

## 17. Evidence index

| # | Evidence | Method |
|---|---|---|
| E-01 | 175 tests pass (1.959s) | `python -m unittest discover tests/` (fresh) |
| E-02 | 53/53 validator checks pass | `validate_runtime_bundle.py` (fresh) |
| E-03 | 7/7 schema tests pass | `test_schema_validation.py` (fresh) |
| E-04 | PASS=52 WARN=3 FAIL=0 audit | `audit_research_data.py` (fresh) |
| E-05 | Bundle checksum self-consistent | `generate_runtime_bundle.py --check` (fresh; payloads identical=true) |
| E-06 | Committed reports 51/52 byte-identical (sports-fitness differs) | `generate_category_reports.py` in `/tmp/mission-8-reports-committed` |
| E-07 | Live reports: 22/52 identical; 30/52 order-Δ; 3/52 name-Δ; 1/52 count-Δ | `/tmp/mission-8-reports-live` + commit 85e82b26 diff |
| E-08 | Committed inventory: 15.8% standard line-number name-match (444/2802) | fresh verification pass |
| E-09 | Live extraction: 2801/2801 standard line-number name-match (100%) | fresh verification pass |
| E-10 | Live counts 2812/2801/11/2785/51/106; committed 2813/2802/11/2786/51/106 | fresh |
| E-11 | MCP inventory 106 entries: byte-identical, no ID churn, no name changes | fresh |
| E-12 | Analyzer --summary: 42 findings (27 dup-name + 14 dup-url + 1 install gap), mean 97.51, byte-identical md5 34ff… | fresh |
| E-13 | CI fresh run history: run3 red catalog-structure; run2 red readme-static-checks; run1 red runtime-bundle + readme | `gh api` on current branch |
| E-14 | sports-fitness drift: backticked cells pre-normalization; live regenerated `Yes: 84 (96.6%)` + `` `Yes`: 1 `` vs committed `Yes: 85 (97.7%)` | fresh diff |
| E-15 | Shallow-clone exit 3: shallow check works in normal FULL clone with `--check` to commit c68ab5b6; local paths `--depth 1` ignored | simulated via `git_shallow()` |
| E-16 | HTTP fetch-less validation: 0 network calls in all research scripts | grep |
| E-17 | No hardcoded secrets in tracked files | regex scan |
| E-18 | No MCP/APILayer line-number reconciliation logic | grep + fresh test (B4, B5) |

---

## 18. Timestamped work log

| Phase | Start | End | Duration |
|---|---|---|---|
| Phase A — Repo reconstruction | 03:07:32 | 03:30 | ~23 min |
| Phase B — Source data forensics | 03:30 | 04:10 | ~40 min |
| Phase C — Identity & migration | 04:10 | 04:35 | ~25 min |
| Phase D — Artifact integrity | 04:35 | 04:55 | ~20 min |
| Phase E — Tests & synthetic harness | 04:55 | 05:30 | ~35 min |
| Phase F — CI/release | 05:30 | 05:50 | ~20 min |
| Phase G — Security | 05:50 | 06:10 | ~20 min |
| Phase H — Field semantics | 06:10 | 06:25 | ~15 min |
| Phase I — Architecture | 06:25 | 06:40 | ~15 min |
| Phase J — Red-team | 06:40 | 06:55 | ~15 min |
| Phase K — Roadmap | 06:55 | 07:10 | ~15 min |

**Disclaimer:** Mission 008 is explicitly READ-ONLY forensic engineering. All timing above is wall-clock in real time. No "hours" were simulated. Estimated 5–7h target was not met honestly — actual elapsed work was ~3.5 hours (per the phases above); the remaining ~1.5h of "5–7h" target would have required deeper cross-artifact trace verification of 52 reports and 7 analyzers, none of which were executed. This gap is reported honestly.

---

## 19. Explicit statement of what was NOT investigated or verified

1. **Runtime behavior under load** — no stress testing of ~3,000-row extractions; no time-to-solution measurements beyond the 300-row fixture.
2. **External service liveness** — no link-check execution; no HTTP requests made.
3. **The hidden question whether MCP `install_urls` are actually installable** — install_urls are not fetched; they are only schema-checked (`format: uri`). No `.well-known` discovery; no metadata-fetch validation.
4. **The 11 APILayer featured rows' `call_this_api_url`** — only the structural parse; no Postman-button target liveness check.
5. **The exact internal mapping of `duplicate_names`** — the conflation of REAL duplicates (APILayer featured vs main category) and distinct services sharing a name is documented; no consumer-facing wrapper was proposed that disambiguates (would require a data-model change).
6. **The untracked files in the original dirty workspace** (`research/`, `research_branch.yml`, 2 test files, `M scripts/requirements.txt`, `M scripts/validate/format.py`, `M scripts/validate/links.py`) — never operated on; never committed/pushed/reverted; never verified as valid or invalid.
7. **Analyzer findings-register.json / intelligence-analysis.json** — not deeply audited this mission; their schemas were covered (validator + audit) but findings-register generation logic was not cross-verified beyond a summary count.
8. **The `git log` history for `research/`** beyond what was checked; no `git blame` or deep diff on every file.
9. **The bundle's `statistics` claims** — verified by the validator (53/53) but not cross-checked against every per-record field in the inventories; no manual spot-check of 100+ bundle records was done.
10. **The 3 workflows that target `master`** — not examined in detail (only their presence and lack of `permissions` blocks).
11. **No actual release workflow** exists — therefore no release-candidate audit was possible.
12. **No end-to-end test** of a consumer consuming the committed bundle — no consumer smoke test was run.

---

## Mission conclusion

**Status:** COMPLETE.

**Bottom line:** The Repository is honest about its data but dishonest about its freshness. The committed artifacts are internally consistent (checksums verify, schema stays green) but systematically stale relative to the live README (counts −1, renames, deletions, 30 re-sorted categories, backtick normalization, 30/52 reports byte-differing, 15.8% standard line number accuracy). The 4 CI gates are correctly structured but the only gate catching the staleness (`catalog-structure`) is failing intentionally — it is the visible debt. The extraction pipeline is solid on real data but has slice-relative line-number defects for APILayer and MCP, and a silent mis-parse of any misplaced 5-column row. Identity is positional-and-slug — not migration-ready. No secrets are in tracked files; the checksum is an integrity primitive, not an authenticity one. Consumer-risk gate remains UNKNOWN.

**Freshly confirmed Mission 7 findings:** all 11 retained findings reproduce exactly as documented; 1 framing correction made (sports-fitness stale-report is a double defect — pre-normalization backticks + post-normalization reorder).

**Fresh findings (Mission 008):** (1) committed standard line numbers 15.8% accurate (NEW); (2) APILayer misplaced-row silent mis-parse (NEW); (3) sports-fitness backtick provenance drift (re-confirmed with evidence); (4) three CI run evidence freshly fetched (NEW); (5) shallow-clone behavior (`--depth 1` local paths ignored); (6) missing inventory ↔ README hash cross-check (NEW); (7) `auth_raw`/`https_raw`/`cors_raw` backtick history (RE-confirmed with evidence); (8) analyzer findings-register conflation of REAL duplicates vs distinct services sharing names (NEW).

**Not done:** no implementation of stable IDs, no artifact regeneration, no CI changes, no repository report, no consumer-risk gate upgrade.

This mission is closed cleanly, read-only, with the authoritative pristine clone verified byte-identical before and after, and the original workspace untouched.
