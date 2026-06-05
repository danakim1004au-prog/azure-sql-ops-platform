# ITIL Process

## Incident Management

Incidents are created when an unplanned interruption or degradation affects Azure SQL, ADF, Logic Apps, Key Vault, or dependent data services.

| Priority | Criteria | Target Response | Example |
| --- | --- | --- | --- |
| P1 | Production outage, data load blocked, or customer-facing service impact | 15 minutes | ADF critical load fails after three restart attempts |
| P2 | Degraded service or failed control with workaround available | 30 minutes | SQL DTU saturation with delayed reporting |
| P3 | Non-urgent operational issue or proactive remediation | 1 business day | Secret expires in 30 days |

## Incident Lifecycle

1. Detect alert or operator report.
2. Create incident issue from the matching template.
3. Assign priority, service, business impact, and runbook.
4. Collect evidence from Azure Monitor, Log Analytics, pipeline run history, and SQL checks.
5. Restore service using the approved runbook.
6. Verify service health and stakeholder communication.
7. Record root cause, resolution steps, and post-incident actions.
8. Close only after evidence is attached and owner approval is recorded.

## Change Enablement

Changes are required for planned modifications to SQL configuration, ADF pipeline logic, Key Vault rotation policy, alert thresholds, Terraform modules, or access model.

| Change Type | Use Case | Approval |
| --- | --- | --- |
| Standard | Pre-approved, low-risk repeatable operation | Service owner |
| Normal | Planned configuration or code change | CAB or technical approver |
| Emergency | Urgent fix for active incident | Incident commander and service owner |

Every change request must include business reason, risk, rollback plan, testing evidence, and change window.

## Problem Management

Problem records are created when incidents repeat, root cause is unknown, or a workaround becomes permanent. The output should be a corrective action, monitoring improvement, runbook update, or architecture change.

## Knowledge Management

Runbooks in `runbooks/` are the source of operational truth. Update them whenever an incident reveals a missing verification step, command, escalation path, or evidence requirement.
