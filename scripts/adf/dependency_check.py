#!/usr/bin/env python3
"""Validate upstream dependencies before restarting an ADF pipeline."""

from __future__ import annotations

import argparse
import json
import socket
from dataclasses import asdict, dataclass
from datetime import datetime, timezone


@dataclass
class DependencyResult:
    name: str
    status: str
    detail: str


def check_tcp(host: str, port: int, timeout: int, dry_run: bool) -> DependencyResult:
    if dry_run:
        return DependencyResult("source_sql_connectivity", "healthy", f"dry-run assumed {host}:{port} reachable")

    try:
        with socket.create_connection((host, port), timeout=timeout):
            return DependencyResult("source_sql_connectivity", "healthy", f"{host}:{port} reachable")
    except OSError as exc:
        return DependencyResult("source_sql_connectivity", "failed", str(exc))


def skipped_sql_check() -> DependencyResult:
    return DependencyResult("source_sql_connectivity", "skipped", "SQL connectivity check skipped by operator")


def check_storage(storage_account: str | None, dry_run: bool) -> DependencyResult:
    if dry_run:
        return DependencyResult("source_storage_access", "healthy", "dry-run assumed storage reachable")

    if not storage_account:
        return DependencyResult("source_storage_access", "skipped", "no storage account supplied")

    return DependencyResult(
        "source_storage_access",
        "manual",
        "configure Azure SDK validation for blob/container access in deployed environment",
    )


def check_upstream_pipeline(pipeline_name: str | None, dry_run: bool) -> DependencyResult:
    if dry_run:
        return DependencyResult("upstream_pipeline_completion", "healthy", "dry-run assumed upstream succeeded")

    if not pipeline_name:
        return DependencyResult("upstream_pipeline_completion", "skipped", "no upstream pipeline supplied")

    return DependencyResult(
        "upstream_pipeline_completion",
        "manual",
        "configure Data Factory SDK lookup for latest upstream run status in deployed environment",
    )


def check_adf_pipeline(
    subscription_id: str | None,
    resource_group: str | None,
    factory_name: str | None,
    upstream_pipeline: str | None,
    dry_run: bool,
) -> DependencyResult:
    if dry_run or not upstream_pipeline:
        return check_upstream_pipeline(upstream_pipeline, dry_run)

    if not all([subscription_id, resource_group, factory_name]):
        return DependencyResult(
            "upstream_pipeline_completion",
            "skipped",
            "subscription, resource group, or factory name missing",
        )

    try:
        from azure.identity import DefaultAzureCredential
        from azure.mgmt.datafactory import DataFactoryManagementClient
        from azure.mgmt.datafactory.models import RunFilterParameters
    except ImportError as exc:
        return DependencyResult("upstream_pipeline_completion", "failed", f"Azure SDK missing: {exc}")

    credential = DefaultAzureCredential()
    client = DataFactoryManagementClient(credential, subscription_id)
    runs = client.pipeline_runs.query_by_factory(
        resource_group,
        factory_name,
        RunFilterParameters(
            last_updated_after=datetime(2020, 1, 1, tzinfo=timezone.utc),
            last_updated_before=datetime.now(timezone.utc),
        ),
    )
    matching = [run for run in runs.value if run.pipeline_name == upstream_pipeline]
    if not matching:
        return DependencyResult("upstream_pipeline_completion", "failed", "no upstream runs found")

    latest = sorted(matching, key=lambda run: run.last_updated or datetime.min.replace(tzinfo=timezone.utc))[-1]
    if latest.status == "Succeeded":
        return DependencyResult("upstream_pipeline_completion", "healthy", f"latest upstream run {latest.run_id} succeeded")
    return DependencyResult("upstream_pipeline_completion", "failed", f"latest upstream status: {latest.status}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate ADF upstream dependencies.")
    parser.add_argument("--source-sql-host", default="localhost")
    parser.add_argument("--source-sql-port", type=int, default=1433)
    parser.add_argument("--skip-sql-connectivity", action="store_true")
    parser.add_argument("--storage-account")
    parser.add_argument("--upstream-pipeline")
    parser.add_argument("--subscription-id")
    parser.add_argument("--resource-group")
    parser.add_argument("--factory-name")
    parser.add_argument("--timeout", type=int, default=5)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    results = [
        skipped_sql_check()
        if args.skip_sql_connectivity
        else check_tcp(args.source_sql_host, args.source_sql_port, args.timeout, args.dry_run),
        check_storage(args.storage_account, args.dry_run),
        check_adf_pipeline(
            args.subscription_id,
            args.resource_group,
            args.factory_name,
            args.upstream_pipeline,
            args.dry_run,
        ),
    ]

    failed = [result for result in results if result.status == "failed"]
    payload = {
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "overall_status": "failed" if failed else "healthy",
        "results": [asdict(result) for result in results],
    }
    print(json.dumps(payload, indent=2))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
