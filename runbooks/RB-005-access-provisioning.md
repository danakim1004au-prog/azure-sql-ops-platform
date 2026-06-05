# RB-005 Access Provisioning

## Trigger

Request to grant, review, or revoke Azure SQL platform access.

## Severity

| Severity | Criteria |
| --- | --- |
| P1 | Access issue blocks active incident recovery |
| P2 | Production access request for planned work |
| P3 | Routine access review or revocation |

## Prerequisites

- Approved change or access request.
- Named user or managed identity.
- Business justification and expiry date for elevated access.

## Procedure

1. Confirm requester identity, service, role, and duration.
2. Validate least-privilege role selection.
3. Run current access audit:

   ```sql
   -- Open scripts/sql/access_audit.sql in Azure Data Studio.
   ```

4. Apply access using Entra group membership or database role assignment.
5. Record approval, command output, and expiry date.
6. Schedule revocation or review.

## Verification

- User or identity can perform approved action only.
- No direct owner-level access is granted without explicit approval.
- Access audit shows expected role membership.

## Escalation

Escalate to security operations for privileged role requests, break-glass access, or unknown identity ownership.

## Evidence Collection

- Approval record.
- Access audit before and after.
- Expiry date or review date.
- Change request link if production access changed.
