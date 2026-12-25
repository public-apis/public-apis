# -*- coding: utf-8 -*-
"""
Link validators for the Public APIs repository.

This module provides two layers:

A. Legacy, network-capable link validation (kept for compatibility):
   find_links_in_text / find_links_in_file (from the Index section onward) /
   check_if_link_is_working / check_if_list_of_links_are_working /
   start_links_working_checker

B. Section-aware OFFLINE duplicate-link analysis:
   normalize_url / parse_readme_title_links / classify_duplicates /
   start_duplicate_links_checker

Section B is the primary gate for the repository's catalog consistency. It:
  - extracts title links from every table row in the README (APILayer featured,
    MCP, and standard API categories),
  - normalizes links with explicit documented rules,
  - distinguishes genuine duplicate links from legitimate repeated references
    (the same project listed in two categories, the APILayer featured section
    echoing a standard entry, distinct products sharing a brand/sponsor
    landing-page URL),
  - reports actionable diagnostics with line numbers and sections.

URL normalization rules (explicit):
  1. Lowercase scheme and host.
  2. Remove default ports (http: 80, https: 443).
  3. Remove trailing slashes from the path.
  4. Remove the fragment (#...).
  5. Query parameters are preserved as meaningful distinctions; tracking
     parameters (utm_*) are NOT stripped, because the sponsored/featured
     README banner deliberately uses different campaign parameters.
  6. Case-insensitive name matching is applied only within the same URL.

Duplicate classification (per URL with 2+ occurrences):
  - SAME-SECTION duplicate (2+ entries in one category with the same
    normalized name — the same product listed more than once)         -> ERROR
  - same name, different sections (dual-listed project / featured echo)       -> WARNING
  - different names across sections (distinct products sharing a
    landing-page URL, or re-listed across categories)                  -> WARNING
"""

import re
import sys
import random
from typing import List, Tuple, Dict, Optional
from urllib.parse import urlsplit, urlunsplit

import requests
from requests.models import Response


def find_links_in_text(text: str) -> List[str]:
    """Find links in a text and return a list of URLs."""

    link_pattern = re.compile(r'((?:https?://|www\d{0,3}[.]|[a-z0-9.\-]+[.][a-z]{2,4}/)(?:[^\s()<>]+|\(([^\s()<>]+|(\([^\s()<>]+\)))*\))+(?:\(([^\s()<>]+|(\([^\s()<>]+\)))*\)|[^\s`!()\[\]{};:\'\".,<>?«»“”‘’]))')

    raw_links = re.findall(link_pattern, text)

    links = [
        str(raw_link[0]) for raw_link in raw_links
    ]

    return links


def find_links_in_file(filename: str) -> List[str]:
    """Return links from the Index section onward (legacy behaviour, kept for compatibility)."""
    with open(filename, mode='r', encoding='utf-8') as file:
        readme = file.read()
        index_section = readme.find('## Index')
        if index_section == -1:
            index_section = 0
        content = readme[index_section:]

    links = find_links_in_text(content)

    return links


def check_duplicate_links(links: List[str]) -> Tuple[bool, List]:
    """Check for duplicated links.

    Returns a tuple with True or False and duplicate list.
    """

    seen = {}
    duplicates = []
    has_duplicate = False

    for link in links:
        link = link.rstrip('/')
        if link not in seen:
            seen[link] = 1
        else:
            if seen[link] == 1:
                duplicates.append(link)
            seen[link] += 1

    if duplicates:
        has_duplicate = True

    return (has_duplicate, duplicates)


def fake_user_agent() -> str:
    """Faking user agent as some hosting services block not-whitelisted UA."""

    user_agents = [
        'Mozilla/5.0 (Windows NT 6.2) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/28.0.1467.0 Safari/537.36',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_13_6) AppleWebKit/605.1.15 (KHTML, like Gecko)',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/80.0.3987.132 Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/97.0.4692.71 Safari/537.36',
    ]

    return random.choice(user_agents)


def get_host_from_link(link: str) -> str:

    host = link.split('://', 1)[1] if '://' in link else link

    # Remove routes, arguments and anchors
    if '/' in host:
        host = host.split('/', 1)[0]

    elif '?' in host:
        host = host.split('?', 1)[0]

    elif '#' in host:
        host = host.split('#', 1)[0]

    return host


