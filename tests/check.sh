#!/usr/bin/env bash
# Local gate: every skill conforms to the Agent Skills spec, the install script
# links the expected files, and the agent docs point at real files.
set -uo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SKILLS_DIR="$REPO_DIR/skills"
failures=0

pass() { echo "ok    $*"; }
fail() { echo "FAIL  $*"; failures=$((failures + 1)); }

# 1. Spec validation. PyYAML may be missing from the system Python, and uv
#    supplies it without touching that interpreter.
if python3 -c 'import yaml' >/dev/null 2>&1; then
  python3 "$REPO_DIR/scripts/validate-skills.py" || fail "validate-skills.py"
else
  uv run --with pyyaml python3 "$REPO_DIR/scripts/validate-skills.py" || fail "validate-skills.py (via uv)"
fi

# 2. Tree shape. install.sh symlinks every child of skills/, so a stray file
#    or a skill directory with no SKILL.md becomes a broken tool directory.
for entry in "$SKILLS_DIR"/*; do
  name="$(basename "$entry")"
  if [[ ! -d "$entry" ]]; then
    fail "skills/$name is not a directory"
  elif [[ ! -f "$entry/SKILL.md" ]]; then
    fail "skills/$name has no SKILL.md"
  fi
done
pass "skills tree shape"

# 3. No tracked file may name a home directory. The harness is cloned into
#    whatever home the machine has, so a hardcoded path only works on one
#    machine. The rule is /Users/<name> at all, not one username.
home_exempt='^tests/check\.sh$'
offenders="$(git -C "$REPO_DIR" grep -l -E '/Users/[A-Za-z0-9._-]+' -- . 2>/dev/null | sed -e 's|^\./||' | grep -v -E "$home_exempt")"
if [[ -n "$offenders" ]]; then
  while IFS= read -r offender; do
    fail "names a home directory: $offender"
  done <<< "$offenders"
else
  pass "no tracked file names a home directory"
fi

# 4. Agent docs. Pointers in AGENTS.md and standards/ must resolve, stay
#    absolute, fit their budgets and be reachable from the router.
if [[ -x "$REPO_DIR/scripts/check-agent-docs.sh" ]]; then
  "$REPO_DIR/scripts/check-agent-docs.sh" "$REPO_DIR" || fail "check-agent-docs.sh"
else
  fail "scripts/check-agent-docs.sh is missing or not executable"
fi

# 5. Project template. The scaffold must create all three files and refuse to
#    overwrite an existing project doc.
scaffold_tmp="$(mktemp -d "${TMPDIR:-/tmp}/agent-docs-scaffold.XXXXXX")"
if [[ -x "$REPO_DIR/scripts/scaffold-agent-docs.sh" ]]; then
  if "$REPO_DIR/scripts/scaffold-agent-docs.sh" "$scaffold_tmp/project" >/dev/null; then
    for expected in AGENTS.md CODING_STANDARDS.md CLAUDE.md; do
      if [[ -f "$scaffold_tmp/project/$expected" ]]; then
        pass "scaffold creates $expected"
      else
        fail "scaffold did not create $expected"
      fi
    done
    if grep -q "PR browser evidence" "$scaffold_tmp/project/CODING_STANDARDS.md"; then
      pass "scaffold includes PR browser evidence"
    else
      fail "scaffold CODING_STANDARDS.md is missing PR browser evidence"
    fi
    if "$REPO_DIR/scripts/scaffold-agent-docs.sh" "$scaffold_tmp/project" >/dev/null 2>&1; then
      fail "scaffold overwrote existing files"
    else
      pass "scaffold refuses to overwrite"
    fi
  else
    fail "scaffold-agent-docs.sh"
  fi
else
  fail "scripts/scaffold-agent-docs.sh is missing or not executable"
fi

# 6. Claude link opt-in. The default install leaves a real CLAUDE.md alone;
#    --link-claude moves it to a timestamped backup and links the router.
install_tmp="$(mktemp -d "${TMPDIR:-/tmp}/agent-docs-install.XXXXXX")"
mkdir -p "$install_tmp/.claude"
printf 'old config\n' > "$install_tmp/.claude/CLAUDE.md"
if HOME="$install_tmp" bash "$REPO_DIR/install.sh" --link-claude >/dev/null 2>&1; then
  if [[ -L "$install_tmp/.claude/CLAUDE.md" && "$(readlink "$install_tmp/.claude/CLAUDE.md")" == "../.agents/AGENTS.md" ]]; then
    pass "install.sh --link-claude links the router"
  else
    fail "install.sh --link-claude did not link the router"
  fi
  if find "$install_tmp/.claude" -maxdepth 1 -type f -name 'CLAUDE.md.bak.*' | grep -q .; then
    pass "--link-claude moves the real file to a .bak"
  else
    fail "--link-claude did not create a timestamped .bak"
  fi
else
  fail "install.sh --link-claude"
fi

default_tmp="$(mktemp -d "${TMPDIR:-/tmp}/agent-docs-default.XXXXXX")"
mkdir -p "$default_tmp/.claude"
printf 'keep me\n' > "$default_tmp/.claude/CLAUDE.md"
if HOME="$default_tmp" bash "$REPO_DIR/install.sh" >/dev/null 2>&1; then
  if [[ "$(cat "$default_tmp/.claude/CLAUDE.md")" == "keep me" ]]; then
    pass "default install leaves CLAUDE.md alone"
  else
    fail "default install changed CLAUDE.md"
  fi
else
  fail "install.sh default run"
fi

if [[ "$failures" -gt 0 ]]; then
  echo
  echo "tests/check.sh: $failures failure(s)"
  exit 1
fi
echo
echo "tests/check.sh: all checks passed"
