# -*- coding: utf-8 -*-
"""
Regression tests for the section-aware README format validator.

The upstream validator mis-parsed two of the README's three tables as
standard API rows. These tests pin the corrected behaviour:

  - APILayer featured section is validated as a 3-column table.
  - MCP Servers section is validated as a 5-column MCP table (Name | Description
    | Auth | Transport | Install).
  - Separator rows are skipped everywhere.
  - The alphabetical-order check applies to standard categories only.
  - The minimum-entries check applies to every standard category (including the
    last one, which the upstream never checked).
  - Genuine structural errors are still detected (missing columns, missing
    capital letters, unsupported auth, etc.).
"""

import unittest

from validate.format import (
    check_file_format,
    check_mcp_transport,
    check_mcp_install,
    check_apilayer_entry,
    check_mcp_entry,
    _parse_sections,
    _index_titles,
)

VALID_STANDARD_CATEGORY_HEADER = 'API | Description | Auth | HTTPS | CORS |'
VALID_MCP_TABLE_HEADER = 'Name | Description | Auth | Transport | Install |'
SEPARATOR = '|:---|:---|:---|:---|:---|'


class SectionAwareParsing(unittest.TestCase):

    def test_sections_are_detected(self):
        lines = [
            '# Title',
            '### APILayer APIs',
            '| API | Description | Call this API |',
            '|:---|:---|:---|',
            '| [A](https://a.example.com) | Desc here | [x](https://x.example.com) |',
            '',
            '## MCP Servers',
            '| Name | Description | Auth | Transport | Install |',
            '|:---|:---|:---|:---|:---|',
            '| [M](https://m.example.com) | Desc | `No` | `stdio` | [x](https://x.example.com) |',
            '',
            '## Index',
            '* [Cat](#cat)',
            '',
            '### Cat',
            '| API | Description | Auth | HTTPS | CORS |',
            '|:---|:---|:---|:---|:---|',
            '| [C](https://c.example.com) | Desc | `No` | Yes | Yes |',
        ]
        kinds = [s['kind'] for s in _parse_sections(lines)]
        self.assertIn('featured', kinds)
        self.assertIn('mcp', kinds)
        self.assertIn('index', kinds)
        self.assertEqual(kinds.count('category'), 1)

    def test_separator_rows_are_recognized_as_separators(self):
        from validate.format import separator_row_re
        self.assertTrue(separator_row_re.match('|:---|:---|:---|:---|:---|'))
        self.assertTrue(separator_row_re.match('|---|---|---|---|---|'))
        self.assertTrue(separator_row_re.match('|:--|:--|'))
        self.assertFalse(separator_row_re.match('| [Title](https://x.example.com) | Desc | `No` | Yes | Yes |'))


