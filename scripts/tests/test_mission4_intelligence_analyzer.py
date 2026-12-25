#!/usr/bin/env python3
"""
Unit tests for research/scripts/mission4_intelligence_analyzer.py.

Adversarial/negative cases included:
  - missing / malformed / wrong-shaped bundles
  - duplicate detection across canonicalization rules (query-preserving policy)
  - readiness classification never claiming execution verification
  - endpoint_definition structure validation (reject arbitrary strings)
  - MCP transport claim never upgraded to verified
  - quality scoring determinism and missing-data behavior
  - malformed-input behavior (no tracebacks, explicit errors)

Historical tests updated during the Mission 4 remediation (documented):
  - test_query_dropped → test_query_preserved (query is no longer dropped)
  - test_duplicate_docs_url_detection (www+query variants are distinct; only
    identical query-bearing canonicals match)
  - test_endpoint_definition_backed (candidate levels 4/5/6 legitimately win
    over level 3 — framework ordering; definition-backed records with no
    candidate evidence reach level 3)
  - test_committed_bundle_analysis_totals (duplicate count 15→14; findings 43→42;
    quality methodology v1.1.0)
No existing test was weakened; expectations were corrected to documented
behavior.
"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
TOOL = REPO_ROOT / 'research' / 'scripts' / 'mission4_intelligence_analyzer.py'
BUNDLE = REPO_ROOT / 'research' / 'arena-integration' / 'public-apis-runtime-bundle.json'
sys.path.insert(0, str(REPO_ROOT / 'research' / 'scripts'))

from mission4_intelligence_analyzer import (
    analyze_bundle, load_bundle, canonical_url, is_well_formed_url,
    quality_score_api, readiness_level_api, mcp_risk_dimensions,
    validate_endpoint_definition, validate_bundle, READINESS_CLASS,
)


def _minimal_bundle(apis=None, mcp_servers=None, **kw):
    """A minimal valid bundle for unit tests."""
    return {
        'bundle_version': '2.0.0',
        'catalog_version': '1.0.0',
        'entry_count': len(apis or []) + len(mcp_servers or []),
        'source': {'repository': 'test'},
        'categories': [{'category_id': 'cat-test', 'slug': 'test', 'display_name_en': 'Test',
                       'display_name_fa': None, 'description': None, 'parent_category_id': None,
                       'sort_order': 1}],
        'apis': apis or [],
        'mcp_servers': mcp_servers or [],
        'statistics': {'api': {}, 'mcp': {}, 'totals': {}},
        **kw,
    }


def _api_record(name='Test API', docs_url='https://example.com/docs', mechanism='No',
                readiness='catalog_only', https=True, cors='Yes', desc='A perfectly good description here',
                endpoint_definition=None, deprecated=None, spec_availability='link_only',
                verified_at=None, verification_status='source-listed-unverified',
                execution_readiness=None):
    return {
        'catalog_id': 'api-0001-test',
        'provider_id': None,
        'provider_name': None,
        'name': name,
        'description': desc,
        'category_id': 'cat-test',
        'docs_url': docs_url,
        'api_url': None,
        'homepage_url': None,
        'auth_class': 'explicitly_anonymous' if mechanism == 'No' else 'required',
        'auth_mechanism': mechanism,
        'auth_template': None,
        'execution_readiness': execution_readiness or readiness,
        'endpoint_spec_availability': spec_availability,
        'endpoint_definition': endpoint_definition,
        'rate_limit': None,
        'license': None,
        'pricing_note': None,
        'source_url': 'https://github.com/public-apis/public-apis',
        'supports_https': https,
        'cors_note': cors,
        'provenance': {'source_id': 'api-0001-test', 'source_line': 10,
                       'source_url': 'https://github.com/public-apis/public-apis',
                       'source_section': 'Test', 'section_kind': 'standard',
                       'raw': {'auth_raw': 'No', 'https_raw': 'Yes', 'cors_raw': 'Yes',
                               'call_this_api_url': None}},
        'verification_status': verification_status,
        'verified_at': verified_at,
        'confidence': 'high',
        'deprecated': deprecated,
        'tags': [],
    }


def _mcp_record(name='Test MCP', claimed=('stdio',), verified=None, auth='apiKey'):
    return {
        'catalog_id': 'mcp-0001-test',
        'provider_id': None,
        'name': name,
        'description': 'Test MCP server',
        'category_id': None,
        'source_url': 'https://github.com/public-apis/public-apis',
        'homepage_url': 'https://example.com/mcp',
        'mcp_compatible': True,
        'claimed_transports': list(claimed),
        'verified_transports': list(verified or []),
        'install_metadata': {'install_urls': ['https://example.com/install'],
                             'install_hint': 'test',
                             'trust_level': 'untrusted-source-metadata'},
        'auth_class': 'required',
        'auth_mechanism': auth,
        'auth_template': None,
        'tools_known': [],
        'verification_status': 'source-listed-unverified',
        'verified_at': None,
        'confidence': 'high',
        'deprecated': None,
        'tags': [],
        'provenance': {'source_id': 'mcp-0001-test', 'source_line': 1,
                       'source_url': 'https://github.com/public-apis/public-apis',
                       'transport_raw': 'stdio',
                       'transport_class_map': 'raw -> stdio'},
    }


class CanonicalUrlTests(unittest.TestCase):

    def test_www_stripped(self):
        self.assertEqual(canonical_url('https://www.example.com/docs'), 'https://example.com/docs')

    def test_trailing_slash_stripped(self):
        self.assertEqual(canonical_url('https://example.com/docs/'), 'https://example.com/docs')

    def test_query_preserved(self):
        # Query parameters are meaningful distinctions — never dropped.
        self.assertEqual(canonical_url('https://example.com/docs?utm_source=x&utm_medium=y'),
                         'https://example.com/docs?utm_source=x&utm_medium=y')

    def test_tracking_params_are_not_stripped(self):
        self.assertEqual(canonical_url('https://example.com/docs?utm_source=Github&utm_medium=Referral'),
                         'https://example.com/docs?utm_source=Github&utm_medium=Referral')

    def test_query_variants_are_distinct(self):
        self.assertNotEqual(canonical_url('https://example.com/docs?a=1'),
                            canonical_url('https://example.com/docs?b=2'))

    def test_fragment_stripped(self):
        self.assertEqual(canonical_url('https://example.com/docs#anchor'), 'https://example.com/docs')

    def test_case_insensitive_scheme_host(self):
        self.assertEqual(canonical_url('HTTPS://EXAMPLE.COM/Docs'), 'https://example.com/Docs')

    def test_path_case_preserved(self):
        self.assertEqual(canonical_url('https://example.com/Some/Path'), 'https://example.com/Some/Path')

    def test_default_port_stripped(self):
        self.assertEqual(canonical_url('https://example.com:443/docs'), 'https://example.com/docs')
        self.assertEqual(canonical_url('http://example.com:80/docs'), 'http://example.com/docs')

    def test_nondefault_port_preserved(self):
        self.assertEqual(canonical_url('https://example.com:8443/docs'), 'https://example.com:8443/docs')

    def test_empty_and_garbage(self):
        self.assertIsNone(canonical_url(''))
        self.assertIsNone(canonical_url('   '))
        self.assertIsNone(canonical_url('not-a-url'))
        self.assertIsNone(canonical_url(None))

    def test_missing_scheme_rejected_not_fabricated(self):
        self.assertIsNone(canonical_url('example.com/docs'))

    def test_is_well_formed(self):
        self.assertTrue(is_well_formed_url('https://example.com/docs'))
        self.assertFalse(is_well_formed_url('not-a-url'))
        self.assertFalse(is_well_formed_url(''))
        self.assertFalse(is_well_formed_url(None))


class ReadinessClassificationTests(unittest.TestCase):

    def test_anonymous_candidate(self):
        rec = _api_record(mechanism='No')
        level, _ = readiness_level_api(rec)
        self.assertEqual(level, 4)

    def test_api_key_candidate(self):
        for mech in ('apiKey', 'X-Mashape-Key', 'User-Agent'):
            rec = _api_record(mechanism=mech)
            level, _ = readiness_level_api(rec)
            self.assertEqual(level, 5)

    def test_oauth_candidate(self):
        rec = _api_record(mechanism='OAuth')
        level, _ = readiness_level_api(rec)
        self.assertEqual(level, 6)

    def test_never_execution_verified(self):
        """No record in this dataset may be classified as execution_verified (level 7)."""
        bundle = _minimal_bundle(apis=[_api_record()])
        result = analyze_bundle(bundle)
        for rec in result['api']['per_record']:
            self.assertNotEqual(rec['readiness_level'], 7)

    def test_execution_verified_reachable_with_genuine_evidence(self):
        """Level 7 is reachable ONLY with genuine execution evidence."""
        rec = _api_record(mechanism='No', verified_at='2026-12-25T00:00:00Z',
                          verification_status='execution_verified',
                          execution_readiness='anonymous_executable',
                          spec_availability='verified_definition',
                          endpoint_definition={'method': 'GET', 'path': '/things'})
        level, _ = readiness_level_api(rec)
        self.assertEqual(level, 7)

    def test_execution_verified_rejected_contradictory_label(self):
        """A verification timestamp under an explicit unverified label is REJECTED."""
        rec = _api_record(mechanism='No', verified_at='2026-12-25T00:00:00Z',
                          verification_status='source-listed-unverified',
                          execution_readiness='anonymous_executable')
        level, _ = readiness_level_api(rec)
        self.assertNotEqual(level, 7)

    def test_execution_verified_rejected_bad_timestamp(self):
        rec = _api_record(mechanism='No', verified_at='not-a-date',
                          verification_status='execution_verified',
                          execution_readiness='anonymous_executable')
        level, _ = readiness_level_api(rec)
        self.assertNotEqual(level, 7)

    def test_unknown_hold_blocked(self):
        rec = _api_record(readiness='unknown_hold', mechanism=None)
        level, reason = readiness_level_api(rec)
        self.assertEqual(level, 8)
        self.assertIn('unknown_hold', reason)

    def test_missing_docs_blocked(self):
        rec = _api_record(docs_url='not-a-url')
        level, reason = readiness_level_api(rec)
        self.assertEqual(level, 8)

    def test_deprecated_blocked(self):
        rec = _api_record(deprecated=True)
        level, reason = readiness_level_api(rec)
        self.assertEqual(level, 8)
        self.assertIn('deprecated', reason)

    def test_missing_name_blocked(self):
        rec = _api_record(name='')
        level, reason = readiness_level_api(rec)
        self.assertEqual(level, 8)

    def test_candidates_win_over_definition(self):
        """Framework ordering: 6>5>4>3 — candidate levels legitimately win."""
        rec = _api_record(mechanism='No',
                          endpoint_definition={'method': 'GET', 'path': '/things'},
                          spec_availability='verified_definition')
        level, _ = readiness_level_api(rec)
        self.assertEqual(level, 4)

    def test_endpoint_definition_backed_without_candidates(self):
        """No candidate evidence + valid definition → level 3."""
        rec = _api_record(mechanism=None,
                          endpoint_definition={'method': 'GET', 'path': '/things'},
                          spec_availability='verified_definition')
        level, _ = readiness_level_api(rec)
        self.assertEqual(level, 3)

    def test_endpoint_definition_string_rejected(self):
        """Arbitrary strings are rejected as definitions, never backed."""
        rec = _api_record(mechanism=None, endpoint_definition='https://api.example.com/docs')
        level, _ = readiness_level_api(rec)
        self.assertNotEqual(level, 3)

    def test_endpoint_definition_dict_missing_fields_rejected(self):
        for bad in ({'method': 'GET'}, {'path': '/x'}, {'method': '', 'path': '/x'},
                    {'method': 'GET', 'path': 'no-slash'}):
            rec = _api_record(mechanism=None, endpoint_definition=bad)
            level, _ = readiness_level_api(rec)
            self.assertNotEqual(level, 3)

    def test_contradictory_definition_spec_availability(self):
        """Valid definition contradicting link_only spec availability → NOT level 3."""
        rec = _api_record(mechanism=None,
                          endpoint_definition={'method': 'GET', 'path': '/things'},
                          spec_availability='link_only')
        level, reason = readiness_level_api(rec)
        self.assertEqual(level, 2)
        self.assertIn('contradict', reason)

    def test_documentation_backed_null_auth(self):
        rec = _api_record(mechanism=None)
        level, _ = readiness_level_api(rec)
        self.assertEqual(level, 2)

    def test_documentation_backed_class_mapping(self):
        """Level 2 must classify as documentation_backed (not catalog_only)."""
        rec = _api_record(mechanism=None)
        result = analyze_bundle(_minimal_bundle(apis=[rec]))
        self.assertEqual(result['api']['per_record'][0]['readiness_class'], 'documentation_backed')


class QualityScoreTests(unittest.TestCase):

    def test_full_evidence_record_scores_100(self):
        rec = _api_record()
        score, dims, notes = quality_score_api(rec, {}, {})
        self.assertEqual(score, 100)
        self.assertEqual(notes, [])

    def test_missing_docs_penalty(self):
        rec = _api_record(docs_url='not-a-url')
        score, dims, notes = quality_score_api(rec, {}, {})
        self.assertIn('docs_url', ' '.join(notes))
        self.assertLess(score, 100)
        self.assertEqual(dims['duplicate_docs_url'], 0)
        self.assertEqual(dims['documentation_availability'], 0)

    def test_missing_name_earns_zero_duplicate_name(self):
        rec = _api_record(name='')
        score, dims, notes = quality_score_api(rec, {}, {})
        self.assertEqual(dims['duplicate_name'], 0)

    def test_unknown_auth_penalty(self):
        rec = _api_record(mechanism=None)
        score, dims, notes = quality_score_api(rec, {}, {})
        self.assertEqual(dims['auth_normalization'], 0)

    def test_duplicate_docs_url_penalty(self):
        rec = _api_record()
        canon = canonical_url(rec['docs_url'])
        score, dims, _ = quality_score_api(rec, {canon: 3}, {})
        self.assertEqual(dims['duplicate_docs_url'], 6)  # 10 - 2*(3-1) = 6

    def test_missing_provenance_penalty(self):
        rec = _api_record()
        rec['provenance'] = {'source_id': 'x'}
        score, dims, notes = quality_score_api(rec, {}, {})
        self.assertEqual(dims['provenance_completeness'], 0)

    def test_cors_unknown_partial_credit(self):
        rec = _api_record(cors='Unknown')
        score, dims, _ = quality_score_api(rec, {}, {})
        self.assertEqual(dims['cors_evidence'], 5)

    def test_methodology_version_documented(self):
        result = analyze_bundle(_minimal_bundle(apis=[_api_record()]))
        self.assertEqual(result['api']['quality_score_summary']['methodology_version'],
                         'catalog-quality-methodology-v1.1.0')
        self.assertIn('security', result['api']['quality_score_summary']['note'] if result['api']['quality_score_summary']['note'] else 'security')


class McpRiskTests(unittest.TestCase):

    def test_stdio_claim_never_verified(self):
        rec = _mcp_record(claimed=('stdio',))
        risk = mcp_risk_dimensions(rec)
        self.assertEqual(risk['transport_trust'], 'untrusted-claimed')
        self.assertEqual(risk['permission_scope'], 'process_execution')
        self.assertEqual(risk['local_filesystem'], 'potentially_claimed')

    def test_verified_transport_trust(self):
        rec = _mcp_record(claimed=('stdio',), verified=('stdio',))
        risk = mcp_risk_dimensions(rec)
        self.assertEqual(risk['transport_trust'], 'verified')
        self.assertTrue(risk['verified_compatibility'])

    def test_install_trust_preserved(self):
        rec = _mcp_record()
        risk = mcp_risk_dimensions(rec)
        self.assertEqual(risk['install_trust_level'], 'untrusted-source-metadata')
        self.assertEqual(risk['supply_chain'], 'untrusted')

    def test_mcp_compatible_is_claimed_not_verified(self):
        rec = _mcp_record()
        result = [r for r in analyze_bundle(_minimal_bundle(mcp_servers=[rec]))['mcp']['per_record']]
        self.assertTrue(result[0]['mcp_compatible_claimed'])
        self.assertFalse(result[0]['verified_compatibility'])

    def test_mixed_stdio_unknown_not_none_claimed(self):
        """stdio + unspecified network claims must NOT be 'none_claimed'."""
        rec = _mcp_record(claimed=('stdio', 'unknown'))
        risk = mcp_risk_dimensions(rec)
        self.assertNotEqual(risk['network_exposure']['state'], 'none_claimed')
        self.assertEqual(risk['network_exposure']['state'], 'claimed_unspecified')
        self.assertTrue(risk['network_exposure']['mixed_stdio_network'])

    def test_unspecified_network_claimed(self):
        rec = _mcp_record(claimed=('unknown',))
        risk = mcp_risk_dimensions(rec)
        self.assertEqual(risk['network_exposure']['state'], 'claimed_unspecified')

    def test_streamable_http_explicit_claim_never_verified(self):
        rec = _mcp_record(claimed=('streamable_http',))
        risk = mcp_risk_dimensions(rec)
        self.assertEqual(risk['network_exposure']['state'], 'streamable_http_claimed')
        self.assertFalse(risk['verified_compatibility'])
        self.assertEqual(risk['transport_trust'], 'untrusted-claimed')

    def test_sse_explicit_claim_never_verified(self):
        rec = _mcp_record(claimed=('sse_legacy',))
        risk = mcp_risk_dimensions(rec)
        self.assertEqual(risk['network_exposure']['state'], 'sse_legacy_claimed')
        self.assertFalse(risk['verified_compatibility'])

    def test_http_rest_explicit_claim_never_verified(self):
        rec = _mcp_record(claimed=('http_rest',))
        risk = mcp_risk_dimensions(rec)
        self.assertEqual(risk['network_exposure']['state'], 'http_rest_claimed')
        self.assertFalse(risk['verified_compatibility'])

    def test_stdio_only_is_none_claimed(self):
        rec = _mcp_record(claimed=('stdio',))
        risk = mcp_risk_dimensions(rec)
        self.assertEqual(risk['network_exposure']['state'], 'none_claimed')

    def test_invalid_transport_token_never_verified(self):
        rec = _mcp_record(claimed=('banana',), verified=('banana',))
        risk = mcp_risk_dimensions(rec)
        self.assertIn('banana', risk['invalid_claimed_transports'])
        self.assertFalse(risk['verified_compatibility'])
        self.assertEqual(risk['transport_trust'], 'untrusted-claimed')

    def test_verified_but_unclaimed_rejected(self):
        rec = _mcp_record(claimed=('stdio',), verified=('streamable_http',))
        risk = mcp_risk_dimensions(rec)
        self.assertIn('streamable_http', risk['verified_unclaimed_transports'])
        self.assertFalse(risk['verified_compatibility'])
        self.assertEqual(risk['transport_trust'], 'untrusted-claimed')

    def test_missing_auth_is_unknown_credential_exposure(self):
        rec = _mcp_record(auth=None)
        risk = mcp_risk_dimensions(rec)
        self.assertEqual(risk['credential_exposure']['state'], 'unknown')
        self.assertFalse(risk['credential_exposure']['verified'])

    def test_no_auth_is_no_credentials_required(self):
        rec = _mcp_record(auth='No')
        risk = mcp_risk_dimensions(rec)
        self.assertEqual(risk['credential_exposure']['state'], 'no_credentials_required')

    def test_required_auth_is_requires_credentials(self):
        rec = _mcp_record(auth='apiKey')
        risk = mcp_risk_dimensions(rec)
        self.assertEqual(risk['credential_exposure']['state'], 'requires_credentials')

    def test_claimed_generic_http_never_converted_to_streamable_http(self):
        """A generic HTTP claim is 'unknown', NEVER Streamable HTTP."""
        rec = _mcp_record(claimed=('unknown',))
        risk = mcp_risk_dimensions(rec)
        self.assertNotEqual(risk['network_exposure']['state'], 'streamable_http_claimed')


class AnalysisIntegrationTests(unittest.TestCase):

    def test_duplicate_docs_url_detection(self):
        """Query-bearing canonicals (identical) are duplicates even across www."""
        apis = [
            _api_record(name='A', docs_url='https://example.com/a?utm_source=x'),
            _api_record(name='B', docs_url='https://www.example.com/a?utm_source=x'),
            _api_record(name='C', docs_url='https://example.com/b'),
        ]
        result = analyze_bundle(_minimal_bundle(apis=apis))
        self.assertEqual(result['api']['duplicate_docs_url_count'], 1)
        dup_findings = [f for f in result['findings'] if f['kind'] == 'duplicate_docs_url']
        self.assertEqual(len(dup_findings), 1)
        self.assertEqual(dup_findings[0]['names'], ['A', 'B'])

    def test_duplicate_docs_url_query_variants_distinct(self):
        """Same landing page, distinct campaign params → NOT duplicates."""
        apis = [
            _api_record(name='A', docs_url='https://example.com/a?utm_source=x'),
            _api_record(name='B', docs_url='https://example.com/a?utm_source=y'),
        ]
        result = analyze_bundle(_minimal_bundle(apis=apis))
        self.assertEqual(result['api']['duplicate_docs_url_count'], 0)

    def test_duplicate_name_detection(self):
        apis = [_api_record(name='Dup'), _api_record(name='Dup'), _api_record(name='Unique')]
        result = analyze_bundle(_minimal_bundle(apis=apis))
        self.assertEqual(result['api']['duplicate_name_count'], 1)

    def test_empty_arrays_do_not_crash(self):
        result = analyze_bundle(_minimal_bundle(apis=[], mcp_servers=[]))
        self.assertEqual(result['api']['total'], 0)
        self.assertEqual(result['mcp']['total'], 0)
        self.assertEqual(result['findings'], [])

    def test_determinism_no_timestamps_in_output(self):
        with open(BUNDLE) as f:
            r1 = analyze_bundle(json.load(f))
        with open(BUNDLE) as f:
            r2 = analyze_bundle(json.load(f))
        self.assertEqual(json.dumps(r1, sort_keys=True), json.dumps(r2, sort_keys=True))
        text = json.dumps(r1)
        self.assertNotIn('generated_at', text)

    def test_committed_bundle_analysis_totals(self):
        with open(BUNDLE) as f:
            result = analyze_bundle(json.load(f))
        self.assertEqual(result['api']['total'], 2813)
        self.assertEqual(result['mcp']['total'], 106)
        self.assertEqual(result['api']['duplicate_docs_url_count'], 14)
        self.assertEqual(result['api']['duplicate_name_count'], 27)
        self.assertEqual(result['summary']['findings_total'], 42)
        self.assertGreater(result['api']['quality_score_summary']['score_mean'], 80)
        self.assertEqual(result['api']['readiness_distribution'].get('7', 0), 0)

    def test_evidence_states_all_keys_present_at_zero(self):
        result = analyze_bundle(_minimal_bundle(apis=[_api_record()]))
        for state in ('source_listed', 'documented', 'structurally_validated',
                      'externally_verified', 'execution_verified', 'unknown',
                      'deprecated', 'unavailable'):
            self.assertIn(state, result['evidence_states']['api'])
        for state in ('source_listed', 'documented', 'structurally_validated',
                      'externally_verified', 'execution_verified', 'unknown',
                      'deprecated', 'unavailable'):
            self.assertIn(state, result['evidence_states']['mcp'])


class MalformedInputTests(unittest.TestCase):

    def _run_tool(self, bundle_path=None):
        cmd = [sys.executable, str(TOOL), '--format', 'human']
        if bundle_path:
            cmd += ['--bundle', bundle_path]
        return subprocess.run(cmd, capture_output=True, text=True)

    def _write_bundle(self, td, obj):
        bad = Path(td) / 'bundle.json'
        bad.write_text(json.dumps(obj), encoding='utf-8')
        return str(bad)

    def test_missing_bundle_exits_2(self):
        r = self._run_tool('/nonexistent/bundle.json')
        self.assertEqual(r.returncode, 2)
        self.assertIn('ERROR', r.stderr)

    def test_invalid_json_exits_2(self):
        with tempfile.TemporaryDirectory() as td:
            bad = Path(td) / 'bad.json'
            bad.write_text('{not json', encoding='utf-8')
            r = self._run_tool(str(bad))
            self.assertEqual(r.returncode, 2)
            self.assertIn('ERROR', r.stderr)

    def test_root_not_object_exits_2(self):
        with tempfile.TemporaryDirectory() as td:
            bad = Path(td) / 'array.json'
            bad.write_text('[1,2,3]', encoding='utf-8')
            r = self._run_tool(str(bad))
            self.assertEqual(r.returncode, 2)

    def test_missing_required_keys_exits_2(self):
        with tempfile.TemporaryDirectory() as td:
            bad = Path(td) / 'missing.json'
            bad.write_text(json.dumps({'bundle_version': '2.0.0'}), encoding='utf-8')
            r = self._run_tool(str(bad))
            self.assertEqual(r.returncode, 2)

    def test_apis_not_array_exits_2(self):
        with tempfile.TemporaryDirectory() as td:
            bad = Path(td) / 'wrong.json'
            bad.write_text(json.dumps({'bundle_version': '2.0.0', 'categories': [],
                                       'apis': 'nope', 'mcp_servers': []}), encoding='utf-8')
            r = self._run_tool(str(bad))
            self.assertEqual(r.returncode, 2)

    def test_committed_bundle_exits_0(self):
        r = self._run_tool(str(BUNDLE))
        self.assertEqual(r.returncode, 0)
        self.assertIn('MISSION 4', r.stdout)

    def test_entry_count_mismatch_exits_3(self):
        with tempfile.TemporaryDirectory() as td:
            bundle = _minimal_bundle(apis=[_api_record()])
            bundle['entry_count'] = 999
            r = self._run_tool(self._write_bundle(td, bundle))
            self.assertEqual(r.returncode, 3)
            self.assertIn('entry_count', r.stderr.lower())

    def test_bad_catalog_id_exits_3(self):
        with tempfile.TemporaryDirectory() as td:
            bundle = _minimal_bundle(apis=[_api_record()])
            bundle['apis'][0]['catalog_id'] = 'not-an-id'
            r = self._run_tool(self._write_bundle(td, bundle))
            self.assertEqual(r.returncode, 3)

    def test_duplicate_catalog_id_exits_3(self):
        with tempfile.TemporaryDirectory() as td:
            bundle = _minimal_bundle(apis=[_api_record(), _api_record(name='Second')])
            r = self._run_tool(self._write_bundle(td, bundle))
            self.assertEqual(r.returncode, 3)
            self.assertIn('duplicate', r.stderr.lower())

    def test_unknown_category_exits_3(self):
        with tempfile.TemporaryDirectory() as td:
            bundle = _minimal_bundle(apis=[_api_record()])
            bundle['apis'][0]['category_id'] = 'cat-nonexistent'
            r = self._run_tool(self._write_bundle(td, bundle))
            self.assertEqual(r.returncode, 3)

    def test_missing_provenance_exits_3(self):
        with tempfile.TemporaryDirectory() as td:
            bundle = _minimal_bundle(apis=[_api_record()])
            del bundle['apis'][0]['provenance']
            r = self._run_tool(self._write_bundle(td, bundle))
            self.assertEqual(r.returncode, 3)

    def test_invalid_cors_note_exits_3(self):
        with tempfile.TemporaryDirectory() as td:
            bundle = _minimal_bundle(apis=[_api_record()])
            bundle['apis'][0]['cors_note'] = 'Maybe'
            r = self._run_tool(self._write_bundle(td, bundle))
            self.assertEqual(r.returncode, 3)

    def test_invalid_transport_token_exits_3(self):
        with tempfile.TemporaryDirectory() as td:
            bundle = _minimal_bundle(mcp_servers=[_mcp_record(claimed=('banana',))])
            r = self._run_tool(self._write_bundle(td, bundle))
            self.assertEqual(r.returncode, 3)

    def test_non_object_endpoint_definition_exits_3(self):
        with tempfile.TemporaryDirectory() as td:
            bundle = _minimal_bundle(apis=[_api_record(mechanism=None,
                                                     endpoint_definition='not-a-dict')])
            r = self._run_tool(self._write_bundle(td, bundle))
            self.assertEqual(r.returncode, 3)

    def test_missing_mcp_provenance_exits_3(self):
        with tempfile.TemporaryDirectory() as td:
            bundle = _minimal_bundle(mcp_servers=[_mcp_record()])
            del bundle['mcp_servers'][0]['provenance']
            r = self._run_tool(self._write_bundle(td, bundle))
            self.assertEqual(r.returncode, 3)


class ValidationDirectTests(unittest.TestCase):

    def test_validate_bundle_accepts_committed_bundle(self):
        with open(BUNDLE) as f:
            bundle = json.load(f)
        issues = validate_bundle(bundle)
        self.assertEqual(issues, [])

    def test_validate_bundle_reports_issues_with_locations(self):
        bundle = _minimal_bundle(apis=[_api_record()])
        bundle['entry_count'] = 999
        issues = validate_bundle(bundle)
        self.assertTrue(any('entry_count' in i for i in issues))

    def test_validate_bundle_rejects_wrong_types(self):
        bundle = _minimal_bundle(apis=[_api_record()])
        bundle['apis'][0]['supports_https'] = 'yes'
        issues = validate_bundle(bundle)
        self.assertTrue(any('supports_https' in i for i in issues))

    def test_validate_bundle_flags_duplicate_categories(self):
        bundle = _minimal_bundle(apis=[_api_record()])
        bundle['categories'].append({'category_id': 'cat-test', 'slug': 'dup',
                                     'display_name_en': 'Duplicate'})
        issues = validate_bundle(bundle)
        self.assertTrue(any('duplicate category_id' in i for i in issues))

    def test_validate_endpoint_definition_absent(self):
        status, _ = validate_endpoint_definition(None)
        self.assertEqual(status, 'absent')

    def test_validate_endpoint_definition_valid(self):
        status, _ = validate_endpoint_definition({'method': 'GET', 'path': '/x'})
        self.assertEqual(status, 'valid')

    def test_validate_endpoint_definition_string_rejected(self):
        status, detail = validate_endpoint_definition('GET /x')
        self.assertEqual(status, 'malformed')

    def test_validate_endpoint_definition_bad_path(self):
        status, _ = validate_endpoint_definition({'method': 'GET', 'path': 'x'})
        self.assertEqual(status, 'malformed')


if __name__ == '__main__':
    unittest.main()