def has_cloudflare_protection(resp: Response) -> bool:
    """Checks if there is any cloudflare protection in the response.

    See scripts/validate/links.py (upstream) for details.
    """

    code = resp.status_code
    server = resp.headers.get('Server') or resp.headers.get('server')
    cloudflare_flags = [
        '403 Forbidden',
        'cloudflare',
        'Cloudflare',
        'Security check',
        'Please Wait... | Cloudflare',
        'We are checking your browser...',
        'Please stand by, while we are checking your browser...',
        'Checking your browser before accessing',
        'This process is automatic.',
        'Your browser will redirect to your requested content shortly.',
        'Please allow up to 5 seconds',
        'DDoS protection by',
        'Ray ID:',
        'Cloudflare Ray ID:',
        '_cf_chl',
        '_cf_chl_opt',
        '__cf_chl_rt_tk',
        'cf-spinner-please-wait',
        'cf-spinner-redirecting'
    ]

    if code in [403, 503] and server == 'cloudflare':
        html = resp.text

        flags_found = [flag in html for flag in cloudflare_flags]
        any_flag_found = any(flags_found)

        if any_flag_found:
            return True

    return False


def check_if_link_is_working(link: str) -> Tuple[bool, str]:
    """Checks if a link is working.

    If an error is identified when the request for the link occurs,
    the return will be a tuple with the first value True and the second
    value a string containing the error message.

    If no errors are identified, the return will be a tuple with the
    first value False and the second an empty string.
    """

    has_error = False
    error_message = ''

    try:
        resp = requests.get(link, timeout=25, headers={
            'User-Agent': fake_user_agent(),
            'host': get_host_from_link(link)
        })

        code = resp.status_code

        if code >= 400 and not has_cloudflare_protection(resp):
            has_error = True
            error_message = f'ERR:CLT: {code} : {link}'

    except requests.exceptions.SSLError as error:
        has_error = True
        error_message = f'ERR:SSL: {error} : {link}'

    except requests.exceptions.ConnectionError as error:
        has_error = True
        error_message = f'ERR:CNT: {error} : {link}'

    except (TimeoutError, requests.exceptions.ConnectTimeout):
        has_error = True
        error_message = f'ERR:TMO: {link}'

    except requests.exceptions.TooManyRedirects as error:
        has_error = True
        error_message = f'ERR:TMR: {error} : {link}'

    except (Exception, requests.exceptions.RequestException) as error:
        has_error = True
        error_message = f'ERR:UKN: {error} : {link}'

    return (has_error, error_message)


def check_if_list_of_links_are_working(list_of_links: List[str]) -> List[str]:
    error_messages = []
    for link in list_of_links:
        has_error, error_message = check_if_link_is_working(link)

        if has_error:
            error_messages.append(error_message)

    return error_messages


def start_duplicate_links_checker(links: List[str]) -> None:
    """Legacy entry point kept for compatibility.

    Uses the raw link-list behaviour: prints duplicate links and exits 1.
    """

    print('Checking for duplicate links...')

    has_duplicate_link, duplicates_links = check_duplicate_links(links)

    if has_duplicate_link:
        print(f'Found duplicate links:')

        for duplicate_link in duplicates_links:
            print(duplicate_link)

        sys.exit(1)
    else:
        print('No duplicate links.')


# ---------------------------------------------------------------------------
# Section-aware offline duplicate analysis
# ---------------------------------------------------------------------------

LINK_RE = re.compile(r'\[(.+?)\]\((https?://[^)]+)\)')
SEPARATOR_ROW_RE = re.compile(r'^\s*\|[\s:\-|]*\|\s*$')
TOP_LEVEL_HEADING_RE = re.compile(r'^##\s(.+)$')
CATEGORY_HEADING_RE = re.compile(r'^###\s(.+)$')

DEFAULT_PORTS = {'http': 80, 'https': 443}


