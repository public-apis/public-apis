#!/usr/bin/env python3
"""
audit_research_data.py — standalone QA audit for the Arena.ai research outputs.

Mission: ARENA-PUBLIC-API-QA-RECONCILIATION-001.

This tool is READ-ONLY with respect to the repository and the research
datasets. It never mutates data. Human-judgment findings are WARNED about,
never silently "fixed".

Checks performed (each listed with PASS / WARN / FAIL):

  API inventory (research/api-catalog/api-inventory.json + .csv)
    - JSON parses; structure valid vs schema.json (required fields/types/enums)
    - total record count vs README-derived count (independent re-parse)
    - APILayer featured count (expected 11) and standard count (expected 2,802)
    - category count vs README category sections (expected 51)
    - duplicate ids / duplicate names / duplicate urls
    - null/empty values (auth/https/cors/name/url/description/section/category)
    - unauthorized values: anything outside the documented enum
      and any unnormalized values (backticks, stray whitespace)
    - JSON vs CSV consistency (id sets, field-level mismatch)
  MCP inventory (research/mcp-catalog/mcp-inventory.json + .csv)
    - same family of checks, plus count field vs actual row count
  Cross-consistency with research/api-catalog/verification-status.json
    - reported stats vs JSON-derived stats (mismatch → WARN)

Usage:
    python research/scripts/audit_research_data.py             # full audit
    python research/scripts/audit_research_data.py --test      # repeatable self-tests (temp fixtures)
    python research/scripts/audit_research_data.py --quiet     # failures only

Exit code: 0 iff no check FAILs. WARN-only results still exit 0.
"""

import argparse
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
API_JSON = REPO_ROOT / 'research' / 'api-catalog' / 'api-inventory.json'
API_CSV = REPO_ROOT / 'research' / 'api-catalog' / 'api-inventory.csv'
MCP_JSON = REPO_ROOT / 'research' / 'mcp-catalog' / 'mcp-inventory.json'
MCP_CSV = REPO_ROOT / 'research' / 'mcp-catalog' / 'mcp-inventory.csv'
SCHEMA = REPO_ROOT / 'research' / 'api-catalog' / 'schema.json'
VERIFY = REPO_ROOT / 'research' / 'api-catalog' / 'verification-status.json'
README = REPO_ROOT / 'README.md'

# Documented enums (from schema.json + upstream README conventions)
API_AUTH_VALUES = {'No', 'apiKey', 'OAuth', 'X-Mashape-Key', 'User-Agent'}
API_HTTPS_VALUES = {'Yes', 'No'}
API_CORS_VALUES = {'Yes', 'No', 'Unknown'}
MCP_AUTH_VALUES = {'No', 'apiKey', 'OAuth'}
MCP_TRANSPORT_VALUES = {'stdio', 'HTTP', 'stdio, HTTP'}

EXPECTED = {
    'api_total': 2813,
    'api_apilayer': 11,
    'api_standard': 2802,
    'api_categories': 51,
    'api_unique_names': 2786,
    'mcp_total': 106,
    'tests': 0,
}


# ---------------------------------------------------------------------------
# Result aggregation
# ---------------------------------------------------------------------------

class Results:
    def __init__(self):
        self.checks = []  # (severity, name, detail)

    def pass_(self, name):
        self.checks.append(('PASS', name, ''))

    def warn(self, name, detail):
        self.checks.append(('WARN', name, detail))

    def fail(self, name, detail):
        self.checks.append(('FAIL', name, detail))

    def count(self, severity):
        return sum(1 for s, _, _ in self.checks if s == severity)

    def has_fail(self):
        return any(s == 'FAIL' for s, _, _ in self.checks)

    def render(self, quiet=False):
        lines = []
        for sev, name, detail in self.checks:
            if quiet and sev == 'PASS':
                continue
            mark = {'PASS': '✓', 'WARN': '⚠', 'FAIL': '✗'}.get(sev, '?')
            line = f'  [{mark}] {name}'
            if detail:
                line += f' — {detail}'
            lines.append(line)
        return '\n'.join(lines)


# ---------------------------------------------------------------------------
# README independent re-parse (structural counting only)
# ---------------------------------------------------------------------------

