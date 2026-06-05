# RB-001 Backup Failure

## Trigger

Azure Monitor alert or operator report that Azure SQL automated backup, PITR readiness, or LTR policy validation failed.

## Severity

| Severity | Criteria |
| --- | --- |
| P1 | Production database has no valid recent restore point |
| P2 | Backup is delayed but prior restore point exists |
| P3 | LTR policy drift or proactive backup evidence request |

## Prerequisites

- Azure SQL Reader or SQL DB Contributor access.
- Log Analytics Reader access.
- Approved incident issue with affected database and business impact.

## Procedure

1. Confirm database name, server, environment, and last successful restore point.
2. Check Azure SQL backup retention and LTR policy.
3. Query SQL health evidence using `scripts/sql/health_check.sql`.
4. Review Azure Activity for recent changes to database, firewall, identity, or policy.
5. Classify the failure cause: policy drift, storage pressure, platform issue, access issue, or unknown.
6. If restore point is missing for production, escalate as P1 and contact Microsoft Support.
7. If policy drift is found, raise a change request and restore the Terraform-backed policy.

## Verification

- Current restore point is visible in Azure SQL backup settings.
- PITR retention is 7 days.
- LTR policy shows weekly retention of 4 weeks and monthly retention of 12 months.
- Incident issue contains screenshot or command output evidence.

## Escalation

Escalate to database owner and cloud operations lead if no valid restore point exists, if restore validation fails, or if the issue repeats within 7 days.

## Evidence Collection

- Azure SQL backup settings screenshot.
- Log Analytics query output.
- Azure Activity entries for recent configuration changes.
- Change request link if policy remediation is required.
