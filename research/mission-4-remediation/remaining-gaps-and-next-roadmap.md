# Remaining Gaps and Next Roadmap — Mission 4 Remediation

Scope: evidence + roadmap. Historical gaps preserved; **additions** are the remediation's own honest appraisal.

## Known gaps (historical, preserved verbatim in substance)

1. **Documentation-only dataset** — 0 endpoint definitions, 0 credentials, 0 verified HTTPS, 0 rate-limit evidence. Resolution: dedicated safe-verification mission.
2. **MCP claims unverified** — 106/106 records claims-only; 0 transports verified; 95 claimed-unspecified + 11 stdio-only claims; no Streamable HTTP exists in the dataset. Resolution: future sandboxed verification mission.
3. **Missing provider identity** — 0/2,813 API records. Resolution: upstream data improvement — not inventable offline.
4. **Missing lifecycle/deprecation evidence** — `deprecated = null` everywhere. Resolution: external verification — future mission.
5. **External reachability unknown** — offline constraints. Resolution: throttled allowlisted probe tool — not in this remediation.
6. **README data debt** — 72 format findings (30 alphabetical, 13 APILayer, 24 standard, 5 extra-column); 3 duplicate-link error groups; 19 warnings. Resolution: upstream README mission — out of scope.
7. **Escaped-pipe / malformed-header validator limitations** — naive pipe splitting; escaped pipes and malformed headers produce imprecise/silent errors. Resolution: dedicated validator-hardening mission.
8. **Duplicate landing pages / cross-category listings** — 14 duplicate canonical docs_url groups (1 NASA + 1 APILayer sponsor + 12 cross-category) + 1 duplicate-name group; 27 duplicate-name groups overall. Resolution: documented, never deleted — source integrity.
9. **Escaped pipes / malformed headers / APILayer landing-page sprawl** — documented, not hidden.
10. **Provenance sources are uniform** — all records share `source_url = https://github.com/public-apis/public-apis`. Resolution: upstream data improvement.

## New gaps introduced/preserved by this remediation (honest)

1. **Remote CI not run** — the CI workflow changes (full-history checkout) could not be validated against a real GitHub runner (no push authorized). Local full-history + shallow reproductions are documented as such; **no "CI green" claim is made**.
2. **The MCP credential/network exposure states are source claims** — the remediated model makes the claim explicit; it is not independently verified behavior. 59 records report `no_credentials_required`, and 47 `requires_credentials` — all unverified source claims.
3. **The duplicate-docs-url policy change is a deliberate re-classification** — the 14-group count (vs 15 historical) is honest but any downstream consumer keying on exact group ids should be re-verified against the corrected register (`findings-register.json`).
4. **Quality min 62 is not a security signal** — the corrected score measures metadata completeness; it must never be read as a trust rating.
5. **`git_shallow` detection is best-effort** — a vendored/submodules-style checkout with full commit history but missing parent ids would not be flagged as shallow and could still produce a misleadingly-resolved commit. Full history is required for the determinism gate; CI enforces it.
6. **No schema v3** — unchanged by design; the v2.0.0 contract stands.

## Next roadmap (Mission 5 direction)

1. **Safe API verification mission** — offline-first, allowlisted, read-only, rate-limited; capture per-record verification evidence in a separate register (unchanged).
2. **MCP sandboxed verification mission** — explicit user approval; sandboxed local; never launch untrusted MCP servers (unchanged).
3. **Validator hardening** — pipe-aware segmentation; escaped-pipe handling; malformed-header reporting (unchanged).
4. **Source-quality external probe** — throttled, allowlisted, rate-limited; separate from CI (unchanged).
5. **Contract evolution** — deferred (v3.0.0 only if consumers demand it).
6. **Upstream README data-debt mission** — fix 72 findings + duplicate lists (unchanged).
7. **Historical-register consistency mission** — optionally consolidate the two findings registers (historical + remediated) in one reviewed register with explicit migration notes; do **not** rewrite history.
