#!/usr/bin/env python3
"""Create a GitHub issue from an ITIL incident payload."""

from __future__ import annotations

import argparse
import json
import os
import urllib.error
import urllib.request


def create_issue(repo: str, token: str, payload: dict) -> dict:
    request = urllib.request.Request(
        f"https://api.github.com/repos/{repo}/issues",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": "2022-11-28",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8")
        raise RuntimeError(f"GitHub API failed: {exc.code} {detail}") from exc


def main() -> int:
    parser = argparse.ArgumentParser(description="Create ITIL incident issue in GitHub.")
    parser.add_argument("--repo", default=os.getenv("GITHUB_REPOSITORY"))
    parser.add_argument("--title", required=True)
    parser.add_argument("--body", required=True)
    parser.add_argument("--priority", default="P2")
    parser.add_argument("--service", default="Azure Data Factory")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    payload = {
        "title": args.title,
        "body": args.body,
        "labels": ["incident", args.priority, "itil", args.service.lower().replace(" ", "-")],
    }

    if args.dry_run:
        print(json.dumps({"dry_run": True, "payload": payload}, indent=2))
        return 0

    token = os.getenv("GITHUB_TOKEN")
    if not args.repo:
        raise SystemExit("repo is required. Pass --repo owner/name or set GITHUB_REPOSITORY.")
    if not token:
        raise SystemExit("GITHUB_TOKEN is required to create an issue.")

    issue = create_issue(args.repo, token, payload)
    print(json.dumps({"issue_url": issue["html_url"], "number": issue["number"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