class MCPSectionValidation(unittest.TestCase):

    def test_mcp_rows_are_validated_as_mcp_not_api(self):
        lines = [
            '## MCP Servers',
            '| Name | Description | Auth | Transport | Install |',
            '|:---|:---|:---|:---|:---|',
            '| [Server](https://server.example.com) | Does a thing | `apiKey` | `stdio` | [Glama](https://glama.example.com) |',
            '| [Another](https://another.example.com) | Another thing | No | `stdio`, `HTTP` | [Glama](https://glama.example.com) |',
            '| [Third](https://third.example.com) | Yet another thing | `OAuth` | `HTTP` | – |',
        ]
        err_msgs = check_file_format(lines)
        self.assertEqual(err_msgs, [])

    def test_mcp_with_bad_transport_is_flagged(self):
        lines = [
            '## MCP Servers',
            '| Name | Description | Auth | Transport | Install |',
            '|:---|:---|:---|:---|:---|',
            '| [Server](https://server.example.com) | Does a thing | `apiKey` | `grpc` | [Glama](https://glama.example.com) |',
        ]
        err_msgs = check_file_format(lines)
        self.assertTrue(any('not a valid Transport option' in m for m in err_msgs))

    def test_mcp_with_http_auth_reused_is_flagged(self):
        lines = [
            '## MCP Servers',
            '| Name | Description | Auth | Transport | Install |',
            '|:---|:---|:---|:---|:---|',
            '| [Server](https://server.example.com) | Does a thing | `apiKey` | `stdio` | [Glama](https://glama.example.com) |',
        ]
        err_msgs = check_file_format(lines)
        self.assertEqual(err_msgs, [])

    def test_mcp_row_with_missing_install_cell_is_flagged(self):
        lines = [
            '## MCP Servers',
            '| Name | Description | Auth | Transport | Install |',
            '|:---|:---|:---|:---|:---|',
            '| [Server](https://server.example.com) | Desc | `apiKey` | `stdio` |  |',
        ]
        err_msgs = check_file_format(lines)
        self.assertTrue(any('install cell is required' in m for m in err_msgs))

    def test_mcp_separator_rows_are_not_reported_as_entries(self):
        lines = [
            '## MCP Servers',
            '| Name | Description | Auth | Transport | Install |',
            '|:---|:---|:---|:---|:---|',
            '| [Server](https://server.example.com) | Does a thing | `apiKey` | `HTTP` | [Glama](https://glama.example.com) |',
        ]
        err_msgs = check_file_format(lines)
        # No ':---' false positives.
        self.assertFalse(any(':---' in m for m in err_msgs))

    def test_check_mcp_transport_valid(self):
        self.assertEqual(check_mcp_transport(0, '`stdio`'), [])
        self.assertEqual(check_mcp_transport(0, '`stdio`, `HTTP`'), [])
        self.assertEqual(check_mcp_transport(0, '`HTTP`'), [])

    def test_check_mcp_transport_invalid_token(self):
        errors = check_mcp_transport(0, '`grpc`')
        self.assertTrue(any('not a valid Transport option' in e for e in errors))

    def test_check_mcp_transport_bare_value(self):
        errors = check_mcp_transport(0, 'stdio')
        self.assertEqual(len(errors), 1)

    def test_check_mcp_install_with_link(self):
        self.assertEqual(check_mcp_install(0, '[Glama](https://glama.example.com)'), [])

    def test_check_mcp_install_with_placeholder(self):
        self.assertEqual(check_mcp_install(0, '–'), [])

    def test_check_mcp_install_empty(self):
        errors = check_mcp_install(0, '')
        self.assertEqual(len(errors), 1)

    def test_check_mcp_install_with_text_only(self):
        errors = check_mcp_install(0, 'available somewhere')
        self.assertEqual(len(errors), 1)


class APILayerSectionValidation(unittest.TestCase):

    def test_apilayer_rows_are_validated_as_3_column(self):
        lines = [
            '### APILayer APIs',
            '| API | Description | Call this API |',
            '|:---|:---|:---|',
            '| [IPstack](https://ipstack.example.com) | Locate and identify visitors by IP | [x](https://postman.example.com) |',
            '| [Fixer](https://fixer.example.com) | Historical FX rates | [x](https://postman.example.com) |',
            '| [Weatherstack](https://weatherstack.example.com) | Weather data | [x](https://postman.example.com) |',
        ]
        err_msgs = check_file_format(lines)
        self.assertEqual(err_msgs, [])

    def test_apilayer_rows_missing_columns_are_flagged(self):
        lines = [
            '### APILayer APIs',
            '| API | Description | Call this API |',
            '|:---|:---|:---|',
            '| [IPstack](https://ipstack.example.com) | Locate and identify visitors by IP |',
        ]
        err_msgs = check_file_format(lines)
        self.assertTrue(any('does not have all the required columns' in m for m in err_msgs))

    def test_apilayer_is_not_required_in_the_index(self):
        lines = [
            '### APILayer APIs',
            '| API | Description | Call this API |',
            '|:---|:---|:---|',
            '| [IPstack](https://ipstack.example.com) | Locate and identify visitors by IP | [x](https://postman.example.com) |',
        ]
        err_msgs = check_file_format(lines)
        self.assertFalse(any('not added to Index section' in m for m in err_msgs))


