# -*- coding: utf-8 -*-
"""
Section-aware README format validator for the Public APIs repository.

The README contains three distinct tables and one featured section. A naive
"5-column API row" check mis-parses two of them, which is the root cause of
the hundreds of false errors the previous version reported. This validator
parses the README into sections first and validates each table against its
own documented layout:

  - '### APILayer APIs'   -> 3-column table  (API | Description | Call this API)
                            do NOT require Index membership; featured sponsor section
  - '## MCP Servers'      -> 5-column table  (Name | Description | Auth | Transport | Install)
                            do NOT use HTTPS/CORS; transport is validated instead
  - '## Index' + '### X'  -> 5-column table  (API | Description | Auth | HTTPS | CORS)
                            standard category rows; alphabetical, minimum entries,
                            index membership
  - everything else       -> parsed for context only; no row validation

Separator rows (|:---|..., |---|...) are skipped in every table. Header rows
(not starting with '|') are ignored. Row formatting, titles, descriptions, auth
keys, HTTPS/CORS keys and transport values are validated with explicit
messages and line numbers.

Public API (kept compatible with the upstream layout):
  error_message(line_number, message)
  get_categories_content(contents)
  check_alphabetical_order(lines)
  check_title(line_num, raw_title)
  check_description(line_num, description)
  check_auth(line_num, auth)
  check_https(line_num, https)
  check_cors(line_num, cors)
  check_mcp_transport(line_num, transport)
  check_mcp_install(line_num, install)
  check_entry(line_num, segments)            # standard API row
  check_apilayer_entry(line_num, segments)   # APILayer row
  check_mcp_entry(line_num, segments)        # MCP row
  check_file_format(lines)
  main(filename)

CLI: python scripts/validate/format.py <README.md>
  Exit 1 with actionable errors on stdout, exit 0 on success.
"""

import re
import sys
from string import punctuation
from typing import List, Tuple, Dict

# Temporary replacement
# The descriptions that contain () at the end must adapt to the new policy later
punctuation = punctuation.replace('()', '')

anchor = '###'
auth_keys = ['apiKey', 'OAuth', 'X-Mashape-Key', 'User-Agent', 'No']
https_keys = ['Yes', 'No']
cors_keys = ['Yes', 'No', 'Unknown']
transport_keys = ['stdio', 'HTTP']

index_title = 0
index_desc = 1
index_auth = 2
index_https = 3
index_cors = 4

num_segments = 5
min_entries_per_category = 3
max_description_length = 100

anchor_re = re.compile(anchor + '\\s(.+)')
category_title_in_index_re = re.compile('\\*\\s\\[(.*)\\]')
link_re = re.compile('\\[(.+)\\]\\((http.*)\\)')
top_level_heading_re = re.compile(r'^##\s(.+)$')
separator_row_re = re.compile(r'^\s*\|[\s:\-|]*\|\s*$')
api_layer_header_re = re.compile(r'^###\s(.+)$')

# Type aliases
APIList = List[str]
Categories = Dict[str, APIList]
CategoriesLineNumber = Dict[str, int]


def error_message(line_number: int, message: str) -> str:
    line = line_number + 1
    return f'(L{line:03d}) {message}'


def get_categories_content(contents: List[str]) -> Tuple[Categories, CategoriesLineNumber]:
    """Backwards-compatible helper: category -> list of upper-cased titles.

    Kept for the existing unit tests and the alphabetical-order helper. It
    treats every '### ' heading as a category regardless of body layout.
    """
    categories = {}
    category_line_num = {}

    category = None

    for line_num, line_content in enumerate(contents):
        if line_content.startswith(anchor):
            category = line_content.split(anchor)[1].strip()
            categories[category] = []
            category_line_num[category] = line_num
            continue

        if category is None:
            continue

        if not line_content.startswith('|') or separator_row_re.match(line_content):
            continue

        raw_title = [
            raw_content.strip() for raw_content in line_content.split('|')[1:-1]
        ][0]

        title_match = link_re.match(raw_title)
        if title_match:
            title = title_match.group(1).upper()
            categories[category].append(title)

    return (categories, category_line_num)


# ---------------------------------------------------------------------------
# Section detection
# ---------------------------------------------------------------------------

def _is_separator_row(line_content: str) -> bool:
    return bool(separator_row_re.match(line_content))


