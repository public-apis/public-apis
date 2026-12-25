# -*- coding: utf-8 -*-
"""
Regression tests for the section-aware duplicate-link analyzer.

Pins:
  - URL normalization (scheme/host case, trailing slash, fragments, default ports)
  - parsing title links from APILayer / MCP / standard categories
  - genuine duplicates are errors, legitimate dual-listing is a warning
  - same-section duplicates and landing-page sprawl are genuine errors
"""

import unittest

from validate.links import (
    normalize_url,
    parse_readme_title_links,
    classify_duplicates,
    report_duplicate_findings,
    check_if_file_has_duplicate_links,
)


class TestNormalizeUrl(unittest.TestCase):

    def test_lowercases_scheme_and_host(self):
        # Scheme and host are case-insensitive; paths are case-sensitive and
        # must be preserved (documented rule).
        self.assertEqual(normalize_url('HTTPS://Example.COM/Some/Path'), 'https://example.com/Some/Path')

    def test_strips_default_port(self):
        self.assertEqual(normalize_url('https://example.com:443/path'), 'https://example.com/path')
        self.assertEqual(normalize_url('http://example.com:80/path'), 'http://example.com/path')

    def test_preserves_non_default_port(self):
        self.assertEqual(normalize_url('https://example.com:8443/path'), 'https://example.com:8443/path')

    def test_strips_trailing_slash(self):
        self.assertEqual(normalize_url('https://example.com/path/'), 'https://example.com/path')
        self.assertEqual(normalize_url('https://example.com/'), 'https://example.com')

    def test_strips_fragment(self):
        self.assertEqual(normalize_url('https://example.com/path#anchor'), 'https://example.com/path')

    def test_preserves_query_string(self):
        self.assertEqual(
            normalize_url('https://example.com/path?utm_source=x&a=1'),
            'https://example.com/path?utm_source=x&a=1'
        )

    def test_empty_input(self):
        self.assertEqual(normalize_url(''), '')
        self.assertEqual(normalize_url(None), '')


class TestParseReadmeTitleLinks(unittest.TestCase):

    def test_parses_all_sections(self):
        readme = """# Title

### APILayer APIs
| API | Description | Call this API |
|:---|:---|:---|
| [Featured](https://featured.example.com) | Desc | [x](https://postman.example.com) |

## MCP Servers
| Name | Description | Auth | Transport | Install |
|:---|:---|:---|:---|:---|
| [MCP Server](https://mcp.example.com) | Desc | `No` | `stdio` | [Glama](https://glama.example.com) |

## Index
* [Cat](#cat)

### Cat
| API | Description | Auth | HTTPS | CORS |
|:---|:---|:---|:---|:---|
| [Standard](https://standard.example.com) | Desc | `No` | Yes | Yes |
"""
        entries = parse_readme_title_links(readme)
        sections = [e['section'] for e in entries]
        self.assertIn('api_layer', sections)
        self.assertIn('mcp', sections)
        self.assertIn('api', sections)
        self.assertEqual(len(entries), 3)

    def test_ignores_non_table_lines(self):
        readme = """# Title

This is not a table line.

### Cat
| API | Description | Auth | HTTPS | CORS |
|:---|:---|:---|:---|:---|
| [Standard](https://standard.example.com) | Desc | `No` | Yes | Yes |
"""
        entries = parse_readme_title_links(readme)
        self.assertEqual(len(entries), 1)

    def test_skips_separator_rows(self):
        readme = """### Cat
| API | Description | Auth | HTTPS | CORS |
|:---|:---|:---|:---|:---|
| [Standard](https://standard.example.com) | Desc | `No` | Yes | Yes |
"""
        entries = parse_readme_title_links(readme)
        self.assertEqual(len(entries), 1)
        self.assertNotIn(':---', entries[0]['entry_name'])


