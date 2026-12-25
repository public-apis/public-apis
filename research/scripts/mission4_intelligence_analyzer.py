#!/usr/bin/env python3
"""
mission4_intelligence_analyzer.py — offline, deterministic intelligence & quality analyzer.

Mission: BQP-PUBLIC-API-MISSION-4-PRODUCTION-READINESS-001 (historical baseline)
        BQP-PUBLIC-API-MISSION-4-REMEDIATION-001 (this revision).

This tool is READ-ONLY with respect to the repository and the committed runtime
bundle. It performs no network calls, no source mutation, and no MCP server
launch. All classifications derive exclusively from the committed, deterministic
runtime bundle (research/arena-integration/public-apis-runtime-bundle.json).

It produces:
  1. Evidence-state distribution (never collapsed into a single "verified" flag)
  2. API readiness classification (evidence-bound; "candidate" != verified)
  3. MCP transport + risk classification (claim vs verified; never upgraded)
  4. Catalog quality score (versioned methodology; explicit weights;
     missing-data behavior; never represented as security/trust)
  5. Findings (duplicate documentation URLs/names, install metadata gaps)

Usage:
    python3 research/scripts/mission4_intelligence_analyzer.py [--bundle PATH]
                                                  [--output PATH]
                                                  [--format json|human]
                                                  [--summary]

Exit codes (explicit contract):
    0 — tool ran; findings are reported (exit code is not a pass/fail gate on data)
    2 — bundle unreadable or malformed (missing file, invalid JSON, non-object root,
        required keys absent, apis/mcp_servers not arrays)
    3 — bundle fails schema-shape validation (records violate the contract:
        wrong types, invalid enums, bad ids, entry_count mismatch, duplicates,
        unknown categories, invalid transport tokens, incoherent provenance)

Design notes:
  - Deterministic: JSON output contains no timestamps, no host-specific paths,
    no wall-clock data. Output is byte-identical across identical inputs.
  - URL canonicalization policy (this tool): query-preserving canonical form
    documented below; it mirrors scripts/validate/links.py::normalize_url
    (same rules — scheme/host lowercase, www-strip, default-port strip,
    trailing-slash strip, fragment strip, query preserved) with one explicit,
    documented difference: a MISSING scheme/netloc is rejected as malformed
    rather than auto-prefixed, and empty/whitespace input is rejected.
  - URL canonicalization NEVER drops query parameters — query parameters are
    meaningful distinctions (e.g. sponsored campaign URLs), matching the
    documented links.py policy.
  - The readiness classification NEVER emits "execution_verified" silently —
    level 7 is reachable only through genuine independently supported execution
    evidence, and no record in this dataset carries it.
  - "Candidate" levels mean "eligible for future safe read-only verification",
    not "verified".
  - Quality score measures metadata/evidence completeness — it is NOT a
    security, trust, or safety rating.
  - MCP risk classification distinguish source claims from independently
    verified evidence; absence of evidence is never evidence of safety.
"""

import argparse
import json
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
DEFAULT_BUNDLE = REPO_ROOT / 'research' / 'arena-integration' / 'public-apis-runtime-bundle.json'

MISSION_ID = 'BQP-PUBLIC-API-MISSION-4-PRODUCTION-READINESS-001'
REMEDIATION_ID = 'BQP-PUBLIC-API-MISSION-4-REMEDIATION-001'
SCHEMA_VERSION = '2.0.0'
ANALYSIS_VERSION = '2.0.0'
METHODOLOGY_VERSION = 'catalog-quality-methodology-v1.1.0'

# ---------------------------------------------------------------------------
# Methodology — catalog quality score (versioned, v1.1.0)
# ---------------------------------------------------------------------------
# v1.0.0 → v1.1.0 changes (2026-12-25 remediation):
#   * duplicate_docs_url + duplicate_name dimensions now score 0 when the
#     underlying value is missing/malformed (v1.0.0 silently credited full
#     points for a missing docs_url or name).
#   * quality score is explicitly never represented as security/trust.
#   * canonical_url now preserves query parameters (query-preserving policy).
QUALITY_DIMENSIONS = [
    ('provenance_completeness', 25, 'provenance object completeness', 'Provenance object completeness', 'missing → 0'),
    ('documentation_availability', 20, 'docs_url present and well-formed', 'docs_url', 'missing → 0'),
    ('auth_normalization', 15, 'auth_mechanism in documented set', 'auth_mechanism', 'unknown/null → 0'),
    ('https_evidence', 10, 'supports_https true → 10; false → 3; null → 0', 'supports_https', 'null → 0'),
    ('cors_evidence', 10, 'cors Yes/No → 10; Unknown → 5; null → 0', 'cors_note', 'null → 0'),
    ('duplicate_docs_url', 10, '0 when docs_url missing/malformed; 10 at most; 10 − 2 per extra record sharing the canonical URL; floor 0', 'docs_url', 'missing → 0'),
    ('duplicate_name', 5, '0 when name missing; 5 at most; 5 − 1 per extra record with same name; floor 0', 'name', 'missing → 0'),
    ('description_quality', 5, '5 if description >= 20 chars; 2 if present but short; 0 if missing', 'description', 'missing → 0'),
]
QUALITY_WEIGHTS_SUM = sum(w for _, w, *_ in QUALITY_DIMENSIONS)

