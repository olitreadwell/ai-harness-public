#!/usr/bin/env bash
# Copy the project agent-doc starter into a new directory.
#
# Usage: bash scripts/scaffold-agent-docs.sh <target-dir>
set -euo pipefail

if [[ $# -ne 1 ]]; then
  echo "usage: $0 <target-dir>" >&2
  exit 2
fi

TARGET="$1"
SOURCE="$(cd "$(dirname "${BASH_SOURCE[0]}")/../templates/project" && pwd)"
FILES=(AGENTS.md CLAUDE.md)

mkdir -p "$TARGET"

for file in "${FILES[@]}"; do
  if [[ -e "$TARGET/$file" || -L "$TARGET/$file" ]]; then
    echo "refuse: $TARGET/$file already exists" >&2
    exit 1
  fi
done

for file in "${FILES[@]}"; do
  cp "$SOURCE/$file" "$TARGET/$file"
  echo "created: $TARGET/$file"
done

python3 "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/ensure-coding-standards.py" \
  --repo "$TARGET" --apply

cat <<EOF
Next:
1. Fill the placeholders in $TARGET/AGENTS.md and correct the detected facts in $TARGET/CODING_STANDARDS.md.
2. Run the command in AGENTS.md, then commit both files.
EOF
