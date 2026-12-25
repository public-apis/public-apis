# Cost Control — Arena.ai Integration Center

**Verification date:** 2026-12-25
**Evidence classification:** INFERRED

---

## 1. Why cost control is necessary

The public-apis catalog mixes free, freemium, and paid APIs. Connecting paid
APIs without limits would surprise users with bills and create uncontrolled
spend.

## 2. Cost model (proposed)

- **Free-tier providers** — unmetered; no billing.
- **Freemium providers** — free quota; paid per-call or per-tier.
- **Paid-only providers** — Arena.ai must pay per call OR the user is billed.

## 3. Controls

### 3.1 Per-user budget
- Default: 0 (opt-out requires explicit user action).
- Configurable per user ($ cap).
- Alerts at 80% and 100% of budget.
- Auto-disable when budget exceeded (with confirmation prompt).

### 3.2 Per-workspace budget
- Same as per-user, applied at workspace level.

### 3.3 Per-connection request limits
- Configurable per provider.
- Default: no limit for free providers; 1000/day for freemium providers.

### 3.4 Cost estimation
- For each provider, Arena.ai estimates:
  - Per-request cost (if known).
  - Total monthly cost (if quota exists).
- Displayed in Connection Manager.

### 3.5 Unexpected-cost prevention
- Spend-confirmation screen before the first expensive call.
- Spending kill-switch when the provider returns an error that indicates
  unauthorized usage.

## 4. Known gaps

- No authoritative pricing data is in the public-apis catalog.
- Per-provider pricing must be verified against official sources before any
  billing policy can be applied.

## 5. Failure modes

- Provider changes pricing mid-month — must be re-verified.
- Provider returns unauthorized usage error — must be surfaced.
- Arena.ai metering bugs — must be reviewed.
