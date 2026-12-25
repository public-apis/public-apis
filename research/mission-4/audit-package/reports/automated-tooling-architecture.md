# Automated Tooling Architecture — Mission 4

## Tooling added this mission

### 1. `research/scripts/mission4_intelligence_analyzer.py`

Deterministic, offline, machine-readable intelligence and quality analyzer.

**Inputs** (read-only): `research/arena-integration/public-apis-runtime-bundle.json`
**Outputs**: stdout or `--output PATH`; `--format json|human`; `--summary` for compact committed-artifact form
**Exit codes**: 0 success · 2 bundle unreadable/malformed · 3 (unused)

**Sub-modules**: readiness classification, MCP transport/risk classification, evidence-state distribution, quality scoring (methodology v1.0.0), duplicate detection, findings register builder.

**Constraints honored**:
- No network calls (offline by construction)
- No source mutation (reads only)
- No timestamps in output (byte-identical across runs — verified)
- Deterministic, sort-stable JSON
- Malformed input → clean error, never a traceback
- `candidate` labels never claim verification

Regenerate the committed artifact:
```bash
python3 research/scripts/mission4_intelligence_analyzer.py --summary > research/mission-4/intelligence-analysis.json
```

**Tests**: `scripts/tests/test_mission4_intelligence_analyzer.py` — 38 tests (adversarial/negative cases: malformed bundles, duplicate detection, readiness classification, quality scoring, MCP risk, non-verified claims, determinism).

## Tooling NOT added (and deliberately not needed for v1)

| Tool | Rationale for omission |
|---|---|
| Source metadata auditor (network) | Requires outbound connectivity; deliberately out of offline CI. Design specified — see BQP blueprint |
| Provenance completeness checker | All records pass; the analyzer includes the check |
| Canonical URL detector | Included (quality model + duplicate detection) |
| Evidence-state validator | Included (evidence-state distribution) |
| Bundle compatibility checker | `validate_runtime_bundle.py` already 53/53 |
| Deterministic generation verifier | `generate_runtime_bundle.py --check` (3/3 runs) |
| Historical regression comparator | Documented in validator-and-ci-assessment.md |

## Exit-code conventions (uniform)

- 0 — analysis complete; findings reported (findings are not a failure of the tool)
- 2 — bundle unreadable / malformed / wrong shape
- Any other unexpected error — never a silent exit 0

## No hidden network dependencies

The analyzer uses stdlib only: `json`, `re`, `argparse`, `pathlib`, `urllib.parse`, `collections`, `sys`, `subprocess` (tests). CI does not depend on third-party availability.