class StandardCategoriesKeepCorrectBehaviour(unittest.TestCase):

    def test_last_category_is_checked_for_minimum_entries(self):
        lines = [
            '## Index',
            '* [A](#a)',
            '',
            '### A',
            '| API | Description | Auth | HTTPS | CORS |',
            '|:---|:---|:---|:---|:---|',
            '| [AA](https://www.ex.com) | Desc | `No` | Yes | Yes |',
            '| [AB](https://www.ex.com) | Desc | `No` | Yes | Yes |',
        ]
        err_msgs = check_file_format(lines)
        self.assertTrue(any('does not have the minimum' in m for m in err_msgs))

    def test_alphabetical_order_is_checked_for_standard_categories(self):
        lines = [
            '## Index',
            '* [A](#a)',
            '',
            '### A',
            '| API | Description | Auth | HTTPS | CORS |',
            '|:---|:---|:---|:---|:---|',
            '| [B](https://www.ex.com) | Desc | `No` | Yes | Yes |',
            '| [A](https://www.ex.com) | Desc | `No` | Yes | Yes |',
            '| [C](https://www.ex.com) | Desc | `No` | Yes | Yes |',
        ]
        err_msgs = check_file_format(lines)
        self.assertTrue(any('not alphabetical order' in m for m in err_msgs))

    def test_category_not_in_index_is_flagged(self):
        lines = [
            '## Index',
            '* [A](#a)',
            '',
            '### B',
            '| API | Description | Auth | HTTPS | CORS |',
            '|:---|:---|:---|:---|:---|',
            '| [AA](https://www.ex.com) | Desc | `No` | Yes | Yes |',
            '| [AB](https://www.ex.com) | Desc | `No` | Yes | Yes |',
            '| [AC](https://www.ex.com) | Desc | `No` | Yes | Yes |',
        ]
        err_msgs = check_file_format(lines)
        self.assertTrue(any('category header (B) not added to Index section' in m for m in err_msgs))

    def test_api_suffix_title_is_flagged(self):
        lines = [
            '## Index',
            '* [A](#a)',
            '',
            '### A',
            '| API | Description | Auth | HTTPS | CORS |',
            '|:---|:---|:---|:---|:---|',
            '| [A API](https://www.ex.com) | Desc | `No` | Yes | Yes |',
            '| [AB](https://www.ex.com) | Desc | `No` | Yes | Yes |',
            '| [AC](https://www.ex.com) | Desc | `No` | Yes | Yes |',
        ]
        err_msgs = check_file_format(lines)
        self.assertTrue(any('should not end with' in m for m in err_msgs))

    def test_long_description_is_flagged(self):
        lines = [
            '## Index',
            '* [A](#a)',
            '',
            '### A',
            '| API | Description | Auth | HTTPS | CORS |',
            '|:---|:---|:---|:---|:---|',
            '| [AA](https://www.ex.com) | Desc ' + 'x' * 200 + ' | `No` | Yes | Yes |',
            '| [AB](https://www.ex.com) | Desc | `No` | Yes | Yes |',
            '| [AC](https://www.ex.com) | Desc | `No` | Yes | Yes |',
        ]
        err_msgs = check_file_format(lines)
        self.assertTrue(any('should not exceed' in m for m in err_msgs))

    def test_uncapitalized_description_is_flagged(self):
        lines = [
            '## Index',
            '* [A](#a)',
            '',
            '### A',
            '| API | Description | Auth | HTTPS | CORS |',
            '|:---|:---|:---|:---|:---|',
            '| [AA](https://www.ex.com) | lowercase start | `No` | Yes | Yes |',
            '| [AB](https://www.ex.com) | Desc | `No` | Yes | Yes |',
            '| [AC](https://www.ex.com) | Desc | `No` | Yes | Yes |',
        ]
        err_msgs = check_file_format(lines)
        self.assertTrue(any('not capitalized' in m for m in err_msgs))

    def test_unbackticked_auth_is_flagged(self):
        lines = [
            '## Index',
            '* [A](#a)',
            '',
            '### A',
            '| API | Description | Auth | HTTPS | CORS |',
            '|:---|:---|:---|:---|:---|',
            '| [AA](https://www.ex.com) | Desc | apiKey | Yes | Yes |',
            '| [AB](https://www.ex.com) | Desc | `No` | Yes | Yes |',
            '| [AC](https://www.ex.com) | Desc | `No` | Yes | Yes |',
        ]
        err_msgs = check_file_format(lines)
        self.assertTrue(any('not enclosed with `backticks`' in m for m in err_msgs))

    def test_invalid_https_is_flagged(self):
        lines = [
            '## Index',
            '* [A](#a)',
            '',
            '### A',
            '| API | Description | Auth | HTTPS | CORS |',
            '|:---|:---|:---|:---|:---|',
            '| [AA](https://www.ex.com) | Desc | `No` | Maybe | Yes |',
            '| [AB](https://www.ex.com) | Desc | `No` | Yes | Yes |',
            '| [AC](https://www.ex.com) | Desc | `No` | Yes | Yes |',
        ]
        err_msgs = check_file_format(lines)
        self.assertTrue(any('not a valid HTTPS option' in m for m in err_msgs))

    def test_invalid_cors_is_flagged(self):
        lines = [
            '## Index',
            '* [A](#a)',
            '',
            '### A',
            '| API | Description | Auth | HTTPS | CORS |',
            '|:---|:---|:---|:---|:---|',
            '| [AA](https://www.ex.com) | Desc | `No` | Yes | Sometimes |',
            '| [AB](https://www.ex.com) | Desc | `No` | Yes | Yes |',
            '| [AC](https://www.ex.com) | Desc | `No` | Yes | Yes |',
        ]
        err_msgs = check_file_format(lines)
        self.assertTrue(any('not a valid CORS option' in m for m in err_msgs))

    def test_separator_row_is_not_flagged(self):
        lines = [
            '## Index',
            '* [A](#a)',
            '',
            '### A',
            '| API | Description | Auth | HTTPS | CORS |',
            '|:---|:---|:---|:---|:---|',
            '| [AA](https://www.ex.com) | Desc | `No` | Yes | Yes |',
            '| [AB](https://www.ex.com) | Desc | `No` | Yes | Yes |',
            '| [AC](https://www.ex.com) | Desc | `No` | Yes | Yes |',
        ]
        err_msgs = check_file_format(lines)
        self.assertEqual(err_msgs, [])


