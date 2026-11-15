#!/usr/bin/env bash
# Lint the agent docs this repo installs everywhere.
#
# Checks:
#   1. Every ~/.agents/... pointer in AGENTS.md or standards/ resolves on disk.
#   2. Those files use no relative pointer beginning skills/, standards/ or docs/.
#   3. AGENTS.md is at most 6,000 bytes.
#   4. Every standards file has a purpose line before its first ## heading.
#   5. Every standards file is named by a pointer in AGENTS.md or another
#      standards file.
#
# Usage: bash scripts/check-agent-docs.sh [repo-root]
set -uo pipefail

REPO_ROOT="${1:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
if ! REPO_ROOT="$(cd "$REPO_ROOT" 2>/dev/null && pwd)"; then
  echo "FAIL  repo root does not exist: ${1:-}"
  exit 2
fi

AGENTS="$REPO_ROOT/AGENTS.md"
STANDARDS_DIR="$REPO_ROOT/standards"
failures=0

pass() { echo "ok    $*"; }
fail() { echo "FAIL  $*"; failures=$((failures + 1)); }

relative_path() {
  local path="$1"
  local prefix="$REPO_ROOT/"
  if [[ "$path" == "$prefix"* ]]; then
    printf '%s' "${path#"$prefix"}"
  else
    printf '%s' "$path"
  fi
}

doc_files=()
if [[ -f "$AGENTS" ]]; then
  doc_files+=("$AGENTS")
fi
if [[ -d "$STANDARDS_DIR" ]]; then
  while IFS= read -r file; do
    doc_files+=("$file")
  done < <(find "$STANDARDS_DIR" -maxdepth 1 -type f -name '*.md' | sort)
fi

if [[ ! -f "$AGENTS" ]]; then
  fail "AGENTS.md is missing"
fi

# 1. Absolute ~/.agents pointers must resolve. The checkout is the root, so the
#    check works in a temp copy as well as in ~/.agents.
pointer_failures=0
for file in "${doc_files[@]+"${doc_files[@]}"}"; do
  rel="$(relative_path "$file")"
  while IFS= read -r pointer; do
    [[ -n "$pointer" ]] || continue
    resolved="$REPO_ROOT/${pointer#\~/.agents/}"
    resolved="${resolved%/}"
    if [[ ! -e "$resolved" ]]; then
      fail "$rel has an unresolved pointer: $pointer"
      pointer_failures=$((pointer_failures + 1))
    fi
  done < <(grep -oE '~/.agents/[A-Za-z0-9._/-]+' "$file" 2>/dev/null | sort -u)
done
(( pointer_failures > 0 )) || pass "~/.agents pointers resolve"

# 2. Relative skills/, standards/ and docs/ pointers drift when the docs move.
relative_failures=0
for file in "${doc_files[@]+"${doc_files[@]}"}"; do
  rel="$(relative_path "$file")"
  while IFS= read -r hit; do
    [[ -n "$hit" ]] || continue
    fail "$rel has a relative pointer: $hit"
    relative_failures=$((relative_failures + 1))
  done < <(awk '
    {
      rest = $0
      while (match(rest, /(^|[[:space:]`(])(skills|standards|docs)\/[A-Za-z0-9._\/-]*/)) {
        hit = substr(rest, RSTART, RLENGTH)
        sub(/^[[:space:]`(]/, "", hit)
        printf "%s:%d relative pointer: %s\n", FILENAME, NR, hit
        rest = substr(rest, RSTART + RLENGTH)
      }
    }
  ' "$file")
done
(( relative_failures > 0 )) || pass "no relative skills/, standards/ or docs/ pointers"

# 3. Keep the always-loaded router small.
if [[ -f "$AGENTS" ]]; then
  agents_bytes="$(wc -c < "$AGENTS" | tr -d ' ')"
  if (( agents_bytes > 6000 )); then
    fail "AGENTS.md is $agents_bytes bytes, over the 6,000-byte limit"
  else
    pass "AGENTS.md is $agents_bytes bytes"
  fi
fi

# 4. A standards file opens with a title and a purpose line before its first
#    section heading, so a reader knows when to open it.
purpose_failures=0
if [[ -d "$STANDARDS_DIR" ]]; then
  while IFS= read -r file; do
    if ! awk '
      /^## / { exit found ? 0 : 1 }
      /^#/ { next }
      /[^[:space:]]/ { found = 1 }
      END { exit found ? 0 : 1 }
    ' "$file"; then
      fail "$(relative_path "$file") has no purpose line before its first ## heading"
      purpose_failures=$((purpose_failures + 1))
    fi
  done < <(find "$STANDARDS_DIR" -maxdepth 1 -type f -name '*.md' | sort)
fi
(( purpose_failures > 0 )) || pass "standards files have purpose lines"

# 5. Every standards file needs a pointer from the router or a sibling, or it is
#    invisible and will rot.
orphan_failures=0
if [[ -d "$STANDARDS_DIR" ]]; then
  while IFS= read -r file; do
    name="$(basename "$file")"
    found=0
    for source in "$AGENTS" "$STANDARDS_DIR"/*.md; do
      [[ -e "$source" ]] || continue
      [[ "$source" == "$file" ]] && continue
      if grep -qF "~/.agents/standards/$name" "$source" 2>/dev/null; then
        found=1
        break
      fi
    done
    if (( found == 0 )); then
      fail "$(relative_path "$file") has no pointer from AGENTS.md or another standards file"
      orphan_failures=$((orphan_failures + 1))
    fi
  done < <(find "$STANDARDS_DIR" -maxdepth 1 -type f -name '*.md' | sort)
fi
(( orphan_failures > 0 )) || pass "standards files are pointed at"

if (( failures > 0 )); then
  echo
  echo "check-agent-docs: $failures failure(s)"
  exit 1
fi
echo "check-agent-docs: all checks passed"
