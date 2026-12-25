#!/usr/bin/env python3
"""
generate_findings_register.py — deterministic findings-register generator.

Mission: BQP-PUBLIC-API-MISSION-4-REMEDIATION-001.

Merges the analyzer-derived findings (deterministic, recomputed live from the
runtime bundle) with the seven mission-level evidence findings
(M4-EVIDENCE-001…007) preserved verbatim from the historical Mission 4
findings register. The output is deterministic: fixed ordering (analyzer
findings first in their own sorted order, then mission-level findings in
id-sorted order), fixed serialization, and no wall-clock or host-specific
data.

The historical register under research/mission-4/ is NEVER modified by this
tool — it is historical evidence. This tool only writes to the remediation
deliverable directory (default: research/mission-4-remediation/findings-register.json).

Usage:
    python3 research/scripts/generate_findings_register.py [--output PATH]

Exit codes: 0 ok / 2 input unreadable or malformed / 3 register build failure.
"""

import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
BUNDLE = REPO_ROOT / 'research' / 'arena-integration' / 'public-apis-runtime-bundle.json'
HISTORICAL_REGISTER = REPO_ROOT / 'research' / 'mission-4' / 'findings-register.json'
DEFAULT_OUTPUT = REPO_ROOT / 'research' / 'mission-4-remediation' / 'findings-register.json'

MISSION_ID = 'BQP-PUBLIC-API-MISSION-4-PRODUCTION-READINESS-001'
REMEDIATION_ID = 'BQP-PUBLIC-API-MISSION-4-REMEDIATION-001'
SCHEMA_VERSION = '2.0.0'

# Titles/root_cause/impact/action templates — identical to the historical register.
TEMPLATE = {
    'duplicate_docs_url': {
        'title': 'Duplicate docs url',
        'severity': 'medium',
        'root_cause': 'Source dataset',
        'impact': 'Users may see the same landing page in multiple categories; informational, not a defect',
        'recommended_action': 'Document as informational duplicate; do NOT delete source records',
        'resolution_status': 'documented-not-fixed (source integrity preserved)',
        'affected_component': 'research/arena-integration/public-apis-runtime-bundle.json',
    },
    'duplicate_name': {
        'title': 'Duplicate name',
        'severity': 'low',
        'root_cause': 'Source dataset',
        'impact': 'Category duplication; informational, not a defect',
        'recommended_action': 'Document as informational duplicate; do NOT delete source records',
        'resolution_status': 'documented-not-fixed (source integrity preserved)',
        'affected_component': 'research/arena-integration/public-apis-runtime-bundle.json',
    },
    'install_metadata_gap': {
        'title': 'Install metadata gap',
        'severity': 'medium',
        'root_cause': 'Source dataset missing metadata',
        'impact': '14 MCP records lack install URLs — documented source gap',
        'recommended_action': 'Documented source gap; do not infer install capability',
        'resolution_status': 'documented-not-fixed (source integrity preserved)',
        'affected_component': 'research/arena-integration/public-apis-runtime-bundle.json',
    },
}

EVIDENCE_TEMPLATE_FIELDS = ('id', 'title', 'severity', 'confidence', 'kind', 'evidence',
                            'affected_component', 'root_cause', 'impact',
                            'recommended_action', 'resolution_status', 'evidence_ref')


def _load_analyzer():
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from mission4_intelligence_analyzer import analyze_bundle, load_bundle
    return analyze_bundle, load_bundle


def _enrich_finding(f):
    kind = f.get('kind')
    tmpl = TEMPLATE.get(kind)
    if tmpl is None:
        raise RuntimeError(f'unsupported finding kind: {kind!r}')
    out = {
        'id': f['id'],
        'title': tmpl['title'],
        'severity': f.get('severity') or tmpl['severity'],
        'confidence': 'VERIFIED',
        'kind': kind,
        'evidence': f['evidence'],
        'affected_component': tmpl['affected_component'],
        'root_cause': tmpl['root_cause'],
        'impact': tmpl['impact'],
        'recommended_action': tmpl['recommended_action'],
        'resolution_status': tmpl['resolution_status'],
        'evidence_ref': 'intelligence-analysis.json',
    }
    # preserve catalog_ids/names where the analyzer emitted them
    if f.get('catalog_ids'):
        out['catalog_ids'] = list(f['catalog_ids'])
    if f.get('names'):
        out['names'] = list(f['names'])
    return out


def _load_mission_level_findings():
    """Preserve the seven mission-level evidence findings VERBATIM."""
    if not HISTORICAL_REGISTER.is_file():
        raise RuntimeError(f'historical findings register not found: {HISTORICAL_REGISTER}')
    with open(HISTORICAL_REGISTER, encoding='utf-8') as f:
        historical = json.load(f)
    level = [f for f in historical.get('findings', []) if f.get('id', '').startswith('M4-EVIDENCE-')]
    if len(level) != 7:
        raise RuntimeError(f'expected 7 mission-level findings in historical register, found {len(level)}')
    level.sort(key=lambda f: f['id'])
    for f in level:
        for fld in EVIDENCE_TEMPLATE_FIELDS:
            if fld not in f:
                raise RuntimeError(f'mission-level finding {f.get("id")!r} missing field {fld!r}')
    return [{k: f[k] for k in EVIDENCE_TEMPLATE_FIELDS} for f in level]


def build_register(bundle_path):
    analyze_bundle, load_bundle = _load_analyzer()
    bundle = load_bundle(bundle_path)
    result = analyze_bundle(bundle)

    enriched = [_enrich_finding(f) for f in result['findings']]
    mission_level = _load_mission_level_findings()

    findings = enriched + mission_level

    # deterministic ordering: by kind (analyzer) then mission-level, all
    # already in sorted order by id/finder.
    by_severity = {}
    by_resolution = {}
    for f in findings:
        by_severity[f['severity']] = by_severity.get(f['severity'], 0) + 1
        by_resolution[f['resolution_status']] = by_resolution.get(f['resolution_status'], 0) + 1

    register = {
        'schema_version': SCHEMA_VERSION,
        'mission': MISSION_ID,
        'remediation_id': REMEDIATION_ID,
        'generated_from': 'research/arena-integration/public-apis-runtime-bundle.json (remediated analyzer) + research/mission-4/findings-register.json (mission-level findings, preserved)',
        'methodology': result['api']['quality_score_summary']['methodology_version'],
        'summary': {
            'total_findings': len(findings),
            'by_severity': by_severity,
            'by_resolution_status': by_resolution,
        },
        'findings': findings,
    }
    return register


def main():
    parser = argparse.ArgumentParser(description='Deterministic findings-register generator (Mission 4 remediation)')
    parser.add_argument('--bundle', default=str(BUNDLE), help='path to runtime bundle JSON')
    parser.add_argument('--output', default=str(DEFAULT_OUTPUT), help='output JSON path')
    args = parser.parse_args()
    try:
        register = build_register(args.bundle)
    except ValueError as e:
        print(f'ERROR: {e}', file=sys.stderr)
        return 2
    except RuntimeError as e:
        print(f'ERROR: {e}', file=sys.stderr)
        return 3

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(register, indent=2, ensure_ascii=False, sort_keys=False) + '\n', encoding='utf-8')
    print(f'register written: {out}')
    print(f'  findings: {register["summary"]["total_findings"]} '
          f'({register["summary"]["total_findings"] - 7} analyzer-derived + 7 mission-level)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