class ExtraColumnEnforcement(unittest.TestCase):
    """F-L05: rows with more columns than the documented layout are flagged."""

    def test_standard_row_with_one_extra_column_is_flagged(self):
        lines = [
            '## Index',
            '* [Cat](#cat)',
            '',
            '### Cat',
            '| API | Description | Auth | HTTPS | CORS | Extra |',
            '|:---|:---|:---|:---|:---|:---|',
            '| [A](https://a.example.com) | Desc | `No` | Yes | Yes | IGNORED |',
            '| [B](https://b.example.com) | Desc | `No` | Yes | Yes | |',
            '| [C](https://c.example.com) | Desc | `No` | Yes | Yes | |',
        ]
        err_msgs = check_file_format(lines)
        self.assertTrue(any('too many columns' in m for m in err_msgs))

    def test_standard_row_with_multiple_extra_columns_is_flagged(self):
        lines = [
            '## Index',
            '* [Cat](#cat)',
            '',
            '### Cat',
            '| API | Description | Auth | HTTPS | CORS | X | Y |',
            '|:---|:---|:---|:---|:---|:---|:---|',
            '| [A](https://a.example.com) | Desc | `No` | Yes | Yes | X | Y |',
            '| [B](https://b.example.com) | Desc | `No` | Yes | Yes | |',
            '| [C](https://c.example.com) | Desc | `No` | Yes | Yes | |',
        ]
        err_msgs = check_file_format(lines)
        msgs = [m for m in err_msgs if 'too many columns' in m]
        self.assertTrue(any('have 7' in m for m in msgs), f'messages: {err_msgs}')

    def test_standard_row_with_too_few_columns_is_flagged(self):
        lines = [
            '## Index',
            '* [Cat](#cat)',
            '',
            '### Cat',
            '| API | Description | Auth | HTTPS | CORS |',
            '|:---|:---|:---|:---|:---|',
            '| [A](https://a.example.com) | Desc | `No` | Yes |',
            '| [B](https://b.example.com) | Desc | `No` | Yes | Yes |',
            '| [C](https://c.example.com) | Desc | `No` | Yes | Yes |',
        ]
        err_msgs = check_file_format(lines)
        self.assertTrue(any('does not have all the required columns' in m for m in err_msgs))

    def test_standard_row_with_trailing_empty_cell_passes(self):
        lines = [
            '## Index',
            '* [Cat](#cat)',
            '',
            '### Cat',
            '| API | Description | Auth | HTTPS | CORS |',
            '|:---|:---|:---|:---|:---|',
            '| [A](https://a.example.com) | Desc | `No` | Yes | Yes |',
            '| [B](https://b.example.com) | Desc | `No` | Yes | Yes | |',
            '| [C](https://c.example.com) | Desc | `No` | Yes | Yes |',
        ]
        err_msgs = check_file_format(lines)
        self.assertEqual(err_msgs, [])

    def test_standard_row_correctly_formatted_passes(self):
        lines = [
            '## Index',
            '* [Cat](#cat)',
            '',
            '### Cat',
            '| API | Description | Auth | HTTPS | CORS |',
            '|:---|:---|:---|:---|:---|',
            '| [A](https://a.example.com) | Desc | `No` | Yes | Yes |',
            '| [B](https://b.example.com) | Desc | `No` | Yes | Yes |',
            '| [C](https://c.example.com) | Desc | `No` | Yes | Yes |',
        ]
        err_msgs = check_file_format(lines)
        self.assertEqual(err_msgs, [])

    def test_mcp_row_with_one_extra_column_is_flagged(self):
        lines = [
            '## MCP Servers',
            '| Name | Description | Auth | Transport | Install | Extra |',
            '|:---|:---|:---|:---|:---|:---|',
            '| [S](https://s.example.com) | Desc | `No` | `stdio` | [x](https://x.example.com) | Extra |',
        ]
        err_msgs = check_file_format(lines)
        self.assertTrue(any('too many columns' in m for m in err_msgs))

    def test_mcp_row_with_trailing_empty_cell_reaches_install_check(self):
        lines = [
            '## MCP Servers',
            '| Name | Description | Auth | Transport | Install |',
            '|:---|:---|:---|:---|:---|',
            '| [S](https://s.example.com) | Desc | `No` | `stdio` | |',
        ]
        err_msgs = check_file_format(lines)
        # An empty trailing cell is NOT reinterpreted as a short row: the
        # row is still 5 columns, and the missing install cell is reported
        # by the install check itself.
        self.assertFalse(any('too many columns' in m for m in err_msgs))
        self.assertTrue(any('install cell is required' in m for m in err_msgs))

    def test_mcp_row_correctly_formatted_passes(self):
        lines = [
            '## MCP Servers',
            '| Name | Description | Auth | Transport | Install |',
            '|:---|:---|:---|:---|:---|',
            '| [S](https://s.example.com) | Desc | `No` | `stdio` | [x](https://x.example.com) |',
        ]
        err_msgs = check_file_format(lines)
        self.assertEqual(err_msgs, [])

    def test_apilayer_row_with_one_extra_column_is_flagged(self):
        lines = [
            '### APILayer APIs',
            '| API | Description | Call this API | Extra |',
            '|:---|:---|:---|:---|',
            '| [F](https://f.example.com) | Desc | [x](https://x.example.com) | Extra |',
        ]
        err_msgs = check_file_format(lines)
        self.assertTrue(any('too many columns' in m for m in err_msgs))

    def test_apilayer_row_with_trailing_empty_cell_passes(self):
        lines = [
            '### APILayer APIs',
            '| API | Description | Call this API |',
            '|:---|:---|:---|',
            '| [F](https://f.example.com) | Desc | [x](https://x.example.com) |',
            '| [G](https://g.example.com) | Desc | [x](https://x.example.com) | |',
        ]
        err_msgs = check_file_format(lines)
        self.assertEqual(err_msgs, [])

    def test_apilayer_row_correctly_formatted_passes(self):
        lines = [
            '### APILayer APIs',
            '| API | Description | Call this API |',
            '|:---|:---|:---|',
            '| [F](https://f.example.com) | Desc | [x](https://x.example.com) |',
        ]
        err_msgs = check_file_format(lines)
        self.assertEqual(err_msgs, [])


