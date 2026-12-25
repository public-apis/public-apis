#!/usr/bin/env python3
"""
generate_runtime_bundle.py — deterministic runtime catalog bundle generator.

Mission ARENA-PUBLIC-API-RUNTIME-CATALOG-PREPARATION-001 (Agent 2, Public APIs repo only).

Reads the research inventories and produces the normalized runtime bundle JSON
(research/arena-integration/public-apis-runtime-bundle.json).

Determinism contract:
  - Given the same source data and git HEAD, regeneration produces IDENTICAL
    bundle bytes except for the `generated_at` field (excluded from checksum).
  - The SHA-256 integrity checksum is computed over the canonical payload:
      the bundle with `generated_at` and `bundle_checksum_sha256` removed,
      serialized as UTF-8 JSON with recursively sorted keys, no whitespace,
      array order preserved (source order).
  - Independent verification: parse the bundle, delete the two excluded fields,
    canonical-serialize, SHA-256 hex, compare with `bundle_checksum_sha256`.

Usage:
    python3 research/scripts/generate_runtime_bundle.py [--output PATH] [--check]

Output is written to research/arena-integration/public-apis-runtime-bundle.json
(unless --output is given). With --check the bundle is NOT written; the script
only verifies the committed bundle against a fresh regeneration.
Exit codes: 0 ok / 2 --check output validation conflict (checksum mismatch) /
3 honesty failure: cannot build or verify the bundle honestly (shallow/limited
checkout, unresolvable data-snapshot commit, or --check target missing).
"""

import argparse
import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
API_INVENTORY = REPO_ROOT / 'research' / 'api-catalog' / 'api-inventory.json'
MCP_INVENTORY = REPO_ROOT / 'research' / 'mcp-catalog' / 'mcp-inventory.json'
DEFAULT_OUTPUT = REPO_ROOT / 'research' / 'arena-integration' / 'public-apis-runtime-bundle.json'
SCHEMA_PATH = REPO_ROOT / 'research' / 'arena-integration' / 'public-apis-runtime-bundle.schema.json'

BUNDLE_VERSION = '2.0.0'
CATALOG_VERSION = '1.0.0'
SOURCE_URL = 'https://github.com/public-apis/public-apis'
SOURCE_REPOSITORY = 'MrSalimzadeh/public-apis'
SOURCE_SCHEMA_VERSION = '1.0'

# -----------------------------------------------------------------------------
# canonical serialization (documented in the schema + changelog)
# -----------------------------------------------------------------------------

def canonical_json(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False)

