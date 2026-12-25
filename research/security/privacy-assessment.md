# Privacy Assessment — Arena.ai Integration Center

**Verification date:** 2026-12-25
**Evidence classification:** INFERRED (no Arena.ai source)

---

## 1. Data minimization

- Only connection-required data is stored (no raw API responses by default).
- Usage metering uses hashes, not raw identifiers.
- All external data leaves Arena.ai over the user's chosen channel — not by default.

## 2. Retention policy (proposed)

| Data | Retention | Deletion |
|---|---|---|
| Connection credentials | Deleted on connection deletion | Auto |
| Usage records | 90 days default | Auto |
| IntegrationLog | 30 days | Auto |
| AuditEvent | 1 year | Compliance |
| Connection health | 90 days | Auto |

## 3. External provider disclosure

- Before a user connects a service, Arena.ai displays:
  - What data will be sent to the provider.
  - Whether Arena.ai stores the response.
  - Whether the provider is personal-data-related.

## 4. Consent

- First connection to a server requires explicit consent (per-connection disclosure).
- Personal-data servers require explicit identity-confirmation.
- Destructive tools require per-call confirmation.

## 5. Logging policies

- Logs never contain secrets.
- Logs redact personal data.
- Logs are user-visible (connection owner).
- Logs cannot be shared outside the user's account.

## 6. Data deletion

- User deletion: all connections, credentials, logs, usage records deleted.
- Connection deletion: all connection-specific data deleted.
- Data export: available to user; includes connection metadata and usage records.

## 7. Audit trail

- Every credential access, connection change, tool execution is logged.
- Logs are viewable by connection owner.
- Logs are immutable (audit).

## 8. Known gaps

- Arena.ai's retention policy must be aligned — not inspected here.
- GDPR / KVKK compliance must be reviewed by legal.
- EU-specific workstreams must be reviewed with legal.
