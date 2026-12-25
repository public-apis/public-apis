#!/usr/bin/env python3
"""
Extract the full API catalog from README.md into structured JSON/CSV.

Usage:
    python research/scripts/extract_catalog.py <README.md>

Outputs (defaults to files under research/):
    research/api-catalog/api-inventory.json
    research/api-catalog/api-inventory.csv
    research/mcp-catalog/mcp-inventory.json
    research/mcp-catalog/mcp-inventory.csv
    research/api-catalog/verification-status.json

This script is READ-ONLY with respect to the repository contents. It only reads
README.md and writes research artifacts. It does not access the network.
"""
import csv
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

LINK_RE = re.compile(r'\[(.+?)\]\((.+?)\)')

# --- Source reading -----------------------------------------------------------

def read_readme(path: Path):
    return path.read_text(encoding='utf-8')


def split_sections(readme: str):
    """Split README into the structural sections we care about."""
    mcp_start = readme.find('## MCP Servers')
    mcp_end = readme.find('## Learn more about Public APIs')
    index_start = readme.find('## Index')
    license_start = readme.find('## License')
    return {
        'mcp': readme[mcp_start:mcp_end] if mcp_start != -1 and mcp_end != -1 else '',
        'index': readme[index_start:license_start] if index_start != -1 and license_start != -1 else '',
        'api_layer': readme[readme.find('### APILayer APIs'):mcp_start] if '### APILayer APIs' in readme else '',
    }


# --- Row-level parsing --------------------------------------------------------

def split_row(line):
    """Split a Markdown table row into stripped segments (no leading/trailing pipe)."""
    if not line.startswith('|'):
        return None
    segments = line.split('|')
    # First and last elements are empty-ish due to the leading/trailing pipe
    segments = [s.strip() for s in segments]
    if segments and segments[0] == '':
        segments = segments[1:]
    if segments and segments[-1] == '':
        segments = segments[:-1]
    return segments



def clean_field(value):
    """Normalize a README cell value: trim whitespace and strip surrounding
    backticks. The raw source value is preserved separately in the *_raw fields.
    Returns ``None`` for empty/missing values (never fabricates data)."""
    if value is None:
        return None
    v = str(value).strip()
    if v == '':
        return None
    return re.sub(r'`', '', v).strip()

def parse_api_row(line, line_number, category, section_kind):
    segments = split_row(line)
    if segments is None:
        return None
    if section_kind == 'apilayer':
        # API | Description | Call this API
        if len(segments) < 3:
            return None
        raw_title, description, call_this_api = segments[0], segments[1], segments[2]
        title_match = LINK_RE.match(raw_title)
        if not title_match:
            return None
        api = {
            'name': title_match.group(1).strip(),
            'url': title_match.group(2).strip(),
            'description': description.strip(),
            'auth': None,
            'https': None,
            'cors': None,
            'call_this_api_url': call_this_api if '](' in call_this_api else None,
            'section': 'APILayer APIs',
            'line': line_number,
            'category': category,
            'auth_raw': None,
            'https_raw': None,
            'cors_raw': None,
        }
        return api
    # Standard API row: API | Description | Auth | HTTPS | CORS
    if len(segments) < 5:
        return None
    raw_title, description, auth, https, cors = segments[:5]
    title_match = LINK_RE.match(raw_title)
    if not title_match:
        return None
    api = {
        'name': title_match.group(1).strip(),
        'url': title_match.group(2).strip(),
        'description': description.strip(),
        'auth': clean_field(auth),
        'https': clean_field(https),
        'cors': clean_field(cors),
        'section': category,
        'category': category,
        'line': line_number,
        'auth_raw': auth.strip(),
        'https_raw': https.strip(),
        'cors_raw': cors.strip(),
    }
    return api


def parse_mcp_row(line, line_number):
    segments = split_row(line)
    if segments is None:
        return None
    if len(segments) < 5:
        return None
    raw_title, description, auth, transport, install = segments[:5]
    title_match = LINK_RE.match(raw_title)
    if not title_match:
        return None
    install_links = LINK_RE.findall(install)
    install_urls = [u for _, u in install_links]
    return {
        'name': title_match.group(1).strip(),
        'url': title_match.group(2).strip(),
        'description': description.strip(),
        'auth': clean_field(auth),
        'transport': clean_field(transport),
        'install': install.strip(),
        'install_urls': install_urls,
        'line': line_number,
    }


# --- Categories -----------------------------------------------------------------

