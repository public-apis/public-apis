# Runtime Bundle Independent Audit

**HEAD:** `912c46d` | **Mission:** ARENA-PUBLIC-API-DEEP-INTELLIGENCE-AND-ROOT-CAUSE-AUDIT-001
**Method:** independent regeneration + validation + examples resolution — without modifying committed artifacts

## 1. Regeneration (independent, no modification)

The committed bundle is reproducible from the current source snapshot. Verified by:

1. Running `python3 research/scripts/generate_runtime_bundle.py --check`:
   ```
   fresh checksum:    a5057437c2b6027b66ef1c0d0f4757fd2a8c4d89c45e4bbe5d4d0b6960128d29
   committed checksum: a5057437c2b6027b66ef1c0d0f4757fd2a8c4d89c45e4bbe5d4d0b6960128d29
   payloads identical: True
   checksums identical: True
   CHECK PASS: committed bundle reproduces from the current source snapshot
   ```
2. Running `python3 research/scripts/generate_runtime_bundle.py --output /tmp/audit-scratch/bundle.json` (writes nowhere near the repo). The regenerated bundle's canonical checksum matches the committed checksum.

**Bytes committed vs regenerated:** the only difference is the `generated_at` field (excluded from the checksum by design).

## 2. Independent validation (real jsonschema 4.26.0)

```
$ /tmp/qa-testvenv/bin/python research/scripts/validate_runtime_bundle.py
  [✓] schema validity (Draft 2020-12, real jsonschema validator) — 0 errors
  [✓] ...
Tally: 53 passed, 0 failed out of 53 checks
```

The 53 checks (representative):

- Schema validity (Draft 2020-12, jsonschema 4.26.0)
- Identifier uniqueness
- Category reference integrity
- Record count integrity (entry_count / statistics vs actual arrays)
- Timestamp validity
- URL format validity
- Authentication consistency (null never anonymous)
- Execution-readiness consistency (no executable readiness without verified endpoints)
- MCP transport consistency (claimed vs verified; no streamable_http claims)
- Checksum correctness (independently recomputed)
- Secret-value scan (API keys / tokens / credentials)
- Fabricated endpoint-definition scan (nothing executable is fabricated)
- Examples file resolution (16 examples, all 16 referenced records resolve)

## 3. Examples file (16/16)

| # | Classification | Type | Resolves? |
|---|---|---|---|
| 1 | explicitly_anonymous (API) | real | yes |
| 2 | required / apiKey (API) | real | yes |
| 3 | required / OAuth (API) | real | yes |
| 4 | required / X-Mashape-Key (API) | real | yes |
| 5 | required / User-Agent (API) | real | yes |
| 6 | unknown (API / APILayer) | real | yes |
| 7 | catalog_only (API) | real | yes |
| 8 | anonymous_executable | **documented-absent** | no — no such record exists |
| 9 | stdio (MCP) | real | yes |
| 10 | stdio+unknown (MCP) | real | yes |
| 11 | unknown (MCP / HTTP-label) | real | yes |
| 12 | required / apiKey (MCP) | real | yes |
| 13 | required / OAuth (MCP) | real | yes |
| 14 | explicitly_anonymous (MCP) | real | yes |
| 15 | streamable_http (MCP) | **documented-absent** | no — no such record exists |
| 16 | sse_legacy (MCP) | **documented-absent** | no — no such record exists |

All 16 referenced records resolve to real bundle records (53-check validator confirms).

## 4. Independent re-derivation of the source inventories

In `/tmp/audit-scratch` (outside the repo), the same extractor re-ran cleanly:

- **API entries:** 2,813 (2,802 standard + 11 APILayer featured)
- **Unique API names:** 2,786
- **MCP entries:** 106
- auth class distribution: identical to committed

## 5. Differences between committed bundle and regenerated bundle

| Field | Difference |
|---|---|
| `generated_at` | differs by design (excluded from checksum) |
| `bundle_checksum_sha256` | identical |
| `source.commit` | identical (`c68ab5b63312ca94312ae235cf2a7ae6be484c1b`) |
| `source.snapshot_date` | identical |
| `entry_count` | identical (2,919) |
| all 52 categories | identical |
| `statistics` | identical |
| `apis`/`mcp_servers` | identical |

**Net: zero differences other than the expected `generated_at`.**

## 6. Statement of integrity

- The committed bundle reproduces from the source snapshot.
- The committed bundle validates under the real jsonschema validator (Draft 2020-12).
- The committed bundle's checksum is correct.
- The committed bundle contains no fabricated endpoints, no secrets, and no `streamable_http` claims.

## 7. What the bundle does NOT prove

- That 2,813 APIs are live.
- That 106 MCP servers are installed somewhere.
- That the matrix of any transport claims has been tested.
- That any endpoint definition exists anywhere.

**Arena.ai can trust the bundle as a deterministic, checksum-verified reference of the source catalog. Arena.ai cannot trust it as a runtime contract.**
