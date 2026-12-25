#!/usr/bin/env python3
"""
mission4_intelligence_analyzer.py — offline, deterministic intelligence & quality analyzer.

Mission: BQP-PUBLIC-API-MISSION-4-PRODUCTION-READINESS-001.

This tool is READ-ONLY with respect to the repository and the committed runtime
bundle. It performs no network calls and never mutates source records. All
classifications derive exclusively from the committed, deterministic runtime bundle
(research/arena-integration/public-apis-runtime-bundle.json).

It produces:
  1. Evidence-state distribution (never collapsed into a single "verified" flag)
  2. API readiness classification (evidence-bound; "candidate" != verified)
  3. MCP transport + risk classification (claim vs verified; never inferred)
  4. Catalog quality score (versioned methodology v1.0.0; explicit weights;
     missing-data behavior; never represented as objective truth)
  5. Findings (duplicates, provenance gaps, missing evidence)

Usage:
    python3 research/scripts/mission4_intelligence_analyzer.py [--bundle PATH]
                                                  [--output PATH]
                                                  [--format json|human]
                                                  [--evidence-states]

Exit codes:
    0 — tool ran; findings are reported (exit code is not a pass/fail gate on data)
    2 — bundle unreadable or malformed
    3 — bundle fails schema-shape validation

Design notes:
  - Deterministic: JSON output contains no timestamps or host-specific paths.
  - The readiness classification NEVER emits "execution_verified" — current
    bundle has no execution evidence; the tool preserves that honestly.
  - "Candidate" levels mean "eligible for future safe read-only verification",
    not "verified".
"""

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
DEFAULT_BUNDLE = REPO_ROOT / 'research' / 'arena-integration' / 'public-apis-runtime-bundle.json'

MISSION_ID = 'BQP-PUBLIC-API-MISSION-4-PRODUCTION-READINESS-001'
SCHEMA_VERSION = '1.0.0'
METHODOLOGY_VERSION = '1.0.0'

# ---------------------------------------------------------------------------
# Methodology — catalog quality score (versioned)
#
# Every score has: defined dimensions, explicit weighting, reproducible
# calculation, evidence references, missing-data behavior, versioned methodology.
# The score is an explicit agent observation, never an objective truth.
# ---------------------------------------------------------------------------
QUALITY_DIMENSIONS = [
    # (key, weight, description, evidence, missing_data_behavior)
    ('provenance_completeness', 25,
     'provenance.source_id/source_line/source_url/source_section/section_kind',
     'Provenance object completeness',
     'missing → 0 for dimension'),
    ('documentation_availability', 20,
     'docs_url present and well-formed',
     'docs_url',
     'missing → 0 for dimension'),
    ('auth_normalization', 15,
     'auth_mechanism in documented set (No/apiKey/OAuth/X-Mashape-Key/User-Agent)',
     'auth_mechanism',
     'unknown/null → 0 for dimension'),
    ('https_evidence', 10,
     'supports_https true → 10; false → 3; null → 0',
     'supports_https',
     'null → 0'),
    ('cors_evidence', 10,
     'cors_note Yes/No → 10 (explicit note); Unknown → 5; null → 0',
     'cors_note',
     'null → 0'),
    ('duplicate_docs_url', 10,
     '0 if docs_url unique among records; −2 per extra record sharing a canonical URL; floor 0',
     'docs_url',
     'missing → 0 (never guessed)'),
    ('duplicate_name', 5,
     '0 if record name unique; −1 per extra record with same name; floor 0',
     'name',
     'missing → 0'),
    ('description_quality', 5,
     '5 if description >= 20 chars; 2 if present but short; 0 if missing/blank',
     'description',
     'missing → 0'),
]

DOC_URL_EMPTY_PATTERN = re.compile(r'^\s*$')


def canonical_url(url):
    """Canonicalize a URL for duplicate detection (case, default ports, trailing slash).

    Mirrors the documented rules in scripts/validate/links.py (normalize_url).
    Returns None for unparseable/empty input — never fabricates.
    """
    if not isinstance(url, str) or not url.strip():
        return None
    try:
        p = urlsplit(url.strip())
        if not p.scheme or not p.netloc:
            return None
        scheme = p.scheme.lower()
        host = p.netloc.lower()
        if host.startswith('www.'):
            host = host[4:]
        if host.startswith('['):  # IPv6 literal — keep as-is (no canonical re-formatting)
            return f'{scheme}://{host}{p.path.rstrip("/")}'
        if ':' in host:
            host_part, port_str = host.rsplit(':', 1)
            if port_str.isdigit():
                port = int(port_str)
                if (scheme == 'http' and port == 80) or (scheme == 'https' and port == 443):
                    host = host_part
                else:
                    host = f'{host_part}:{port}'
            else:
                return None
        path = p.path.rstrip('/')
        return f'{scheme}://{host}{path}'
    except Exception:
        return None


