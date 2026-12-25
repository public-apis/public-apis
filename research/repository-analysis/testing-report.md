# Testing Report — public-apis

**Verification date:** 2026-12-25
**Evidence classification:** VERIFIED (test run in this sandbox)

---

## Test environment

- **OS:** Linux (Debian 12, Python 3.11.2)
- **Python:** 3.11.2 (system) + a throwaway venv at `/tmp/testvenv` with `requests==2.34.2`
- **Network:** not used for tests (unit tests only)

## Test command

```bash
cd scripts
/tmp/testvenv/bin/python -m unittest discover tests/ --verbose
```

## Result

```
Ran 31 tests in 0.004s
OK
```

**31 tests, 0 failures, 0 errors.** This is the upstream unit test suite for
the format validator and the link checker.

Note: unit tests pass on the **validator's own logic** (synthetic fixtures) but
do NOT test the validator against the actual README.md — see
`validation-analysis.md`.

## Format validation run (VERIFIED)

```bash
/tmp/testvenv/bin/python scripts/validate/format.py README.md
```

**Result: exit 1** with **797 error messages**:
- 766 spurious (APILayer + MCP section rows misclassified as API-table rows)
- 31 real alphabetical-order violations across 31 of 51 categories

This means the upstream PR gate is currently **failing on the live README**,
which matches the "action_required"/"failure" CI conclusion on 2026-12-25.

## Duplicate-link check (VERIFIED)

```bash
/tmp/testvenv/bin/python scripts/validate/links.py README.md --only_duplicate_links_checker
```

**Result: exit 1.** Duplicates found and printed:
`https://isitdownstatus.com`, `https://apilayer.com/developers/suite`,
`https://tastedive.com/read/api`, `https://github.com/lukePeavey/quotable`,
`https://api.nasa.gov`, `https://open-meteo.com`.

The upstream push-side workflow (`validate_links.yml` / `test_of_push_and_pull.yml`)
runs this exact check on master pushes, so **upstream `push` runs are also
failing** on the current README.

## Limitations of this testing

- No live network tests of API endpoints were performed (out of scope; would
  require creating accounts/keys and is not authorized).
- No tests beyond the upstream unit suite were run.
- No stress tests on the link sweep (deliberately not run to avoid hammering
  third-party services; the local checkout's link-extraction was validated
  instead).

## Arena.ai relevance

Arena.ai should:
- Add integration tests against its structured catalog (not synthetic fixtures).
- Treat the upstream validator as a **pattern to improve**, not a baseline to trust.
- Add MCP-section validation — the upstream validator has none.
