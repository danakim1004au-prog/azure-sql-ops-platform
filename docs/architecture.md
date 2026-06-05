# Architecture

## Goal

Build an Azure SQL operations platform that proves production support capability: database operations, ADF pipeline recovery, ITIL governance, and automation evidence.

## Logical Components

| Component | Purpose |
| --- | --- |
| Azure SQL Database | Primary managed relational data platform |
| Azure Data Factory | Data pipeline orchestration and dependency-aware recovery |
| Logic Apps | Notification, escalation, and operator handoff |
| Azure Monitor | Metrics, scheduled query alerts, and action groups |
| Log Analytics Workspace | Central evidence store for SQL, ADF, Key Vault, and automation logs |
| Key Vault | Secret and certificate lifecycle management |
| Managed Identity | Passwordless access from automation components |
| GitHub Issues | ITIL-style incident, problem, and change records |

## Operational Flow

1. Terraform provisions SQL, ADF, Key Vault, Monitor, Logic Apps, and diagnostic settings.
2. Azure SQL and ADF emit metrics and logs into Log Analytics.
3. Azure Monitor detects backup failure, DTU pressure, failed connections, ADF failure, and Key Vault secret expiry.
4. Action Groups call Logic Apps and automation scripts.
5. ADF run-level automation validates dependencies before restarting failed pipelines.
6. After repeated failure, automation opens an ITIL incident issue with runbook links and evidence.
7. Operators follow runbooks, record verification, and create change requests when remediation needs planned work.

## Design Principles

- Prefer managed identity over stored credentials.
- Treat automatic restart as safe only after dependency validation passes.
- Stop automation after bounded retries and escalate with evidence.
- Keep runbooks executable by junior operators while preserving escalation paths.
- Capture every incident with trigger, impact, diagnosis, resolution, verification, and follow-up actions.

## Monitoring Signals

| Domain | Signals |
| --- | --- |
| SQL Availability | Backup status, failed connections, deadlocks, storage usage |
| SQL Performance | DTU or CPU pressure, slow queries, waits, index fragmentation |
| ADF Reliability | Failed pipeline runs, activity retry count, dependency failure |
| Security | Key Vault secret expiry, access changes, SQL role drift |
| Governance | Change window adherence, incident SLA, post-incident action completion |
