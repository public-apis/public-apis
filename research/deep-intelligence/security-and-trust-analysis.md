# Security & Trust Analysis

**Scope:** offline, static, document-classification. No penetration test was performed; no third-party service was contacted.

## 1. Trust model

| Layer | Trust |
|---|---|
| Repository code (README + scripts) | upstream-curated, but every check in CI is broken/missing on this tree |
| `research/` artifacts | produced by this session's scripts; deterministic, checksum-verified |
| Third-party MCP servers | **untrusted** — install URLs are source-listed only, trust = `untrusted-source-metadata` |
| Third-party API endpoints (2,813 URLs) | **untrusted** — no verification; every record is `source-listed-unverified` |
| No live credentials | complete — no secrets present in the repository (see F-018) |

## 2. Secrets scan (F-018, VERIFIED)

The repo-wide grep for `apiKey`/`secret`/`token`/`password`/`bearer`/`private-key`/AWS-style key patterns returned no credential values; only the literal `apiKey` token in the MCP/API auth column, and the MIT license and README prose. No hidden tokens, no SSH keys, no certificates, no private keys.

**Workflows reference no credentials.** `.github/workflows/*.yml` files do not use `${{ secrets.* }}`. The PR script uses the `pull_request` context (read-only `GITHUB_TOKEN` by default).

## 3. Workflow-level trust concerns

| Concern | Detail | Severity |
|---|---|---|
| PR-diff validation downloads attacker-influenced content | `scripts/github_pull_request.sh` curls `patch-diff.githubusercontent.com/raw/<repo>/pull/<number>.diff` and runs link validation on the added lines | medium (F-017) |
| The PR script's URLs are attacker-controlled | every regex-matched URL in the diff is checked with an outbound request | medium |
| No URL allowlist | links.py checks every URL the regex extracts, including attacker-supplied ones | medium (F-017) |
| Daily link validation | ~2,800+ sequential `requests.get` calls per cron run; rate-limit-friendly by design but noisy | low–medium (F-016) |
| `.gitattributes` / `.gitignore` | no suspicious differences | informational |

## 4. Supply-chain risk

| Layer | Risk |
|---|---|
| `requirements.txt` | stale pins — `certifi==2021.10.8`, `charset-normalizer==2.0.10`, `idna==3.3`, `urllib3==1.26.8` — see F-022; upstream CI runs on these |
| Git tags / releases | **none** — no SLSA provenance, no signing, no release artifacts |
| Git history | single squashed master — hides the upstream review trail; the research branch adds 17 commits with no provenance |
| Dependabot branch | `dependabot/pip/scripts/certifi-2022.12.7` exists on remote — upstream tracks pip deps (informational; not exercised) |
| MCP install URLs | untrusted-source-metadata by design; not reviewed |
| MCP servers | 106 source-listed servers; none launched; none verified; no tool list |
| MCP 14 link-free entries | BlockVectra, CoworkingView, Data and APIs, European Financial Data, Filesystem, Git, iGaming Tools, IndiaInsurances, Kuro, OpenApps, QRlanza, RealMarket, Requstory, Twinbay |

## 5. Security posture, honestly stated

- ✅ No committed secrets (F-018)
- ✅ No Arena.ai credentials, no auth flows, no tokens in the source
- ✅ Deterministic runtime bundle with checksum verification (CHECK PASS)
- ❌ No sandbox/allowlist on validator outbound requests (F-017)
- ❌ No branch-level CI coverage on the session branch (F-015)
- ❌ No provenance or signing
- ❌ No SLSA attestation
- ❌ No independent security reviews of third-party MCP servers
- ❌ No rate-limit/abuse-protection design (none exists in source)

## 6. Trust labels for Arena.ai

Arena.ai should display:

| Field | Trust |
|---|---|
| Repository code | upstream-curated (`source-listed-unverified`) |
| Research bundle | deterministic + checksum-verified (~`high`) |
| MCP install metadata | untrusted-source-metadata (always) |
| MCP transport claims | UNVERIFIED claims (never verified) |
| API endpoint presence | link-only; no verification |
| API auth class | `explicitly_anonymous` (`No`) / `required` (≥ one mechanism) / `unknown` (11 APILayer rows) by source |

**Never present any record as verified or live-checked.**