def is_well_formed_url(url):
    """A well-formed URL has scheme+netloc and non-empty path/query-or-empty."""
    c = canonical_url(url)
    return c is not None and bool(c)


def _valid_provenance(prov):
    """Provenance element: all required fields present and sane."""
    if not isinstance(prov, dict):
        return False, 'provenance missing or not an object'
    for field in ('source_id', 'source_line', 'source_url', 'source_section', 'section_kind'):
        if field not in prov:
            return False, f'provenance.{field} missing'
    if not isinstance(prov.get('source_line'), int) or prov['source_line'] < 1:
        return False, 'provenance.source_line invalid'
    if not isinstance(prov.get('source_url'), str) or not prov['source_url'].strip():
        return False, 'provenance.source_url missing'
    if not isinstance(prov.get('section_kind'), str) or prov['section_kind'] not in ('standard', 'apilayer'):
        return False, 'provenance.section_kind invalid'
    if not isinstance(prov.get('source_id'), str) or not prov['source_id'].strip():
        return False, 'provenance.source_id missing'
    return True, 'ok'


def quality_score_api(record, dup_docs_url_counts, dup_names_counts):
    """Return (score 0-100, dimension breakdown, missing notes).

    Reproducible calculation; missing-data behavior is explicit.
    """
    details = {}
    missing_notes = []

    # 1. provenance (25)
    prov_ok, _ = _valid_provenance(record.get('provenance'))
    details['provenance_completeness'] = 25 if prov_ok else 0
    if not prov_ok:
        missing_notes.append('provenance incomplete')

    # 2. documentation (20)
    docs = record.get('docs_url')
    if is_well_formed_url(docs):
        details['documentation_availability'] = 20
    else:
        details['documentation_availability'] = 0
        missing_notes.append('docs_url missing/malformed')

    # 3. auth normalization (15)
    mechanism = record.get('auth_mechanism')
    if mechanism in ('No', 'apiKey', 'OAuth', 'X-Mashape-Key', 'User-Agent'):
        details['auth_normalization'] = 15
    else:
        details['auth_normalization'] = 0
        missing_notes.append('auth_mechanism unknown/null')

    # 4. https evidence (10)
    if record.get('supports_https') is True:
        details['https_evidence'] = 10
    elif record.get('supports_https') is False:
        details['https_evidence'] = 3
    else:
        details['https_evidence'] = 0
        missing_notes.append('supports_https null')

    # 5. cors evidence (10)
    cors = record.get('cors_note')
    if cors in ('Yes', 'No'):
        details['cors_evidence'] = 10
    elif cors == 'Unknown':
        details['cors_evidence'] = 5
        missing_notes.append('cors_note Unknown')
    else:
        details['cors_evidence'] = 0
        missing_notes.append('cors_note null')

    # 6. duplicate docs_url (10)
    canon = canonical_url(docs)
    if canon and canon in dup_docs_url_counts:
        extra = dup_docs_url_counts[canon] - 1
        details['duplicate_docs_url'] = max(0, 10 - 2 * extra)
    else:
        details['duplicate_docs_url'] = 10

    # 7. duplicate name (5)
    name = record.get('name')
    if name and name in dup_names_counts:
        extra = dup_names_counts[name] - 1
        details['duplicate_name'] = max(0, 5 - extra)
    else:
        details['duplicate_name'] = 5

    # 8. description quality (5)
    desc = record.get('description')
    if isinstance(desc, str) and len(desc.strip()) >= 20:
        details['description_quality'] = 5
    elif isinstance(desc, str) and len(desc.strip()) > 0:
        details['description_quality'] = 2
        missing_notes.append('description short (<20 chars)')
    else:
        details['description_quality'] = 0
        missing_notes.append('description missing/blank')

    total = sum(details.values())
    return total, details, missing_notes


