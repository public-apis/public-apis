# Security and Provenance Improvements Report

Mission BQP-PUBLIC-API-INTEGRATION-READINESS-AND-REPOSITORY-HARDENING-001 — workstream F.

## Credential / secret posture (verified by this mission)

No credentials, tokens, keys, passwords, private keys, or PII were found in
anything added or modified in this mission:

```
$ grep -riE "(api[_-]?key|secret|token|password|credential|ssh-rsa|BEGIN (RSA|OPENSSH|PRIVATE))" \
  scripts/validate/format.py scripts/validate/links.py \
  scripts/requirements.txt .github/workflows/research_branch.yml \
  scripts/tests/test_validate_format_sections.py \
  scripts/tests/test_validate_links_sections.py
```

Result: matches are documentation / test fixtures only (e.g. `apiKey` in
validator source, `apiKey` in tests) — no real credential values. The deep-intelligence
mission F-018 found the repository itself clean; this mission preserves that:
no file in this mission introduces any credential.

## Provenance

- **Source of truth**: the upstream repository on branch
  `arena/d62caac2-public-apis`, baseline SHA `26605f7`.
- **Source snapshot pin**: the runtime bundle embeds `source.snapshot_commit`
  (`c68ab5b`, the data-identity pin that last touched the source inventories)
  and `source.bundle_commit` (git HEAD when the bundle was regenerated).
- **Bundle integrity**: `bundle_checksum_sha256` is the SHA-256 of the
  canonical payload — verified reproducible by this mission (3/3 `--check` runs).
- **Source inventories**: `research/api-catalog/api-inventory.json` and
  `research/mcp-catalog/mcp-inventory.json` are byte-reproduced from the
  README by the audit; no source inventory was modified.
- **Provenance is observable in every record**: every bundle record carries
  `provenance.source_id` (e.g. `api-####-<slug>`) and `provenance.source_line`
  (README line number), with no source loss.

## Trust boundary (explicit)

```
   BQP (local-first app)
      │
      │  offline import (checksum-verified)
      ▼
  runtime-bundle.json  (source of truth for documentation)
      │
      │  validated by CI, schema, 53-check validator, structural audit
      ▼
  inventories (api-catalog, mcp-catalog)  ←  READ-ONLY, no executability
```

- BQP consumes the bundle offline at import time.
- The bundle is **not** executed. No HTTP, no MCP, no credential.
- No record in the catalog is a runnable endpoint. No MCP server is
  launchable from this catalog.
- Any import of the bundle by BQP must not be confused with any API call.

## CI hardening

- Branch-scoped trigger (`arena/d62caac2-public-apis`) — no `master`
  auto-run.
- Least-privilege permissions: `contents: read`.
- Pinned actions and Python (`setup-python@v5`, `checkout@v4`).
- Pinned dependencies (`jsonschema==4.26.0`, `requests==2.34.2`).
- No secrets are read by CI. No secrets are exposed to the workflow job.
- No outbound network calls from the branch-level CI. The upstream
  `validate_links.yml` daily network checker is left as-is and is documented
  as a known risk (F-016 / F-017) — see `remaining-gaps-and-next-missions.md`.
- No path is executed from untrusted PR diffs. The upstream
  `github_pull_request.sh` is **not** invoked by the branch-level CI.

## Provenance of changes (this mission)

Every change in this mission is recorded in `change-manifest.json` with
file path, kind (modified / added / deleted), a summary, and the rationale.
No change was made to: `README.md`, `research/api-catalog/**`,
`research/mcp-catalog/**`, `research/arena-integration/public-apis-runtime-bundle.schema.json`,
`research/arena-integration/public-apis-runtime-bundle.json`,
`research/arena-integration/runtime-bundle-examples.json`,
`.github/workflows/test_of_push_and_pull.yml`,
`.github/workflows/test_of_validate_package.yml`,
`.github/workflows/validate_links.yml`, `scripts/github_pull_request.sh`.

## Findings NOT closed by this mission

- **F-018 / F-019** (no secrets; bundle regenerated and verified) — already
  clean at mission start.
- **F-024 (SLSA provenance)** — not addressed. Out of scope; requires
  changes to repo settings/releases.
- **F-016 / F-017** (outbound network; PR-diff validation) — not addressed;
  documented as deferred work. See `remaining-gaps-and-next-missions.md`.