def _meaningful_segments(segments: List[str], min_keep: int = 1) -> List[str]:
    """Drop trailing whitespace-only segments before column-count checking.

    A row like ``| A | B | ... | Unknown | |`` (with a stray empty trailing
    cell) must keep its current interpretation — trailing empty cells are a
    formatting variation that does not change the actual column count.
    ``min_keep`` is the layout's minimum column count; a trailing empty
    cell is only dropped while the row would still retain that many cells,
    so a row with an empty final cell (e.g. a missing MCP install cell) is
    NOT reinterpreted as a short row. Leading or middle empty segments are
    NOT normalized away.
    """
    segs = list(segments)
    while len(segs) > min_keep and not segs[-1].strip():
        segs.pop()
    return segs


def _parse_sections(lines: List[str]) -> List[Dict]:
    """Split the README into typed sections.

    Returns a list of dicts with keys:
      kind       - 'intro' | 'featured' | 'mcp' | 'index' | 'category' | 'other'
      name       - section name (category name for 'category', else the heading)
      start      - index of the first line of the section (0-based)
      end        - index one past the last line of the section
      header_line - 0-based index of the section's heading line, or None
    """
    sections: List[Dict] = []
    current: Dict = {'kind': 'intro', 'name': None, 'start': 0, 'end': 0,
                    'header_line': None}

    def flush(end_idx: int):
        if current['start'] < end_idx:
            current['end'] = end_idx
            sections.append(dict(current))

    for idx, raw in enumerate(lines):
        line = raw.strip()
        heading_match = top_level_heading_re.match(raw)
        category_match = api_layer_header_re.match(line)

        if heading_match:
            title = heading_match.group(1).strip()
            if title == 'MCP Servers':
                flush(idx)
                current = {'kind': 'mcp', 'name': title, 'start': idx,
                           'end': len(lines), 'header_line': idx}
                continue
            if title == 'Index':
                flush(idx)
                current = {'kind': 'index', 'name': title, 'start': idx,
                           'end': len(lines), 'header_line': idx}
                continue
            # Other top-level sections are parsed but never row-validated.
            flush(idx)
            current = {'kind': 'other', 'name': title, 'start': idx,
                       'end': len(lines), 'header_line': idx}
            continue

        if category_match:
            name = category_match.group(1).strip()
            if name == 'APILayer APIs':
                flush(idx)
                current = {'kind': 'featured', 'name': name, 'start': idx,
                           'end': len(lines), 'header_line': idx}
                continue
            # Standard API category.
            flush(idx)
            current = {'kind': 'category', 'name': name, 'start': idx,
                       'end': len(lines), 'header_line': idx}
            continue

    flush(len(lines))
    return sections


def _index_titles(index_lines: List[str]) -> List[str]:
    """Collect '* [Title](#anchor)' titles from the Index section."""
    titles = []
    for line in index_lines:
        m = category_title_in_index_re.match(line.strip())
        if m:
            titles.append(m.group(1))
    return titles


# ---------------------------------------------------------------------------
# Row-level checks (kept behavior-identical for standard categories)
# ---------------------------------------------------------------------------

def check_title(line_num: int, raw_title: str) -> List[str]:
    err_msgs = []

    title_match = link_re.match(raw_title)

    # url should be wrapped in "[TITLE](LINK)" Markdown syntax
    if not title_match:
        err_msg = error_message(line_num, 'Title syntax should be "[TITLE](LINK)"')
        err_msgs.append(err_msg)
    else:
        # do not allow "... API" in the entry title
        title = title_match.group(1)
        if title.upper().endswith(' API'):
            err_msg = error_message(line_num, 'Title should not end with "... API". Every entry is an API here!')
            err_msgs.append(err_msg)

    return err_msgs


def check_description(line_num: int, description: str) -> List[str]:
    err_msgs = []

    if not description:
        err_msg = error_message(line_num, 'description is required')
        err_msgs.append(err_msg)
        return err_msgs

    first_char = description[0]
    if first_char.upper() != first_char:
        err_msg = error_message(line_num, 'first character of description is not capitalized')
        err_msgs.append(err_msg)

    last_char = description[-1]
    if last_char in punctuation:
        err_msg = error_message(line_num, f'description should not end with {last_char}')
        err_msgs.append(err_msg)

    desc_length = len(description)
    if desc_length > max_description_length:
        err_msg = error_message(line_num, f'description should not exceed {max_description_length} characters (currently {desc_length})')
        err_msgs.append(err_msg)

    return err_msgs