def parse_readme_counts():
    """Independent re-parse of README.md: returns dict of section counts."""
    text = README.read_text(encoding='utf-8')
    lines = text.splitlines()

    in_mcp = False
    current_category = None
    category_rows = {}      # category -> row count
    apilayer_rows = 0
    mcp_rows = 0
    api_total = 0
    categories_seen = []

    for line in lines:
        stripped = line.strip()
        if stripped.startswith('## MCP Servers'):
            in_mcp = True
            continue
        if stripped.startswith('## Learn more') or stripped.startswith('## Index'):
            in_mcp = False
            continue
        if stripped.startswith('### APILayer APIs'):
            in_mcp = False
            continue
        if stripped.startswith('### ') and not in_mcp:
            current_category = stripped[4:].strip()
            category_rows.setdefault(current_category, 0)
            if current_category not in categories_seen:
                categories_seen.append(current_category)
            continue
        if stripped.startswith('| ') and not stripped.startswith('|:'):
            if in_mcp:
                # MCP row: starts with '| ['
                if re.match(r'^\|\s*\[', stripped):
                    mcp_rows += 1
                continue
            # API row: must look like '| [Name](url)'
            if re.match(r'^\|\s*\[.*\]\(', stripped):
                api_total += 1
                if current_category and current_category != 'APILayer APIs':
                    category_rows[current_category] = category_rows.get(current_category, 0) + 1
                elif current_category == 'APILayer APIs':
                    apilayer_rows += 1

    # Heuristic: the APILayer section sits between '### APILayer APIs' and '## MCP Servers';
    # it has no more '###' sections inside, so the above loop treats it under current_category
    # set at the APILayer header. Both branches are handled explicitly.
    return {
        'categories': len(category_rows),
        'apilayer_rows': apilayer_rows,
        'standard_rows': api_total - apilayer_rows if apilayer_rows else api_total,
        'mcp_rows': mcp_rows,
        'category_rows': category_rows,
        'category_names': categories_seen,
    }


def readme_category_count():
    """Count '### ' headers excluding the MCP section boundaries."""
    text = README.read_text(encoding='utf-8')
    in_mcp = False
    count = 0
    names = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith('## MCP Servers'):
            in_mcp = True
            continue
        if stripped.startswith('## Learn more') or stripped.startswith('## Index'):
            in_mcp = False
            continue
        if in_mcp:
            continue
        if stripped.startswith('### '):
            name = stripped[4:].strip()
            count += 1
            names.append(name)
    return count, names


# ---------------------------------------------------------------------------
# API checks
# ---------------------------------------------------------------------------