def extract_api_catalog(readme: str):
    sections = split_sections(readme)
    index_text = sections['index']

    # Parse the Index list (names in order)
    index_entries = []
    in_index = False
    for line in readme.splitlines():
        if line.strip() == '## Index':
            in_index = True
            continue
        if in_index:
            if line.startswith('### '):
                in_index = False  # leaving index section (index list is above categories)
                break
            m = re.match(r'\*\s\[(.+?)\]\(#(.+?)\)', line.strip())
            if m:
                index_entries.append({'name': m.group(1), 'anchor': m.group(2)})

    # Parse main category sections from the index text
    current_category = None
    entries = []
    for i, line in enumerate(readme.splitlines()):
        stripped = line.strip()
        if stripped.startswith('### '):
            current_category = stripped[4:].strip()
            continue
        if current_category and stripped.startswith('| ') and not stripped.startswith('|:---'):
            if stripped.lower().startswith('| api'):
                continue
            row = parse_api_row(line, i + 1, current_category, 'standard')
            if row and row['name'] and row.get('url', '').startswith('http'):
                entries.append(row)
        elif current_category == 'APILayer APIs':
            pass

    # Parse APILayer section separately (3-column format)
    apilayer_start = readme.find('### APILayer APIs')
    apilayer_end = readme.find('## MCP Servers')
    apilayer_lines = readme[apilayer_start:apilayer_end].splitlines()
    apilayer_entries = []
    for i, line in enumerate(apilayer_lines):
        stripped = line.strip()
        if not stripped.startswith('| ') or stripped.startswith('|:---') or stripped.lower().startswith('| api'):
            continue
        row = parse_api_row(line, i + 1, 'APILayer APIs', 'apilayer')
        if row and row['name'] and row.get('url', '').startswith('http'):
            apilayer_entries.append(row)

    # Remove the APILayer section from the standard parse by filtering it out
    # (the standard parse iterates the whole file; filter by section)
    entries = [r for r in entries if r['section'] != 'APILayer APIs']

    all_api_entries = apilayer_entries + entries

    return {
        'index_entries': index_entries,
        'apilayer_entries': apilayer_entries,
        'standard_entries': entries,
        'all': all_api_entries,
    }


def extract_mcp_catalog(readme: str):
    sections = split_sections(readme)
    mcp_text = sections['mcp']
    entries = []
    for i, line in enumerate(mcp_text.splitlines()):
        stripped = line.strip()
        if not stripped.startswith('| ') or stripped.startswith('|:---') or stripped.lower().startswith('| name'):
            continue
        row = parse_mcp_row(line, i + 1)
        if row and row['name'] and row['url'].startswith('http'):
            entries.append(row)
    return entries


# --- IDs and stats --------------------------------------------------------------

def build_ids(entries, prefix):
    seen = {}
    id_by_name = {}
    for idx, e in enumerate(entries):
        slug = re.sub(r'[^a-z0-9]+', '-', e['name'].lower()).strip('-')
        key = (e['name'], e.get('url', ''))
        if key in seen:
            seen[key] += 1
            slug = f"{slug}-{seen[key]}"
        else:
            seen[key] = 1
        e['id'] = f"{prefix}-{idx + 1:04d}-{slug}"
        id_by_name[e['name']] = e['id']
    return entries


