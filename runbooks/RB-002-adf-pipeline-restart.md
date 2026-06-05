# RB-002 ADF Pipeline Restart

## Trigger

ADF pipeline run fails or times out for a critical SQL load pipeline.

## Severity

| Severity | Criteria |
| --- | --- |
| P1 | Business-critical data load is blocked after three attempts |
| P2 | Pipeline failed once and SLA risk is present |
| P3 | Non-critical failed run or manual replay request |

## Run Levels

| Level | Action |
| --- | --- |
| L0 Observe | Collect failed run state and activity error details |
| L1 Validate | Run dependency checks before any restart |
| L2 Restart | Restart failed pipeline when dependencies are healthy |
| L3 Escalate | Open incident and notify owner after repeated failure |

## Prerequisites

- Data Factory Contributor or approved automation identity.
- Access to upstream SQL, storage, and dependent pipeline run history.
- Incident issue for P1/P2 events.

## Procedure

1. Capture failed pipeline name, run ID, failure time, and error message.
2. Run dependency validation:

   ```bash
   python3 scripts/adf/dependency_check.py --dry-run
   ```

3. If dependencies are healthy, restart or resubmit:

   ```bash
   python3 scripts/adf/restart_pipeline.py --pipeline-name daily-sql-load --run-id failed-run-001
   ```

4. If dependencies fail, do not restart. Escalate to the owning upstream team.
5. If the restart fails three times, open a P1/P2 incident issue and trigger Logic Apps notification.

## Verification

- New pipeline run status is `Succeeded`.
- Downstream SQL table row count or freshness check passes.
- Incident issue includes failed run ID, new run ID, dependency result, and final status.

## Escalation

Escalate to data engineering when dependency failure is upstream. Escalate to cloud operations when ADF integration runtime, identity, or network access is failing.

## Evidence Collection

- ADF pipeline run screenshot.
- Activity error details.
- Dependency check output.
- Restart command output or automation log.