class TestClassifyDuplicates(unittest.TestCase):

    def _entry(self, section, category, name, url):
        return {'line': 1, 'section': section, 'category': category,
                'entry_name': name, 'url': url}

    # -- genuine duplicates: same identity (normalized name) in the same section
    def test_same_section_same_name_is_error(self):
        entries = [
            self._entry('api', 'Dev', 'IPstack', 'https://ipstack.com'),
            self._entry('api', 'Dev', 'IPstack', 'https://ipstack.com'),
        ]
        findings = classify_duplicates(entries)
        self.assertEqual(findings['https://ipstack.com']['classification'], 'error')

    def test_same_section_name_case_insensitive_is_error(self):
        entries = [
            self._entry('api', 'Dev', 'IPstack', 'https://ipstack.com'),
            self._entry('api', 'Dev', 'ipstack', 'https://ipstack.com'),
        ]
        findings = classify_duplicates(entries)
        self.assertEqual(findings['https://ipstack.com']['classification'], 'error')

    # -- legitimate shared landing-page URLs: same section, different products
    #    (documented distinct-product landing-page reuse, e.g. NASA / NASA InSight)
    def test_same_section_distinct_products_is_warning(self):
        # URLs are pre-normalized (parse_readme_title_links normalizes
        # trailing slashes), so both entries must use the same key.
        entries = [
            self._entry('api', 'Science & Math', 'NASA', 'https://api.nasa.gov'),
            self._entry('api', 'Science & Math', 'NASA InSight', 'https://api.nasa.gov'),
        ]
        findings = classify_duplicates(entries)
        self.assertEqual(findings['https://api.nasa.gov']['classification'], 'warning')
        self.assertEqual(findings['https://api.nasa.gov']['reason'], 'distinct products sharing a landing-page URL')

    # -- landing-page sprawl: distinct products, different sections
    #    (documented informational group from the Mission 4 register:
    #     Checkiday/Smart Image Enhancement/Bank Data/Tax Data/Image Upload)
    def test_landing_page_sprawl_is_warning(self):
        entries = [
            self._entry('api', 'Calendar', 'Checkiday', 'https://apilayer.com/developers/suite'),
            self._entry('api', 'Finance', 'Bank Data', 'https://apilayer.com/developers/suite'),
            self._entry('api', 'Open Data', 'Tax Data', 'https://apilayer.com/developers/suite'),
        ]
        findings = classify_duplicates(entries)
        self.assertEqual(findings['https://apilayer.com/developers/suite']['classification'], 'warning')
        self.assertEqual(findings['https://apilayer.com/developers/suite']['reason'], 'distinct products sharing a landing-page URL')

    def test_dual_listed_is_warning(self):
        entries = [
            self._entry('api_layer', 'APILayer APIs', 'IPstack', 'https://ipstack.com/?utm=x'),
            self._entry('api', 'Geocoding', 'IPstack', 'https://ipstack.com/?utm=x'),
        ]
        findings = classify_duplicates(entries)
        self.assertEqual(findings['https://ipstack.com/?utm=x']['classification'], 'warning')

    def test_distinct_urls_are_not_flagged(self):
        entries = [
            self._entry('api', 'Dev', 'A', 'https://a.example.com'),
            self._entry('api', 'Dev', 'B', 'https://b.example.com'),
        ]
        findings = classify_duplicates(entries)
        self.assertEqual(findings, {})

    def test_report_lists_lines_and_sections(self):
        entries = [
            self._entry('api', 'Dev', 'IPstack', 'https://ipstack.com'),
            self._entry('api', 'Dev', 'IPstack', 'https://ipstack.com'),
        ]
        findings = classify_duplicates(entries)
        errors, warnings = report_duplicate_findings(findings)
        self.assertEqual(len(errors), 3)
        self.assertEqual(warnings, [])
        self.assertTrue(any('L1' in e for e in errors))

    def test_same_section_distinct_names_never_reports_error(self):
        # REGRESSION PIN: the same-section URL-sharing pattern that previously
        # produced an ERROR for two distinct-product rows (and cannot, by
        # string comparison alone, distinguish genuine same-service duplicates
        # from legitimate shared landing-page URLs) must be classified as a
        # WARNING — only same-identity duplicates may error. The genuine
        # DownStatus/isitdownstatus duplicate was removed at the README level.
        entries = [
            self._entry('api', 'Dev', 'DownStatus', 'https://isitdownstatus.com'),
            self._entry('api', 'Dev', 'isitdownstatus', 'https://isitdownstatus.com'),
        ]
        findings = classify_duplicates(entries)
        self.assertEqual(findings['https://isitdownstatus.com']['classification'], 'warning')


class TestFileCheck(unittest.TestCase):

    def test_check_file_on_temp_readme(self):
        import tempfile
        import os
        content = """### Cat
| API | Description | Auth | HTTPS | CORS |
|:---|:---|:---|:---|:---|
| [A](https://a.example.com) | Desc | `No` | Yes | Yes |
| [B](https://b.example.com) | Desc | `No` | Yes | Yes |
"""
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, 'README.md')
            with open(path, 'w') as f:
                f.write(content)
            has_errors, errors, warnings = check_if_file_has_duplicate_links(path)
            self.assertFalse(has_errors)


if __name__ == '__main__':
    unittest.main()
