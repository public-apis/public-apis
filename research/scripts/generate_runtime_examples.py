#!/usr/bin/env python3
"""
generate_runtime_examples.py — representative runtime bundle examples.

Mission ARENA-PUBLIC-API-RUNTIME-CATALOG-PREPARATION-001.

Picks real records from the generated runtime bundle that represent every
important classification. Records are never fabricated or edited; each
example is a copy of an actual bundle record. Classifications with no real
example (e.g. verified executable APIs, streamable_http MCP servers) are
documented explicitly as absent — never invented.

Usage:
    python3 research/scripts/generate_runtime_examples.py
"""

import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
BUNDLE = REPO_ROOT / 'research' / 'arena-integration' / 'public-apis-runtime-bundle.json'
OUTPUT = REPO_ROOT / 'research' / 'arena-integration' / 'runtime-bundle-examples.json'

def find(apis, mcp_servers, predicate):
    for a in apis:
        if predicate(a, 'api'):
            return a
    for r in mcp_servers:
        if predicate(r, 'mcp'):
            return r
    return None

def example_entry(label, classification, kind, record, note):
    return {
        'label': label,
        'classification': classification,
        'kind': kind,
        'note': note,
        'record': record,
    }

def main():
    bundle = json.loads(BUNDLE.read_text(encoding='utf-8'))
    apis = bundle['apis']
    mcps = bundle['mcp_servers']

    examples = []

    def add_api(label, classification, predicate, note):
        record = next((a for a in apis if predicate(a)), None)
        if record:
            examples.append(example_entry(label, classification, 'api', record, note))
        else:
            examples.append({'label': label, 'classification': classification, 'kind': 'api',
                             'note': f'NO REAL EXAMPLE EXISTS in this bundle — do not fabricate one. {note}',
                             'record': None})

    def add_mcp(label, classification, predicate, note):
        record = next((r for r in mcps if predicate(r)), None)
        if record:
            examples.append(example_entry(label, classification, 'mcp', record, note))
        else:
            examples.append({'label': label, 'classification': classification, 'kind': 'mcp',
                             'note': f'NO REAL EXAMPLE EXISTS in this bundle — do not fabricate one. {note}',
                             'record': None})

    # --- REST API classifications ---
    add_api('explicitly anonymous API (auth == "No")',
            'explicitly_anonymous',
            lambda a: a['auth_class'] == 'explicitly_anonymous',
            'auth=No; source claim; not live-verified.')
    add_api('API-key required API',
            'required',
            lambda a: a['auth_class'] == 'required' and a['auth_mechanism'] == 'apiKey',
            'auth=apiKey; authentication is required per source; credential placement not documented.')
    add_api('OAuth required API',
            'required',
            lambda a: a['auth_class'] == 'required' and a['auth_mechanism'] == 'OAuth',
            'auth=OAuth; source claim; no OAuth flow definition exists in the source.')
    add_api('X-Mashape-Key required API',
            'required',
            lambda a: a['auth_class'] == 'required' and a['auth_mechanism'] == 'X-Mashape-Key',
            'auth=X-Mashape-Key; source claim.')
    add_api('User-Agent required API',
            'required',
            lambda a: a['auth_class'] == 'required' and a['auth_mechanism'] == 'User-Agent',
            'auth=User-Agent; source claim.')
    add_api('unknown-auth API (null auth — APILayer featured row)',
            'unknown',
            lambda a: a['auth_class'] == 'unknown',
            'auth=null; null is NEVER treated as anonymous.')
    add_api('catalog_only API (browseable, no verified endpoint)',
            'catalog_only',
            lambda a: a['execution_readiness'] == 'catalog_only',
            'listed in the source; browseable; unverified.')
    add_api('verified executable API (verified endpoint definition)',
            'anonymous_executable',
            lambda a: a['execution_readiness'] in ('anonymous_executable', 'api_key_executable', 'oauth_executable'),
            'NO real record in this bundle meets the verified-endpoint criteria; execution readiness without a verified definition is intentionally not claimed.')

    # --- MCP classifications ---
    add_mcp('MCP stdio server',
            'stdio',
            lambda r: 'stdio' in r['claimed_transports'] and 'unknown' not in r['claimed_transports'],
            'source transport label: stdio; claimed only, never verified.')
    add_mcp('MCP stdio + HTTP server (HTTP part unverified)',
            'stdio+unknown',
            lambda r: 'stdio' in r['claimed_transports'] and 'unknown' in r['claimed_transports'],
            'source transport label "stdio, HTTP"; HTTP part never relabelled as Streamable HTTP.')
    add_mcp('MCP HTTP-label server (not classified as Streamable HTTP)',
            'unknown',
            lambda r: r['provenance']['transport_raw'].strip().lower() == 'http',
            'source transport label "HTTP"; unclassified and never equated to REST or Streamable HTTP.')
    add_mcp('MCP apiKey server',
            'required',
            lambda r: r['auth_class'] == 'required' and r['auth_mechanism'] == 'apiKey',
            'source lists MCP server with apiKey auth.')
    add_mcp('MCP OAuth server',
            'required',
            lambda r: r['auth_class'] == 'required' and r['auth_mechanism'] == 'OAuth',
            'source lists MCP server with OAuth auth.')
    add_mcp('MCP explicitly anonymous server',
            'explicitly_anonymous',
            lambda r: r['auth_class'] == 'explicitly_anonymous',
            'auth=No; source claim.')
    add_mcp('MCP streamable_http server (spec-verified Streamable HTTP)',
            'streamable_http',
            lambda r: 'streamable_http' in r['claimed_transports'],
            'NO real record in this bundle claims Streamable HTTP; do not assume an MCP HTTP label is Streamable HTTP.')
    add_mcp('MCP SSE legacy server',
            'sse_legacy',
            lambda r: 'sse_legacy' in r['claimed_transports'],
            'NO real record in this bundle claims SSE; source never evidences it.')

    out = {
        'bundle_version': bundle['bundle_version'],
        'catalog_version': bundle['catalog_version'],
        'description': (
            'Representative examples for every important classification. Every example record is a '
            'verbatim copy of an actual bundle record (catalog_id preserved). Classifications with no '
            'real record are documented explicitly as absent — never fabricated.'
        ),
        'bundle_checksum_sha256': bundle['bundle_checksum_sha256'],
        'examples': examples,
    }
    OUTPUT.write_text(json.dumps(out, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(f'examples written: {OUTPUT}')
    present = sum(1 for e in examples if e['record'] is not None)
    absent = sum(1 for e in examples if e['record'] is None)
    print(f'  {present} present, {absent} documented-absent')

if __name__ == '__main__':
    main()
