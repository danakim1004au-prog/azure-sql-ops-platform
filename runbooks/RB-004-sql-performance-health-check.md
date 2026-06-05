# RB-004 SQL Performance Health Check

## Trigger

SQL DTU, CPU, storage, blocking, or query duration alert.

## Severity

| Severity | Criteria |
| --- | --- |
| P1 | Production database unavailable or severe blocking |
| P2 | Sustained performance degradation |
| P3 | Proactive capacity or tuning review |

## Prerequisites

- SQL read access to dynamic management views.
- Log Analytics Reader access.
- Maintenance window approval for index changes.

## Procedure

1. Confirm alert scope, time window, and business impact.
2. Run `scripts/sql/health_check.sql`.
3. Review top slow queries, waits, blocking sessions, storage, and index fragmentation.
4. If index maintenance is needed, create a change request and use `scripts/sql/index_maintenance.sql`.
5. If query regression is suspected, capture execution plan and assign to application owner.

## Verification

- DTU or CPU returns below alert threshold.
- Blocking sessions are cleared.
- Slow query trend improves after approved remediation.

## Escalation

Escalate to DBA or application owner when query plan changes, schema changes, or application code remediation is required.

## Evidence Collection

- Health check output.
- Metric chart for affected time window.
- Query IDs and execution plan references.
- Change request link for maintenance action.