def check_auth(line_num: int, auth: str) -> List[str]:
    err_msgs = []

    backtick = '`'
    if auth != 'No' and (not auth.startswith(backtick) or not auth.endswith(backtick)):
        err_msg = error_message(line_num, 'auth value is not enclosed with `backticks`')
        err_msgs.append(err_msg)

    if auth.replace(backtick, '') not in auth_keys:
        err_msg = error_message(line_num, f'{auth} is not a valid Auth option')
        err_msgs.append(err_msg)

    return err_msgs


def check_https(line_num: int, https: str) -> List[str]:
    err_msgs = []

    if https not in https_keys:
        err_msg = error_message(line_num, f'{https} is not a valid HTTPS option')
        err_msgs.append(err_msg)

    return err_msgs


def check_cors(line_num: int, cors: str) -> List[str]:
    err_msgs = []

    if cors not in cors_keys:
        err_msg = error_message(line_num, f'{cors} is not a valid CORS option')
        err_msgs.append(err_msg)

    return err_msgs


def check_mcp_transport(line_num: int, transport: str) -> List[str]:
    """Validate the transport cell of an MCP row.

    The format is backticked tokens separated by commas, e.g. '`stdio`',
    '`stdio`, `HTTP`'. Tokens are restricted to the transport keys.
    """
    err_msgs = []
    raw = transport.strip()

    if not raw:
        err_msgs.append(error_message(line_num, 'transport is required'))
        return err_msgs

    tokens = re.findall(r'`([^`]+)`', raw)
    if not tokens:
        err_msgs.append(error_message(
            line_num,
            f'transport value must be backticked tokens separated by commas (got {raw!r})'))
        return err_msgs

    for token in tokens:
        if token.strip() not in transport_keys:
            err_msgs.append(error_message(line_num, f'{token} is not a valid Transport option'))

    if len(tokens) != raw.count('`') // 2:
        err_msgs.append(error_message(
            line_num,
            f'transport value contains backticks outside the recognised token pattern (got {raw!r})'))

    remainder = re.sub(r'`[^`]+`|\s|,', '', raw)
    if remainder:
        err_msgs.append(error_message(
            line_num,
            f'transport value contains unexpected characters (got {raw!r})'))

    return err_msgs


def check_mcp_install(line_num: int, install: str) -> List[str]:
    """Validate the install cell of an MCP row.

    An install cell must be non-empty and contain at least one Markdown link,
    or be the em-dash placeholder used when the source lists no install link.
    """
    err_msgs = []
    raw = install.strip()

    if not raw:
        err_msgs.append(error_message(line_num, 'install cell is required'))
        return err_msgs

    if raw in ('–', '-', '—', '_', 'N/A'):
        return err_msgs

    if not link_re.search(raw) and not re.search(r'\]\(\s*https?://', raw):
        err_msgs.append(error_message(
            line_num,
            'install cell must contain a Markdown link or be the em-dash placeholder'))

    return err_msgs


def check_entry(line_num: int, segments: List[str]) -> List[str]:
    raw_title = segments[index_title]
    description = segments[index_desc]
    auth = segments[index_auth]
    https = segments[index_https]
    cors = segments[index_cors]

    title_err_msgs = check_title(line_num, raw_title)
    desc_err_msgs = check_description(line_num, description)
    auth_err_msgs = check_auth(line_num, auth)
    https_err_msgs = check_https(line_num, https)
    cors_err_msgs = check_cors(line_num, cors)

    err_msgs = [
        *title_err_msgs,
        *desc_err_msgs,
        *auth_err_msgs,
        *https_err_msgs,
        *cors_err_msgs
    ]

    return err_msgs


def check_apilayer_entry(line_num: int, segments: List[str]) -> List[str]:
    """Validate an APILayer featured row: API | Description | Call this API."""
    err_msgs = []

    raw_title = segments[0]
    description = segments[1]

    title_match = link_re.match(raw_title)
    if not title_match:
        err_msgs.append(error_message(line_num, 'Title syntax should be "[TITLE](LINK)"'))
    else:
        title = title_match.group(1)
        if title.upper().endswith(' API'):
            err_msgs.append(error_message(line_num, 'Title should not end with "... API". Every entry is an API here!'))

    err_msgs.extend(check_description(line_num, description))

    return err_msgs


def check_mcp_entry(line_num: int, segments: List[str]) -> List[str]:
    """Validate an MCP row: Name | Description | Auth | Transport | Install."""
    err_msgs = []

    raw_title = segments[0]
    description = segments[1]
    auth = segments[2]
    transport = segments[3]
    install = segments[4]

    err_msgs.extend(check_title(line_num, raw_title))
    err_msgs.extend(check_description(line_num, description))
    err_msgs.extend(check_auth(line_num, auth))
    err_msgs.extend(check_mcp_transport(line_num, transport))
    err_msgs.extend(check_mcp_install(line_num, install))

    return err_msgs


