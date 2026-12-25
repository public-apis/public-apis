#!/usr/bin/env python3
"""
validate_runtime_bundle.py — runtime catalog bundle validator.

Mission ARENA-PUBLIC-API-RUNTIME-CATALOG-PREPARATION-001 (Agent 2).

Performs real, local (offline) validation of the normalized runtime bundle:
  - schema validity (Draft 2020-12, real jsonschema validator)
  - identifier uniqueness
  - category reference integrity
  - record count integrity (entry_count / statistics vs actual arrays)
  - timestamp validity
  - URL format validity
  - authentication consistency (null never anonymous)
  - execution-readiness consistency (no executable readiness without verified endpoints)
  - MCP transport consistency (claimed vs verified; no streamable_http claims)
  - checksum correctness (independently recomputed)
  - secret-value scan (API keys / tokens / credentials)
  - fabricated endpoint-definition scan (nothing executable is fabricated)

Usage:
    python3 research/scripts/validate_runtime_bundle.py [--bundle PATH] [--schema PATH] [--examples PATH]

Exit codes: 0 all checks pass / 1 validation failed / 2 validator unavailable / 3 fixtures not found.
"""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse
from datetime import datetime

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
DEFAULT_BUNDLE = REPO_ROOT / 'research' / 'arena-integration' / 'public-apis-runtime-bundle.json'
DEFAULT_SCHEMA = REPO_ROOT / 'research' / 'arena-integration' / 'public-apis-runtime-bundle.schema.json'
DEFAULT_EXAMPLES = REPO_ROOT / 'research' / 'arena-integration' / 'runtime-bundle-examples.json'

W = '[✓]'
F = '[✗]'

results = []

def check(label, ok, detail=''):
    results.append({'label': label, 'ok': ok, 'detail': detail})

def canonical_json(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False)

