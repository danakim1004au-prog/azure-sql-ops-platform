# RB-006 Incident Escalation

## Trigger

Automation reaches retry limit, dependency validation fails, incident impact increases, or a runbook cannot restore service.

## Severity

| Severity | Criteria |
| --- | --- |
| P1 | Critical business service unavailable |
| P2 | Degraded production service with SLA risk |
| P3 | Non-production or low-impact issue requiring owner input |

## Prerequisites

- Incident issue exists.
- Evidence from the triggering runbook is attached.
- Current owner and service impact are known.

## Procedure

1. Confirm impact, start time, affected service, and current mitigation.
2. Assign incident commander for P1.
3. Notify service owner through Logic Apps or Teams/email path.
4. Attach runbook evidence, failed run IDs, dependency output, and current status.
5. Define next action owner and next update time.
6. If remediation requires production change, create emergency change request.
7. After resolution, record root cause and post-incident actions.

## Verification

- Stakeholders received update.
- Owner accepted next action.
- Incident issue has timeline, evidence, root cause, and closure notes.

## Escalation

Escalate to Microsoft Support for Azure platform issues, to data engineering for upstream pipeline or schema issues, and to security operations for identity or secret failures.

## Evidence Collection

- Alert payload.
- Automation logs.
- Dependency check output.
- Customer or stakeholder update.
- RCA and action items.