def sha256_hex(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()

def canonical_payload(bundle):
    """Bundle minus the non-deterministic fields."""
    p = {k: v for k, v in bundle.items() if k not in ('generated_at', 'bundle_checksum_sha256')}
    return canonical_json(p)

def bundle_checksum(bundle):
    return sha256_hex(canonical_payload(bundle))

# -----------------------------------------------------------------------------
# helpers
# -----------------------------------------------------------------------------

def data_snapshot_commit():
    """Commit that last touched the source inventories (data-identity pin).

    Returns None when the commit cannot be honestly resolved (limited or
    shallow history, missing git metadata, or no matching history). Never
    silently substitutes the current HEAD — see `check_shallow()`.
    """
    try:
        return subprocess.check_output(
            ['git', 'log', '-1', '--format=%H', '--',
             'research/api-catalog/api-inventory.json',
             'research/mcp-catalog/mcp-inventory.json'],
            cwd=REPO_ROOT, text=True
        ).strip() or None
    except Exception:
        return None

def git_shallow():
    """True when this checkout is depth-limited / shallow."""
    try:
        out = subprocess.check_output(
            ['git', 'rev-parse', '--is-shallow-repository'], cwd=REPO_ROOT, text=True
        ).strip()
        return out.lower() == 'true'
    except Exception:
        return True  # assume limited: never silently claim full history

def git_branch():
    try:
        return subprocess.check_output(
            ['git', 'rev-parse', '--abbrev-ref', 'HEAD'], cwd=REPO_ROOT, text=True
        ).strip()
    except Exception:
        return 'unknown'

def file_sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def slugify(name):
    s = name.lower()
    s = s.replace('&', 'and')
    s = re.sub(r'[^a-z0-9]+', '-', s)
    return s.strip('-')

def source_snapshot_date(api_inventory):
    generated_at = api_inventory.get('generated_at') or ''
    # ISO 8601 (UTC) -> YYYY-MM-DD
    if len(generated_at) >= 10:
        return generated_at[:10]
    return None

def auth_class_from(auth):
    if auth is None:
        return 'unknown'
    if auth == 'No':
        return 'explicitly_anonymous'
    return 'required'

def execution_readiness_from(auth_class):
    if auth_class == 'unknown':
        return 'unknown_hold'
    return 'catalog_only'

def endpoint_spec_from(docs_url):
    return 'link_only' if docs_url else 'none'

def mcp_claimed_transports(raw):
    """Map the source transport label to claimed transport classes.

    Source labels are preserved verbatim in provenance.HTTP is never silently
    relabelled as Streamable HTTP. Only the stdio label is a clear source
    claim; anything HTTP-ish is left unclassified ('unknown').
    """
    raw_clean = (raw or '').strip()
    if raw_clean == 'stdio':
        return ['stdio']
    if raw_clean == 'SSE':
        return ['sse_legacy']
    if raw_clean == 'Streamable HTTP':
        return ['streamable_http']
    if raw_clean.lower() == 'stdio, http':
        return ['stdio', 'unknown']
    if raw_clean.lower() == 'http':
        return ['unknown']
    # Conservative: keep the source label's explicit stdio component, else unknown
    if 'stdio' in raw_clean.lower():
        return ['stdio', 'unknown']
    return ['unknown']

def transport_class_map_desc(raw):
    """Human-readable description of the mapping (preserved as provenance)."""
    return {
        'stdio': "'stdio' -> ['stdio']",
        'SSE': "'SSE' -> ['sse_legacy']",
        'Streamable HTTP': "'Streamable HTTP' -> ['streamable_http']",
        'stdio, HTTP': "'stdio, HTTP' -> ['stdio', 'unknown'] (HTTP part never relabelled as Streamable HTTP)",
        'HTTP': "'HTTP' -> ['unknown'] (never relabelled; not REST/Streamable-HTTP verified)",
    }.get(raw, f"'{raw}' -> ['unknown'] (conservative fallback)")

# -----------------------------------------------------------------------------
# builders
# -----------------------------------------------------------------------------

def build_categories(api_inventory):
    categories = []
    seen_slugs = set()
    for idx, c in enumerate(api_inventory['categories'], start=1):
        name = c['name']
        slug = slugify(name)
        if slug in seen_slugs:
            raise RuntimeError(f'category slug collision: {slug} (from {name!r})')
        seen_slugs.add(slug)
        categories.append({
            'category_id': f'cat-{slug}',
            'slug': slug,
            'display_name_en': name,
            'display_name_fa': None,
            'description': None,
            'parent_category_id': None,
            'sort_order': idx,
        })
    # APILayer featured section is a separate sponsor section, not a standard
    # category. It is included as a resolvable category so that featured rows
    # do not orphan; it is flagged via display_name/slug and sort_order.
    featured_slug = slugify('APILayer APIs')
    if featured_slug not in seen_slugs:
        categories.append({
            'category_id': f'cat-{featured_slug}',
            'slug': featured_slug,
            'display_name_en': 'APILayer APIs',
            'display_name_fa': None,
            'description': 'APILayer featured section: sponsor-listed rows (11), separate from the 51 standard categories. Not a standard API category.',
            'parent_category_id': None,
            'sort_order': len(categories) + 1,
        })
    return categories

def build_api_record(entry, category_by_name, source_url, commit):
    section = entry.get('section') or ''
    section_kind = 'apilayer' if section == 'APILayer APIs' else 'standard'
    https_value = entry.get('https')
    # Support_https mapping: Yes->true, No->false, null->null (never invent)
    supports_https = True if https_value == 'Yes' else (False if https_value == 'No' else None)
    cors_note = entry.get('cors')
    # auth normalization (honest): No -> explicitly_anonymous; recognized values
    # other than No -> required; null -> unknown
    auth = entry.get('auth')
    auth_class = auth_class_from(auth)
    readiness = execution_readiness_from(auth_class)
    docs_url = entry.get('url') or None
    endpoint_spec = endpoint_spec_from(docs_url)
    return {
        'catalog_id': entry['id'],
        'provider_id': None,
        'provider_name': None,
        'name': entry['name'],
        'description': entry.get('description') or '',
        'category_id': category_by_name.get(entry.get('category')),
        'docs_url': docs_url,
        'api_url': None,
        'homepage_url': None,
        'auth_class': auth_class,
        'auth_mechanism': auth,
        'auth_template': None,
        'execution_readiness': readiness,
        'endpoint_spec_availability': endpoint_spec,
        'endpoint_definition': None,
        'rate_limit': None,
        'license': None,
        'pricing_note': None,
        'source_url': source_url,
        'supports_https': supports_https,
        'cors_note': cors_note,
        'provenance': {
            'source_id': entry['id'],
            'source_line': entry.get('line'),
            'source_url': source_url,
            'source_section': section,
            'section_kind': section_kind,
            'raw': {
                'auth_raw': entry.get('auth_raw'),
                'https_raw': entry.get('https_raw'),
                'cors_raw': entry.get('cors_raw'),
                'call_this_api_url': entry.get('call_this_api_url'),
            },
        },
        'verification_status': 'source-listed-unverified',
        'verified_at': None,
        'confidence': 'high',
        'deprecated': None,
        'tags': [],
    }

def build_mcp_record(entry, source_url, commit):
    auth = entry.get('auth')
    auth_class = auth_class_from(auth)
    raw_transport = entry.get('transport') or ''
    claimed = mcp_claimed_transports(raw_transport)
    return {
        'catalog_id': entry['id'],
        'provider_id': None,
        'name': entry['name'],
        'description': entry.get('description') or '',
        'category_id': None,
        'source_url': source_url,
        'homepage_url': entry.get('url'),
        'mcp_compatible': True,
        'claimed_transports': claimed,
        'verified_transports': [],
        'install_metadata': {
            'install_urls': entry.get('install_urls') or [],
            'install_hint': entry.get('install'),
            'trust_level': 'untrusted-source-metadata',
        },
        'auth_class': auth_class,
        'auth_mechanism': auth,
        'auth_template': None,
        'tools_known': [],
        'verification_status': 'source-listed-unverified',
        'verified_at': None,
        'confidence': 'high',
        'deprecated': None,
        'tags': [],
        'provenance': {
            'source_id': entry['id'],
            'source_line': entry.get('line'),
            'source_url': source_url,
            'transport_raw': raw_transport,
            'transport_class_map': transport_class_map_desc(raw_transport),
        },
    }

def build_statistics(apis, mcp_servers, categories):
    api_base = {'total': len(apis), 'standard': 0, 'apilayer_featured': 0,
                'auth_class': {'required': 0, 'explicitly_anonymous': 0, 'unknown': 0},
                'auth_mechanism': {'No': 0, 'apiKey': 0, 'OAuth': 0, 'X-Mashape-Key': 0, 'User-Agent': 0, 'unknown': 0},
                'execution_readiness': {'catalog_only': 0, 'anonymous_executable': 0, 'api_key_executable': 0,
                                        'oauth_executable': 0, 'unknown_hold': 0},
                'endpoint_spec_availability': {'none': 0, 'link_only': 0, 'verified_definition': 0},
                'supports_https': {'true': 0, 'false': 0, 'null': 0},
                'cors': {'Yes': 0, 'No': 0, 'Unknown': 0, 'null': 0},
                'categories_used': 0}
    api_cat_ids = set()
    for r in apis:
        api_base['auth_class'][r['auth_class']] += 1
        if r['auth_mechanism'] is None:
            api_base['auth_mechanism']['unknown'] += 1
        else:
            api_base['auth_mechanism'][r['auth_mechanism']] += 1
        api_base['execution_readiness'][r['execution_readiness']] += 1
        api_base['endpoint_spec_availability'][r['endpoint_spec_availability']] += 1
        if r['supports_https'] is True:
            api_base['supports_https']['true'] += 1
        elif r['supports_https'] is False:
            api_base['supports_https']['false'] += 1
        else:
            api_base['supports_https']['null'] += 1
        cors = r.get('cors_note')
        api_base['cors'][cors if cors in ('Yes', 'No', 'Unknown') else 'null'] += 1
        api_cat_ids.add(r['category_id'])
        if r['provenance']['section_kind'] == 'apilayer':
            api_base['apilayer_featured'] += 1
        else:
            api_base['standard'] += 1
    api_base['categories_used'] = len(api_cat_ids)

    mcp_base = {'total': len(mcp_servers),
                'auth_class': {'required': 0, 'explicitly_anonymous': 0, 'unknown': 0},
                'auth_mechanism': {'No': 0, 'apiKey': 0, 'OAuth': 0, 'X-Mashape-Key': 0, 'User-Agent': 0, 'unknown': 0},
                'claimed_transports': {'stdio': 0, 'streamable_http': 0, 'sse_legacy': 0, 'http_rest': 0, 'unknown': 0}}
    for r in mcp_servers:
        mcp_base['auth_class'][r['auth_class']] += 1
        if r['auth_mechanism'] is None:
            mcp_base['auth_mechanism']['unknown'] += 1
        else:
            mcp_base['auth_mechanism'][r['auth_mechanism']] += 1
        for t in r['claimed_transports']:
            mcp_base['claimed_transports'][t] += 1

    return {
        'api': api_base,
        'mcp': mcp_base,
        'totals': {
            'records': len(apis) + len(mcp_servers),
            'categories': len(categories),
            'api': len(apis),
            'mcp': len(mcp_servers),
        },
    }

# -----------------------------------------------------------------------------
# main
# -----------------------------------------------------------------------------

def build_bundle():
    api_inv = json.load(open(API_INVENTORY, encoding='utf-8'))
    mcp_inv = json.load(open(MCP_INVENTORY, encoding='utf-8'))

    # Honest source-commit resolution: never silently substitute current HEAD.
    # In a depth-limited checkout the data-snapshot commit cannot be resolved,
    # and a bundle carrying a fabricated source pin would lie about its snapshot.
    if git_shallow():
        raise RuntimeError(
            'shallow/limited checkout: the data-snapshot commit cannot be resolved honestly '
            '(git history is truncated). Run with full history (e.g. actions/checkout with '
            'fetch-depth: 0, or a full clone) to build or verify the runtime bundle.'
        )
    commit = data_snapshot_commit()
    if not commit:
        raise RuntimeError(
            'data-snapshot commit could not be resolved from git history '
            '(research/api-catalog/api-inventory.json + research/mcp-catalog/mcp-inventory.json)'
        )
    ref = git_branch()
    snapshot_date = source_snapshot_date(api_inv)

    categories = build_categories(api_inv)
    cat_by_name = {c['display_name_en']: c['category_id'] for c in categories}

    apis = [build_api_record(e, cat_by_name, SOURCE_URL, commit) for e in api_inv['entries']]
    mcp_servers = [build_mcp_record(e, SOURCE_URL, commit) for e in mcp_inv['entries']]

    # integrity checks done here (fail fast, before writing anything)
    ids = [a['catalog_id'] for a in apis]
    ids_mcp = [r['catalog_id'] for r in mcp_servers]
    assert len(ids) == len(set(ids)), 'API catalog_id duplicates'
    assert len(ids_mcp) == len(set(ids_mcp)), 'MCP catalog_id duplicates'
    cat_ids = {c['category_id'] for c in categories}
    for r in apis:
        if r['category_id'] not in cat_ids:
            raise RuntimeError(f"API record {r['catalog_id']!r} references unknown category {r['category_id']!r}")

    statistics = build_statistics(apis, mcp_servers, categories)

    generated_at = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.') + f'{datetime.now(timezone.utc).microsecond:06d}Z'

    bundle = {
        'bundle_version': BUNDLE_VERSION,
        'catalog_version': CATALOG_VERSION,
        'generated_at': generated_at,
        'bundle_checksum_sha256': '',
        'entry_count': len(apis) + len(mcp_servers),
        'source': {
            'repository': SOURCE_REPOSITORY,
            'ref': ref,
            'commit': commit,
            'source_url': SOURCE_URL,
            'snapshot_date': snapshot_date,
            'source_schema_version': SOURCE_SCHEMA_VERSION,
            'artifacts': {
                'api_inventory_sha256': hashlib.sha256(API_INVENTORY.read_bytes()).hexdigest(),
                'mcp_inventory_sha256': hashlib.sha256(MCP_INVENTORY.read_bytes()).hexdigest(),
            },
        },
        'categories': categories,
        'apis': apis,
        'mcp_servers': mcp_servers,
        'statistics': statistics,
    }
    bundle['bundle_checksum_sha256'] = bundle_checksum(bundle)
    return bundle

def main():
    parser = argparse.ArgumentParser(description='Generate the runtime catalog bundle.')
    parser.add_argument('--output', default=str(DEFAULT_OUTPUT), help='Bundle output path')
    parser.add_argument('--check', action='store_true',
                        help='Do not write; verify the committed bundle against a fresh regeneration. Exit 3 on mismatch.')
    args = parser.parse_args()

    try:
        bundle = build_bundle()
    except RuntimeError as e:
        print(f'ERROR: {e}', file=sys.stderr)
        return 3
    output_path = Path(args.output)

    if args.check:
        if not output_path.exists():
            print(f'ERROR: bundle not found at {output_path}', file=sys.stderr)
            return 3
        committed = json.loads(output_path.read_text(encoding='utf-8'))
        fresh = bundle
        fresh_checksum = fresh['bundle_checksum_sha256']
        committed_checksum = committed.get('bundle_checksum_sha256')
        fresh_payload = canonical_payload(fresh)
        committed_payload = canonical_payload(committed)
        payloads_match = fresh_payload == committed_payload
        print(f'fresh checksum:    {fresh_checksum}')
        print(f'committed checksum: {committed_checksum}')
        print(f'payloads identical: {payloads_match}')
        print(f'checksums identical: {fresh_checksum == committed_checksum}')
        if committed_checksum != fresh_checksum or not payloads_match:
            return 2
        print('CHECK PASS: committed bundle reproduces from the current source snapshot')
        return 0

    # write bundle (deterministic except generated_at)
    new_bytes = json.dumps(bundle, indent=2, ensure_ascii=False) + '\n'
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(new_bytes, encoding='utf-8')
    print(f'bundle written: {output_path}')
    print(f'  records: {bundle["entry_count"]}  (apis {len(bundle["apis"])}, mcp {len(bundle["mcp_servers"])})')
    print(f'  checksum: {bundle["bundle_checksum_sha256"]}')
    print(f'  snapshot: commit={bundle["source"]["commit"]} snapshot={bundle["source"]["snapshot_date"]}')
    return 0

if __name__ == '__main__':
    sys.exit(main())