def sha256_hex(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()

# ---------------------------------------------------------------------------
# individual check helpers
# ---------------------------------------------------------------------------

def parse_time(value):
    """Parse ISO 8601 date-time (with Z or offset) or date. Returns a datetime or raises."""
    if not isinstance(value, str):
        raise ValueError('not a string')
    s = value.strip()
    if s.endswith('Z'):
        s = s[:-1] + '+00:00'
    return datetime.fromisoformat(s)

def parse_date(value):
    if not isinstance(value, str):
        raise ValueError('not a string')
    return datetime.strptime(value, '%Y-%m-%d')

def url_ok(value):
    if not isinstance(value, str) or not value:
        return False
    try:
        parsed = urlparse(value)
    except Exception:
        return False
    if parsed.scheme not in ('http', 'https'):
        return False
    if not parsed.netloc:
        return False
    return True

def secret_scan(text, where):
    """Return list of suspicious secret-like patterns found in `text`."""
    findings = []
    patterns = [
        (re.compile(r'(?<![A-Za-z0-9_-])sk-[A-Za-z0-9_\-]{10,}'), 'API-key-like token (sk-...)'),
        (re.compile(r'(?<![A-Za-z0-9_-])AIza[A-Za-z0-9_\-]{20,}'), 'Google-style key'),
        (re.compile(r'(?<![A-Za-z0-9_-])ghp_[A-Za-z0-9_]{20,}'), 'GitHub-style token'),
        (re.compile(r'(?<![A-Za-z0-9_-])xox[baprs]-[A-Za-z0-9_-]{10,}'), 'Slack-style token'),
        (re.compile(r'(?:authorization|token|secret|password|api[_-]?key)\s*[=:]\s*[\'"]?[A-Za-z0-9_\-]{20,}', re.I), 'credential-looking assignment'),
        (re.compile(r'https?://[^/@\s"\']+:[^/@\s"\']+@[^/\s"\']+'), 'URL with embedded credentials'),
        (re.compile(r'bearer\s+[A-Za-z0-9_\-\.]{20,}', re.I), 'Bearer token'),
    ]
    for rx, label in patterns:
        m = rx.search(text)
        if m:
            findings.append((where, label, m.group(0)[:40] + '...'))
    return findings

# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description='Validate the runtime catalog bundle.')
    parser.add_argument('--bundle', default=str(DEFAULT_BUNDLE))
    parser.add_argument('--schema', default=str(DEFAULT_SCHEMA))
    parser.add_argument('--examples', default=str(DEFAULT_EXAMPLES))
    args = parser.parse_args()

    bundle_path = Path(args.bundle)
    schema_path = Path(args.schema)
    examples_path = Path(args.examples)

    if not bundle_path.exists() or not schema_path.exists():
        print('ERROR: bundle or schema not found', file=sys.stderr)
        return 3

    try:
        from importlib.metadata import version as _pkg_version
        from jsonschema import Draft202012Validator
        jsonschema_version = _pkg_version('jsonschema')
    except ImportError:
        print('ERROR: jsonschema is not available — real Draft 2020-12 validation was NOT performed')
        return 2

    bundle = json.loads(bundle_path.read_text(encoding='utf-8'))
    schema = json.loads(schema_path.read_text(encoding='utf-8'))

    # --- schema integrity --------------------------------------------------
    Draft202012Validator.check_schema(schema)
    check('authoritative schema is valid Draft 2020-12', True, f'jsonschema {jsonschema_version}')

    bundle_errors = list(Draft202012Validator(schema).iter_errors(bundle))
    check('runtime bundle validates against schema (Draft 2020-12)',
          not bundle_errors,
          f'{len(bundle_errors)} error(s)' if bundle_errors else '0 errors')
    if bundle_errors:
        for e in bundle_errors[:10]:
            print('  -', e.message, list(e.absolute_path))

    apis = bundle['apis']
    mcp_servers = bundle['mcp_servers']
    categories = bundle['categories']

    # --- identifier integrity ----------------------------------------------
    api_ids = [a['catalog_id'] for a in apis]
    mcp_ids = [r['catalog_id'] for r in mcp_servers]
    cat_ids = [c['category_id'] for c in categories]
    check('API catalog_ids unique', len(api_ids) == len(set(api_ids)), f'{len(api_ids)} records, {len(set(api_ids))} unique')
    check('MCP catalog_ids unique', len(mcp_ids) == len(set(mcp_ids)), f'{len(mcp_ids)} records, {len(set(mcp_ids))} unique')
    check('category_ids unique', len(cat_ids) == len(set(cat_ids)), f'{len(cat_ids)} categories, {len(set(cat_ids))} unique')
    check('category slugs unique', len({c['slug'] for c in categories}) == len(categories))
    check('catalog_ids distinct across namespaces (api vs mcp)',
          not (set(api_ids) & set(mcp_ids)))

    # --- category reference integrity --------------------------------------
    cat_id_set = set(cat_ids)
    bad_api_cats = [a['catalog_id'] for a in apis if a['category_id'] not in cat_id_set]
    check('API category references resolve', not bad_api_cats,
          f'{len(bad_api_cats)} dangling (e.g. {bad_api_cats[:3]})' if bad_api_cats else 'all resolve')
    bad_mcp_cats = [r['catalog_id'] for r in mcp_servers if r.get('category_id') is not None and r['category_id'] not in cat_id_set]
    check('MCP category references resolve (or are null)', not bad_mcp_cats,
          f'{len(bad_mcp_cats)} dangling' if bad_mcp_cats else 'all null or resolve')
    # no orphaned categories (every category is referenced by at least one API)
    referenced = {a['category_id'] for a in apis}
    orphan_cats = [c['category_id'] for c in categories if c['category_id'] not in referenced]
    check('no orphaned categories', not orphan_cats,
          f'{orphan_cats[:5]}' if orphan_cats else 'all referenced')

    # --- count integrity ----------------------------------------------------
    totals = bundle['statistics']['totals']
    check('entry_count == len(apis) + len(mcp_servers)',
          bundle['entry_count'] == len(apis) + len(mcp_servers),
          f'{bundle["entry_count"]} vs {len(apis) + len(mcp_servers)}')
    check('statistics.totals.records == entry_count',
          totals['records'] == bundle['entry_count'],
          f'{totals["records"]} vs {bundle["entry_count"]}')
    check('statistics.totals.api == len(apis)', totals['api'] == len(apis))
    check('statistics.totals.mcp == len(mcp_servers)', totals['mcp'] == len(mcp_servers))
    check('statistics.totals.categories == len(categories)', totals['categories'] == len(categories))
    check('statistics.api.total == len(apis)', bundle['statistics']['api']['total'] == len(apis))
    check('statistics.mcp.total == len(mcp_servers)', bundle['statistics']['mcp']['total'] == len(mcp_servers))

    # --- statistics parity (recomputed from records) ------------------------
    api_stats = bundle['statistics']['api']
    auth_class_recomputed = {'required': 0, 'explicitly_anonymous': 0, 'unknown': 0}
    readiness_recomputed = {'catalog_only': 0, 'anonymous_executable': 0, 'api_key_executable': 0, 'oauth_executable': 0, 'unknown_hold': 0}
    endpoint_recomputed = {'none': 0, 'link_only': 0, 'verified_definition': 0}
    supports_https_recomputed = {'true': 0, 'false': 0, 'null': 0}
    cors_recomputed = {'Yes': 0, 'No': 0, 'Unknown': 0, 'null': 0}
    standard_count = apilayer_count = 0
    for a in apis:
        auth_class_recomputed[a['auth_class']] += 1
        readiness_recomputed[a['execution_readiness']] += 1
        endpoint_recomputed[a['endpoint_spec_availability']] += 1
        if a['supports_https'] is True:
            supports_https_recomputed['true'] += 1
        elif a['supports_https'] is False:
            supports_https_recomputed['false'] += 1
        else:
            supports_https_recomputed['null'] += 1
        cors = a['cors_note']
        cors_recomputed[cors if cors in ('Yes', 'No', 'Unknown') else 'null'] += 1
        if a['provenance']['section_kind'] == 'apilayer':
            apilayer_count += 1
        else:
            standard_count += 1
    check('statistics.api.auth_class parity',
          api_stats['auth_class'] == auth_class_recomputed,
          f'claim {api_stats["auth_class"]} vs actual {auth_class_recomputed}')
    check('statistics.api.execution_readiness parity',
          api_stats['execution_readiness'] == readiness_recomputed,
          f'claim {api_stats["execution_readiness"]} vs actual {readiness_recomputed}')
    check('statistics.api.endpoint_spec_availability parity',
          api_stats['endpoint_spec_availability'] == endpoint_recomputed,
          f'claim {api_stats["endpoint_spec_availability"]} vs actual {endpoint_recomputed}')
    check('statistics.api.supports_https parity',
          api_stats['supports_https'] == supports_https_recomputed,
          f'claim {api_stats["supports_https"]} vs actual {supports_https_recomputed}')
    check('statistics.api.cors parity',
          api_stats['cors'] == cors_recomputed,
          f'claim {api_stats["cors"]} vs actual {cors_recomputed}')
    check('statistics.api.standard/apilayer parity',
          api_stats['standard'] == standard_count and api_stats['apilayer_featured'] == apilayer_count,
          f'{api_stats["standard"]}/{api_stats["apilayer_featured"]} vs {standard_count}/{apilayer_count}')

    claimed_recomputed = {'stdio': 0, 'streamable_http': 0, 'sse_legacy': 0, 'http_rest': 0, 'unknown': 0}
    for r in mcp_servers:
        for t in r['claimed_transports']:
            claimed_recomputed[t] += 1
    check('statistics.mcp.claimed_transports parity',
          bundle['statistics']['mcp']['claimed_transports'] == claimed_recomputed,
          f'claim {bundle["statistics"]["mcp"]["claimed_transports"]} vs actual {claimed_recomputed}')

    # --- timestamps --------------------------------------------------------
    try:
        parse_time(bundle['generated_at'])
        gen_ok = True
    except Exception:
        gen_ok = False
    check('generated_at is a valid ISO 8601 timestamp', gen_ok, bundle['generated_at'])
    try:
        parse_date(bundle['source']['snapshot_date'])
        snap_ok = True
    except Exception:
        snap_ok = False
    check('source.snapshot_date is a valid date', snap_ok, bundle['source']['snapshot_date'])
    verified_at_values = [r['verified_at'] for r in apis if r['verified_at'] is not None]
    verified_at_values += [r['verified_at'] for r in mcp_servers if r['verified_at'] is not None]
    check('verified_at is null everywhere (no record is live-verified)',
          len(verified_at_values) == 0,
          f'{len(verified_at_values)} non-null verified_at')

    # --- URL integrity -----------------------------------------------------
    bad_docs = [a['catalog_id'] for a in apis if not url_ok(a['docs_url'])]
    check('API docs_url values are valid http(s) URLs', not bad_docs,
          f'{len(bad_docs)} invalid (e.g. {bad_docs[:3]})' if bad_docs else f'{len(apis)} valid')
    bad_sources = [a['catalog_id'] for a in apis if not url_ok(a['source_url'])]
    check('API source_url values are valid http(s) URLs', not bad_sources)
    bad_mcp_urls = [r['catalog_id'] for r in mcp_servers if not url_ok(r['source_url'])]
    check('MCP source_url values are valid http(s) URLs', not bad_mcp_urls)
    bad_mcp_home = [r['catalog_id'] for r in mcp_servers if r['homepage_url'] is not None and not url_ok(r['homepage_url'])]
    check('MCP homepage_url (source-listed URL) values are valid http(s) URLs', not bad_mcp_home,
          f'{len(bad_mcp_home)} invalid' if bad_mcp_home else f'{len(mcp_servers)} valid')
    install_url_bad = [r['catalog_id'] for r in mcp_servers
                       for u in r['install_metadata']['install_urls'] if not url_ok(u)]
    check('MCP install_urls are valid http(s) URLs', not install_url_bad,
          f'{len(install_url_bad)} invalid' if install_url_bad else 'all valid')

    # --- authentication consistency ----------------------------------------
    auth_map_fail = []
    for a in apis:
        mech = a['auth_mechanism']
        expected = 'unknown' if mech is None else ('explicitly_anonymous' if mech == 'No' else 'required')
        if a['auth_class'] != expected:
            auth_map_fail.append(a['catalog_id'])
    for r in mcp_servers:
        mech = r['auth_mechanism']
        expected = 'unknown' if mech is None else ('explicitly_anonymous' if mech == 'No' else 'required')
        if r['auth_class'] != expected:
            auth_map_fail.append(r['catalog_id'])
    check('auth_class ↔ auth_mechanism consistent in both kinds',
          not auth_map_fail,
          f'{len(auth_map_fail)} mismatch' if auth_map_fail else 'all consistent')
    # null auth must never appear as anonymous
    null_auth_anon = [a['catalog_id'] for a in apis
                      if a['auth_mechanism'] is None and a['auth_class'] == 'explicitly_anonymous']
    null_auth_anon_mcp = [r['catalog_id'] for r in mcp_servers
                          if r['auth_mechanism'] is None and r['auth_class'] == 'explicitly_anonymous']
    check('null auth is NEVER counted/classified as anonymous',
          not null_auth_anon and not null_auth_anon_mcp,
          f'{len(null_auth_anon) + len(null_auth_anon_mcp)} misclassified')
    # auth_template must be null (nothing documented)
    templates = [a['catalog_id'] for a in apis if a['auth_template'] is not None]
    templates_mcp = [r['catalog_id'] for r in mcp_servers if r['auth_template'] is not None]
    check('auth_template is null everywhere (no credential placement documented)',
          not templates and not templates_mcp,
          f'{len(templates) + len(templates_mcp)} non-null')

    # --- execution-readiness consistency -----------------------------------
    executable = [a['catalog_id'] for a in apis if a['execution_readiness'] != 'catalog_only' and a['execution_readiness'] != 'unknown_hold']
    check('no record is marked executable (no verified endpoints exist)',
          not executable,
          f'{len(executable)} executable (e.g. {executable[:3]})')
    wrong = [a['catalog_id'] for a in apis if a['execution_readiness'] == 'unknown_hold' and a['auth_class'] != 'unknown']
    check('unknown_hold used only for unknown auth',
          not wrong,
          f'{len(wrong)}')
    wrong2 = [a['catalog_id'] for a in apis if a['execution_readiness'] == 'catalog_only' and a['auth_class'] != 'explicitly_anonymous' and a['auth_class'] != 'required']
    check('catalog_only only for explicitly_anonymous/required auth',
          not wrong2,
          f'{len(wrong2)}')
    fabricated_endpoint = [a['catalog_id'] for a in apis if a['endpoint_definition'] is not None]
    check('no endpoint_definition is fabricated',
          not fabricated_endpoint,
          f'{len(fabricated_endpoint)} non-null')
    executable_fields_non_null = [a['catalog_id'] for a in apis if a['api_url'] is not None or a['homepage_url'] is not None]
    check('no api_url / homepage_url is fabricated',
          not executable_fields_non_null,
          f'{len(executable_fields_non_null)} non-null')
    endpoint_link_check = [a['catalog_id'] for a in apis
                           if a['endpoint_spec_availability'] == 'verified_definition' and a['endpoint_definition'] is None]
    check('verified_definition only when endpoint_definition exists', not endpoint_link_check)
    executable_endpoint = [a['catalog_id'] for a in apis
                           if a['execution_readiness'] in ('anonymous_executable', 'api_key_executable', 'oauth_executable')
                           and a['endpoint_spec_availability'] != 'verified_definition']
    check('no executable readiness without verified_definition endpoint',
          not executable_endpoint,
          f'{len(executable_endpoint)}')

    # --- MCP transport consistency ------------------------------------------
    verified_non_empty = [r['catalog_id'] for r in mcp_servers if r['verified_transports']]
    check('no transports are verified (nothing is live-tested)',
          not verified_non_empty,
          f'{len(verified_non_empty)}')
    streamable_claimed = [r['catalog_id'] for r in mcp_servers if 'streamable_http' in r['claimed_transports']]
    check('no record claims streamable_http (source never evidences it)',
          not streamable_claimed,
          f'{len(streamable_claimed)}')
    rest_claimed = [r['catalog_id'] for r in mcp_servers if 'http_rest' in r['claimed_transports']]
    check('no record claims http_rest (REST is never equated to MCP HTTP)',
          not rest_claimed,
          f'{len(rest_claimed)}')
    unknown_transport = sum(1 for r in mcp_servers if 'unknown' in r['claimed_transports'])
    stdio_transport = sum(1 for r in mcp_servers if 'stdio' in r['claimed_transports'])
    check('MCP claimed transports match source label mapping (stdio claim present)',
          37 <= stdio_transport, f'stdio claimed={stdio_transport}')
    check('MCP claimed transports: 95 unknown (HTTP source labels, not verified)',
          unknown_transport == 95, f'unknown claimed={unknown_transport}')
    mcp_tools = [r['catalog_id'] for r in mcp_servers if r['tools_known']]
    check('no MCP tools are invented (tools_known empty everywhere)',
          not mcp_tools, f'{len(mcp_tools)} non-empty')
    mcp_compatible_true = sum(1 for r in mcp_servers if r['mcp_compatible'] is True)
    check('MCP records are source-listed in the MCP section (mcp_compatible=true as source claim)',
          mcp_compatible_true == len(mcp_servers))
    tools_empty_claim_http = [r for r in mcp_servers if r['claimed_transports'] == ['unknown']]
    raw_http = len([r for r in mcp_servers if r['provenance']['transport_raw'].strip().lower() == 'http'])
    check('MCP HTTP-label records classified unknown transport',
          len(tools_empty_claim_http) == raw_http,
          f'{len(tools_empty_claim_http)} of {raw_http} raw-HTTP-label records')

    # --- checksum correctness ----------------------------------------------
    payload = {k: v for k, v in bundle.items() if k not in ('generated_at', 'bundle_checksum_sha256')}
    recomputed = sha256_hex(canonical_json(payload))
    check('bundle checksum correctness (independently recomputed)',
          recomputed == bundle['bundle_checksum_sha256'],
          f'rec={recomputed} vs claim={bundle["bundle_checksum_sha256"]}')

    # --- no secrets (bundle + examples) ------------------------------------
    text_bundle = json.dumps(bundle, ensure_ascii=False)
    findings = secret_scan(text_bundle, 'bundle')
    if examples_path.exists():
        findings += secret_scan(examples_path.read_text(encoding='utf-8'), 'examples')
    check('no secret values in the bundle or examples',
          not findings,
          f'{len(findings)} suspicious: {findings[:3]}' if findings else 'clean')

    # --- examples consistency ----------------------------------------------
    if examples_path.exists():
        examples = json.loads(examples_path.read_text(encoding='utf-8'))
        known_api = {a['catalog_id'] for a in apis}
        known_mcp = {r['catalog_id'] for r in mcp_servers}
        bad_examples = []
        for ex in examples.get('examples', []):
            record = ex.get('record')
            expected_kind = ex.get('kind')
            known = known_api if expected_kind == 'api' else known_mcp
            if record is None:
                # documented-absent example: expected to be absent, must not be fabricated
                if 'NO REAL EXAMPLE' not in ex.get('note', ''):
                    bad_examples.append('absent example missing documentation: ' + str(ex.get('label')))
                continue
            cat_id = record.get('catalog_id')
            if cat_id not in known:
                bad_examples.append(ex.get('label'))
            # label/classification honesty — the record checked must match the stated class
            if expected_kind == 'api':
                auth_class = ex['record']['auth_class']
                if ex.get('classification') == 'explicitly_anonymous' and auth_class != 'explicitly_anonymous':
                    bad_examples.append('label-vs-record mismatch: ' + str(ex.get('label')))
                if ex.get('classification') == 'required' and auth_class != 'required':
                    bad_examples.append('label-vs-record mismatch: ' + str(ex.get('label')))
                if ex.get('classification') == 'unknown' and auth_class != 'unknown':
                    bad_examples.append('label-vs-record mismatch: ' + str(ex.get('label')))
        check('examples file references real, correctly-classified records',
              not bad_examples,
              f'{bad_examples[:5]}' if bad_examples else f'{len(examples.get("examples", []))} examples all resolve')
    else:
        check('examples file present', False, 'examples file missing')

    # --- final tally --------------------------------------------------------
    passed = sum(1 for r in results if r['ok'])
    failed = sum(1 for r in results if not r['ok'])
    print()
    print('=' * 72)
    for r in results:
        mark = W if r['ok'] else F
        detail = f' — {r["detail"]}' if r['detail'] else ''
        print(f'  {mark} {r["label"]}{detail}')
    print('=' * 72)
    print(f'Tally: {passed} passed, {failed} failed out of {len(results)} checks')
    return 0 if failed == 0 else 1

if __name__ == '__main__':
    sys.exit(main())