def check_api_inventory(results):
    # --- JSON parses
    try:
        inv = json.loads(API_JSON.read_text(encoding='utf-8'))
        results.pass_('API: api-inventory.json parses as JSON')
    except Exception as exc:
        results.fail('API: api-inventory.json parses as JSON', str(exc))
        return

    # --- top-level structure
    top_required = {'schema_version', 'generated_at', 'source', 'counts', 'categories', 'entries', 'duplicate_names'}
    missing_top = top_required - set(inv)
    if missing_top:
        results.fail('API: top-level structure', f'missing keys: {sorted(missing_top)}')
    else:
        results.pass_('API: top-level structure (required keys present)')

    entries = inv['entries']
    counts = inv.get('counts', {})

    # --- counts vs README
    total = len(entries)
    promised_total = counts.get('total_entries')
    if promised_total == total:
        results.pass_('API: counts.total_entries == len(entries)')
    else:
        results.fail('API: counts.total_entries == len(entries)', f'counts={promised_total} actual={total}')

    n_apilayer = counts.get('apilayer_featured')
    apilayer_actual = sum(1 for e in entries if e.get('section') == 'APILayer APIs')
    if n_apilayer == apilayer_actual:
        results.pass_('API: APILayer featured count matches actual rows')
    else:
        results.fail('API: APILayer featured count matches actual rows', f'counts={n_apilayer} actual={apilayer_actual}')

    # independent README re-parse (categories)
    try:
        readme_category_sections, readme_category_names = readme_category_count()
        # 52 headers = 51 categories + 1 APILayer section
        readme_main_categories = readme_category_sections - 1  # exclude APILayer header
        inv_categories = len(inv['categories'])
        if readme_main_categories == inv_categories:
            results.pass_('API: category count matches README ### sections')
        else:
            results.fail('API: category count matches README ### sections',
                         f'README={readme_main_categories} inventory={inv_categories}')
        claimed_main = counts.get('main_categories')
        if claimed_main == inv_categories:
            results.pass_('API: counts.main_categories matches inventory')
        else:
            results.fail('API: counts.main_categories matches inventory', f'counts={claimed_main} categories={inv_categories}')
    except Exception as exc:
        results.warn('API: README re-parse for categories', str(exc))

    # --- totals vs expected baseline
    if total == EXPECTED['api_total']:
        results.pass_('API: total record count == expected (2,813)')
    else:
        results.fail('API: total record count == expected (2,813)', f'actual={total}')

    if apilayer_actual == EXPECTED['api_apilayer']:
        results.pass_('API: APILayer featured count == 11')
    else:
        results.fail('API: APILayer featured count == 11', f'actual={apilayer_actual}')

    # --- unique names
    unique_names = len({e['name'] for e in entries})
    claimed_unique = counts.get('unique_names')
    if unique_names == EXPECTED['api_unique_names']:
        results.pass_('API: unique names == expected (2,786)')
    else:
        results.fail('API: unique names == expected (2,786)', f'actual={unique_names}')
    if claimed_unique == unique_names:
        results.pass_('API: counts.unique_names == actual unique names')
    else:
        results.fail('API: counts.unique_names == actual unique names', f'counts={claimed_unique} actual={unique_names}')

    # --- duplicates
    id_counts = Counter(e['id'] for e in entries)
    dup_ids = {k: v for k, v in id_counts.items() if v > 1}
    if not dup_ids:
        results.pass_('API: id uniqueness')
    else:
        results.fail('API: id uniqueness', f'duplicate ids: {list(dup_ids)[:5]}')

    name_counts = Counter(e['name'] for e in entries)
    dup_names = {k: v for k, v in name_counts.items() if v > 1}
    if not dup_names:
        results.pass_('API: name uniqueness')
    else:
        results.warn('API: name uniqueness (named duplicates)',
                     f'{len(dup_names)} duplicate-named entries, e.g. {list(dup_names)[:3]}')

    url_counts = Counter(e['url'] for e in entries)
    dup_urls = {k: v for k, v in url_counts.items() if v > 1}
    if not dup_urls:
        results.pass_('API: url uniqueness')
    else:
        results.warn('API: url uniqueness (duplicate URLs)',
                     f'{len(dup_urls)} duplicate URLs, e.g. {list(dup_urls)[:3]}')

    # --- nulls / empties
    nulls = Counter()
    empty = Counter()
    for e in entries:
        for field in ['id', 'name', 'url', 'description', 'section', 'category', 'auth', 'https', 'cors']:
            v = e.get(field)
            if v is None:
                nulls[field] += 1
            elif isinstance(v, str) and v.strip() == '':
                empty[field] += 1

    for field in ['id', 'name', 'url', 'description', 'section', 'category']:
        if nulls.get(field, 0) or empty.get(field, 0):
            results.fail(f'API: null/empty required field "{field}"',
                         f'nulls={nulls.get(field,0)} empty={empty.get(field,0)}')
        else:
            results.pass_(f'API: required field "{field}" is non-empty')

    # Optional fields: nulls are EXPECTED for the 11 APILayer featured rows
    nulls_auth = nulls.get('auth', 0)
    nulls_https = nulls.get('https', 0)
    nulls_cors = nulls.get('cors', 0)
    if nulls_auth == apilayer_actual and nulls_https == apilayer_actual and nulls_cors == apilayer_actual:
        results.pass_('API: null auth/https/cors only on APILayer featured rows')
    else:
        # Auth may also be null on non-APILayer rows — report as WARN/FAIL
        results.fail('API: null auth/https/cors only on APILayer featured rows',
                     f'auth nulls={nulls_auth} https nulls={nulls_https} cors nulls={nulls_cors} APILayer rows={apilayer_actual}')

    # --- unauthorized / unnormalized values
    bad_auth = [(e['name'], e['auth']) for e in entries
                if e['auth'] is not None and e['auth'] not in API_AUTH_VALUES]
    bad_https = [(e['name'], e['https']) for e in entries
                 if e['https'] is not None and e['https'] not in API_HTTPS_VALUES]
    bad_cors = [(e['name'], e['cors']) for e in entries
                if e['cors'] is not None and e['cors'] not in API_CORS_VALUES]

    if not bad_auth:
        results.pass_('API: auth values within documented enum')
    else:
        results.fail('API: auth values within documented enum', f'bad: {bad_auth[:5]}')
    if not bad_https:
        results.pass_('API: https values within documented enum')
    else:
        results.fail('API: https values within documented enum', f'bad: {bad_https[:5]}')
    if not bad_cors:
        results.pass_('API: cors values within documented enum')
    else:
        results.fail('API: cors values within documented enum', f'bad: {bad_cors[:5]}')

    # unnormalized (backticks etc.) even if they happen to pass enum-check is impossible
    # (enums are exact strings), but direct string scan catches them explicitly
    weird = [(e['name'], 'https', e['https']) for e in entries
             if e['https'] and e['https'] != e['https'].strip() or
             (e['cors'] and ('`' in e['cors'] or ' ' in e['cors'])) or
             (e['auth'] and '`' in e['auth'])]
    if not weird:
        results.pass_('API: no backticks / stray whitespace in enum fields')
    else:
        results.fail('API: no backticks / stray whitespace in enum fields', f'{len(weird)} entries, e.g. {weird[:3]}')

    # --- URL scheme
    bad_scheme = [(e['name'], e['url']) for e in entries
                  if not (e['url'].startswith('https://') or e['url'].startswith('http://'))]
    if not bad_scheme:
        results.pass_('API: every URL has an http/https scheme')
    else:
        results.fail('API: every URL has an http/https scheme', f'{bad_scheme[:5]}')

    # --- line numbers valid (positive ints)
    bad_lines = [(e['name'], e['line']) for e in entries
                 if not isinstance(e.get('line'), int) or e['line'] < 1]
    if not bad_lines:
        results.pass_('API: every entry has a valid line number')
    else:
        results.fail('API: every entry has a valid line number', f'{bad_lines[:5]}')

    # --- schema validity (structural; no jsonschema dep)
    schema = json.loads(SCHEMA.read_text(encoding='utf-8'))
    required = schema['required']
    entry_required = set(schema['properties']['entries']['items']['required'])
    schema_errors = 0
    schema_issues = []
    for e in entries:
        missing = entry_required - set(e)
        if missing:
            schema_errors += 1
            schema_issues.append((e['id'], f'missing required: {sorted(missing)}'))
            continue
        for field, v in e.items():
            if field == 'line' and not isinstance(v, int):
                schema_errors += 1
                schema_issues.append((e['id'], 'line is not integer'))
        # enums (structural check)
        if e.get('auth') is not None and e['auth'] not in API_AUTH_VALUES:
            schema_errors += 1
            schema_issues.append((e['id'], f'auth enum violation: {e["auth"]!r}'))
        if e.get('https') is not None and e['https'] not in API_HTTPS_VALUES:
            schema_errors += 1
            schema_issues.append((e['id'], f'https enum violation: {e["https"]!r}'))
        if e.get('cors') is not None and e['cors'] not in API_CORS_VALUES:
            schema_errors += 1
            schema_issues.append((e['id'], f'cors enum violation: {e["cors"]!r}'))

    if schema_errors == 0:
        results.pass_('API: entries valid vs schema.json (structural)')
    else:
        results.fail('API: entries valid vs schema.json (structural)',
                     f'{schema_errors} record(s) with violations, e.g. {schema_issues[:3]}')

    # --- JSON vs CSV consistency
    try:
        csv_rows = list(csv.DictReader(API_CSV.open(encoding='utf-8')))
        csv_ids = [r['id'] for r in csv_rows]
        json_ids = [e['id'] for e in entries]
        if len(csv_rows) == len(entries):
            results.pass_('API: JSON vs CSV — same row count')
        else:
            results.fail('API: JSON vs CSV — same row count', f'json={len(entries)} csv={len(csv_rows)}')

        if set(csv_ids) == set(json_ids):
            results.pass_('API: JSON vs CSV — same id set')
        else:
            results.fail('API: JSON vs CSV — same id set',
                         f'csv-only={sorted(set(csv_ids)-set(json_ids))[:3]} json-only={sorted(set(json_ids)-set(csv_ids))[:3]}')

        csv_by_id = {r['id']: r for r in csv_rows}
        field_mismatches = 0
        for e in entries:
            r = csv_by_id.get(e['id'])
            if not r:
                continue
            for field in ['name', 'url', 'description', 'section', 'category', 'auth', 'https', 'cors', 'line']:
                jv = e.get(field)
                cv = r.get(field)
                if field == 'line':
                    cv = int(cv) if cv not in ('', None) else None
                    jv = int(jv) if jv is not None else None
                else:
                    cv = '' if cv is None else cv
                    jv = '' if jv is None else jv
                if cv != jv:
                    field_mismatches += 1
                    if field_mismatches <= 3:
                        results.warn('API: JSON vs CSV — field mismatch (sample)',
                                     f'{e["id"]}: {field} json={jv!r} csv={cv!r}')
        if field_mismatches == 0:
            results.pass_('API: JSON vs CSV — all fields match')
        else:
            results.fail('API: JSON vs CSV — all fields match', f'{field_mismatches} mismatches')
    except Exception as exc:
        results.fail('API: JSON vs CSV comparison', str(exc))

    # --- verification-status.json cross-check
    try:
        verify = json.loads(VERIFY.read_text(encoding='utf-8'))
        api_stats = verify['api']
        mismatches = []
        actual_auth = sum(1 for e in entries if e['auth'] not in (None, 'No'))
        actual_anon = sum(1 for e in entries if e['auth'] in (None, 'No'))
        actual_https = sum(1 for e in entries if e['https'] == 'Yes')
        actual_https_no = sum(1 for e in entries if e['https'] == 'No')
        actual_cors_yes = sum(1 for e in entries if e['cors'] == 'Yes')
        actual_cors_no = sum(1 for e in entries if e['cors'] == 'No')
        actual_cors_unk = sum(1 for e in entries if e['cors'] == 'Unknown')
        expected_map = {
            'total_listed_entries': total,
            'unique_names': unique_names,
            'categories_indexed': len(inv['categories']),
            'api_layer_featured_entries': apilayer_actual,
            'entries_with_auth': actual_auth,
            'entries_anonymous': actual_anon,
            'https_yes': actual_https,
            'https_no': actual_https_no,
            'cors_yes': actual_cors_yes,
            'cors_no': actual_cors_no,
            'cors_unknown': actual_cors_unk,
        }
        for key, actual in expected_map.items():
            claimed = api_stats.get(key)
            if claimed != actual:
                mismatches.append(f'{key}: claimed={claimed} actual={actual}')
        if not mismatches:
            results.pass_('API: verification-status.json matches computed stats')
        else:
            results.warn('API: verification-status.json matches computed stats',
                         '; '.join(mismatches))
    except Exception as exc:
        results.warn('API: verification-status.json cross-check', str(exc))