# ---------------------------------------------------------------------------
# URL canonicalization policy — documented, strict, query-preserving
# ---------------------------------------------------------------------------
CANONICALIZATION_POLICY = {
    'name': 'query-preserved canonicalization (analyzer policy, v1.1.0)',
    'mirrors': 'scripts/validate/links.py::normalize_url',
    'rules': [
        'lowercase scheme and host (hostname form, case-insensitive)',
        'strip leading www. (documented analyzer-only difference from normalize_url)',
        'strip default ports (http:80, https:443)',
        'strip trailing slashes from path (path case preserved)',
        'PRESERVE query parameters (meaningful distinctions; utm_* NOT stripped)',
        'strip fragments',
        'strict: missing/empty scheme or netloc → None (never auto-prefixed, never fabricated)',
    ],
}

DEFAULT_PORTS = {'http': 80, 'https': 443}

# ---------------------------------------------------------------------------
# Evidence states (explicit, never collapsed; all keys present at zero)
# ---------------------------------------------------------------------------
EVIDENCE_STATES = [
    'source_listed', 'documented', 'structurally_validated',
    'externally_verified', 'execution_verified', 'unknown',
    'deprecated', 'unavailable',
]

# Execution evidence — the only path to level 7. No record in the committed
# dataset satisfies it (verification_status is schema-constrained to
# "source-listed-unverified" and verified_at is null everywhere).
EXECUTABLE_READINESS = ('anonymous_executable', 'api_key_executable', 'oauth_executable')
EXEC_EVIDENCE_REQUIRED = ('verified_at', 'execution_readiness')

# MCP transport allowlist (mirrors the runtime bundle schema enum)
TRANSPORT_ALLOWLIST = ('streamable_http', 'sse_legacy', 'stdio', 'http_rest', 'unknown')

# ---------------------------------------------------------------------------
# URL canonicalization
# ---------------------------------------------------------------------------

def canonical_url(url):
    """Canonicalize a URL for duplicate detection (case, www, default ports,
    trailing slashes, query preservation, fragment strip).

    Returns None for unparseable/empty input — never fabricates.
    """
    if not isinstance(url, str) or not url.strip():
        return None
    try:
        parts = urlsplit(url.strip())
    except Exception:
        return None
    if not parts.scheme or not parts.netloc:
        return None
    scheme = parts.scheme.lower()
    try:
        host = parts.hostname.lower()
    except Exception:
        return None
    if not host:
        return None
    if host.startswith('www.'):
        host = host[4:]
    try:
        port = parts.port
    except ValueError:
        return None
    if port is not None and port == DEFAULT_PORTS.get(scheme):
        port = None
    netloc = host if port is None else f'{host}:{port}'
    path = parts.path.rstrip('/')
    query = parts.query  # preserved: meaningful distinctions
    return urlunsplit((scheme, netloc, path, query, ''))


def is_well_formed_url(url):
    """A well-formed URL has scheme+netloc and a canonical form."""
    return canonical_url(url) is not None


# ---------------------------------------------------------------------------
# Provenance
# ---------------------------------------------------------------------------

def _valid_provenance(prov):
    """Provenance element: all required fields present and sane."""
    if not isinstance(prov, dict):
        return False, 'provenance missing or not an object'
    for field in ('source_id', 'source_line', 'source_url', 'source_section', 'section_kind'):
        if field not in prov:
            return False, f'provenance.{field} missing'
    if not isinstance(prov.get('source_line'), int) or isinstance(prov.get('source_line'), bool) or prov['source_line'] < 1:
        return False, 'provenance.source_line invalid'
    if not isinstance(prov.get('source_url'), str) or not prov['source_url'].strip():
        return False, 'provenance.source_url missing'
    if not isinstance(prov.get('section_kind'), str) or prov['section_kind'] not in ('standard', 'apilayer'):
        return False, 'provenance.section_kind invalid'
    if not isinstance(prov.get('source_id'), str) or not prov['source_id'].strip():
        return False, 'provenance.source_id missing'
    return True, 'ok'


# ---------------------------------------------------------------------------
# Endpoint definition validation (strict; reject arbitrary strings/dicts)
# ---------------------------------------------------------------------------

def validate_endpoint_definition(value):
    """Validate an endpoint_definition value. Returns (status, detail).

    status: 'absent' | 'valid' | 'malformed'
    valid requires: dict, non-empty string `method`, non-empty path
    string beginning with '/'. Extra keys are allowed (extensible).
    """
    if value is None:
        return 'absent', None
    if not isinstance(value, dict):
        return 'malformed', 'endpoint_definition must be an object'
    method = value.get('method')
    path = value.get('path')
    if not isinstance(method, str) or not method.strip():
        return 'malformed', 'endpoint_definition.method missing or blank'
    if not isinstance(path, str) or not path.strip():
        return 'malformed', 'endpoint_definition.path missing or blank'
    if not path.strip().startswith('/'):
        return 'malformed', 'endpoint_definition.path must start with "/"'
    return 'valid', None


# ---------------------------------------------------------------------------
# Quality scoring (metadata/evidence completeness — NOT security/trust)
# ---------------------------------------------------------------------------