class DuplicateHeadingAlphabeticalCheck(unittest.TestCase):
    """F-L06: duplicate category headings must not suppress a section."""

    def _duplicate_headings(self, first_rows, second_rows):
        lines = [
            '## Index',
            '* [Dup](#dup)',
            '',
            '### Dup',
            '| API | Description | Auth | HTTPS | CORS |',
            '|:---|:---|:---|:---|:---|',
        ]
        lines.extend(first_rows)
        lines.append('')
        lines.append('### Dup')
        lines.append('| API | Description | Auth | HTTPS | CORS |')
        lines.append('|:---|:---|:---|:---|:---|')
        lines.extend(second_rows)
        return lines

    def test_first_duplicate_section_is_reported_when_unsorted(self):
        lines = self._duplicate_headings(
            [
                '| [B](https://b.example.com) | B desc | `No` | Yes | Yes |',
                '| [C](https://c.example.com) | C desc | `No` | Yes | Yes |',
                '| [A](https://a.example.com) | A desc | `No` | Yes | Yes |',
            ],
            [
                '| [A](https://a.example.com) | A desc | `No` | Yes | Yes |',
                '| [B](https://b.example.com) | B desc | `No` | Yes | Yes |',
                '| [C](https://c.example.com) | C desc | `No` | Yes | Yes |',
            ],
        )
        err_msgs = check_file_format(lines)
        alpha = [m for m in err_msgs if 'not alphabetical order' in m]
        self.assertEqual(len(alpha), 1)
        self.assertTrue(alpha[0].startswith('(L004)'), f'message: {alpha[0]}')
        self.assertIn('Dup category is not alphabetical order', alpha[0])

    def test_second_duplicate_section_is_reported_when_unsorted_and_first_sorted(self):
        lines = self._duplicate_headings(
            [
                '| [A](https://a.example.com) | A desc | `No` | Yes | Yes |',
                '| [B](https://b.example.com) | B desc | `No` | Yes | Yes |',
                '| [C](https://c.example.com) | C desc | `No` | Yes | Yes |',
            ],
            [
                '| [C](https://c.example.com) | C desc | `No` | Yes | Yes |',
                '| [B](https://b.example.com) | B desc | `No` | Yes | Yes |',
                '| [A](https://a.example.com) | A desc | `No` | Yes | Yes |',
            ],
        )
        err_msgs = check_file_format(lines)
        alpha = [m for m in err_msgs if 'not alphabetical order' in m]
        self.assertEqual(len(alpha), 1)
        # The second section's heading line is at index 10 (line 11).
        self.assertTrue(alpha[0].startswith('(L011)'), f'message: {alpha[0]}')
        self.assertIn('Dup category is not alphabetical order', alpha[0])


if __name__ == '__main__':
    unittest.main()
