# RB-003 Secret Expiry Remediation

## Trigger

Key Vault secret or certificate expires within 30 days, 7 days, or 1 day.

## Severity

| Severity | Criteria |
| --- | --- |
| P1 | Secret expires within 24 hours and no tested replacement exists |
| P2 | Secret expires within 7 days |
| P3 | Secret expires within 30 days |

## Prerequisites

- Key Vault Secrets Officer or approved automation identity.
- Service owner confirmation for dependent application.
- Change request for production rotation.

## Procedure

1. Run the secret scan:

   ```bash
   python3 scripts/keyvault/secret_rotation.py --vault-name kv-sql-ops-demo --dry-run
   ```

2. Identify affected applications, owners, and expiry date.
3. Create a change request with rollback plan and test evidence.
4. Rotate the secret through approved automation or service owner process.
5. Validate dependent service connectivity.
6. Close the incident only after the new secret is active and the old value is retired.

## Verification

- Key Vault shows new version with expected expiry.
- Dependent application can authenticate.
- No failed authentication spike appears in Log Analytics.

## Escalation

Escalate to security operations if ownership is unknown, if rotation fails, or if expired credentials cause production authentication failures.

## Evidence Collection

- Secret metadata without secret value.
- Change request link.
- Test result from dependent service.
- Authentication error trend before and after rotation.