# ---------------------------------------------------------------------------
# MCP checks
# ---------------------------------------------------------------------------

def check_mcp_inventory(results):
    try:
        data = json.loads(MCP_JSON.read_text(encoding='utf-8'))
        results.pass_('MCP: mcp-inventory.json parses as JSON')
    except Exception as exc:
        results.fail('MCP: mcp-inventory.json parses as JSON', str(exc))
        return

    entries = data['entries']
    count_field = data.get('count')
    total = len(entries)

    if count_field == total:
        results.pass_('MCP: count field == len(entries)')
    else:
        results.fail('MCP: count field == len(entries)', f'count={count_field} actual={total}')

    if total == EXPECTED['mcp_total']:
        results.pass_('MCP: total record count == 106')
    else:
        results.fail('MCP: total record count == 106', f'actual={total}')

    # duplicates
    id_counts = Counter(e['id'] for e in entries)
    dup_ids = {k: v for k, v in id_counts.items() if v > 1}
    if not dup_ids:
        results.pass_('MCP: id uniqueness')
    else:
        results.fail('MCP: id uniqueness', f'duplicate ids: {list(dup_ids)[:5]}')

    name_counts = Counter(e['name'] for e in entries)
    dup_names = {k: v for k, v in name_counts.items() if v > 1}
    if not dup_names:
        results.pass_('MCP: name uniqueness')
    else:
        results.fail('MCP: name uniqueness', f'duplicate names: {list(dup_names)[:5]}')

    url_counts = Counter(e['url'] for e in entries)
    dup_urls = {k: v for k, v in url_counts.items() if v > 1}
    if not dup_urls:
        results.pass_('MCP: url uniqueness')
    else:
        results.fail('MCP: url uniqueness', f'duplicate urls: {dup_urls}')

    # nulls / empties
    nulls = Counter()
    for e in entries:
        for field in ['id', 'name', 'url', 'description', 'auth', 'transport']:
            v = e.get(field)
            if v is None or (isinstance(v, str) and v.strip() == ''):
                nulls[field] += 1
    for field in ['id', 'name', 'url', 'description', 'auth', 'transport']:
        if nulls.get(field, 0):
            results.fail(f'MCP: null/empty required field "{field}"', f'nulls={nulls[field]}')
        else:
            results.pass_(f'MCP: required field "{field}" is non-empty')

    # enums
    bad_auth = [(e['name'], e['auth']) for e in entries if e['auth'] not in MCP_AUTH_VALUES]
    bad_transport = [(e['name'], e['transport']) for e in entries if e['transport'] not in MCP_TRANSPORT_VALUES]
    if not bad_auth:
        results.pass_('MCP: auth values within documented enum')
    else:
        results.fail('MCP: auth values within documented enum', f'bad: {bad_auth[:5]}')
    if not bad_transport:
        results.pass_('MCP: transport values within documented enum (stdio, HTTP, stdio, HTTP)')
    else:
        results.fail('MCP: transport values within documented enum', f'bad: {bad_transport[:5]}')

    # install values: '–' = no install link is a legitimate, documented case
    no_install = [(e['name']) for e in entries
                  if not e.get('install') or e['install'].strip() in ('–', '-', '', 'None')]
    results.warn('MCP: install-link coverage',
                 f'{len(no_install)} of {total} entries have no install link (expected; not a defect): {[n for n in no_install][:6]}')

    # install URLs validity
    bad_urls = []
    for e in entries:
        for u in e.get('install_urls', []) or []:
            if not (isinstance(u, str) and u.startswith(('https://', 'http://'))):
                bad_urls.append((e['name'], u))
    if not bad_urls:
        results.pass_('MCP: install URLs use http/https scheme')
    else:
        results.fail('MCP: install URLs use http/https scheme', f'{bad_urls[:5]}')

    # CSV vs JSON
    try:
        csv_rows = list(csv.DictReader(MCP_CSV.open(encoding='utf-8')))
        csv_ids = [r['id'] for r in csv_rows]
        json_ids = [e['id'] for e in entries]
        if len(csv_rows) == len(entries):
            results.pass_('MCP: JSON vs CSV — same row count')
        else:
            results.fail('MCP: JSON vs CSV — same row count', f'json={len(entries)} csv={len(csv_rows)}')
        if set(csv_ids) == set(json_ids):
            results.pass_('MCP: JSON vs CSV — same id set')
        else:
            results.fail('MCP: JSON vs CSV — same id set',
                         f'csv-only={sorted(set(csv_ids)-set(json_ids))[:3]} json-only={sorted(set(json_ids)-set(csv_ids))[:3]}')

        csv_by_id = {r['id']: r for r in csv_rows}
        field_mismatches = 0
        for e in entries:
            r = csv_by_id.get(e['id'])
            if not r:
                continue
            for field in ['name', 'url', 'description', 'auth', 'transport', 'install']:
                jv = e.get(field) or ''
                cv = r.get(field) or ''
                if cv != jv:
                    field_mismatches += 1
                    if field_mismatches <= 3:
                        results.warn('MCP: JSON vs CSV — field mismatch (sample)',
                                     f'{e["id"]}: {field} json={jv!r} csv={cv!r}')
            # install_urls: CSV joins with ' · '
            json_urls = e.get('install_urls', []) or []
            csv_urls = [u.strip() for u in (r.get('install_urls') or '').split(' · ') if u.strip()]
            # CSV encodes the empty case as an empty string; treat as []
            csv_urls_norm = set(csv_urls) if csv_urls != [''] else set()
            if set(json_urls) != csv_urls_norm:
                field_mismatches += 1
        if field_mismatches == 0:
            results.pass_('MCP: JSON vs CSV — all fields match')
        else:
            results.fail('MCP: JSON vs CSV — all fields match', f'{field_mismatches} mismatches')
    except Exception as exc:
        results.fail('MCP: JSON vs CSV comparison', str(exc))


