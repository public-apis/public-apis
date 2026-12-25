# Runtime Contract Compatibility — Mission 4

Status: **analysis only — no schema changes implemented**.

## Current contract

- Schema version: **2.0.0** (`public-apis-runtime-bundle.schema.json`)
- Catalog version: **1.0.0** (`catalog_version`)
- Draft: JSON Schema Draft 2020-12
- Metadata `additionalProperties: false`; all top-level fields required
- `verification_status` constrained to `source-listed-unverified` (const)
- `verified_at` nullable date-time, always null (2,813 + 106 records)
- Checksum: SHA-256 over canonical payload (bundle minus `generated_at` + `bundle_checksum_sha256`)
- `bundle_checksum_sha256`: `a5057437c2b6027b66ef1c0d0f4757fd2a8c4d89c45e4bbe5d4d0b6960128d29` (verified deterministic, 3/3 runs)

## Compatibility analysis — does the current contract support the intelligence model?

**Yes, for what it already covers** — provenance (source_id/line/section/kind), auth, HTTPS, CORS, confidence, duplicates — all present.

**Not fully covered — what Mission 4 needs and the contract lacks** (none of these are implemented):

1. **Evidence references** — a structured mechanism to attach verification evidence outside the bundle (separation of immutable source data from derived evidence).
2. **Lifecycle status** — `deprecated`/`unavailable` fields exist in the schema but are always null; no evidence is recorded.
3. **Source freshness** — no field ties a record to a fetch/verification date.
4. **Trust classifications** — `confidence` exists (always high) but is coarse; a real trust model needs per-dimension trust evidence.
5. **Risk classifications** — absent entirely.
6. **Readiness dimensions** — collapsed into a single `execution_readiness` enum; cannot express 4–6 candidate levels distinctly.
7. **Version compatibility / incremental updates** — no migration metadata or compatibility statement.
8. **Backward compatibility** — no version-negotiation mechanism.

## Version-change decision: **NO schema v3 in Mission 4**

Reasons:
1. The current contract is **fully sufficient for catalog browsing and integration preparation** — everything the consumers need to import and browse is present.
2. Mission 4's evidence-based intelligence is derived — it lives in the separate `research/mission-4/` artifact (and its JSON), not the bundle. Data integrity is preserved.
3. A schema v3 would require coordinated changes to the generator, validators, examples, and verification-status — a much larger mission with no demonstrated consumer requirement.
4. Breaking changes to v2 consumers are unacceptable without a migration story; v2.0.0 remains the authoritative contract.

## Migration proposal (for a future mission)

If consumers genuinely require the Mission 4 evidence/trust model inside the bundle, a v3.0.0 could be proposed:

1. Add optional, non-required fields to each record (e.g., `trust_dimensions`, `evidence_state`, `risk_class`, `verification_evidence`) — keeps v2 records valid.
2. Bump `bundle_version` to `3.0.0` and `catalog_version` separately (catalog revision, not contract).
3. Add a migration test suite + examples.
4. Add a compatibility statement to the bundle changelog.
5. Keep the v2 path working — consumers reading v2 continue to work.
6. Do NOT remove v2 fields or change semantics of existing fields.

**Recommendation**: defer to a dedicated contract-evolution mission. For now, Mission 4's derived intelligence is committed separately (`intelligence-analysis.json`) and referenced from reports.
