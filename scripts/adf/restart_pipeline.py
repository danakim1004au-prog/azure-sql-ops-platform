#!/usr/bin/env python3
"""Restart an ADF pipeline with bounded retry and dependency validation."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


def run_dependency_check(args: argparse.Namespace) -> dict:
    script = Path(__file__).with_name("dependency_check.py")
    command = [sys.executable, str(script)]
    for flag, value in [
        ("--subscription-id", args.subscription_id),
        ("--resource-group", args.resource_group),
        ("--factory-name", args.factory_name),
        ("--upstream-pipeline", args.upstream_pipeline),
    ]:
        if value:
            command.extend([flag, value])
    if args.skip_sql_connectivity:
        command.append("--skip-sql-connectivity")
    if args.dry_run:
        command.append("--dry-run")

    completed = subprocess.run(command, check=False, capture_output=True, text=True)
    try:
        payload = json.loads(completed.stdout)
    except json.JSONDecodeError:
        payload = {
            "overall_status": "failed",
            "results": [{"name": "dependency_check", "status": "failed", "detail": completed.stderr}],
        }

    payload["exit_code"] = completed.returncode
    return payload


def start_pipeline_run(args: argparse.Namespace) -> str:
    if args.dry_run:
        return f"dryrun-{args.pipeline_name}-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}"

    if not all([args.subscription_id, args.resource_group, args.factory_name]):
        raise ValueError("subscription-id, resource-group, and factory-name are required for live restart")

    try:
        from azure.identity import DefaultAzureCredential
        from azure.mgmt.datafactory import DataFactoryManagementClient
    except ImportError as exc:
        raise RuntimeError(f"Azure SDK missing. Run `pip install -r requirements.txt`: {exc}") from exc

    credential = DefaultAzureCredential()
    client = DataFactoryManagementClient(credential, args.subscription_id)
    response = client.pipelines.create_run(args.resource_group, args.factory_name, args.pipeline_name)
    return response.run_id


def create_incident_payload(pipeline_name: str, run_id: str, reason: str) -> dict:
    return {
        "title": f"ADF pipeline escalation: {pipeline_name}",
        "labels": ["incident", "adf", "itil", "needs-owner"],
        "body": "\n".join(
            [
                "## Incident Description",
                f"Pipeline `{pipeline_name}` requires escalation.",
                "",
                "## Failed Run",
                run_id,
                "",
                "## Reason",
                reason,
                "",
                "## Runbook",
                "RB-002-adf-pipeline-restart.md",
            ]
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Restart failed ADF pipeline safely.")
    parser.add_argument("--pipeline-name", required=True)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--subscription-id")
    parser.add_argument("--resource-group")
    parser.add_argument("--factory-name")
    parser.add_argument("--upstream-pipeline")
    parser.add_argument("--skip-sql-connectivity", action="store_true")
    parser.add_argument("--retry-attempt", type=int, default=1)
    parser.add_argument("--max-retries", type=int, default=3)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    dependency_result = run_dependency_check(args)
    if dependency_result.get("overall_status") != "healthy":
        payload = create_incident_payload(args.pipeline_name, args.run_id, "dependency validation failed")
        print(json.dumps({"action": "escalate", "incident": payload, "dependency_result": dependency_result}, indent=2))
        return 2

    if args.retry_attempt > args.max_retries:
        payload = create_incident_payload(args.pipeline_name, args.run_id, "retry limit exceeded")
        print(json.dumps({"action": "escalate", "incident": payload, "dependency_result": dependency_result}, indent=2))
        return 3

    new_run_id = start_pipeline_run(args)
    action = {
        "action": "restart",
        "pipeline_name": args.pipeline_name,
        "failed_run_id": args.run_id,
        "new_run_id": new_run_id,
        "retry_attempt": args.retry_attempt,
        "run_level": "L2",
        "dependency_result": dependency_result,
    }
    print(json.dumps(action, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
