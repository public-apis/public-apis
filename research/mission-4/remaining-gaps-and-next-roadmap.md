# Remaining Gaps and Next Roadmap — Mission 4

## Known gaps (explicit, never masked)

### 1. Documentation-only dataset
**Gap**: All 2,813 API records are documentation-only; 0 endpoint definitions, 0 credentials, 0 verified HTTPS, 0 rate-limit evidence.
**Impact**: The catalog is not an execution surface. BQP must display it as documentation.
**Resolution path**: A dedicated safe-verification mission — allowlist, strict timeouts, read-only GETs, synthetic credentials, rate limits. Out of scope here.

### 2. MCP claims unverified
**Gap**: 106/106 MCP records are claims-only; 0 transports verified; 37 stdio claims are untrusted; no Streamable HTTP exists in this dataset.
**Impact**: MCP records are catalog information only.
**Resolution path**: Future safe MCP verification mission (sandboxed; explicit allowlist; user approval).

### 3. Missing provider identity
**Gap**: `provider_id`/`provider_name` absent everywhere (0/2,813).
**Impact**: Cannot display provider information; cannot perform any per-provider policy.
**Resolution path**: Upstream data improvement (new source material) — not inventable offline.

### 4. Missing lifecycle/deprecation evidence
**Gap**: `deprecated = null` for all records; nothing about status or shutdown.
**Impact**: Cannot distinguish active/stale/abandoned projects.
**Resolution path**: External verification only (future mission).

### 5. External reachability unknown
**Gap**: No external probe was performed (offline, rate-limiting, legal/ethical constraints).
**Impact**: "Dead/unreachable links" cannot be detected honestly.
**Resolution path**: A dedicated, throttled, allowlisted verification tool — not Mission 4.

### 6. Data debt in README
**Gap**: 72 format findings (30 alphabetical, 13 APILayer, 24 standard, 5 extra-column); 3 duplicate-link error groups; 19 warnings.
**Impact**: CI honestly fails on these.
**Resolution path**: Upstream README edit mission (out of scope; README is a protected source artifact).

### 7. Escaped-pipe / malformed-header validator limitations
**Gap**: Naive pipe splitting in format.py; escaped pipes and some malformed headers produce imprecise or silent errors.
**Impact**: Honest findings, not precise diagnostics.
**Resolution path**: Dedicated validator-hardening mission (not mixed into Mission 4).

### 8. Duplicate landing pages / cross-category listings
**Gap**: 14 duplicate canonical docs_url groups (17 extra records); 27 duplicate-name groups; NASA + NASA InSight share `https://api.nasa.gov`.
*(Remediation note 2026-12-25: the historical count of 15 groups was computed with a query-dropping canonicalization policy. The corrected query-preserving policy yields 14 groups — the Aviationstack / apilayer aviationstack pair carries distinct campaign parameters and is now correctly distinct. See research/mission-4-remediation/analyzer-correctness-report.md.)*
**Impact**: Users see the same project in multiple categories.
**Resolution path**: Not deleted (source integrity); document as informational debt in reports (done).

### 9. Escaped pipes / malformed headers / APILayer landing-page sprawl
These are documented limitations, not defects.

### 10. Provenance sources are uniform
**Gap**: All records share `source_url = https://github.com/public-apis/public-apis` — no per-record source.
**Impact**: Provenance is coarse; it identifies the source repository, not the provider.
**Resolution path**: Upstream data improvement.

## Next roadmap (Mission 5 direction)

1. **Safe API verification mission** — offline-first, allowlisted, read-only, rate-limited, strict timeouts; capture per-record verification evidence in a separate register.
2. **MCP sandboxed-verification mission** — explicit user approval; sandboxed local; never launch untrusted MCP servers.
3. **Validator hardening** — pipe-aware segmentation; escaped-pipe handling; malformed-header reporting.
4. **Source-quality external probe** — throttled, allowlisted, rate-limited; separate from CI.
5. **Contract evolution** — if consumers require ingestion of evidence/trust inside the bundle, plan a v3.0.0 with full migration + tests. **Defer indefinitely until consumers demand it.**
6. **Upstream README data-debt mission** — fix the 72 format findings + duplicate lists, with README-change integration tests.
