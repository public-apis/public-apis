# Validation Analysis — public-apis

**Verification date:** 2026-12-25
**Evidence classification:** VERIFIED (source inspection, upstream issue tracker)

---

## 1. The two validation layers

### Layer 1 — Format validation (fast, offline, per PR)
- **Tool:** `scripts/validate/format.py`
- **Scope:** the main API table only (51 categories + Index). Does NOT cover:
  - the APILayer featured section (3-column format),
  - the MCP Servers section (5-column format, different semantics).
- **Pass criteria:** exit 0 (no errors). Exit 1 with printed error list.
- **Checks:** column structure, padding rules, title syntax, no trailing
  " API", description length ≤ 100, first char capitalized, no trailing
  punctuation, auth in allowed set, HTTPS in {Yes, No}, CORS in {Yes, No, Unknown},
  minimum 3 entries/category, alphabetical ordering, Index-category match.

### Layer 2 — Link validation (slow, network, daily)
- **Tool:** `scripts/validate/links.py`
- **Scope:** the Index + all sections (links are extracted from the entire
  README after the Index marker, but the `## Index` section is the only part
  the regex matches reliably).
- **Checks:** duplicate links (exact match after rstrip '/'), HTTP liveness
  (GET, 25 s timeout, random UA, Cloudflare heuristic).
- **Trigger:** daily cron + manual dispatch; PR-time link check via
  `github_pull_request.sh`.

## 2. Format validator — known weak spots (verified)

| # | Issue | Impact |
|---|---|---|
| 1 | Duplicate `### Category` headers silently overwrite earlier entries and suppress alphabetical-order errors | **High** — a mis-headed category is invisible to CI |
| 2 | MCP Servers section never validated | **High** — 106 entries go unchecked |
| 3 | APILayer featured section never validated | **Medium** |
| 4 | Naive Index check: order-insensitive exact match | **Low** — missing categories are caught; ordering mistakes are not |
| 5 | Case-insensitive alphabetical check | **Low** |
| 6 | Hardcoded auth/HTTPS/CORS allowed sets | **Medium** — drift between CONTRIBUTING.md and the validator would be silent |

## 3. Links validator — known weak spots (verified)

| # | Issue | Impact |
|---|---|---|
| 1 | Single-threaded, 25 s/link timeout | **High** — unusable for 2,800 links in a PR; daily cron may take hours |
| 2 | Cloudflare heuristic is content-based | **Medium** — false positives and false negatives both occur |
| 3 | Duplicate-link detection is exact match | **Medium** — `http://` vs `https://` of same API is invisible |
| 4 | No HTTPS enforcement | **Low** |
| 5 | No retry / no caching | **High** — transient failures fail the build |
| 6 | Read timeout vs connect timeout vs TooManyRedirects are conflated | **Medium** |

## 4. Issues verified in the upstream tracker

| Number | Title | Status (2026-12-25) |
|---|---|---|
| #10623 | Duplicate category headings silently overwrite earlier entries and suppress alphabetical-order validation errors | Open |
| #10557 | F-05 — [Low] Dead failure branch in github_pull_request.sh | Open |
| #10556 | F-04 — [Low] Link checker misclassifies read timeouts and mis-parses Host for some URLs | Open |

These confirm that the upstream tooling has known bugs that are tracked, not
closed. The validation architecture is **not** trustworthy as-is for a
product-grade catalog.

## 5. Structural limitations of the validator architecture

The validation architecture is built for the **main API table only**. It
cannot:
- Validate MCP-server entries (different format, different semantics).
- Validate APILayer featured entries (different format).
- Validate entries with HTTP != HTTPS schemes, or non-HTTP links.
- Validate cross-row invariants (e.g., the same API must not appear in two
  categories as two different entries).
- Validate URL correctness (title vs link mismatch).
- Detect malformed auth values beyond the five allowed keys.

## 6. What the validator does well

- Offline, deterministic, fast (< 1 s on README.md at ~3,400 lines).
- Strict, simple, single-purpose — the right shape for a PR gate.
- Well-tested: 20+ unit tests for format.py and 6 for links.py.
- Independent of the network.

## 7. Arena.ai relevance

- Adopt the two-layer pattern, not the single-file/regex approach (see
  `automation-opportunities.md`).
- The MCP section must get its own validator — Arena.ai's Integration Center
  will need a transport-aware schema.
- Arena.ai should treat the validator architecture as a pattern to improve,
  not a baseline to copy.

See `data-quality.md` and `schema-analysis.md`.