def main():
    readme_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('README.md')
    out_dir = Path('research')
    readme = read_readme(readme_path)

    api_data = extract_api_catalog(readme)
    mcp_entries = extract_mcp_catalog(readme)

    api_entries = api_data['all']
    build_ids(api_entries, 'api')
    build_ids(mcp_entries, 'mcp')

    # --- JSON: API inventory --------------------------------------------------
    api_inventory = {
        'schema_version': '1.0',
        'generated_at': datetime.now(timezone.utc).isoformat(),
        'source': 'README.md',
        'source_url': 'https://github.com/public-apis/public-apis',
        'counts': {
            'total_entries': len(api_entries),
            'apilayer_featured': len(api_data['apilayer_entries']),
            'main_categories': len({e['category'] for e in api_data['standard_entries']}),
            'index_categories': len(api_data['index_entries']),
            'unique_names': len({e['name'] for e in api_entries}),
        },
        'categories': [],
        'entries': api_entries,
    }

    # Per-category breakdown
    cat_map = {}
    for e in api_data['standard_entries']:
        cat_map.setdefault(e['category'], []).append(e)
    for cat, rows in cat_map.items():
        api_inventory['categories'].append({
            'name': cat,
            'entry_count': len(rows),
            'unique_names': len({r['name'] for r in rows}),
            'auth_values': sorted({r['auth'] for r in rows}),
            'https_values': sorted({r['https'] for r in rows}),
            'cors_values': sorted({r['cors'] for r in rows}),
        })

    api_inventory['categories'].sort(key=lambda c: c['name'])

    # Duplicate names across categories
    name_counts = {}
    for e in api_entries:
        name_counts.setdefault(e['name'], 0)
        name_counts[e['name']] += 1
    api_inventory['duplicate_names'] = {n: c for n, c in name_counts.items() if c > 1}

    out_api_json = out_dir / 'api-catalog' / 'api-inventory.json'
    out_api_json.parent.mkdir(parents=True, exist_ok=True)
    out_api_json.write_text(json.dumps(api_inventory, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')

    # --- CSV: API inventory ----------------------------------------------------
    out_api_csv = out_dir / 'api-catalog' / 'api-inventory.csv'
    with out_api_csv.open('w', newline='', encoding='utf-8') as fh:
        writer = csv.DictWriter(fh, fieldnames=[
            'id', 'name', 'url', 'description', 'section', 'category',
            'auth', 'https', 'cors', 'line',
        ], quoting=csv.QUOTE_MINIMAL, lineterminator='\n')
        writer.writeheader()
        for e in api_entries:
            writer.writerow({
                'id': e['id'],
                'name': e['name'],
                'url': e['url'],
                'description': e['description'],
                'section': e['section'],
                'category': e['category'],
                'auth': e['auth'] or '',
                'https': e['https'] or '',
                'cors': e['cors'] or '',
                'line': e['line'],
            })

    # --- JSON: MCP inventory ---------------------------------------------------
    mcp_inventory = {
        'schema_version': '1.0',
        'generated_at': datetime.now(timezone.utc).isoformat(),
        'source': 'README.md',
        'source_url': 'https://github.com/public-apis/public-apis',
        'count': len(mcp_entries),
        'entries': mcp_entries,
    }
    out_mcp_json = out_dir / 'mcp-catalog' / 'mcp-inventory.json'
    out_mcp_json.parent.mkdir(parents=True, exist_ok=True)
    out_mcp_json.write_text(json.dumps(mcp_inventory, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')

    # --- CSV: MCP inventory ----------------------------------------------------
    out_mcp_csv = out_dir / 'mcp-catalog' / 'mcp-inventory.csv'
    with out_mcp_csv.open('w', newline='', encoding='utf-8') as fh:
        writer = csv.DictWriter(fh, fieldnames=[
            'id', 'name', 'url', 'description', 'auth', 'transport', 'install', 'install_urls', 'line',
        ], quoting=csv.QUOTE_MINIMAL, lineterminator='\n')
        writer.writeheader()
        for e in mcp_entries:
            writer.writerow({
                'id': e['id'],
                'name': e['name'],
                'url': e['url'],
                'description': e['description'],
                'auth': e['auth'] or '',
                'transport': e['transport'] or '',
                'install': e['install'] or '',
                'install_urls': ' · '.join(e.get('install_urls', [])),
                'line': e['line'],
            })

    # --- verification-status.json ----------------------------------------------
    verification_status = {
        'schema_version': '1.0',
        'generated_at': datetime.now(timezone.utc).isoformat(),
        'source': 'README.md',
        'methodology': {
            'verification_date': '2026-12-25',
            'note': 'Catalog entries are listed in the upstream README; none have been personally verified for liveness by this research process. Status values below reflect structural parsing only.',
            'verification_method': 'Structural parse of README.md (no network calls)',
        },
        'api': {
            'total_listed_entries': len(api_entries),
            'unique_names': api_inventory['counts']['unique_names'],
            'duplicate_named_entries': len(api_inventory['duplicate_names']),
            'categories_indexed': api_inventory['counts']['index_categories'],
            'api_layer_featured_entries': len(api_data['apilayer_entries']),
            # Distinguish three groups explicitly (null is never anonymous):
            #   authentication required: a recognized auth value other than "No"
            #   explicitly anonymous:    auth == "No"
            #   unknown:                 auth == null (e.g. APILayer featured rows)
            'entries_authentication_required': sum(1 for e in api_entries if e['auth'] not in (None, 'No')),
            'entries_explicitly_anonymous': sum(1 for e in api_entries if e['auth'] == 'No'),
            'entries_unknown_auth': sum(1 for e in api_entries if e['auth'] is None),
            'https_yes': sum(1 for e in api_entries if e['https'] == 'Yes'),
            'https_no': sum(1 for e in api_entries if e['https'] == 'No'),
            'cors_yes': sum(1 for e in api_entries if e['cors'] == 'Yes'),
            'cors_no': sum(1 for e in api_entries if e['cors'] == 'No'),
            'cors_unknown': sum(1 for e in api_entries if e['cors'] == 'Unknown'),
        },
        'mcp': {
            'total_listed_entries': len(mcp_entries),
            'entries_authentication_required': sum(1 for e in mcp_entries if e['auth'] not in (None, 'No')),
            'entries_explicitly_anonymous': sum(1 for e in mcp_entries if e['auth'] == 'No'),
            'entries_unknown_auth': sum(1 for e in mcp_entries if e['auth'] is None),
            'transports': sorted({t.strip() for e in mcp_entries for t in e['transport'].split(',')}),
            'transport_values': sorted({e['transport'] for e in mcp_entries}),
        },
    }
    out_status_json = out_dir / 'api-catalog' / 'verification-status.json'
    out_status_json.write_text(json.dumps(verification_status, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')

    print(f"API entries extracted: {len(api_entries)}")
    print(f"  - standard category entries: {len(api_data['standard_entries'])}")
    print(f"  - APILayer featured entries: {len(api_data['apilayer_entries'])}")
    print(f"  - unique names: {api_inventory['counts']['unique_names']}")
    print(f"  - categories in index: {len(api_data['index_entries'])}")
    print(f"MCP entries extracted: {len(mcp_entries)}")
    print(f"Wrote: {out_api_json}")
    print(f"Wrote: {out_api_csv}")
    print(f"Wrote: {out_mcp_json}")
    print(f"Wrote: {out_mcp_csv}")
    print(f"Wrote: {out_status_json}")


if __name__ == '__main__':
    main()