def readiness_level_api(record):
    """Evidence-bound readiness classification.

    Levels (never inferred beyond evidence):
      7 execution_verified — REQUIRES verified execution evidence (none in this dataset)
      6 oauth_execution_candidate — auth OAuth + docs present; NOT verified
      5 api_key_execution_candidate — documented API-key-family mechanism + docs; NOT verified
      4 anonymous_execution_candidate — explicitly anonymous (No) + docs; NOT verified
      3 endpoint_definition_backed — endpoint_definition present (none in this dataset)
      2 documentation_backed — docs_url present, no candidate-evidence above
      1 catalog_only — minimal evidence only
      8 unknown_or_blocked — unknown_hold, deprecated, or structurally unusable
    """
    # 8. blocked/unknown — explicit
    if record.get('deprecated') is True:
        return 8, 'deprecated record'
    if not record.get('name') or not isinstance(record.get('name'), str):
        return 8, 'name missing'
    if record.get('execution_readiness') == 'unknown_hold':
        return 8, 'unknown_hold (no source evidence)'
    if not is_well_formed_url(record.get('docs_url')):
        return 8, 'missing/malformed docs_url'

    # 3. endpoint-definition-backed — explicit endpoint_definition
    if record.get('endpoint_definition'):
        return 3, 'endpoint_definition present'

    # 6/5/4. candidates — explicitly labeled NOT verified
    mechanism = record.get('auth_mechanism')
    if mechanism == 'OAuth':
        return 6, 'OAuth documented; future safe verification candidate; NOT verified'
    if mechanism in ('apiKey', 'X-Mashape-Key', 'User-Agent'):
        return 5, 'documented credentialled mechanism; future safe verification candidate; NOT verified'
    if mechanism == 'No':
        return 4, 'explicitly anonymous; future safe verification candidate; NOT verified'

    # 2/1. documentation-backed / catalog-only
    if is_well_formed_url(record.get('docs_url')):
        return 2, 'documentation present; no candidate-evidence (auth null); NOT verified'
    return 1, 'catalog_only'


def mcp_risk_dimensions(record):
    """Risk classification for an MCP record. Claims are never upgraded to verified."""
    claimed = record.get('claimed_transports') or []
    verified = record.get('verified_transports') or []
    trust = record.get('install_metadata', {}).get('trust_level')

    transport_trust = 'untrusted-claimed'
    if any(t in verified for t in ('streamable_http', 'sse_legacy', 'stdio')):
        transport_trust = 'verified'

    stdio_claimed = 'stdio' in claimed
    sse_claimed = 'sse_legacy' in claimed
    http_claimed = 'streamable_http' in claimed or 'http_rest' in claimed

    return {
        'transport_trust': transport_trust,
        'claimed_transports': claimed,
        'verified_transports': verified,
        'publisher_trust': 'unknown',  # no publisher identity is recorded anywhere
        'code_provenance': 'absent',   # no signed package/repo evidence
        'permission_scope': 'process_execution' if stdio_claimed else 'network_only',
        'credential_exposure': 'requires_credentials' if record.get('auth_mechanism') not in ('No', None) else 'no_credentials_required',
        'network_access': 'none_claimed' if stdio_claimed and not http_claimed else 'network_claimed',
        'local_filesystem': 'potentially_claimed' if stdio_claimed else 'not_claimed',
        'process_execution': 'potentially_claimed' if stdio_claimed else 'not_claimed',
        'supply_chain': 'untrusted' if trust == 'untrusted-source-metadata' else 'unknown',
        'mcp_compatible_claimed': record.get('mcp_compatible'),
        'verified_compatibility': len(verified) > 0,
        'install_urls_present': len(record.get('install_metadata', {}).get('install_urls') or []) > 0,
        'install_trust_level': trust,
    }


