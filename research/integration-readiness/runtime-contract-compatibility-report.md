# Runtime Contract and Compatibility Report

Mission BQP-PUBLIC-API-INTEGRATION-READINESS-AND-REPOSITORY-HARDENING-001 — workstream C.

## Status: reviewed and unchanged (deliberately)

The runtime bundle contract was **not modified** in this mission. It is a
single authoritative schema and a versioned generated artifact. The mission
requires review, compat proof, and clear documentation — not rewrite.

## The contract (preserved)

| Artifact | Value |
|---|---|
| Authoritative schema | `research/arena-integration/public-apis-runtime-bundle.schema.json` — **Draft 2020-12** |
| Bundle | `research/arena-integration/public-apis-runtime-bundle.json` — **v2.0.0** |
| Bundle date | 2026-12-25 snapshot |
| Records | 2,919 (2,813 API + 106 MCP) |
| Source commit | `c68ab5b` (data snapshot pin) |
| Source inventories | `research/api-catalog/api-inventory.json` (2,813) + `research/mcp-catalog/mcp-inventory.json` (106) |
| Checksum | `a5057437c2b6027b66ef1c0d0f4757fd2a8c4d89c45e4bbe5d4d0b6960128d29` |
| Record IDs | Stable, format `api-/mcp-<NNNN>-<slug>` — never regenerated to a different scheme |
| Examples | `runtime-bundle-examples.json` — 16 examples (13 real + 3 documented-absent) |

## Verification performed (this mission, real runs)

```
$ python3 research/scripts/generate_runtime_bundle.py --check
CHECK PASS: committed bundle reproduces from the current source snapshot   # 3/3 runs
$ python3 research/scripts/validate_runtime_bundle.py
Tally: 53 passed, 0 failed out of 53 checks
$ python3 research/scripts/test_schema_validation.py
Tally: 7 passed, 0 failed out of 7 tests
$ python3 research/scripts/audit_research_data.py
Tally: PASS=52 WARN=3 FAIL=0
```

## Field-level contract (preserved, never lossy)

Every source field is preserved in the bundle with both a normalized value
and its raw source form — for API records (`auth_raw`, `https_raw`,
`cors_raw`, `call_this_api_url`) and for MCP records (`auth_raw`,
`transport_raw`, `install_raw`). Null is carried as `null`, never silently
coerced; `No` is mapped to `explicitly_anonymous` only with documented
source evidence.

Field-level semantics are defined in the schema; silently renormalizing a
source field (e.g. dropping `Transport: stdio, HTTP` to `stdio`) is
**forbidden** and does not occur.

## Versioning policy

- The schema is **Draft 2020-12**. A change to it requires a coordinated
  re-validation of the bundle (53 checks) and the examples; no change is
  made without that proof.
- Bundle `v2.0.0` with catalog `1.0.0` — the catalog version is independent
  of the bundle version.
- `v1.0.x` era bundle versions are out of scope of this mission; they are
  not touched.
- `verification_status.json` is regenerated from the live inventory to stay
  in lock-step with it; it is not hand-edited.

## Backward compatibility

- Bundle fields are **additive-only**: new optional fields may be added
  without bumping the major version.
- Bundle records are **never renamed or removed**: deleting or renaming a
  record would break every downstream consumer that has stored the
  `catalog_id`.
- Examples are **never rewritten to match a changed bundle**: they are
  regenerated from the bundle rather than hand-edited.

## Compatibility proof for BQP consumption

BQP (when its integration work begins) consumes the bundle **offline** at
import time. Compatibility semantics:

1. The consumer reads the bundle JSON, verifies the SHA-256 against
   `bundle_checksum_sha256` (this is a checksum of the canonical payload,
   not the file bytes), and then may walk the records.
2. The consumer may ignore `apis[]` and `mcp_servers[]` sub-arrays and treat
   them as independent indexes (the bundle is append-only across these two).
3. The consumer **must not** execute any record — the bundle carries
   documentation, never runnable logic.
4. The consumer **must not** assume `verification_status: verified` equals
   `verified_at != null` — verification is documented as `untrusted-source`
   in this mission.

## Change log for this mission

None. The schema and the bundle are unchanged. If a future change modifies
them, it must bump the bundle version, re-run `generate_runtime_bundle.py
--check`, re-run `validate_runtime_bundle.py`, and re-verify the 16 examples
against the bundle.
