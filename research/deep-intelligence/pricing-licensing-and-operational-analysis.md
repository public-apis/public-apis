# Pricing, Licensing & Operational Analysis

**Scope:** offline, source-data-only.

## 1. Pricing

**No pricing data exists in the source.** The README's API table has no pricing column; the APILayer featured table has a Postman button, not a price. The bundle preserves this by `pricing_note = null` everywhere.

Specifically:

| Field | API | MCP |
|---|---|---|
| `pricing_note` | null (all 2,813) | null (all 106) |
| pricing class | not in source | not in source |

Arena.ai must NOT infer pricing from "free"/"no key" claims or category names. For a chicken-and-egg judgment, the only defensible signal is `auth = No` → likely anonymous use, but pricing still unstated.

## 2. Licensing

**Per-record license is not recorded anywhere in the source.** The only licensing signal in the repository is the top-level `LICENSE` file (MIT, 21 lines, © 2026? — see "License" section below) — this is the license of the catalog repository itself, not of the individual APIs it lists.

| Field | API | MCP |
|---|---|---|
| `license` | null (all 2,813) | null (all 106) |

**Category-level licensing: none recorded.** No source file enumerates the legal/commercial terms of any listed API. The APILayer sponsorship is documented in README (sponsored banner + one free key), and publicapis.lol is the advertised "official home" of the repo.

**Operational risk:** Arena.ai consumers must assume each listed API has its own terms of service and/or commercial license, unknown and unverified, with no guarantee that the source-listed URL is a working endpoint.

## 3. Operational constraints

### 3.1 APILayer sponsorship

The README advertises sponsorship:

- APILayer logo banner + "One free API key" + "Get your free API key"
- APILayer APIs section (11 featured entries, 3-column layout)
- Links to `apilayer.com/products` and `app.apilayer.com`

This is a **sponsorship, not a license**. Arena.ai must not interpret sponsorship as authorization to redistribute or depend on this sponsor's product.

### 3.2 Upstream hosting

The README advertises `publicapis.lol` as the "official home" — that is an external service with its own sync/validation pipeline (daily status checks). This repository is documentation, not the live service. Nothing in this repository monitors the upstream service; nothing verifies it.

### 3.3 Rate limits

**None stated.** No per-record rate-limit, throttle or quota note appears anywhere in the source or in the bundle.

### 3.4 Operational state

| State | Source |
|---|---|
| Catalog availability | source-listed only; never live-verified |
| Record availability (API/MCP) | 2,813 / 106 source-listed |
| Record freshness | 2026-12-25 snapshot, README HEAD = 48c3fcf (squash) |
| CI coverage | CI on master only; research branch unguarded |
| Provenance | squashed master; 17 same-day research commits |

## 4. Legal/operational constraints vs. use by Arena.ai

- **Do not redistribute or proxy** any listed API without its terms-of-service.
- **Do not treat the README's "free" / "no key" claims** as licensing guarantees.
- **Do not treat the APILayer sponsorship** as an authorization to bill or resell.
- **Do not expect marketplace/community licensing** for any record.
- The MIT license covers this repository (README, scripts, research artifacts) — and nothing else.