def analyze_bundle(bundle):
    """Produce the full Mission 4 analysis."""
    apis = bundle.get('apis') or []
    mcp = bundle.get('mcp_servers') or []

    # ---- duplicates (canonical) -------------------------------------------
    api_docs_canon = Counter(canonical_url(r.get('docs_url')) for r in apis if canonical_url(r.get('docs_url')))
    api_names = Counter(r.get('name') for r in apis if r.get('name'))
    mcp_homepage_canon = Counter(canonical_url(r.get('homepage_url')) for r in mcp if canonical_url(r.get('homepage_url')))

    dup_docs_url_records = {k: v for k, v in api_docs_canon.items() if v > 1}
    dup_name_records = {k: v for k, v in api_names.items() if v > 1}

    # ---- API per-record analysis ------------------------------------------
    api_records = []
    for r in apis:
        score, dims, notes = quality_score_api(r, api_docs_canon, api_names)
        level, reason = readiness_level_api(r)
        prov_ok, prov_reason = _valid_provenance(r.get('provenance'))
        api_records.append({
            'catalog_id': r.get('catalog_id'),
            'name': r.get('name'),
            'category_id': r.get('category_id'),
            'docs_url': r.get('docs_url'),
            'readiness_level': level,
            'readiness_reason': reason,
            'readiness_class': (
                'catalog_only' if level in (1, 2)
                else 'documentation_backed' if level == 2
                else 'endpoint_definition_backed' if level == 3
                else 'anonymous_execution_candidate' if level == 4
                else 'api_key_execution_candidate' if level == 5
                else 'oauth_execution_candidate' if level == 6
                else 'execution_verified' if level == 7
                else 'unknown_or_blocked'
            ),
            'quality_score': score,
            'quality_dimensions': dims,
            'quality_missing_notes': notes,
            'provenance_ok': prov_ok,
            'provenance_reason': prov_reason,
            'auth_mechanism': r.get('auth_mechanism'),
            'supports_https': r.get('supports_https'),
            'cors_note': r.get('cors_note'),
            'http_duplicate_docs_url': canonical_url(r.get('docs_url')) in dup_docs_url_records,
            'http_duplicate_name': r.get('name') in dup_name_records,
            'deprecated_is_true': r.get('deprecated') is True,
        })

    readiness_dist = Counter(rec['readiness_level'] for rec in api_records)
    quality_scores = [rec['quality_score'] for rec in api_records]
    quality_dist = Counter(min(9, max(0, score // 10)) * 10 for score in quality_scores)  # buckets: 0,10,...,90

    # ---- MCP per-record analysis ------------------------------------------
    mcp_records = []
    for r in mcp:
        risk = mcp_risk_dimensions(r)
        install_present = len(r.get('install_metadata', {}).get('install_urls') or []) > 0
        provenance_ok = all(k in (r.get('provenance') or {}) for k in
                            ('source_id', 'source_line', 'source_url'))
        required_fields_ok = bool(
            r.get('name')
            and isinstance(r.get('name'), str)
            and isinstance(r.get('source_url'), str)
            and r.get('source_url').strip()
            and isinstance(r.get('claimed_transports'), list)
        )
        mcp_records.append({
            'catalog_id': r.get('catalog_id'),
            'name': r.get('name'),
            'claimed_transports': risk['claimed_transports'],
            'verified_transports': risk['verified_transports'],
            'risk': risk,
            'install_urls_present': install_present,
            'transport_trust': risk['transport_trust'],
            'mcp_compatible_claimed': risk['mcp_compatible_claimed'],
            'verified_compatibility': risk['verified_compatibility'],
            'structurally_validated': bool(provenance_ok and required_fields_ok),
        })

    claimed_transport_dist = Counter(t for r in mcp for t in (r.get('claimed_transports') or []))
    verified_transport_dist = Counter(t for r in mcp for t in (r.get('verified_transports') or []))
    trust_dist = Counter(r['transport_trust'] for r in mcp_records)

    # ---- evidence-state distribution --------------------------------------
    EVIDENCE_STATES = [
        'source_listed', 'documented', 'structurally_validated',
        'externally_verified', 'execution_verified', 'unknown',
        'deprecated', 'unavailable',
    ]

    evidence_api = Counter({k: 0 for k in EVIDENCE_STATES})
    for rec in api_records:
        # never collapse into a single verified flag — track dimensions separately
        evidence_api['source_listed'] += 1
        if rec['readiness_level'] >= 4 and rec['readiness_level'] <= 6:
            evidence_api['documented'] += 1
        if rec['provenance_ok']:
            evidence_api['structurally_validated'] += 1
        if rec['readiness_level'] == 7:
            evidence_api['execution_verified'] += 1
        if rec['readiness_level'] == 8:
            evidence_api['unknown'] += 1
        if rec['readiness_level'] == 3:
            evidence_api['endpoint_definition_backed'] += 1
        if rec.get('deprecated_is_true') is True:
            evidence_api['deprecated'] += 1

    evidence_mcp = Counter({k: 0 for k in EVIDENCE_STATES})
    for rec in mcp_records:
        evidence_mcp['source_listed'] += 1
        if rec['install_urls_present']:
            evidence_mcp['documented'] += 1
        if rec['verified_transports']:
            evidence_mcp['externally_verified'] += 1
        if rec['structurally_validated']:
            evidence_mcp['structurally_validated'] += 1
        if rec['transport_trust'] == 'untrusted-claimed':
            evidence_mcp['unknown'] += 1

    # ---- findings ----------------------------------------------------------
    findings = []
    for idx, (canon, count) in enumerate(sorted(dup_docs_url_records.items())):
        names = [r.get('name') for r in apis if canonical_url(r.get('docs_url')) == canon]
        findings.append({
            'id': f'M4-API-DUP-URL-{idx+1:02d}',
            'severity': 'medium',
            'kind': 'duplicate_docs_url',
            'evidence': f'{count} records share canonical docs_url: {canon}',
            'names': names,
        })
    for idx, (name, count) in enumerate(sorted(dup_name_records.items())):
        ids = [r.get('catalog_id') for r in apis if r.get('name') == name]
        findings.append({
            'id': f'M4-API-DUP-NAME-{idx+1:02d}',
            'severity': 'low',
            'kind': 'duplicate_name',
            'evidence': f'{count} records share name: {name}',
            'catalog_ids': ids,
        })

    mcp_no_install = [r.get('catalog_id') for r in mcp_records if not r['install_urls_present']]
    if mcp_no_install:
        findings.append({
            'id': 'M4-MCP-NO-INSTALL',
            'severity': 'medium',
            'kind': 'install_metadata_gap',
            'evidence': f'{len(mcp_no_install)} MCP records have no install URL (expected by the source; not a defect)',
            'catalog_ids': mcp_no_install,
        })

    # ---- quality aggregates ------------------------------------------------
    score_values = [rec['quality_score'] for rec in api_records]
    quality_summary = {
        'methodology_version': METHODOLOGY_VERSION,
        'score_min': min(score_values) if score_values else None,
        'score_max': max(score_values) if score_values else None,
        'score_mean': round(sum(score_values) / len(score_values), 2) if score_values else None,
        'score_distribution': dict(sorted(Counter(s // 10 * 10 for s in score_values).items())),
        'below_70': sum(1 for s in score_values if s < 70),
        'below_60': sum(1 for s in score_values if s < 60),
    }

    return {
        'mission': MISSION_ID,
        'schema_version': SCHEMA_VERSION,
        'report_type': 'mission-4-intelligence-and-quality-analysis',
        'evidence_policy': {
            'no_network_calls': True,
            'no_source_mutation': True,
            'execution_verified_claimed': False,
            'candidate_labels_are_not_verified': True,
        },
        'evidence_states': {
            'api': dict(evidence_api),
            'mcp': dict(evidence_mcp),
        },
        'api': {
            'total': len(apis),
            'readiness_distribution': {str(k): v for k, v in sorted(readiness_dist.items())},
            'quality_score_summary': quality_summary,
            'duplicate_docs_url_count': len(dup_docs_url_records),
            'duplicate_name_count': len(dup_name_records),
            'records_with_missing_provenance': sum(1 for rec in api_records if not rec['provenance_ok']),
            'per_record': api_records,
        },
        'mcp': {
            'total': len(mcp),
            'claimed_transport_distribution': dict(claimed_transport_dist.most_common()),
            'verified_transport_distribution': dict(verified_transport_dist.most_common()),
            'transport_trust_distribution': dict(trust_dist.most_common()),
            'install_urls_present': sum(1 for r in mcp_records if r['install_urls_present']),
            'install_urls_absent': len(mcp_no_install),
            'mcp_compatible_claimed_true': sum(1 for r in mcp_records if r['mcp_compatible_claimed']),
            'verified_compatibility_true': sum(1 for r in mcp_records if r['verified_compatibility']),
            'per_record': mcp_records,
        },
        'findings': findings,
        'summary': {
            'api_total': len(apis),
            'mcp_total': len(mcp),
            'api_readiness_distribution': {str(k): v for k, v in sorted(readiness_dist.items())},
            'mcp_transport_trust_distribution': dict(trust_dist.most_common()),
            'duplicate_docs_url_groups': len(dup_docs_url_records),
            'duplicate_name_groups': len(dup_name_records),
            'quality_mean': quality_summary['score_mean'],
            'findings_total': len(findings),
        },
    }


def load_bundle(path):
    """Load a bundle. Raises with an explicit message for unreadable/malformed input."""
    p = Path(path)
    if not p.is_file():
        raise ValueError(f'bundle not found: {p}')
    try:
        with open(p, 'r', encoding='utf-8') as f:
            bundle = json.load(f)
    except json.JSONDecodeError as e:
        raise ValueError(f'bundle is not valid JSON: {e}')
    if not isinstance(bundle, dict):
        raise ValueError('bundle root must be an object')
    for key in ('bundle_version', 'categories', 'apis', 'mcp_servers'):
        if key not in bundle:
            raise ValueError(f'bundle missing required key: {key}')
    if not isinstance(bundle['apis'], list) or not isinstance(bundle['mcp_servers'], list):
        raise ValueError('bundle apis/mcp_servers must be arrays')
    return bundle


def _human_report(result):
    lines = []
    lines.append('MISSION 4 — INTELLIGENCE AND QUALITY ANALYSIS')
    lines.append(f'Mission: {result["mission"]}  |  methodology: v1.0.0')
    lines.append('')
    lines.append('CORE TOTALS')
    lines.append(f'  API records: {result["api"]["total"]}')
    lines.append(f'  MCP records: {result["mcp"]["total"]}')
    lines.append('')
    lines.append('API READINESS DISTRIBUTION')
    for lvl, count in result['api']['readiness_distribution'].items():
        lines.append(f'  level {lvl}: {count}')
    lines.append('')
    lines.append('CATALOG QUALITY (score 0-100, mean / min / max)')
    qs = result['api']['quality_score_summary']
    lines.append(f'  mean={qs["score_mean"]}  min={qs["score_min"]}  max={qs["score_max"]}  below70={qs["below_70"]}  below60={qs["below_60"]}')
    lines.append('')
    lines.append('DUPLICATES')
    lines.append(f'  canonical docs_url duplicate groups ({result["api"]["duplicate_docs_url_count"]}): {len([f for f in result["findings"] if f["kind"]=="duplicate_docs_url"])}')
    lines.append(f'  duplicate name groups ({result["api"]["duplicate_name_count"]}): {len([f for f in result["findings"] if f["kind"]=="duplicate_name"])}')
    lines.append('')
    lines.append('MCP')
    lines.append(f'  claimed transports: {result["mcp"]["claimed_transport_distribution"]}')
    lines.append(f'  verified transports: {result["mcp"]["verified_transport_distribution"]}')
    lines.append(f'  install URL present: {result["mcp"]["install_urls_present"]}/{result["mcp"]["total"]}')
    lines.append(f'  transport trust: {result["mcp"]["transport_trust_distribution"]}')
    lines.append('')
    lines.append('FINDINGS (total: %d)' % len(result['findings']))
    for f in result['findings']:
        lines.append(f'  [{f["severity"]:<6}] {f["id"]:<26} {f["kind"]}')
    lines.append('')
    lines.append('NOTE: no execution readiness is claimed. "candidate" levels are NOT verified.')
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description='Mission 4 offline intelligence analyzer')
    parser.add_argument('--bundle', default=str(DEFAULT_BUNDLE), help='path to runtime bundle JSON')
    parser.add_argument('--output', default=None, help='write JSON report to this path')
    parser.add_argument('--format', choices=['json', 'human'], default='json', help='output format')
    parser.add_argument('--summary', action='store_true',
                        help='emit a compact summary JSON (no per-record arrays)')
    args = parser.parse_args()

    try:
        bundle = load_bundle(args.bundle)
    except ValueError as e:
        print(f'ERROR: {e}', file=sys.stderr)
        return 2

    result = analyze_bundle(bundle)

    if args.format == 'human':
        text = _human_report(result)
        if args.output:
            Path(args.output).write_text(text, encoding='utf-8')
        else:
            print(text)
    else:
        if args.summary:
            compact = {
                'mission': result['mission'],
                'schema_version': result['schema_version'],
                'report_type': result['report_type'],
                'evidence_policy': result['evidence_policy'],
                'evidence_states': result['evidence_states'],
                'api': {k: v for k, v in result['api'].items() if k != 'per_record'},
                'mcp': {k: v for k, v in result['mcp'].items() if k != 'per_record'},
                'findings': result['findings'],
                'summary': result['summary'],
            }
            text = json.dumps(compact, indent=2, ensure_ascii=False, sort_keys=False)
        else:
            text = json.dumps(result, indent=2, ensure_ascii=False, sort_keys=False)
        if args.output:
            Path(args.output).write_text(text + '\n', encoding='utf-8')
        else:
            print(text)
    return 0


if __name__ == '__main__':
    sys.exit(main())