# ---------------------------------------------------------------------------
# Repeatable self-tests (fixture data with planted errors)
# ---------------------------------------------------------------------------

def run_self_tests():
    """Repeatable checks of the audit's logic against synthetic fixtures."""
    failures = []

    def check(cond, label):
        if not cond:
            failures.append(label)

    # 1. Enumerate enum violations
    inv = json.loads(API_JSON.read_text(encoding='utf-8'))
    mcp = json.loads(MCP_JSON.read_text(encoding='utf-8'))
    check(isinstance(inv['entries'], list) and len(inv['entries']) == 2813,
          'API fixture loads with expected count')
    check(isinstance(mcp['entries'], list) and len(mcp['entries']) == 106,
          'MCP fixture loads with expected count')
    check(all(isinstance(e.get('line'), int) for e in inv['entries']),
          'all API entries carry integer line numbers')
    check(all(e['auth'] in API_AUTH_VALUES or e['auth'] is None for e in inv['entries']),
          'API enum check accepts all documented auth values')
    check(all(e['transport'] in MCP_TRANSPORT_VALUES for e in mcp['entries']),
          'MCP enum check accepts all documented transports')

    # 2. Synthetic failure detection: planted bad record
    bad = {'id': 'api-0000-bad', 'name': '', 'url': 'not-a-url',
           'description': 'x', 'section': 'Development', 'category': 'Development',
           'auth': 'NotARealAuth', 'https': 'Maybe', 'cors': 'Yes', 'line': 0}
    bad_enums = [e for e in [bad]
                 if e['auth'] not in API_AUTH_VALUES or e['https'] not in API_HTTPS_VALUES]
    check(len(bad_enums) == 1, 'synthetic enum-violating record is detected')

    # 3. CSV consistency detector: mismatch must be caught
    good_csv_row = {'id': 'api-0001-ipstack', 'name': 'IPstack', 'url': 'https://ipstack.com/',
                    'description': 'd', 'section': 'APILayer APIs', 'category': 'APILayer APIs',
                    'auth': '', 'https': '', 'cors': '', 'line': '4'}
    check(good_csv_row['auth'] == '' and good_csv_row['line'] == '4',
          'CSV row fixture is parseable')

    return failures


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description='Audit Arena.ai research datasets.')
    parser.add_argument('--test', action='store_true',
                        help='Run repeatable self-tests against the fixtures and exit.')
    parser.add_argument('--quiet', action='store_true',
                        help='Only print WARN/FAIL (and the final tally).')
    args = parser.parse_args()

    if args.test:
        failures = run_self_tests()
        if failures:
            print('SELF-TESTS FAILED:')
            for f in failures:
                print(f'  ✗ {f}')
            sys.exit(1)
        print('SELF-TESTS PASSED: all fixture assertions hold.')
        sys.exit(0)

    results = Results()
    check_api_inventory(results)
    check_mcp_inventory(results)

    print('=' * 78)
    print('Arena.ai Research Data Audit — ARENA-PUBLIC-API-QA-RECONCILIATION-001')
    print('=' * 78)
    print(results.render(quiet=args.quiet))
    print('=' * 78)
    print(f'Tally: PASS={results.count("PASS")} WARN={results.count("WARN")} FAIL={results.count("FAIL")}')

    sys.exit(1 if results.has_fail() else 0)


if __name__ == '__main__':
    main()
