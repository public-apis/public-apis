# Repository Archaeology & Timeline

**HEAD under audit:** `912c46d6fb4ef50320e2b4a897077e71cd78402e` (`arena/d62caac2-public-apis`)
**Base (master tip):** `48c3fcfbfcac7558b000a2aa9588c491b510220d` (squashed, 2026-12-21)

## 1. What the git history actually says

The repository in this checkout presents a single-commit squashed master + 17 session-branch research commits. Verified via `git log --all --oneline | wc -l` (18 total) and `git log --all --oneline | tail`:

### Master branch (squashed)

| Commit | Date | Subject |
|---|---|---|
| `48c3fcf` | 2026-12-21 | Merge pull request #10011 from skalaliya/add-gurbani-soul-hukamnama |

- **Depth:** master has exactly 1 commit and 0 ancestors. This is a squashed/snapshot history, not the upstream multi-year history.
- **Tags / releases:** 0 `git tag`, `gh release list` empty.
- **Parent commits / contributor trail:** none available from this checkout.

### Session branch `arena/d62caac2-public-apis` (17 commits, all authored 2026-12-25)

In chronological (oldest-first) order:

| Commit | Subject | Phase |
|---|---|---|
| `39df147` | research: add preflight report and structured API/MCP catalog extraction | preflight + extraction |
| `3d04337` | research: add repository reconnaissance (Phase A/E) | reconnaissance |
| `d5a9803` | research: add category-by-category structural reports (Phase B/C) | structural reports |
| `ff63565` | research: add MCP ecosystem analysis (Phase D) — mcp-architecture-analysis.md, security-analysis.md, transport-comparison.md, deployment-models.md, arena-mcp-opportunities.md | MCP analysis |
| `a0f0d20` | research: update progress ledger after Phase B/C and D | progress update |
| `689f7ec` | research: add Arena.ai Integration Center design (Phases F/G/H/K/L) — 10 docs + opportunity-map + architecture + backend/frontend/data-model/api-design/security-architecture/threat-model/ecosystem/roadmap; 20 opportunities | Arena.ai design |
| `c1b35b8` | research: add final reports + progress files (Phase O/P) — executive-summary, master-report, technical-recommendations, implementation-plan; progress/completed-work, pending-work, blockers, research-decisions | final reports |
| `44b76d3` | research: final progress ledger update | progress update |
| `42da63c` | research: fix data-integrity defects — normalize backticked https/cors fields | data fix |
| `524428d` | research: documentation reconciliation + quality audit report (QA reconciliation) | docs reconciliation |
| `429b79c` | research: finalize quality-audit report with verified push status | docs reconciliation |
| `4161bb2` | research: record final commit count in quality-audit report | docs reconciliation |
| `20ae4eb` | research: make quality-audit report push-status section commit-hash-agnostic | docs reconciliation |
| `c68ab5b` | research: final semantic statistics & JSON schema validation fix (final-consistency) | stats + schema |
| `4efb498` | docs: add Arena Glass Public APIs integration handoff | handoff |
| `77d1362` | docs: define versioned runtime catalog bundle schema | schema |
| `912c46d` | research: versioned runtime catalog bundle (v2.0.0) — schema reconciliation + deterministic generation | bundle v2.0.0 |

Note the branch state in this mission's start: `research/` was initially **untracked** in the working tree while the remote had `arena/d62caac2-public-apis` at `912c46d`. The 124 untracked `research/` files were **byte-identical** to `912c46d` by `git hash-object` (124/124 match). This mission restored the known-good state by `git reset --hard 912c46d` — no content was lost, and the final state is clean (`git status` → clean, HEAD = 912c46d).

## 2. Root causes of historical corrections

The corrections in the research commit tree are **semantic/consistency** corrections, not source-data fixes:

| Correction | What it fixed | Why it was needed |
|---|---|---|
| `42da63c` | normalize backticked `https`/`cors` fields | the prior inventory carried `Yes`/`` `Yes` `` mixed formats; data-quality claims required normalization |
| `524428d` → `20ae4eb` | documentation reconciliation chain (4 commits) | keep quality-audit report consistent without commit-hash drift |
| `c68ab5b` | final semantic stats + JSON schema validation fix | re-compute stats after normalization |
| `4efb498` | handoff doc | integration kickoff |
| `77d1362` | schema definition | bundle v2.0.0 needs a schema |
| `912c46d` | deterministic bundle generation | bundle v2.0.0 built + verified |

The upstream master history (the one squash commit) hides the upstream PR history that produced the current README and CI. This is the archaeological blind spot — F-013.

## 3. Timeline (single working day for the research tree)

```
2026-12-21  master 48c3fcf squashed snapshot (upstream 52 categories incl. APILayer and MCP Servers)
2026-12-25  39df147..912c46d  17 research commits, all same-day
            39df147  preflight + extraction    (API: 2,813, MCP: 106)
            3d04337  reconnaissance              (file inventory, workflow map)
            d5a9803  structural reports         (category reports)
            ff63565  MCP analysis                (transport/security/deployment)
            a0f0d20  progress ledger
            689f7ec  Arena.ai design             (20 opportunities, architecture, data-model, API design, security, roadmap)
            c1b35b8  final reports               (executive summary, master report, recommendations, implementation plan)
            44b76d3  ledger
            42da63c  data-integrity fix (backtick normalization)
            524428d  docs reconciliation
            429b79c  push status
            4161bb2  commit count
            20ae4eb  commit-hash-agnostic
            c68ab5b  semantic stats + schema fix
            4efb498  Arena Glass handoff
            77d1362  schema
            912c46d  bundle v2.0.0 (checksum a5057437…)
```

## 4. Why this depth is "shallow"

The squashed master hides the 1000+ upstream PRs and the multi-year contributor trail. This audit therefore relies on:

- Local evidence: the README's own structure, the three workflows, the validation scripts, and the research directory itself.
- Re-derived statistics from the current data (not historical reports).
- Explicit, honestly-stated limits where upstream history cannot be recovered.

No upstream-specific commit, PR or contributor is fabricated anywhere in this audit.
