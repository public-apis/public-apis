# Licensing Analysis — public-apis

**Verification date:** 2026-12-25
**Evidence classification:** VERIFIED (LICENSE file, repository metadata)

---

## Repository license

**MIT License** (c) 2022 public-apis

```
MIT License
Copyright (c) 2022 public-apis

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software...
```

Full text: `LICENSE` in the repository root.

## What this license covers

- Repository content (README.md, scripts, workflows, CONTRIBUTING, .gitignore, etc.) — free to reuse, modify, redistribute (with the copyright notice).
- The catalog content itself (API names, descriptions, URLs) — free to reuse.

## What this license does NOT cover

- The listed APIs' own terms — the catalog is a directory, not a grant of access to any API.
- Each API's data — each listed API has its own terms of service; the catalog does not grant any right to use any listed API's data.
- API descriptions' attribution — Arena.ai should credit the upstream repository when redistributing catalog content.

## Arena.ai implications

### Compliant uses

- Importing the catalog as a **discovery source** (API names, descriptions, URLs) for the Integration Center's Marketplace — MIT-licensed, free to reuse with attribution.
- Mirroring or adapting the catalog as an internal reference — MIT-licensed.
- Building on the catalog's two-layer validation pattern (PR-time + daily sweep) — MIT-licensed scripts.
- Distilling categories into an integration schema — free to do.

### Not compliant / requires review

- Redistributing any listed API's **documentation** without checking its own
  terms (e.g., some APIs have strict terms about the use of their docs).
- Making the catalog a **marketing tool** (upstream CONTRIBUTING.md explicitly
  refuses marketing PR submissions; Arena.ai should not do this either).
- Claiming the catalog is an "official" endorsement of any listed API.

### Recommended attribution

When redistributing catalog content, include:
> API catalog sourced from [public-apis](https://github.com/public-apis/public-apis) (MIT License)

## Related upstream licenses

- APILayer-featured section in the README is part of the upstream catalog and
  is MIT-licensed; APILayer is the sponsor of the upstream repo.
- MCP servers in the MCP Servers section may have their own licenses
  (CONTRIBUTING.md is explicit that MCP entries are independent).
- Each listed API (and MCP server) has its own license — Arena.ai must check
  per-entry before claiming any specific license.

**Unknowns:** no catalog-wide license for any single API has been verified
during this mission. Per-API licenses must be verified by Arena.ai's Integration
Center before any redistribution or product claim.