# ---------------------------------------------------------------------------
# Section-aware validation
# ---------------------------------------------------------------------------

def _section_titles(lines: List[str], start: int, end: int) -> List[str]:
    """Collect upper-cased titles from the rows of a single section.

    Separator rows, table header rows, and lines without a Markdown title
    link are ignored — the same row interpretation the other section
    validators use.
    """
    titles = []
    for line_idx in range(start, end):
        line_content = lines[line_idx]
        stripped = line_content.strip()
        if not stripped.startswith('|'):
            continue
        if _is_separator_row(line_content):
            continue
        if stripped.lower().startswith('| api'):
            continue  # table header row
        segments = _meaningful_segments(line_content.split('|')[1:-1])
        if not segments:
            continue
        raw_title = segments[0].strip()
        title_match = link_re.match(raw_title)
        if title_match:
            titles.append(title_match.group(1).upper())
    return titles


def check_alphabetical_order(lines: List[str]) -> List[str]:
    """Check standard API categories for alphabetical order.

    Featured APILayer and MCP sections are not categories and are skipped.
    Every category section is checked independently: two sections with the
    same heading name each get their own alphabetical-order evaluation,
    so a duplicate heading can no longer suppress the check for the
    earlier section.
    """
    err_msgs = []

    sections = _parse_sections(lines)

    for section in sections:
        if section['kind'] != 'category':
            continue
        if section['header_line'] is None:
            continue
        api_list = _section_titles(lines, section['start'], section['end'])
        if sorted(api_list) != api_list:
            err_msg = error_message(
                section['header_line'],
                f'{section["name"]} category is not alphabetical order'
            )
            err_msgs.append(err_msg)

    return err_msgs


def _validate_standard_rows(lines: List[str], start: int, end: int,
                            category: str) -> List[str]:
    """Validate 5-column standard API rows inside a category section."""
    err_msgs = []

    for line_idx in range(start, end):
        line_content = lines[line_idx]
        stripped = line_content.strip()

        if not stripped.startswith('|'):
            continue
        if _is_separator_row(line_content):
            continue
        if stripped.lower().startswith('| api'):
            continue  # table header row

        segments = _meaningful_segments(line_content.split('|')[1:-1], num_segments)
        if len(segments) != num_segments:
            if len(segments) < num_segments:
                err_msg = error_message(
                    line_idx,
                    f'entry does not have all the required columns (have {len(segments)}, need {num_segments})'
                )
            else:
                err_msg = error_message(
                    line_idx,
                    f'entry has too many columns (have {len(segments)}, need {num_segments})'
                )
            err_msgs.append(err_msg)
            continue

        for segment in segments:
            n_left = len(segment) - len(segment.lstrip())
            n_right = len(segment) - len(segment.rstrip())
            if n_left != 1 or n_right != 1:
                err_msg = error_message(
                    line_idx,
                    'each segment must start and end with exactly 1 space'
                )
                err_msgs.append(err_msg)

        stripped_segments = [segment.strip() for segment in segments]
        err_msgs.extend(check_entry(line_idx, stripped_segments))

    return err_msgs


def _validate_mcp_rows(lines: List[str], start: int, end: int,
                       category: str) -> List[str]:
    """Validate 5-column MCP rows (Name | Description | Auth | Transport | Install)."""
    err_msgs = []

    for line_idx in range(start, end):
        line_content = lines[line_idx]
        stripped = line_content.strip()

        if not stripped.startswith('|'):
            continue
        if _is_separator_row(line_content):
            continue
        if stripped.lower().startswith('| name'):
            continue  # table header row

        segments = _meaningful_segments(line_content.split('|')[1:-1], 5)
        if len(segments) != 5:
            if len(segments) < 5:
                err_msg = error_message(
                    line_idx,
                    f'entry does not have all the required columns (have {len(segments)}, need 5)'
                )
            else:
                err_msg = error_message(
                    line_idx,
                    f'entry has too many columns (have {len(segments)}, need 5)'
                )
            err_msgs.append(err_msg)
            continue

        for segment in segments:
            n_left = len(segment) - len(segment.lstrip())
            n_right = len(segment) - len(segment.rstrip())
            if n_left != 1 or n_right != 1:
                err_msg = error_message(
                    line_idx,
                    'each segment must start and end with exactly 1 space'
                )
                err_msgs.append(err_msg)

        stripped_segments = [segment.strip() for segment in segments]
        err_msgs.extend(check_mcp_entry(line_idx, stripped_segments))

    return err_msgs


