#!/usr/bin/env python3
"""
Generate per-category API analysis markdown files from the inventory dataset.

Usage:
    python research/scripts/generate_category_reports.py

Output: research/api-catalog/categories/<category>.md for each of the 51
main categories plus one additional report for the APILayer featured section.

Each file contains:
- header (category, entry count, unique names, sources)
- statistical summary (auth, HTTPS, CORS distributions)
- the list of entries with their source line
- a scope note: what is known, what is unknown
"""
import json
import re
from pathlib import Path
from collections import Counter

INVENTORY = Path('research/api-catalog/api-inventory.json')
OUT_DIR = Path('research/api-catalog/categories')

def slug(name):
    s = re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')
    return s

def distribution(entries, key):
    counts = Counter(e.get(key) or 'Unknown' for e in entries)
    total = len(entries)
    lines = []
    for k in sorted(counts):
        lines.append(f"  - {k}: {counts[k]} ({100 * counts[k] / total:.1f}%)")
    return lines, total

def main():
    inv = json.load(open(INVENTORY))
    entries = inv['entries']
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    by_cat = {}
    for e in entries:
        if e['section'] == 'APILayer APIs':
            continue
        by_cat.setdefault(e['category'], []).append(e)

    # APILayer featured report
    apilayer = [e for e in entries if e['section'] == 'APILayer APIs']
    write_report('APILayer APIs', 'APILayer featured (sponsored)', apilayer,
                 'Featured APILayer-sponsored entries. Separate from the main 51 categories; auth/HTTPS/CORS are not recorded in this section.')

    for cat, rows in sorted(by_cat.items()):
        write_report(cat, cat, rows,
                    f'Main category entry — {len(rows)} rows in README.md (source: public-apis/public-apis, 2026-12-25).')

    print(f"Wrote {len(by_cat) + 1} category reports to {OUT_DIR}")

def write_report(cat_name, title, rows, blurb):
    auth_lines, total = distribution(rows, 'auth')
    https_lines, _ = distribution(rows, 'https')
    cors_lines, _ = distribution(rows, 'cors')
    unique = len({e['name'] for e in rows})

    lines = [
        f"# {cat_name} — Category Analysis",
        "",
        f"**Category:** {cat_name}  ",
        f"**Entries:** {len(rows)} (unique: {unique})  ",
        f"**Source:** public-apis/public-apis README.md — `### {cat_name}`  ",
        f"**Verification date:** 2026-12-25  ",
        f"**Evidence classification:** VERIFIED (structural parse) — NOT independently liveness-verified  ",
        "",
        "## Scope",
        "",
        blurb,
        "",
        "## Statistical summary",
        "",
        f"- Auth distribution (n={total}):",
        *auth_lines,
        "",
        "- HTTPS distribution:",
        *https_lines,
        "",
        "- CORS distribution:",
        *cors_lines,
        "",
        "## Entries (alphabetical, source order preserved from README)",
        "",
        "| # | Name | Auth | HTTPS | CORS |",
        "|---:|---|:---|:---|:---|",
    ]
    for i, e in enumerate(rows, 1):
        auth = (e['auth'] or 'No').strip('`')
        lines.append(f"| {i} | [{e['name']}]({e['url']}) | {auth} | {e['https'] or '?'} | {e['cors'] or '?'} |")
    lines += [
        "",
        "## Arena.ai relevance",
        "",
        "See the master Arena.ai relevance analysis in `research/arena-integration/opportunity-map.md`.",
        "This per-category file is a structural snapshot, NOT a live verification.",
        "",
        "## Unknowns",
        "",
        "- Per-entry pricing, rate limits, quotas, SDK availability, endpoints, and deprecation status are not in the README and are not verified.",
        "- Per-entry security posture (privacy, data sensitivity) is not in the README and is not verified.",
        "- Live liveness (HTTP 200) was NOT tested for any entry in this category.",
        "",
    ]
    out = OUT_DIR / f"{slug(cat_name)}.md"
    out.write_text('\n'.join(lines), encoding='utf-8')

if __name__ == '__main__':
    main()