def normalize_url(link: str) -> str:
    """Normalize a URL for duplicate comparison.

    Documented rules:
      1. Lowercase scheme and host.
      2. Strip default ports (http:80, https:443).
      3. Strip trailing slashes from the path.
      4. Strip the fragment (#...).
      5. Query parameters are preserved as meaningful distinctions.
    """
    if not isinstance(link, str) or not link.strip():
        return ''

    link = link.strip()

    # Add scheme if missing so the URL parses.
    if '://' not in link:
        link = 'https://' + link

    try:
        parts = urlsplit(link)
    except Exception:
        return link.lower().rstrip('/')

    scheme = (parts.scheme or 'https').lower()
    host = (parts.hostname or '').lower()

    try:
        port = parts.port
    except ValueError:
        port = None

    if port == DEFAULT_PORTS.get(scheme):
        port = None

    host_part = host
    if port is not None:
        host_part = f'{host}:{port}'

    path = parts.path or '/'
    # Strip trailing slashes from the path.
    path = path.rstrip('/')
    if not path:
        path = ''

    query = parts.query  # preserved: meaningful distinction
    fragment = ''

    normalized = urlunsplit((scheme, host_part, path, query, fragment))
    return normalized


def parse_readme_title_links(readme: str) -> List[Dict]:
    """Extract title links from every table row in the README.

    Returns a list of dicts with keys:
      line (int, 1-based), section ('api_layer' | 'mcp' | 'api' | 'other'),
      category (str | None), entry_name (str), url (str, normalized)
    """
    entries: List[Dict] = []
    lines = readme.splitlines()
    current_section: Optional[str] = None
    current_category: Optional[str] = None

    for idx, raw in enumerate(lines):
        line_raw = raw.rstrip()
        line = line_raw.strip()

        category_match = CATEGORY_HEADING_RE.match(line)
        heading_match = TOP_LEVEL_HEADING_RE.match(line)

        if category_match:
            name = category_match.group(1).strip()
            if name == 'APILayer APIs':
                current_section = 'api_layer'
                current_category = name
            else:
                current_section = 'api'
                current_category = name
            continue

        if heading_match:
            title = heading_match.group(1).strip()
            if title == 'MCP Servers':
                current_section = 'mcp'
                current_category = title
            else:
                current_section = 'other'
                current_category = None
            continue

        if current_section not in ('api_layer', 'mcp', 'api'):
            continue

        if not line.startswith('|'):
            continue
        if SEPARATOR_ROW_RE.match(line):
            continue
        if line.lower().startswith('| api') or line.lower().startswith('| name'):
            continue  # table header row

        segments = line_raw.split('|')[1:-1]
        if len(segments) < 3:
            continue

        title_cell = segments[0].strip()
        match = LINK_RE.match(title_cell)
        if not match:
            continue

        entries.append({
            'line': idx + 1,
            'section': current_section,
            'category': current_category,
            'entry_name': match.group(1).strip(),
            'url': normalize_url(match.group(2)),
        })

    return entries


def _normalize_name(name: str) -> str:
    """Normalize an entry name for identity comparison.

    Lower-case, keep only alphanumerics. "NASA" -> "nasa"; "NASA InSight" ->
    "nasainsight"; "IPstack" and "ipstack" -> "ipstack".
    """
    return ''.join(c for c in name.lower() if c.isalnum())


def classify_duplicates(entries: List[Dict]) -> Dict[str, List[Dict]]:
    """Group duplicate URLs and classify each group.

    Classification rules:
      - SAME-SECTION, same product/service (normalized name identical)  -> 'error'
        This is the only genuine-duplicate case: the same entry listed more
        than once in one section/category under (different spellings of) the
        same name. Note: "same section, different names" is NOT an error —
        distinct products often share a sponsor/brand landing-page URL and
        this must not be flagged (see BQP-PUBLIC-API-MISSION-5A-REMEDIATION).
      - everything else                                                 -> 'warning'
        o same name across sections (featured echo / MCP dual-listing) ->
          'dual-listed project / different sections'
        o distinct products spanning sections (landing-page sprawl) ->
          'distinct products sharing a landing-page URL'
        o otherwise (different names, different sections) ->
          're-listed across categories'

    Returns dict: { "url": { "classification": str, "reason": str, "entries": [...] } }
    """
    groups: Dict[str, List[Dict]] = {}
    for entry in entries:
        if not entry['url']:
            continue
        groups.setdefault(entry['url'], []).append(entry)

    result: Dict[str, List[Dict]] = {}
    for url, group in groups.items():
        if len(group) < 2:
            continue

        sections = {(e['section'], e['category']) for e in group}
        names = {e['entry_name'].lower() for e in group}
        normalized = {_normalize_name(e['entry_name']) for e in group}

        if len(sections) == 1 and len(normalized) == 1:
            classification = 'error'
            reason = 'same section/category — same product listed more than once'
        elif len(normalized) == 1:
            classification = 'warning'
            reason = 'dual-listed project / different sections'
        elif len(sections) == 1:
            classification = 'warning'
            reason = 'distinct products sharing a landing-page URL'
        elif len(group) >= 3:
            classification = 'warning'
            reason = 'distinct products sharing a landing-page URL'
        else:
            classification = 'warning'
            reason = 'dual-listed project / different sections' if len(names) <= 2 else 're-listed across categories'

        result[url] = {
            'classification': classification,
            'reason': reason,
            'entries': group,
        }

    return result


