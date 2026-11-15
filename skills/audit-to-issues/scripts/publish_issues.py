#!/usr/bin/env python3
"""Publish frontend-audit issue drafts with fingerprint dedupe and a cap."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path
from typing import Any


REQUIRED_SECTIONS = (
    "**Category:**",
    "**Summary:**",
    "**Current behavior:**",
    "**Desired behavior:**",
    "**Key interfaces:**",
    "**Acceptance criteria:**",
    "**Verification:**",
    "**Out of scope:**",
)

FINGERPRINT_RE = re.compile(r"<!--\s*audit-fingerprint:\s*([^\s>]+)\s*-->")
TITLE_RE = re.compile(r"^#\s+(.+)$", re.M)
LABELS_RE = re.compile(r"^Labels:\s*(.+)$", re.M)
FINGERPRINT_LINE_RE = re.compile(r"^Fingerprint:\s*`([^`]+)`", re.M)

DEFAULT_LABELS = ["ready-for-agent", "audit:frontend-checklist"]
DEFAULT_HUMAN_LABEL = "ready-for-human"


def slug(value: str) -> str:
    value = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return value or "finding"


def stable_fingerprint(title: str, body: str) -> str:
    digest = hashlib.sha256(f"{title}\n{body}".encode()).hexdigest()[:16]
    return f"audit/generated/{digest}/v1"


def extract_fingerprint(body: str) -> str | None:
    match = FINGERPRINT_RE.search(body or "")
    return match.group(1) if match else None


def parse_draft(path: Path) -> dict[str, Any]:
    text = path.read_text()
    title_match = TITLE_RE.search(text)
    if not title_match:
        raise ValueError(f"{path}: missing '# Title' heading")

    if "## Agent Brief" not in text:
        raise ValueError(f"{path}: missing '## Agent Brief' section")

    title = title_match.group(1).strip()
    body = text.split("## Agent Brief", 1)[1].lstrip()
    body = "## Agent Brief\n\n" + body

    missing = [section for section in REQUIRED_SECTIONS if section not in body]
    if missing:
        raise ValueError(f"{path}: missing required section(s): {', '.join(missing)}")

    labels_match = LABELS_RE.search(text)
    labels = []
    if labels_match:
        labels = [item.strip().strip("`") for item in labels_match.group(1).split(",")]
        labels = [item for item in labels if item]
    if not labels:
        labels = list(DEFAULT_LABELS)
    if not any(label.startswith("ready-for-") for label in labels):
        labels.insert(0, "ready-for-agent")

    fingerprint_match = FINGERPRINT_LINE_RE.search(text)
    fingerprint = fingerprint_match.group(1) if fingerprint_match else stable_fingerprint(title, body)
    full_body = f"<!-- audit-fingerprint: {fingerprint} -->\n\n{body}"

    return {
        "path": path,
        "title": title,
        "labels": labels,
        "fingerprint": fingerprint,
        "body": full_body,
    }


def load_config(repo_root: Path) -> dict[str, Any]:
    config: dict[str, Any] = {
        "repo": None,
        "max_issues": 10,
        "labels": list(DEFAULT_LABELS),
        "human_label": DEFAULT_HUMAN_LABEL,
    }
    config_path = repo_root / ".audit.toml"
    if not config_path.exists():
        return config

    data = tomllib.loads(config_path.read_text())
    project = data.get("project", {})
    audit = data.get("audit", {})
    issues = data.get("issues", {})
    config["repo"] = project.get("repo")
    config["max_issues"] = int(audit.get("max_issues", config["max_issues"]))
    config["labels"] = list(issues.get("labels", config["labels"]))
    config["human_label"] = issues.get("human_label", config["human_label"])
    return config


def latest_audit_dir(repo_root: Path) -> Path:
    audit_root = repo_root / ".audit"
    if not audit_root.is_dir():
        raise FileNotFoundError(f"{audit_root}: audit directory not found")
    dirs = [path for path in audit_root.iterdir() if path.is_dir()]
    if not dirs:
        raise FileNotFoundError(f"{audit_root}: no audit run directories found")
    return sorted(dirs, key=lambda path: path.name)[-1]


def infer_repo(repo_root: Path) -> str | None:
    try:
        result = subprocess.run(
            ["git", "-C", str(repo_root), "remote", "get-url", "origin"],
            check=True,
            capture_output=True,
            text=True,
        )
    except (subprocess.CalledProcessError, FileNotFoundError):
        return None
    match = re.search(r"github\.com[:/]([^/]+/[^/]+?)(?:\.git)?$", result.stdout.strip())
    return match.group(1) if match else None


def run_gh(args: list[str]) -> str:
    result = subprocess.run(["gh", *args], check=False, capture_output=True, text=True)
    if result.returncode != 0:
        message = (result.stderr or result.stdout).strip()
        raise RuntimeError(f"gh {' '.join(args)} failed: {message}")
    return result.stdout


def fetch_existing_issues(repo: str) -> list[dict[str, Any]]:
    output = run_gh(
        [
            "issue",
            "list",
            "--repo",
            repo,
            "--state",
            "all",
            "--limit",
            "1000",
            "--json",
            "number,title,state,body,url",
        ]
    )
    return json.loads(output or "[]")


def plan_issues(
    drafts: list[dict[str, Any]],
    existing: list[dict[str, Any]],
    max_issues: int,
) -> dict[str, list[dict[str, Any]]]:
    existing_by_fingerprint: dict[str, dict[str, Any]] = {}
    for issue in existing:
        fingerprint = extract_fingerprint(issue.get("body", ""))
        if fingerprint:
            existing_by_fingerprint[fingerprint] = issue

    plan: dict[str, list[dict[str, Any]]] = {"create": [], "skip": []}
    seen: set[str] = set()
    for draft in drafts:
        item = {
            "file": str(draft["path"]),
            "title": draft["title"],
            "fingerprint": draft["fingerprint"],
            "labels": draft["labels"],
            "body": draft["body"],
        }
        if draft["fingerprint"] in existing_by_fingerprint:
            issue = existing_by_fingerprint[draft["fingerprint"]]
            plan["skip"].append(
                {
                    **item,
                    "reason": "already-filed",
                    "issue": issue.get("url"),
                    "state": issue.get("state"),
                }
            )
            continue
        if draft["fingerprint"] in seen:
            plan["skip"].append({**item, "reason": "duplicate-draft"})
            continue
        if len(plan["create"]) >= max_issues:
            plan["skip"].append({**item, "reason": "cap"})
            continue
        seen.add(draft["fingerprint"])
        plan["create"].append(item)
    return plan


def ensure_labels(repo: str, labels: set[str]) -> None:
    output = run_gh(["label", "list", "--repo", repo, "--limit", "200", "--json", "name"])
    existing = {item["name"] for item in json.loads(output or "[]")}
    colors = {
        "ready-for-agent": "0E8A16",
        "ready-for-human": "D93F0B",
        "accessibility": "5319E7",
        "bug": "D73A4A",
    }
    for label in sorted(labels - existing):
        color = colors.get(label, "1D76DB")
        result = subprocess.run(
            [
                "gh",
                "label",
                "create",
                label,
                "--repo",
                repo,
                "--color",
                color,
                "--description",
                "Created by the frontend audit pipeline",
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        if result.returncode != 0 and "already exists" not in (result.stderr or "").lower():
            raise RuntimeError(f"failed to create label {label}: {result.stderr.strip()}")


def publish_plan(repo: str, audit_dir: Path, plan: dict[str, list[dict[str, Any]]]) -> list[dict[str, Any]]:
    ensure_labels(repo, {label for item in plan["create"] for label in item["labels"]})
    rendered_dir = audit_dir / "rendered"
    rendered_dir.mkdir(exist_ok=True)
    published = []
    for item in plan["create"]:
        body_path = rendered_dir / f"{slug(item['title'])}.md"
        body_path.write_text(item["body"])
        command = [
            "gh",
            "issue",
            "create",
            "--repo",
            repo,
            "--title",
            item["title"],
            "--body-file",
            str(body_path),
        ]
        for label in item["labels"]:
            command += ["--label", label]
        result = subprocess.run(command, check=False, capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(f"failed to create {item['title']}: {result.stderr.strip()}")
        url = result.stdout.strip()
        published.append({**item, "url": url})
        print(url)
    return published


def write_json(path: Path, data: Any) -> None:
    path.write_text(json.dumps(data, indent=2) + "\n")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", help="GitHub repo, owner/name. Defaults to .audit.toml or origin.")
    parser.add_argument("--audit-dir", type=Path, help="Audit run directory. Defaults to the latest under .audit/.")
    parser.add_argument("--max", type=int, help="Maximum new issues to create in this run.")
    parser.add_argument("--publish", action="store_true", help="Create issues. Without this flag the command is a dry run.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    repo_root = Path.cwd()
    config = load_config(repo_root)
    repo = args.repo or config["repo"] or infer_repo(repo_root)
    if not repo:
        print("No repo. Pass --repo or set [project].repo in .audit.toml.", file=sys.stderr)
        return 2

    audit_dir = args.audit_dir or latest_audit_dir(repo_root)
    issue_dir = audit_dir / "issues"
    if not issue_dir.is_dir():
        print(f"No issue drafts at {issue_dir}. Run frontend-audit first.", file=sys.stderr)
        return 2

    paths = sorted(issue_dir.glob("*.md"))
    if not paths:
        print(f"No issue drafts at {issue_dir}. Run frontend-audit first.", file=sys.stderr)
        return 2

    drafts = []
    for path in paths:
        try:
            drafts.append(parse_draft(path))
        except ValueError as error:
            print(error, file=sys.stderr)
            return 2

    max_issues = args.max if args.max is not None else config["max_issues"]
    existing = fetch_existing_issues(repo)
    plan = plan_issues(drafts, existing, max_issues)
    write_json(audit_dir / "publish-plan.json", plan)

    print(f"repo: {repo}")
    print(f"audit: {audit_dir}")
    print(f"create: {len(plan['create'])}  skip: {len(plan['skip'])}  cap: {max_issues}")
    for item in plan["skip"]:
        print(f"  skip {item['reason']}: {item['title']}")

    if not args.publish:
        print("dry run: pass --publish to create issues")
        return 0

    published = publish_plan(repo, audit_dir, plan)
    write_json(audit_dir / "published.json", published)
    print(f"published: {len(published)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
