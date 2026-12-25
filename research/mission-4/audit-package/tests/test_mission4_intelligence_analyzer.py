#!/usr/bin/env python3
"""
Unit tests for research/scripts/mission4_intelligence_analyzer.py.

Adversarial/negative cases included:
  - missing / malformed / wrong-shaped bundles
  - duplicate detection across canonicalization rules
  - readiness classification never claiming execution verification
  - MCP transport claim never upgraded to verified
  - quality scoring determinism and missing-data behavior
  - malformed-input behavior (no tracebacks, explicit errors)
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
                endpoint_definition=None, deprecated=None):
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
        'auth_class': 'explicitly_anonymous',
        'auth_mechanism': mechanism,
        'auth_template': None,
        'execution_readiness': readiness,
        'endpoint_spec_availability': 'link_only',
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
        'verification_status': 'source-listed-unverified',
        'verified_at': None,
        'confidence': 'high',
        'deprecated': deprecated,
        'tags': [],
    }


def _mcp_record(name='Test MCP', claimed=('stdio',), verified=None):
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
        'auth_mechanism': 'apiKey',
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

    def test_query_dropped(self):
        self.assertEqual(canonical_url('https://example.com/docs?utm_source=x&utm_medium=y'),
                         'https://example.com/docs')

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

    def test_endpoint_definition_backed(self):
        rec = _api_record(mechanism='No', endpoint_definition={'method': 'GET', 'path': '/things'})
        level, _ = readiness_level_api(rec)
        self.assertEqual(level, 3)

    def test_documentation_backed_null_auth(self):
        rec = _api_record(mechanism=None)
        level, _ = readiness_level_api(rec)
        self.assertEqual(level, 2)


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


class AnalysisIntegrationTests(unittest.TestCase):

    def test_duplicate_docs_url_detection(self):
        apis = [
            _api_record(name='A', docs_url='https://example.com/a?utm_source=x'),
            _api_record(name='B', docs_url='https://www.example.com/a'),
            _api_record(name='C', docs_url='https://example.com/b'),
        ]
        result = analyze_bundle(_minimal_bundle(apis=apis))
        self.assertEqual(result['api']['duplicate_docs_url_count'], 1)
        dup_findings = [f for f in result['findings'] if f['kind'] == 'duplicate_docs_url']
        self.assertEqual(len(dup_findings), 1)
        self.assertEqual(dup_findings[0]['names'], ['A', 'B'])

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
        r1 = analyze_bundle(json.load(open(BUNDLE)))
        r2 = analyze_bundle(json.load(open(BUNDLE)))
        self.assertEqual(json.dumps(r1, sort_keys=True), json.dumps(r2, sort_keys=True))
        # JSON output of a real bundle has no timestamp fields
        text = json.dumps(r1)
        self.assertNotIn('generated_at', text)

    def test_committed_bundle_analysis_totals(self):
        result = analyze_bundle(json.load(open(BUNDLE)))
        self.assertEqual(result['api']['total'], 2813)
        self.assertEqual(result['mcp']['total'], 106)
        # quality mean is in expected range
        self.assertGreater(result['api']['quality_score_summary']['score_mean'], 80)
        # readiness never claims execution verification
        self.assertEqual(result['api']['readiness_distribution'].get('7', 0), 0)


class MalformedInputTests(unittest.TestCase):

    def _run_tool(self, bundle_path=None):
        cmd = [sys.executable, str(TOOL), '--format', 'human']
        if bundle_path:
            cmd += ['--bundle', bundle_path]
        return subprocess.run(cmd, capture_output=True, text=True)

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


if __name__ == '__main__':
    unittest.main()