def report_duplicate_findings(findings: Dict[str, Dict]) -> Tuple[List[str], List[str]]:
    """Return (error_lines, warning_lines) — actionable, line-numbered output."""
    errors: List[str] = []
    warnings: List[str] = []

    for url, info in findings.items():
        entries = info['entries']
        if info['classification'] == 'error':
            errors.append(f'DUP-ERROR: {info["reason"]} — {url}')
            for e in entries:
                errors.append(f'    L{e["line"]} [{e["section"]}/{e["category"]}] {e["entry_name"]}')
        else:
            warnings.append(f'DUP-WARN: {info["reason"]} — {url}')
            for e in entries:
                warnings.append(f'    L{e["line"]} [{e["section"]}/{e["category"]}] {e["entry_name"]}')

    return errors, warnings


def check_if_file_has_duplicate_links(readme_path: str) -> Tuple[bool, List[str], List[str]]:
    """Analyze the README for duplicate links.

    Returns (has_errors, error_lines, warning_lines). No network access.
    """
    with open(readme_path, mode='r', encoding='utf-8') as file:
        readme = file.read()

    entries = parse_readme_title_links(readme)
    findings = classify_duplicates(entries)
    errors, warnings = report_duplicate_findings(findings)

    return (bool(errors), errors, warnings)


def start_offline_duplicate_checker(filename: str) -> None:
    """Offline section-aware duplicate-link gate. Exits 1 on genuine errors."""
    print('Checking for duplicate links...')

    entries = parse_readme_title_links(open(filename, encoding='utf-8').read())
    findings = classify_duplicates(entries)
    errors, warnings = report_duplicate_findings(findings)
    has_errors = bool(errors)

    for warning_line in warnings:
        print(warning_line)

    if errors:
        print('Found genuine duplicate links:')
        for error_line in errors:
            print(error_line)
        n_groups = sum(1 for k, v in findings.items() if v['classification'] == 'error')
        print(f'\n{n_groups} genuine duplicate-link group(s) detected (exit 1).')
        sys.exit(1)

    print('OK: no genuine duplicate links.')


def main(filename: str, only_duplicate_links_checker: bool) -> None:

    links = find_links_in_file(filename)

    if only_duplicate_links_checker:
        # Offline, section-aware duplicate-link gate only.
        # Exits 1 on genuine errors; exits cleanly otherwise.
        start_offline_duplicate_checker(filename)
        return

    # Upstream behaviour: raw duplicate gate + network working-checker.
    start_duplicate_links_checker(links)
    start_links_working_checker(links)


def start_links_working_checker(links: List[str]) -> None:

    print(f'Checking if {len(links)} links are working...')

    errors = check_if_list_of_links_are_working(links)
    if errors:

        num_errors = len(errors)
        print(f'Apparently {num_errors} links are not working properly. See in:')

        for error_message in errors:
            print(error_message)

        sys.exit(1)


if __name__ == '__main__':
    num_args = len(sys.argv)
    only_duplicate_links_checker = False

    if num_args < 2:
        print('No .md file passed')
        sys.exit(1)
    elif num_args == 3:
        third_arg = sys.argv[2].lower()

        if third_arg == '-odlc' or third_arg == '--only_duplicate_links_checker':
            only_duplicate_links_checker = True
        else:
            print(f'Third invalid argument. Usage: python {__file__} [-odlc | --only_duplicate_links_checker]')
            sys.exit(1)

    filename = sys.argv[1]

    main(filename, only_duplicate_links_checker)
