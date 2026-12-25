# Research Decisions — Arena.ai Integration Intelligence

**Last updated:** 2026-12-25 (research complete at 44b76d3; QA reconciliation decisions added)

## Decision 1 — Research persisted on session branch
**Choice:** All research persisted under `research/` directory on the
`arena/d62caac2-public-apis` session branch.
**Reasoning:** Session-level Arena system prompt forbids creating/switching to
other branches; the mission's dedicated `research/arena-integration-intelligence`
branch cannot be created safely.
**Alternative rejected:** Creating `research/arena-integration-intelligence` per
mission spec — would violate the session constraint.

## Decision 2 — Structural-only catalog extraction
**Choice:** Extract catalog from README.md without any network calls; no
endpoint liveness verification.
**Reasoning:** Safety + scope. Mission explicitly allows and requires honest
labeling.
**Alternative rejected:** Network-liveness checks on all 2,813 entries —
would create load on third-party services without authorization.

## Decision 3 — No code implementation
**Choice:** Research documents + datasets + scripts only; no Arena.ai code.
**Reasoning:** Mission explicitly forbids implementation; only planning.

## Decision 4 — Separation from FreeLLMAPI
**Choice:** Integration Center is a new product area, not an extension of
FreeLLMAPI.
**Reasoning:** Cleanest separation of concerns; FreeLLMAPI discovers models,
Integration Center connects/discovers/executes.
**Alternative rejected:** Merge into FreeLLMAPI — would conflate two distinct concerns.

## Decision 5 — No stdio MCP servers for multi-user deployment without sandboxing
**Choice:** stdio servers must be sandboxed; HTTP-only is the default for multi-user.
**Reasoning:** stdio runs unrestricted local subprocesses; cannot be safe in multi-user contexts.

## Decision 6 — MCP is the primary agent-tool transport
**Choice:** MCP adopted as primary protocol; OpenAPI for documentation; no other orchestration framework.
**Reasoning:** MCP is the official AI-agent tool-calling standard.

## Decision 7 — API Layer featured section is separate
**Choice:** APILayer featured section is kept as a distinct "featured" section, not merged into the main catalog.
**Reasoning:** It is a sponsor section, not a catalog category.

## Decision 8 — No live endpoint testing
**Choice:** No Arena.ai-relevant live testing performed; structural parsing only.
**Reasoning:** Safety.

## Decision 9 — Per-API metadata is UNKNOWN
**Choice:** Pricing, quota, rate limits, SDK availability are null/unknown.
**Reasoning:** Not in the README; no independent verification.

## Decision 10 — Arena.ai compatibility claims are INFERRED
**Choice:** All Arena.ai features are INFERRED; source access unavailable.
**Reasoning:** Honest labeling.

## Decision 11 — QA reconciliation mission (ARENA-PUBLIC-API-QA-RECONCILIATION-001)
**Choice:** Data corrections are made as NEW commits only; prior commits are NOT
rewritten; no research files deleted; changes limited to `research/`.
**Reasoning:** Mission constraint; preserves audit trail.
**Alternative rejected:** Force-push or history rewrite — would break the audit trail.

## Decision 12 — Normalize, never fabricate
**Choice:** The QiuXiaoCe Football row (README line 2973) stored backtick-wrapped
values (`Yes`/`Unknown`) in the extracted inventory. The structured fields
(`https`/`cors`) are normalized (trim + strip backticks); raw source values are
preserved in `*_raw` fields. Uncertain semantics are NEVER converted to definite
values (e.g., `No` must not be treated as `Unknown` and vice versa).
**Reasoning:** The mission requires "never convert unknown to definite" while
keeping data integrity — normalization of structural markup is distinct from
claiming information not present in the source.
**Alternative rejected:** Deleting the row or the README fix — README.md is upstream and protected.

## Decision 13 — Arena.ai claims are planning-level
**Choice:** No absolute claims that Arena.ai features exist or are absent
anywhere in the research docs; mission-named areas are labeled as mission-named
areas, not verified capabilities.
**Reasoning:** Arena.ai source unavailable; any existence/absence claim would be
fabricated.