def _validate_featured_rows(lines: List[str], start: int, end: int,
                            category: str) -> List[str]:
    """Validate 3-column APILayer rows (API | Description | Call this API)."""
    err_msgs = []

    for line_idx in range(start, end):
        line_content = lines[line_idx]
        stripped = line_content.strip()

        if not stripped.startswith('|'):
            continue
        if _is_separator_row(line_content):
            continue
        if stripped.lower().startswith('| api'):
            continue  # table header row

        segments = _meaningful_segments(line_content.split('|')[1:-1], 3)
        if len(segments) != 3:
            if len(segments) < 3:
                err_msg = error_message(
                    line_idx,
                    f'entry does not have all the required columns (have {len(segments)}, need 3)'
                )
            else:
                err_msg = error_message(
                    line_idx,
                    f'entry has too many columns (have {len(segments)}, need 3)'
                )
            err_msgs.append(err_msg)
            continue

        for segment in segments:
            n_left = len(segment) - len(segment.lstrip())
            n_right = len(segment) - len(segment.rstrip())
            if n_left != 1 or n_right != 1:
                err_msg = error_message(
                    line_idx,
                    'each segment must start and end with exactly 1 space'
                )
                err_msgs.append(err_msg)

        stripped_segments = [segment.strip() for segment in segments]
        err_msgs.extend(check_apilayer_entry(line_idx, stripped_segments))

    return err_msgs


def _validate_index_membership(sections: List[Dict], lines: List[str]) -> List[str]:
    """Check that each standard category is added to the Index section."""
    err_msgs = []

    index_section = next((s for s in sections if s['kind'] == 'index'), None)
    index_lines = []
    if index_section:
        index_lines = lines[index_section['start']:index_section['end']]

    index_titles = _index_titles(index_lines)

    for section in sections:
        if section['kind'] != 'category':
            continue
        if section['name'] not in index_titles:
            err_msg = error_message(
                section['header_line'],
                f'category header ({section["name"]}) not added to Index section'
            )
            err_msgs.append(err_msg)

    return err_msgs


def _validate_min_entries(sections: List[Dict], lines: List[str]) -> List[str]:
    """Check every standard category has at least `min_entries_per_category` rows."""
    err_msgs = []

    for section in sections:
        if section['kind'] != 'category':
            continue

        count = 0
        for line_idx in range(section['start'], section['end']):
            line_content = lines[line_idx]
            stripped = line_content.strip()
            if not stripped.startswith('|'):
                continue
            if _is_separator_row(line_content):
                continue
            if stripped.lower().startswith('| api'):
                continue  # table header row
            count += 1

        if count < min_entries_per_category:
            err_msg = error_message(
                section['header_line'],
                f'{section["name"]} category does not have the minimum {min_entries_per_category} entries (only has {count})'
            )
            err_msgs.append(err_msg)

    return err_msgs


def check_file_format(lines: List[str]) -> List[str]:
    err_msgs = []

    sections = _parse_sections(lines)

    # Alphabetical order (documented policy for standard categories).
    err_msgs.extend(check_alphabetical_order(lines))

    # Index membership.
    err_msgs.extend(_validate_index_membership(sections, lines))

    # Per-section row validation.
    for section in sections:
        if section['kind'] == 'category':
            err_msgs.extend(_validate_standard_rows(
                lines, section['start'], section['end'], section['name']))
        elif section['kind'] == 'mcp':
            err_msgs.extend(_validate_mcp_rows(
                lines, section['start'], section['end'], section['name']))
        elif section['kind'] == 'featured':
            err_msgs.extend(_validate_featured_rows(
                lines, section['start'], section['end'], section['name']))
        # 'index', 'intro', 'other' are parsed for context only.

    # Minimum entries.
    err_msgs.extend(_validate_min_entries(sections, lines))

    return err_msgs


def main(filename: str) -> None:

    with open(filename, mode='r', encoding='utf-8') as file:
        lines = list(line.rstrip() for line in file)

    file_format_err_msgs = check_file_format(lines)

    if file_format_err_msgs:
        for err_msg in file_format_err_msgs:
            print(err_msg)
        sys.exit(1)


if __name__ == '__main__':

    num_args = len(sys.argv)

    if num_args < 2:
        print('No .md file passed (file should contain Markdown table syntax)')
        sys.exit(1)

    filename = sys.argv[1]

    main(filename)
