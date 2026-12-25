#!/usr/bin/env python3
"""
test_schema_validation.py — real Draft 2020-12 JSON Schema validation tests.

Mission ARENA-PUBLIC-API-FINAL-CONSISTENCY-001, item 2.

These tests use the real `jsonschema` library (Draft 2020-12). If the library
is unavailable, the script exits with code 2 and a clear message — it does
NOT claim validation happened.

Usage:
    python research/scripts/test_schema_validation.py

Exit codes:
    0 — all tests passed
    1 — one or more tests failed
    2 — validator unavailable (jsonschema not installed)
"""

import copy
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
SCHEMA = REPO_ROOT / 'research' / 'api-catalog' / 'schema.json'
INVENTORY = REPO_ROOT / 'research' / 'api-catalog' / 'api-inventory.json'

# The record-level null-accepting pattern (APILayer featured rows)
NULL_AUTH_RECORD = {
    'id': 'api-0000-nullexample',
    'name': 'Null Example',
    'url': 'https://example.com/example',
    'description': 'Example record with null auth/https/cors fields',
    'section': 'APILayer APIs',
    'category': 'APILayer APIs',
    'auth': None,
    'https': None,
    'cors': None,
    'line': 4,
}


def load_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def run():
    try:
        import jsonschema  # noqa: F401
        from jsonschema import Draft202012Validator
    except ImportError as exc:  # pragma: no cover
        print('ERROR: jsonschema is not available — full JSON Schema validation was NOT performed.')
        print(f'  install it with: pip install jsonschema   ({exc})')
        return 2, []

    try:
        schema = load_json(SCHEMA)
        inventory = load_json(INVENTORY)
    except Exception as exc:
        print(f'ERROR: failed to load fixtures: {exc}')
        return 1, []

    validator = Draft202012Validator(schema)
    results = []  # (label, ok, detail)

    def add(label, ok, detail=''):
        results.append((label, ok, detail))

    # 1. Valid inventory acceptance (the real inventory must pass)
    errors = list(validator.iter_errors(inventory))
    add('valid inventory accepted', not errors,
        '; '.join(e.message for e in errors[:3]) if errors else f'inventory validates ({len(inventory["entries"])} records)')

    # 2. Missing required top-level field rejection
    broken = copy.deepcopy(inventory)
    del broken['entries']  # required top-level field
    errors = list(validator.iter_errors(broken))
    add('missing top-level required field rejected', bool(errors),
        'top-level field "entries" removed but validation passed' if not errors else f'rejected ({errors[0].message})')

    # 3. Missing required API record field rejection
    broken = copy.deepcopy(inventory)
    if broken.get('entries'):
        del broken['entries'][0]['id']  # required record field
    errors = list(validator.iter_errors(broken))
    record_errors = [e for e in errors if e.absolute_path and str(e.absolute_path[0]) == 'entries']
    add('missing required record field rejected', bool(record_errors),
        'record missing "id" but validation passed' if not record_errors else f'rejected ({record_errors[0].message})')

    # 4. Invalid authentication enum rejection
    broken = copy.deepcopy(inventory)
    broken['entries'][0]['auth'] = 'BogusAuthKind'
    errors = list(validator.iter_errors(broken))
    add('invalid auth enum rejected', bool(errors),
        'bogus auth value accepted' if not errors else f'rejected ({errors[0].message})')

    # 5. Invalid HTTPS enum rejection
    broken = copy.deepcopy(inventory)
    broken['entries'][0]['https'] = 'Maybe'
    errors = list(validator.iter_errors(broken))
    add('invalid https enum rejected', bool(errors),
        'invalid https value accepted' if not errors else f'rejected ({errors[0].message})')

    # 6. Invalid CORS enum rejection
    broken = copy.deepcopy(inventory)
    broken['entries'][0]['cors'] = 'Maybe'
    errors = list(validator.iter_errors(broken))
    add('invalid cors enum rejected', bool(errors),
        'invalid cors value accepted' if not errors else f'rejected ({errors[0].message})')

    # 7. Null values accepted where explicitly permitted
    fixture = copy.deepcopy(inventory)
    fixture['entries'] = [dict(NULL_AUTH_RECORD)]  # all-null auth/https/cors record (APILayer pattern)
    fixture['counts'] = dict(fixture.get('counts', {}))
    fixture['counts']['total_entries'] = 1
    fixture['counts']['apilayer_featured'] = 1
    fixture['counts']['main_categories'] = 0
    fixture['counts']['index_categories'] = 0
    fixture['counts']['unique_names'] = 1
    fixture['categories'] = []
    fixture['duplicate_names'] = {}
    errors = list(validator.iter_errors(fixture))
    add('null auth/https/cors accepted where permitted', not errors,
        '; '.join(e.message for e in errors[:3]) if errors else 'null-valued record validates')

    return 0, results


main_rc = 0
result = run()
if isinstance(result, tuple) and result[0] == 2:
    # validator unavailable
    sys.exit(2)
rc, results = result

passed = failed = 0
for label, ok, detail in results:
    mark = '✓' if ok else '✗'
    print(f'  [{mark}] {label}{(" — " + detail) if detail else ""}')
    if ok:
        passed += 1
    else:
        failed += 1
print()
print(f'Tally: {passed} passed, {failed} failed out of {len(results)} tests')
sys.exit(1 if failed else 0)
