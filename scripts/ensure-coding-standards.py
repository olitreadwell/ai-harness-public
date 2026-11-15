#!/usr/bin/env python3
"""Create or refresh a repo's CODING_STANDARDS.md and point AGENTS.md at it.

The global baseline stays in ~/.agents/standards/CODING_STANDARDS.md. This
script only writes the repo-specific layer: stack, commands, local rules.

Usage:
  ensure-coding-standards.py --all ~/code ~/Library/Mobile\\ Documents/...
  ensure-coding-standards.py --repo ~/code/foo
  ensure-coding-standards.py --all ~/code --check
  ensure-coding-standards.py --all ~/code --dry-run --force
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

MARKER = "<!-- generated-by: coding-standards ensure -->"
BEGIN = "<!-- coding-standards:begin -->"
END = "<!-- coding-standards:end -->"
SKIP_DIRS = {
    ".git", "node_modules", ".next", ".nuxt", ".svelte-kit", "dist", "build",
    "coverage", ".venv", "venv", "env", "__pycache__", ".mypy_cache",
    ".pytest_cache", ".turbo", ".cache", "target", "vendor", ".loop",
    ".worktrees", "worktrees", ".tmp",
}
SKIP_PATHS = ("/_retired/", "/oss-work/", "/backups/", "/Library/Caches/")


def run_git(repo: Path, *args: str) -> str:
    try:
        result = subprocess.run(
            ["git", "-C", str(repo), *args],
            capture_output=True, text=True, timeout=10, check=False,
        )
        return result.stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return ""


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return ""


def repo_name(repo: Path) -> str:
    return repo.name


def package_json(repo: Path) -> dict:
    raw = read_text(repo / "package.json")
    try:
        return json.loads(raw) if raw else {}
    except json.JSONDecodeError:
        return {}


def detect_node(repo: Path) -> dict | None:
    pkg = package_json(repo)
    if not pkg:
        return None
    deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
    scripts = pkg.get("scripts", {})
    pm = "npm"
    if (repo / "pnpm-lock.yaml").exists():
        pm = "pnpm"
    elif (repo / "yarn.lock").exists():
        pm = "yarn"
    elif (repo / "bun.lockb").exists() or (repo / "bun.lock").exists():
        pm = "bun"
    runner = pm if pm != "npm" else "npm run"
    check = next((s for s in ("check", "check:ci", "check:fast") if s in scripts), None)
    test = next((s for s in ("test", "test:unit", "test:coverage") if s in scripts), None)
    lint = next((s for s in ("lint", "biome:lint") if s in scripts), None)
    types = "typecheck" if "typecheck" in scripts else ("type-check" if "type-check" in scripts else None)
    frameworks = []
    for key, label in (
        ("next", "Next.js"), ("react", "React"), ("vue", "Vue"),
        ("svelte", "Svelte"), ("express", "Express"), ("fastify", "Fastify"),
        ("hono", "Hono"), ("@nestjs/core", "NestJS"),
    ):
        if key in deps:
            frameworks.append(label)
    tests = []
    for key, label in (("vitest", "Vitest"), ("jest", "Jest"),
                       ("@playwright/test", "Playwright"), ("node:test", "node:test")):
        if key in deps:
            tests.append(label)
    typescript = (repo / "tsconfig.json").exists() or "typescript" in deps
    stack = "TypeScript" if typescript else "JavaScript"
    if frameworks:
        stack += " + " + " + ".join(frameworks[:3])
    command = lambda s: f"{pm} run {s}" if pm != "npm" else f"npm run {s}"
    return {
        "stack": stack,
        "package_manager": pm,
        "tests": ", ".join(tests) or "none configured",
        "check": command(check) if check else (command(test) if test else None),
        "test": command(test) if test else None,
        "lint": command(lint) if lint else None,
        "typecheck": command(types) if types else None,
    }


def detect_python(repo: Path) -> dict | None:
    if not ((repo / "pyproject.toml").exists() or (repo / "requirements.txt").exists()
            or (repo / "setup.py").exists()):
        return None
    has_uv = (repo / "uv.lock").exists()
    cmd = "uv run pytest" if has_uv else "pytest"
    return {
        "stack": "Python",
        "package_manager": "uv" if has_uv else "pip",
        "tests": "pytest" if any((repo / p).exists() for p in ("tests", "test", "src")) or "pytest" in read_text(repo / "pyproject.toml") else "none configured",
        "check": None,
        "test": cmd,
        "lint": None,
        "typecheck": None,
    }


def detect_other(repo: Path) -> dict | None:
    if (repo / "go.mod").exists():
        return {"stack": "Go", "package_manager": "go modules", "tests": "go test",
                "check": None, "test": "go test ./...", "lint": None, "typecheck": None}
    if (repo / "Cargo.toml").exists():
        return {"stack": "Rust", "package_manager": "cargo", "tests": "cargo test",
                "check": None, "test": "cargo test", "lint": None, "typecheck": None}
    if (repo / "Gemfile").exists():
        test = "bundle exec rspec" if (repo / "spec").exists() else "bundle exec rake test"
        return {"stack": "Ruby", "package_manager": "bundler", "tests": "RSpec" if "rspec" in test else "rake test",
                "check": None, "test": test, "lint": None, "typecheck": None}
    if (repo / "Makefile").exists():
        makefile = read_text(repo / "Makefile")
        targets = re.findall(r"^([A-Za-z0-9_.-]+):", makefile, re.MULTILINE)
        check = "make check" if "check" in targets else None
        test = "make test" if "test" in targets else None
        return {"stack": "Makefile-driven", "package_manager": "make", "tests": test or "none configured",
                "check": check, "test": test, "lint": None, "typecheck": None}
    if (repo / "AGENTS.md").exists() or (repo / "CLAUDE.md").exists():
        return {"stack": "Unknown: read AGENTS.md and CLAUDE.md", "package_manager": "unknown",
                "tests": "unknown", "check": None, "test": None, "lint": None, "typecheck": None}
    return None


def detect(repo: Path) -> dict:
    facts = detect_node(repo) or detect_python(repo) or detect_other(repo) or {
        "stack": "Documentation or static content", "package_manager": "none",
        "tests": "none configured", "check": None, "test": None,
        "lint": None, "typecheck": None,
    }
    makefile = repo / "Makefile"
    if makefile.exists():
        targets = re.findall(r"^([A-Za-z0-9_.-]+):", read_text(makefile), re.MULTILINE)
        if "check" in targets:
            facts["check"] = "make check"
        if "test" in targets and not facts.get("test"):
            facts["test"] = "make test"
    return facts


def render(repo: Path, facts: dict) -> str:
    name = repo_name(repo)
    test = facts.get("test")
    check = facts.get("check") or test
    lines = [
        MARKER,
        f"# Coding standards: {name}",
        "",
        "Project rules for this repo. The global baseline is",
        "`~/.agents/standards/CODING_STANDARDS.md` and applies unless this file",
        "adds a stricter rule. Read `AGENTS.md` for layout and scope.",
        "",
        "## Stack",
        "",
        f"- Language and framework: {facts['stack']}",
        f"- Package manager: {facts['package_manager']}",
        f"- Test tools: {facts['tests']}",
    ]
    if facts.get("lint"):
        lines.append(f"- Lint: `{facts['lint']}`")
    if facts.get("typecheck"):
        lines.append(f"- Typecheck: `{facts['typecheck']}`")
    lines += ["", "## Commands", ""]
    lines.append(f"- Full gate: `{check}`" if check else "- Full gate: none configured yet; add one before the next behaviour change")
    lines.append(f"- Tests: `{test}`" if test else "- Tests: none configured yet")
    lines += [
        "",
        "## Test-first in this repo",
        "",
        "- Start with a failing test at the nearest seam. Name the seam in one",
        "  line before writing it.",
        "- Watch the test fail for the right reason, then write the least code",
        "  that passes it.",
        "- Run the full gate above before claiming done.",
        "- No test needed for docs, config, dependency bumps, or one-off data",
        "  fixes. Say `no test: <reason>` in the change.",
        "- Never skip, delete, or weaken a test, assertion, type check, or lint",
        "  rule to reach green.",
        "",
        "## Conventions",
        "",
        "- Follow `AGENTS.md`, `CLAUDE.md`, and `CONTRIBUTING.md` for layout,",
        "  naming, and review rules. This file does not repeat them.",
        "- Export names use 2 to 3 domain words (`getUserProfileById`, not `get`).",
        "- One spelling per concept across the repo.",
        "- No `any` or untyped escape hatches. Fix types at the boundary.",
        "- Test files sit next to their source and are named after it.",
        "- Comments explain why, directly above the code they explain.",
        "",
        "## PR browser evidence",
        "",
        "Trigger: a PR diff changes anything a user clicks, types into, or waits",
        "for.",
        "",
        "- Drive the changed flow in a real browser with Playwright, on the final",
        "  code.",
        "- Record one continuous run of the full flow, start to finish.",
        "- Convert it to a GIF under 10 MB so GitHub renders it inline.",
        "- Add it to an `## Evidence` section in the PR description.",
        "- If a step cannot be verified, write `Unverified: <reason>` there.",
        "- No interactive surface means no recording. Write",
        "  `no browser evidence: <reason>` in the Evidence section.",
        "",
        "## Branch names",
        "",
        "`<type>/<domain>/<kebab-description>/<issue-id>`. Omit the trailing id",
        "when no issue exists. Follow the upstream or org convention when one is",
        "clearly in use.",
        "",
        "## Done when",
        "",
        f"`{check}` passes and every changed behaviour has a test, or a one-line" if check
        else "The repo has a gate, the gate passes, and every changed behaviour has a test, or a one-line",
        "reason it has none.",
        "",
    ]
    return "\n".join(lines)


def pointer_block() -> str:
    return (
        f"{BEGIN}\n"
        "Project coding rules: `CODING_STANDARDS.md`. Global baseline:\n"
        "`~/.agents/standards/CODING_STANDARDS.md`. Read both before changing\n"
        "behaviour.\n"
        f"{END}"
    )


def add_pointer(text: str) -> str:
    if BEGIN in text:
        text = re.sub(
            rf"\n*{re.escape(BEGIN)}.*?{re.escape(END)}\n*",
            "\n\n", text, flags=re.DOTALL,
        )
    block = pointer_block() + "\n"
    lines = text.splitlines(keepends=True)
    if lines and lines[0].startswith("# "):
        insert_at = 1
        while insert_at < len(lines) and lines[insert_at].strip() == "":
            insert_at += 1
        prefix = "".join(lines[:insert_at]).rstrip() + "\n\n"
        return prefix + block + "\n\n" + "".join(lines[insert_at:])
    return block + "\n" + text


def default_agents(repo: Path, facts: dict) -> str:
    check = facts.get("check") or facts.get("test") or "<command>"
    return (
        f"# Agent instructions: {repo_name(repo)}\n\n"
        f"{pointer_block()}\n\n"
        "## What this is\n\n"
        f"{repo_name(repo)}. Stack: {facts['stack']}.\n\n"
        "## Must pass\n\n"
        f"`{check}` before every commit.\n\n"
        "## Project facts\n\n"
        f"- Package manager: {facts['package_manager']}\n"
        f"- Tests: `{facts['test']}`\n" if facts.get("test") else
        f"# Agent instructions: {repo_name(repo)}\n\n"
        f"{pointer_block()}\n\n"
        "## What this is\n\n"
        f"{repo_name(repo)}. Stack: {facts['stack']}.\n\n"
        "## Must pass\n\n"
        f"`{check}` before every commit.\n"
    )


def update_file(path: Path, content: str, apply: bool, dry: bool) -> str:
    old = read_text(path)
    if old == content:
        return "unchanged"
    if dry:
        return "would update" if old else "would create"
    if apply:
        path.write_text(content, encoding="utf-8")
    return "updated" if old else "created"


def process(repo: Path, apply: bool, dry: bool, force: bool) -> list[str]:
    facts = detect(repo)
    changes: list[str] = []
    cs = repo / "CODING_STANDARDS.md"
    existing = read_text(cs)
    if existing and MARKER not in existing and not force:
        changes.append("kept CODING_STANDARDS.md (hand-written)")
    else:
        changes.append("CODING_STANDARDS.md: " + update_file(cs, render(repo, facts), apply, dry))

    agents = repo / "AGENTS.md"
    if agents.exists():
        new = add_pointer(read_text(agents))
        changes.append("AGENTS.md: " + update_file(agents, new, apply, dry))
    elif apply or dry:
        changes.append("AGENTS.md: " + update_file(agents, default_agents(repo, facts), apply, dry))

    claude = repo / "CLAUDE.md"
    if claude.exists():
        text = read_text(claude)
        if "CODING_STANDARDS.md" not in text:
            line = "Read `CODING_STANDARDS.md` and `AGENTS.md` before changing behaviour.\n"
            changes.append("CLAUDE.md: " + update_file(claude, line + "\n" + text, apply, dry))
    elif apply or dry:
        changes.append("CLAUDE.md: " + update_file(
            claude, "@AGENTS.md\n", apply, dry))
    return changes


def find_repos(roots: list[Path]) -> list[Path]:
    repos: list[Path] = []
    for root in roots:
        root = root.expanduser().resolve()
        if (root / ".git").exists():
            repos.append(root)
            continue
        for dirpath, dirnames, _ in os.walk(root):
            path = Path(dirpath)
            if any(s in str(path) + "/" for s in SKIP_PATHS):
                dirnames[:] = []
                continue
            dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".bak") and not d.endswith("-worktrees"))
            if (path / ".git").exists():
                repos.append(path)
                dirnames[:] = []
    return sorted(set(repos))


def main() -> int:
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--repo", type=Path)
    group.add_argument("--all", nargs="+", type=Path, metavar="ROOT")
    parser.add_argument("--apply", action="store_true", help="write changes (default is dry-run)")
    parser.add_argument("--dry-run", action="store_true", help="report only")
    parser.add_argument("--force", action="store_true", help="overwrite hand-written files")
    parser.add_argument("--check", action="store_true", help="exit 1 when a repo is missing or stale")
    args = parser.parse_args()

    apply = args.apply and not args.check
    dry = not apply
    repos = [args.repo.expanduser().resolve()] if args.repo else find_repos(args.all)
    stale = 0
    for repo in repos:
        if args.all and not (repo / ".git").exists():
            print(f"skip (not a git repo): {repo}")
            continue
        changes = process(repo, apply, dry, args.force)
        missing = any(c.endswith(("would create", "created")) for c in changes)
        stale += int(missing)
        print(f"{repo}")
        for change in changes:
            print(f"  {change}")
    if args.check:
        if stale:
            print(f"\n{stale} repo(s) need a CODING_STANDARDS.md", file=sys.stderr)
            return 1
        print(f"\nall {len(repos)} repo(s) have CODING_STANDARDS.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