def quality_score_api(record, dup_docs_url_counts, dup_names_counts):
    """Return (score 0-100, dimension breakdown, missing notes).

    Versioned methodology (v1.1.0). Missing-data behavior is explicit:
    a dimension whose underlying value is missing/malformed earns 0 —
    never a full credit — and the reason is recorded in missing_notes.
    This score measures metadata/evidence completeness. It is NEVER a
    security, trust, or safety rating.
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

    # 6. duplicate docs_url (10) — 0 when the value is missing/malformed
    canon = canonical_url(docs)
    if canon is None:
        details['duplicate_docs_url'] = 0
        missing_notes.append('duplicate_docs_url dimension: docs_url missing/malformed')
    elif canon in dup_docs_url_counts:
        extra = dup_docs_url_counts[canon] - 1
        details['duplicate_docs_url'] = max(0, 10 - 2 * extra)
    else:
        details['duplicate_docs_url'] = 10

    # 7. duplicate name (5) — 0 when the name is missing
    name = record.get('name')
    if not (isinstance(name, str) and name.strip()):
        details['duplicate_name'] = 0
        missing_notes.append('duplicate_name dimension: name missing')
    elif name in dup_names_counts:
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


# ---------------------------------------------------------------------------
# Readiness classification (evidence-bound; never inferred beyond evidence)
# ---------------------------------------------------------------------------

def _parse_iso_datetime(value):
    """Best-effort ISO 8601 date-time parse check — returns True if valid."""
    if not isinstance(value, str) or not value.strip():
        return False
    s = value.strip()
    # normalize trailing Z
    if s.endswith(('Z', 'z')):
        s = s[:-1] + '+00:00'
    try:
        datetime.fromisoformat(s)
        return True
    except ValueError:
        return False


def readiness_level_api(record):
    """Evidence-bound readiness classification.

    Levels (never inferred beyond evidence):
      7 execution_verified — REQUIRES genuine execution evidence:
         verified_at non-null + parseable, execution_readiness in the
         executable set, and verification_status NOT 'source-listed-unverified'
         (an unverified label contradicting a verification timestamp is rejected).
         No record in this dataset satisfies this.
      6 oauth_execution_candidate — OAuth documented + docs present; NOT verified
      5 api_key_execution_candidate — documented API-key-family + docs; NOT verified
      4 anonymous_execution_candidate — explicitly anonymous (No) + docs; NOT verified
      3 endpoint_definition_backed — a valid endpoint_definition present; NOT verified
      2 documentation_backed — docs_url present, no candidate-evidence above
      1 catalog_only — minimal evidence only
      8 unknown_or_blocked — unknown_hold, deprecated, or structurally unusable
    """
    # --- 8. blocked/unknown — explicit --------------------------------------
    if record.get('deprecated') is True:
        return 8, 'deprecated record'
    if not record.get('name') or not isinstance(record.get('name'), str) or not record['name'].strip():
        return 8, 'name missing'
    if record.get('execution_readiness') == 'unknown_hold':
        return 8, 'unknown_hold (no source evidence)'
    if not is_well_formed_url(record.get('docs_url')):
        return 8, 'missing/malformed docs_url'

    # --- 7. execution evidence — explicit, never fabricated ------------------
    verified_at = record.get('verified_at')
    execution_readiness = record.get('execution_readiness')
    verification_status = record.get('verification_status')
    if verified_at is not None and execution_readiness in EXECUTABLE_READINESS:
        if not _parse_iso_datetime(verified_at):
            # timestamp present but unparseable — not genuine evidence
            pass
        elif verification_status == 'source-listed-unverified':
            # contradictory: a verification timestamp under an explicit
            # "unverified" label is not independently supported evidence
            pass
        else:
            return 7, 'genuine execution evidence present (never assigned in this dataset)'

    # --- 6/5/4. candidates — explicitly labeled NOT verified ------------------
    mechanism = record.get('auth_mechanism')
    if mechanism == 'OAuth':
        return 6, 'OAuth documented; future safe verification candidate; NOT verified'
    if mechanism in ('apiKey', 'X-Mashape-Key', 'User-Agent'):
        return 5, 'documented credentialled mechanism; future safe verification candidate; NOT verified'
    if mechanism == 'No':
        return 4, 'explicitly anonymous; future safe verification candidate; NOT verified'

    # --- 3. endpoint-definition-backed — explicit, structure-validated --------
    definition_status, definition_detail = validate_endpoint_definition(record.get('endpoint_definition'))
    if definition_status == 'valid':
        # A valid definition contradicts "none"/"link_only" spec availability.
        spec = record.get('endpoint_spec_availability')
        if spec in ('none', 'link_only'):
            return 2, ('endpoint_definition valid but endpoint_spec_availability='
                      f'{spec!r} contradicts it; NOT claiming endpoint_definition_backed')
        return 3, 'endpoint_definition present (valid structure); NOT verified'
    if definition_status == 'malformed':
        # rejected as evidence; NOT collapsed into a candidate level.
        pass

    # --- 2/1. documentation-backed / catalog-only ------------------------------
    if is_well_formed_url(record.get('docs_url')):
        return 2, 'documentation present; no candidate-evidence (auth null); NOT verified'
    return 1, 'catalog_only'


READINESS_CLASS = {
    1: 'catalog_only',
    2: 'documentation_backed',
    3: 'endpoint_definition_backed',
    4: 'anonymous_execution_candidate',
    5: 'api_key_execution_candidate',
    6: 'oauth_execution_candidate',
    7: 'execution_verified',
    8: 'unknown_or_blocked',
}


# ---------------------------------------------------------------------------
# MCP risk classification (claim vs verified; never upgraded)
# ---------------------------------------------------------------------------

def _valid_transports(tokens, source_name):
    """Validate transport tokens against the explicit allowlist."""
    if not isinstance(tokens, list):
        return [], [f'{source_name} must be a list']
    invalid = sorted({t for t in tokens if not isinstance(t, str) or t not in TRANSPORT_ALLOWLIST})
    return [t for t in tokens if t in TRANSPORT_ALLOWLIST], invalid


def mcp_risk_dimensions(record):
    """Risk classification for an MCP record. Claims are never upgraded to verified."""
    claimed_raw = record.get('claimed_transports') or []
    verified_raw = record.get('verified_transports') or []
    claimed, claimed_invalid = _valid_transports(claimed_raw, 'claimed_transports')
    verified, verified_invalid = _valid_transports(verified_raw, 'verified_transports')
    trust = (record.get('install_metadata') or {}).get('trust_level')

    # verified tokens that were never claimed are contradictory evidence
    verified_unclaimed = sorted(set(verified) - set(claimed))

    stdio_claimed = 'stdio' in claimed
    http_claimed = any(t in claimed for t in ('streamable_http', 'sse_legacy', 'http_rest'))
    unspecified_claimed = 'unknown' in claimed
    mixed_stdio_network = stdio_claimed and (http_claimed or unspecified_claimed)

    # network exposure — distinguish no network / claimed-unspecified / explicit /
    # independently verified / unknown; never convert generic HTTP into verified
    # Streamable HTTP.
    if 'streamable_http' in claimed:
        net_state = 'streamable_http_claimed'
    elif 'sse_legacy' in claimed:
        net_state = 'sse_legacy_claimed'
    elif 'http_rest' in claimed:
        net_state = 'http_rest_claimed'
    elif 'unknown' in claimed:
        net_state = 'claimed_unspecified'
    elif claimed == ['stdio']:
        net_state = 'none_claimed'
    elif not claimed:
        net_state = 'unknown'
    else:
        net_state = 'unknown'

    verified_valid = bool(verified)

    # transport trust — verified only for genuinely verified, valid, claimed tokens
    trust_ok = verified_valid and not claimed_invalid and not verified_invalid and not verified_unclaimed
    transport_trust = 'verified' if trust_ok else 'untrusted-claimed'

    # credential exposure — missing/unknown auth must never become
    # "no_credentials_required"; the source claim is unverified.
    auth_mechanism = record.get('auth_mechanism')
    if auth_mechanism == 'No':
        credential_state = 'no_credentials_required'
    elif auth_mechanism in ('apiKey', 'OAuth', 'X-Mashape-Key', 'User-Agent'):
        credential_state = 'requires_credentials'
    else:
        credential_state = 'unknown'

    # overall risk summary — never described as safe by absence of evidence
    if trust_ok:
        overall_risk = 'verified'
    elif claimed_invalid or verified_invalid or verified_unclaimed:
        overall_risk = 'contradicted_claims'
    else:
        overall_risk = 'unverified_source_claim'

    install_urls = (record.get('install_metadata') or {}).get('install_urls') or []

    return {
        'transport_trust': transport_trust,
        'claimed_transports': claimed,
        'verified_transports': verified,
        'invalid_claimed_transports': claimed_invalid,
        'invalid_verified_transports': verified_invalid,
        'verified_unclaimed_transports': verified_unclaimed,
        'publisher_trust': 'unknown',  # no publisher identity is recorded anywhere
        'code_provenance': 'absent',   # no signed package/repo evidence
        'permission_scope': 'process_execution' if stdio_claimed else 'network_only',
        'network_exposure': {
            'state': net_state,
            'mixed_stdio_network': mixed_stdio_network,
            'claimed_transports': claimed,
            'verified_transports': verified,
            'verified_independently': verified_valid,
        },
        'credential_exposure': {
            'state': credential_state,
            'basis': 'source_claim',
            'verified': False,
        },
        'local_filesystem': 'potentially_claimed' if stdio_claimed else 'not_claimed',
        'process_execution': 'potentially_claimed' if stdio_claimed else 'not_claimed',
        'supply_chain': 'untrusted' if trust == 'untrusted-source-metadata' else 'unknown',
        'risk_summary': {
            'overall': overall_risk,
            'source_claim': 'source_inventory',
            'verified_evidence': verified_valid,
            'notes': (
                'never describe absence of evidence as safety'
                if not verified_valid
                else 'at least one transport independently verified'
            ),
        },
        'mcp_compatible_claimed': record.get('mcp_compatible'),
        'verified_compatibility': trust_ok,
        'install_urls_present': len(install_urls) > 0,
        'install_trust_level': trust,
    }


# ---------------------------------------------------------------------------
# Analysis
# ---------------------------------------------------------------------------

def analyze_bundle(bundle):
    """Produce the full Mission 4 analysis."""
    apis = bundle.get('apis') or []
    mcp = bundle.get('mcp_servers') or []

    # ---- duplicates (canonical) -------------------------------------------
    api_docs_canon = Counter(canonical_url(r.get('docs_url')) for r in apis if canonical_url(r.get('docs_url')))
    api_names = Counter(r.get('name') for r in apis if r.get('name'))

    dup_docs_url_records = {k: v for k, v in api_docs_canon.items() if v > 1}
    dup_name_records = {k: v for k, v in api_names.items() if v > 1}

    # ---- API per-record analysis ------------------------------------------
    api_records = []
    for r in apis:
        score, dims, notes = quality_score_api(r, api_docs_canon, api_names)
        level, reason = readiness_level_api(r)
        prov_ok, prov_reason = _valid_provenance(r.get('provenance'))
        definition_status, definition_detail = validate_endpoint_definition(r.get('endpoint_definition'))
        if definition_status == 'malformed':
            notes = list(notes) + [f'endpoint_definition rejected as malformed: {definition_detail}']
        # readiness output should explicitly carry the two contradictory cases
        verified_at = r.get('verified_at')
        contradictions = []
        if verified_at is not None and r.get('verification_status') == 'source-listed-unverified':
            contradictions.append('execution_timestamp_contradicts_unverified_label')
        if definition_status == 'valid' and r.get('endpoint_spec_availability') in ('none', 'link_only'):
            contradictions.append('definition_contradicts_spec_availability')

        api_records.append({
            'catalog_id': r.get('catalog_id'),
            'name': r.get('name'),
            'category_id': r.get('category_id'),
            'docs_url': r.get('docs_url'),
            'readiness_level': level,
            'readiness_reason': reason,
            'readiness_class': READINESS_CLASS.get(level, 'unknown_or_blocked'),
            'endpoint_definition_status': definition_status,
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
            'verified_at_is_set': verified_at is not None,
            'contradictions': contradictions,
        })

    readiness_dist = Counter(rec['readiness_level'] for rec in api_records)
    quality_scores = [rec['quality_score'] for rec in api_records]

    # ---- MCP per-record analysis ------------------------------------------
    mcp_records = []
    for r in mcp:
        risk = mcp_risk_dimensions(r)
        install_present = len((r.get('install_metadata') or {}).get('install_urls') or []) > 0
        prov = r.get('provenance') or {}
        provenance_ok = all(k in prov for k in ('source_id', 'source_line', 'source_url'))
        required_fields_ok = bool(
            isinstance(r.get('name'), str) and r.get('name').strip()
            and isinstance(r.get('source_url'), str) and r.get('source_url').strip()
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
    # All documented keys are deterministic and present at zero.
    evidence_api = Counter({k: 0 for k in EVIDENCE_STATES})
    for rec in api_records:
        evidence_api['source_listed'] += 1
        if rec['readiness_level'] in (2, 3, 4, 5, 6):
            evidence_api['documented'] += 1
        if rec['provenance_ok']:
            evidence_api['structurally_validated'] += 1
        if rec['readiness_level'] == 7:
            evidence_api['execution_verified'] += 1
        if rec['readiness_level'] == 8:
            evidence_api['unknown'] += 1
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
        if rec.get('deprecated_is_true') is True:
            evidence_mcp['deprecated'] += 1

    # ---- findings -----------------------------------------------------------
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
    quality_summary = {
        'methodology_version': METHODOLOGY_VERSION,
        'score_min': min(quality_scores) if quality_scores else None,
        'score_max': max(quality_scores) if quality_scores else None,
        'score_mean': round(sum(quality_scores) / len(quality_scores), 2) if quality_scores else None,
        'score_distribution': dict(sorted(Counter(s // 10 * 10 for s in quality_scores).items())),
        'below_70': sum(1 for s in quality_scores if s < 70),
        'below_60': sum(1 for s in quality_scores if s < 60),
        'note': 'Metadata/evidence completeness only — never a security, trust, or safety rating.',
    }

    return {
        'mission': MISSION_ID,
        'remediation_id': REMEDIATION_ID,
        'schema_version': SCHEMA_VERSION,
        'analysis_version': ANALYSIS_VERSION,
        'report_type': 'mission-4-intelligence-and-quality-analysis',
        'evidence_policy': {
            'no_network_calls': True,
            'no_source_mutation': True,
            'execution_verified_claimed': False,
            'candidate_labels_are_not_verified': True,
        },
        'canonicalization_policy': CANONICALIZATION_POLICY,
        'evidence_states': {
            'api': dict(evidence_api),
            'mcp': dict(evidence_mcp),
        },
        'api': {
            'total': len(apis),
            'readiness_distribution': {str(k): v for k, v in sorted(readiness_dist.items())},
            'quality_score_summary': quality_summary,
            'duplicate_docs_url_count': len(dup_docs_url_records),
            'duplicate_docs_url_extra_records': sum(v - 1 for v in dup_docs_url_records.values()),
            'duplicate_name_count': len(dup_name_records),
            'records_with_missing_provenance': sum(1 for rec in api_records if not rec['provenance_ok']),
            'records_with_malformed_definition': sum(1 for rec in api_records if rec['endpoint_definition_status'] == 'malformed'),
            'records_with_contradictions': sum(1 for rec in api_records if rec['contradictions']),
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
            'transport_trust_unverified_claimed': sum(1 for r in mcp_records if r['transport_trust'] == 'untrusted-claimed'),
            'mcp_with_invalid_transports': sum(1 for r in mcp_records if r['risk']['invalid_claimed_transports'] or r['risk']['invalid_verified_transports']),
            'network_exposure_distribution': dict(Counter(r['risk']['network_exposure']['state'] for r in mcp_records).most_common()),
            'credential_exposure_distribution': dict(Counter(r['risk']['credential_exposure']['state'] for r in mcp_records).most_common()),
            'per_record': mcp_records,
        },
        'findings': findings,
        'summary': {
            'api_total': len(apis),
            'mcp_total': len(mcp),
            'api_readiness_distribution': {str(k): v for k, v in sorted(readiness_dist.items())},
            'mcp_transport_trust_distribution': dict(trust_dist.most_common()),
            'duplicate_docs_url_groups': len(dup_docs_url_records),
            'duplicate_docs_url_extra_records': sum(v - 1 for v in dup_docs_url_records.values()),
            'duplicate_name_groups': len(dup_name_records),
            'quality_mean': quality_summary['score_mean'],
            'findings_total': len(findings),
        },
    }


# ---------------------------------------------------------------------------
# Input loading + schema-shape validation (controlled, actionable — no tracebacks)
# ---------------------------------------------------------------------------

def load_bundle(path):
    """Load a bundle structurally.

    Raises ValueError with an explicit, actionable message for unreadable/
    malformed input. Never leaks tracebacks to the CLI contract.
    """
    p = Path(path)
    if not p.is_file():
        raise ValueError(f'bundle not found: {p}')
    try:
        with open(p, 'r', encoding='utf-8') as f:
            bundle = json.load(f)
    except json.JSONDecodeError as e:
        raise ValueError(f'bundle is not valid JSON: {e}')
    except OSError as e:
        raise ValueError(f'bundle unreadable: {e}')
    if not isinstance(bundle, dict):
        raise ValueError('bundle root must be an object')
    for key in ('bundle_version', 'categories', 'apis', 'mcp_servers'):
        if key not in bundle:
            raise ValueError(f'bundle missing required key: {key}')
    if not isinstance(bundle['apis'], list) or not isinstance(bundle['mcp_servers'], list):
        raise ValueError('bundle apis/mcp_servers must be arrays')
    if not isinstance(bundle['categories'], list):
        raise ValueError('bundle categories must be an array')
    return bundle


ISSUE_FIELD_TYPE_CHECKS = []  # (check_name, validator, severity) — kept minimal & explicit


def _is_non_null_bool(value):
    return isinstance(value, bool)


def validate_bundle(bundle):
    """Schema-shape validation. Returns a list of controlled, actionable issues.

    No tracebacks; every issue is a plain string with a location and reason.
    """
    issues = []

    # ---- top-level ---------------------------------------------------------
    cats = bundle.get('categories')
    if cats is None:
        issues.append('categories: missing')
        cats = []
    if not isinstance(cats, list):
        issues.append('categories: must be an array')
        cats = []
    cat_ids = set()
    for i, cat in enumerate(cats):
        loc = f'categories[{i}]'
        if not isinstance(cat, dict):
            issues.append(f'{loc}: must be an object')
            continue
        if not isinstance(cat.get('category_id'), str) or not re.match(r'^cat-[a-z0-9-]+$', cat.get('category_id') or ''):
            issues.append(f'{loc}: category_id must be a string matching ^cat-[a-z0-9-]+$')
        elif cat['category_id'] in cat_ids:
            issues.append(f'{loc}: duplicate category_id {cat["category_id"]!r}')
        else:
            cat_ids.add(cat['category_id'])
        if not isinstance(cat.get('slug'), str) or not cat.get('slug'):
            issues.append(f'{loc}: slug must be a non-empty string')
        if not isinstance(cat.get('display_name_en'), str) or not cat['display_name_en'].strip():
            issues.append(f'{loc}: display_name_en must be a non-empty string')

    apis = bundle.get('apis')
    mcp = bundle.get('mcp_servers')
    if not isinstance(apis, list):
        issues.append('apis: must be an array')
        apis = []
    if not isinstance(mcp, list):
        issues.append('mcp_servers: must be an array')
        mcp = []

    # entry_count consistency
    entry_count = bundle.get('entry_count')
    if entry_count is not None:
        if not isinstance(entry_count, int) or isinstance(entry_count, bool):
            issues.append('entry_count: must be an integer')
        elif entry_count != len(apis) + len(mcp):
            issues.append(f'entry_count mismatch: bundle declares {entry_count} but has {len(apis) + len(mcp)} records')

    # ---- API records --------------------------------------------------------
    api_ids = set()
    for i, r in enumerate(apis):
        loc = f'apis[{i}]'
        if not isinstance(r, dict):
            issues.append(f'{loc}: must be an object')
            continue
        cat = r.get('catalog_id')
        if not isinstance(cat, str) or not re.match(r'^api-[a-zA-Z0-9-]+$', cat or ''):
            issues.append(f'{loc}: catalog_id must match ^api-[a-zA-Z0-9-]+$')
        elif cat in api_ids:
            issues.append(f'{loc}: duplicate catalog_id {cat!r}')
        else:
            api_ids.add(cat)
        name = r.get('name')
        if not isinstance(name, str) or not name.strip():
            issues.append(f'{loc}: name must be a non-empty string')
        category_id = r.get('category_id')
        if not isinstance(category_id, str) or not re.match(r'^cat-[a-z0-9-]+$', category_id or ''):
            issues.append(f'{loc}: category_id must match ^cat-[a-z0-9-]+$')
        elif category_id not in cat_ids:
            issues.append(f'{loc}: category_id {category_id!r} not found in categories')
        docs_url = r.get('docs_url')
        if docs_url is not None and not isinstance(docs_url, str):
            issues.append(f'{loc}: docs_url must be a string or null')
        if r.get('verification_status') != 'source-listed-unverified':
            issues.append(f'{loc}: verification_status must be "source-listed-unverified" (schema const)')
        if r.get('supports_https') is not None and not isinstance(r.get('supports_https'), bool):
            issues.append(f'{loc}: supports_https must be a boolean or null')
        cors = r.get('cors_note')
        if cors is not None and cors not in ('Yes', 'No', 'Unknown'):
            issues.append(f'{loc}: cors_note must be Yes/No/Unknown or null')
        confidence = r.get('confidence')
        if confidence is not None and confidence not in ('high', 'medium', 'low'):
            issues.append(f'{loc}: confidence must be high/medium/low')
        deprecated = r.get('deprecated')
        if deprecated is not None and not isinstance(deprecated, bool):
            issues.append(f'{loc}: deprecated must be a boolean or null')
        auth_class = r.get('auth_class')
        if auth_class is not None and auth_class not in ('required', 'explicitly_anonymous', 'unknown'):
            issues.append(f'{loc}: auth_class must be required/explicitly_anonymous/unknown')
        auth_mechanism = r.get('auth_mechanism')
        if auth_mechanism is not None and auth_mechanism not in ('No', 'apiKey', 'OAuth', 'X-Mashape-Key', 'User-Agent'):
            issues.append(f'{loc}: auth_mechanism not in the documented set')
        execution_readiness = r.get('execution_readiness')
        if execution_readiness is not None and execution_readiness not in ('catalog_only', 'anonymous_executable', 'api_key_executable', 'oauth_executable', 'unknown_hold'):
            issues.append(f'{loc}: execution_readiness not in the documented set')
        endpoint_spec = r.get('endpoint_spec_availability')
        if endpoint_spec is not None and endpoint_spec not in ('none', 'link_only', 'verified_definition'):
            issues.append(f'{loc}: endpoint_spec_availability must be none/link_only/verified_definition')
        endpoint_definition = r.get('endpoint_definition')
        if endpoint_definition is not None and not isinstance(endpoint_definition, dict):
            issues.append(f'{loc}: endpoint_definition must be an object or null')
        tags = r.get('tags')
        if tags is not None:
            if not isinstance(tags, list):
                issues.append(f'{loc}: tags must be an array')
            elif any(not isinstance(t, str) or not t for t in tags):
                issues.append(f'{loc}: tags must be non-empty strings')
        verified_at = r.get('verified_at')
        if verified_at is not None and not isinstance(verified_at, str):
            issues.append(f'{loc}: verified_at must be a string or null')
        # provenance — required object with typed fields
        prov = r.get('provenance')
        if not isinstance(prov, dict):
            issues.append(f'{loc}: provenance must be an object')
        else:
            for fld in ('source_id', 'source_line', 'source_url', 'source_section', 'section_kind'):
                if fld not in prov:
                    issues.append(f'{loc}: provenance.{fld} missing')
            src = prov.get('source_id')
            if not isinstance(src, str) or not re.match(r'^api-[a-zA-Z0-9-]+$', src or ''):
                issues.append(f'{loc}: provenance.source_id must match ^api-[a-zA-Z0-9-]+$')
            src_line = prov.get('source_line')
            if not isinstance(src_line, int) or isinstance(src_line, bool) or src_line < 1:
                issues.append(f'{loc}: provenance.source_line must be an integer >= 1')
            src_url = prov.get('source_url')
            if not isinstance(src_url, str) or not src_url.strip():
                issues.append(f'{loc}: provenance.source_url must be a non-empty string')
            section_kind = prov.get('section_kind')
            if section_kind not in ('standard', 'apilayer'):
                issues.append(f'{loc}: provenance.section_kind must be standard/apilayer')

    # ---- MCP records --------------------------------------------------------
    mcp_ids = set()
    for i, r in enumerate(mcp):
        loc = f'mcp_servers[{i}]'
        if not isinstance(r, dict):
            issues.append(f'{loc}: must be an object')
            continue
        cat = r.get('catalog_id')
        if not isinstance(cat, str) or not re.match(r'^mcp-[a-zA-Z0-9-]+$', cat or ''):
            issues.append(f'{loc}: catalog_id must match ^mcp-[a-zA-Z0-9-]+$')
        elif cat in mcp_ids:
            issues.append(f'{loc}: duplicate catalog_id {cat!r}')
        else:
            mcp_ids.add(cat)
        name = r.get('name')
        if not isinstance(name, str) or not name.strip():
            issues.append(f'{loc}: name must be a non-empty string')
        if not isinstance(r.get('source_url'), str) or not r['source_url'].strip():
            issues.append(f'{loc}: source_url must be a non-empty string')
        mcp_compat = r.get('mcp_compatible')
        if mcp_compat is not None and not isinstance(mcp_compat, bool):
            issues.append(f'{loc}: mcp_compatible must be a boolean')
        claimed_raw = r.get('claimed_transports')
        verified_raw = r.get('verified_transports')
        claimed_valid, claimed_invalid = _valid_transports(claimed_raw, 'claimed_transports')
        verified_valid, verified_invalid = _valid_transports(verified_raw, 'verified_transports')
        if claimed_invalid:
            issues.append(f'{loc}: claimed_transports contains invalid tokens: {claimed_invalid}')
        if verified_invalid:
            issues.append(f'{loc}: verified_transports contains invalid tokens: {verified_invalid}')
        if claimed_raw is not None and not isinstance(claimed_raw, list):
            issues.append(f'{loc}: claimed_transports must be an array')
        if verified_raw is not None and not isinstance(verified_raw, list):
            issues.append(f'{loc}: verified_transports must be an array')
        install = r.get('install_metadata')
        if not isinstance(install, dict):
            issues.append(f'{loc}: install_metadata must be an object')
        else:
            urls = install.get('install_urls')
            if not isinstance(urls, list):
                issues.append(f'{loc}: install_metadata.install_urls must be an array')
            elif any(not isinstance(u, str) for u in urls):
                issues.append(f'{loc}: install_metadata.install_urls must contain strings')
            if install.get('trust_level') != 'untrusted-source-metadata':
                issues.append(f'{loc}: install_metadata.trust_level must be "untrusted-source-metadata" (schema const)')
        auth_class = r.get('auth_class')
        if auth_class is not None and auth_class not in ('required', 'explicitly_anonymous', 'unknown'):
            issues.append(f'{loc}: auth_class must be required/explicitly_anonymous/unknown')
        auth_mechanism = r.get('auth_mechanism')
        if auth_mechanism is not None and auth_mechanism not in ('No', 'apiKey', 'OAuth', 'X-Mashape-Key', 'User-Agent'):
            issues.append(f'{loc}: auth_mechanism not in the documented set')
        tools = r.get('tools_known')
        if tools is not None:
            if not isinstance(tools, list):
                issues.append(f'{loc}: tools_known must be an array')
            elif any(not isinstance(t, str) or not t for t in tools):
                issues.append(f'{loc}: tools_known must be non-empty strings')
        tags = r.get('tags')
        if tags is not None:
            if not isinstance(tags, list):
                issues.append(f'{loc}: tags must be an array')
            elif any(not isinstance(t, str) or not t for t in tags):
                issues.append(f'{loc}: tags must be non-empty strings')
        confidence = r.get('confidence')
        if confidence is not None and confidence not in ('high', 'medium', 'low'):
            issues.append(f'{loc}: confidence must be high/medium/low')
        deprecated = r.get('deprecated')
        if deprecated is not None and not isinstance(deprecated, bool):
            issues.append(f'{loc}: deprecated must be a boolean or null')
        if r.get('verification_status') != 'source-listed-unverified':
            issues.append(f'{loc}: verification_status must be "source-listed-unverified" (schema const)')
        verified_at = r.get('verified_at')
        if verified_at is not None and not isinstance(verified_at, str):
            issues.append(f'{loc}: verified_at must be a string or null')
        # provenance
        prov = r.get('provenance')
        if not isinstance(prov, dict):
            issues.append(f'{loc}: provenance must be an object')
        else:
            for fld in ('source_id', 'source_line', 'source_url', 'transport_raw', 'transport_class_map'):
                if fld not in prov:
                    issues.append(f'{loc}: provenance.{fld} missing')
            src = prov.get('source_id')
            if not isinstance(src, str) or not re.match(r'^mcp-[a-zA-Z0-9-]+$', src or ''):
                issues.append(f'{loc}: provenance.source_id must match ^mcp-[a-zA-Z0-9-]+$')
            src_line = prov.get('source_line')
            if not isinstance(src_line, int) or isinstance(src_line, bool) or src_line < 1:
                issues.append(f'{loc}: provenance.source_line must be an integer >= 1')
            src_url = prov.get('source_url')
            if not isinstance(src_url, str) or not src_url.strip():
                issues.append(f'{loc}: provenance.source_url must be a non-empty string')
            transport_raw = prov.get('transport_raw')
            if not isinstance(transport_raw, str) or not transport_raw.strip():
                issues.append(f'{loc}: provenance.transport_raw must be a non-empty string')
            transport_class_map = prov.get('transport_class_map')
            if not isinstance(transport_class_map, str) or not transport_class_map.strip():
                issues.append(f'{loc}: provenance.transport_class_map must be a non-empty string')

    return issues


def _human_report(result):
    lines = []
    lines.append('MISSION 4 — INTELLIGENCE AND QUALITY ANALYSIS (REMEDIATED)')
    lines.append(f'Mission: {result["mission"]}  |  methodology: {result["api"]["quality_score_summary"]["methodology_version"]}')
    lines.append('')
    lines.append('CORE TOTALS')
    lines.append(f'  API records: {result["api"]["total"]}')
    lines.append(f'  MCP records: {result["mcp"]["total"]}')
    lines.append('')
    lines.append('API READINESS DISTRIBUTION')
    for lvl, count in result['api']['readiness_distribution'].items():
        lines.append(f'  level {lvl} ({READINESS_CLASS.get(int(lvl), "?")}): {count}')
    lines.append('')
    lines.append('CATALOG QUALITY (score 0-100, mean / min / max)')
    qs = result['api']['quality_score_summary']
    lines.append(f'  mean={qs["score_mean"]}  min={qs["score_min"]}  max={qs["score_max"]}  below70={qs["below_70"]}  below60={qs["below_60"]}')
    lines.append(f'  note: {qs["note"]}')
    lines.append('')
    lines.append('DUPLICATES')
    lines.append(f'  canonical docs_url duplicate groups ({result["api"]["duplicate_docs_url_count"]}): {len([f for f in result["findings"] if f["kind"]=="duplicate_docs_url"])}')
    lines.append(f'  duplicate name groups ({result["api"]["duplicate_name_count"]}): {len([f for f in result["findings"] if f["kind"]=="duplicate_name"])}')
    lines.append(f'  extra records with duplicate docs_url: {result["api"]["duplicate_docs_url_extra_records"]}')
    lines.append('')
    lines.append('MCP')
    lines.append(f'  claimed transports: {result["mcp"]["claimed_transport_distribution"]}')
    lines.append(f'  verified transports: {result["mcp"]["verified_transport_distribution"]}')
    lines.append(f'  install URL present: {result["mcp"]["install_urls_present"]}/{result["mcp"]["total"]}')
    lines.append(f'  transport trust: {result["mcp"]["transport_trust_distribution"]}')
    lines.append(f'  network exposure: {result["mcp"]["network_exposure_distribution"]}')
    lines.append(f'  credential exposure: {result["mcp"]["credential_exposure_distribution"]}')
    lines.append(f'  verified compatibility: {result["mcp"]["verified_compatibility_true"]}/{result["mcp"]["total"]}')
    lines.append('')
    lines.append('FINDINGS (total: %d)' % len(result['findings']))
    for f in result['findings']:
        lines.append(f'  [{f["severity"]:<6}] {f["id"]:<26} {f["kind"]}')
    lines.append('')
    lines.append('NOTE: no execution readiness is claimed. "candidate" levels are NOT verified.')
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description='Mission 4 offline intelligence analyzer (remediated)')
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

    issues = validate_bundle(bundle)
    if issues:
        print('ERROR: bundle failed schema-shape validation (issues: %d)' % len(issues), file=sys.stderr)
        for issue in issues[:40]:
            print(f'  - {issue}', file=sys.stderr)
        if len(issues) > 40:
            print(f'  ... and {len(issues) - 40} more', file=sys.stderr)
        return 3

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
                'remediation_id': result['remediation_id'],
                'schema_version': result['schema_version'],
                'analysis_version': result['analysis_version'],
                'report_type': result['report_type'],
                'evidence_policy': result['evidence_policy'],
                'canonicalization_policy': result['canonicalization_policy'],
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
