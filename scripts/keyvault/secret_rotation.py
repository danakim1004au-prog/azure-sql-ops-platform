#!/usr/bin/env python3
"""Scan Key Vault secret expiry and emit rotation actions."""

from __future__ import annotations

import argparse
import json
import secrets
import string
from datetime import datetime, timedelta, timezone


def dry_run_secrets() -> list[dict]:
    now = datetime.now(timezone.utc)
    return [
        {"name": "sql-app-connection", "expires_on": (now + timedelta(days=6)).isoformat(), "owner": "data-platform"},
        {"name": "adf-webhook-token", "expires_on": (now + timedelta(days=28)).isoformat(), "owner": "cloud-ops"},
    ]


def classify(days_remaining: int) -> str:
    if days_remaining <= 1:
        return "P1"
    if days_remaining <= 7:
        return "P2"
    if days_remaining <= 30:
        return "P3"
    return "none"


def generate_secret_value(length: int = 32) -> str:
    alphabet = string.ascii_letters + string.digits + "-_=+"
    return "".join(secrets.choice(alphabet) for _ in range(length))


def live_secrets(vault_name: str) -> list[dict]:
    try:
        from azure.identity import DefaultAzureCredential
        from azure.keyvault.secrets import SecretClient
    except ImportError as exc:
        raise RuntimeError(f"Azure SDK missing. Run `pip install -r requirements.txt`: {exc}") from exc

    client = SecretClient(vault_url=f"https://{vault_name}.vault.azure.net", credential=DefaultAzureCredential())
    records = []
    for props in client.list_properties_of_secrets():
        expires_on = props.expires_on
        if not expires_on:
            continue
        records.append(
            {
                "name": props.name,
                "expires_on": expires_on.isoformat(),
                "owner": (props.tags or {}).get("owner", "unknown"),
            }
        )
    return records


def rotate_secret(vault_name: str, secret_name: str, expires_days: int) -> dict:
    try:
        from azure.identity import DefaultAzureCredential
        from azure.keyvault.secrets import SecretClient
    except ImportError as exc:
        raise RuntimeError(f"Azure SDK missing. Run `pip install -r requirements.txt`: {exc}") from exc

    client = SecretClient(vault_url=f"https://{vault_name}.vault.azure.net", credential=DefaultAzureCredential())
    expires_on = datetime.now(timezone.utc) + timedelta(days=expires_days)
    new_version = client.set_secret(secret_name, generate_secret_value(), expires_on=expires_on)
    return {"secret_name": secret_name, "version": new_version.properties.version, "expires_on": expires_on.isoformat()}


def main() -> int:
    parser = argparse.ArgumentParser(description="Scan Key Vault secrets for expiry.")
    parser.add_argument("--vault-name", required=True)
    parser.add_argument("--threshold-days", type=int, default=30)
    parser.add_argument("--rotate-secret")
    parser.add_argument("--new-expiry-days", type=int, default=90)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    if args.rotate_secret and not args.dry_run:
        print(json.dumps({"rotation": rotate_secret(args.vault_name, args.rotate_secret, args.new_expiry_days)}, indent=2))
        return 0

    now = datetime.now(timezone.utc)
    secrets_to_scan = dry_run_secrets() if args.dry_run else live_secrets(args.vault_name)
    actions = []
    for secret in secrets_to_scan:
        expires_on = datetime.fromisoformat(secret["expires_on"])
        days_remaining = (expires_on - now).days
        if days_remaining <= args.threshold_days:
            actions.append(
                {
                    "secret_name": secret["name"],
                    "owner": secret["owner"],
                    "days_remaining": days_remaining,
                    "priority": classify(days_remaining),
                    "recommended_action": "create change request and rotate secret",
                }
            )

    print(json.dumps({"vault_name": args.vault_name, "actions": actions}, indent=2))
    return 1 if any(action["priority"] in {"P1", "P2"} for action in actions) else 0


if __name__ == "__main__":
    raise SystemExit(main())
