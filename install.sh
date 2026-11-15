#!/usr/bin/env bash
# Wires this repo's skills/ and AGENTS.md into each installed AI coding tool
# via symlinks. Idempotent — safe to re-run. Run after `git clone` on a new
# machine, or after adding a new skill here.
set -euo pipefail

HARNESS_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

LINK_CLAUDE=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --link-claude) LINK_CLAUDE=1 ;;
    -h|--help) echo "usage: $0 [--link-claude]"; exit 0 ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
  shift
done

link() {
  local target="$1" link_path="$2"
  if [ -L "$link_path" ] && [ "$(readlink "$link_path")" = "$target" ]; then
    return 0 # already correct
  fi
  if [ -e "$link_path" ] && [ ! -L "$link_path" ]; then
    echo "SKIP (real file/dir exists, not a symlink): $link_path"
    return 0
  fi
  mkdir -p "$(dirname "$link_path")"
  ln -sfn "$target" "$link_path"
  echo "linked: $link_path -> $target"
}

# Every agent tool on this machine that loads skills from its own per-tool
# skills directory, as a path relative to $HOME. Nested paths are fine — the
# "../../" prefix is computed from the path depth, so nothing here is
# hand-counted. Add a line when a new tool shows up on the machine.
TOOL_SKILL_DIRS=(
  .claude/skills
  .config/opencode/skills
  .pi/agent/skills
  .roo/skills
  .continue/skills
  .factory/skills
  .config/crush/skills
  .config/devin/skills
  .config/goose/skills
  .adal/skills
  .aider-desk/skills
  .astrbot/data/skills
  .augment/skills
  .autohand/skills
  .bob/skills
  .codeartsdoer/skills
  .codebuddy/skills
  .codeium/windsurf/skills
  .codemaker/skills
  .codestudio/skills
  .commandcode/skills
  .forge/skills
  .fx/skills
  .grok/skills
  .hermes/skills
  .iflow/skills
  .inferencesh/skills
  .jazz/skills
  .junie/skills
  .kilocode/skills
  .kiro/skills
  .kode/skills
  .lingma/skills
  .mcpjam/skills
  .minimax/skills
  .moxby/skills
  .mux/skills
  .neovate/skills
  .ona/skills
  .openclaw/skills
  .openhands/skills
  .pochi/skills
  .posit/assistant/skills
  .qoder/skills
  .qoder-cn/skills
  .qwen/skills
  .reasonix/skills
  .rovodev/skills
  .snowflake/cortex/skills
  .tabnine/agent/skills
  .terramind/skills
  .tinycloud/skills
  .trae/skills
  .trae-cn/skills
  .vibe/skills
  .zcode/skills
  .zencoder/skills
)

# Symlink every skill in this repo into one tool's skills dir. Skips tools
# whose config dir isn't on the machine.
link_harness_skills_into() {
  local rel_skills_dir="$1"
  local tool_dir="${rel_skills_dir%/skills}"

  [ -d "$HOME/$tool_dir" ] || return 0

  local depth up
  depth="$(awk -F/ '{print NF}' <<<"$rel_skills_dir")"
  up="$(printf '../%.0s' $(seq 1 "$depth"))"

  local skill_dir name
  for skill_dir in "$HARNESS_DIR"/skills/*/; do
    name="$(basename "$skill_dir")"
    link "${up}.agents/skills/$name" "$HOME/$rel_skills_dir/$name"
  done
}

for rel in "${TOOL_SKILL_DIRS[@]}"; do
  link_harness_skills_into "$rel"
done

# Codex CLI: reads AGENTS.md natively + skills via the ai-harness plugin
if [ -d "$HOME/.codex" ]; then
  link "../.agents/AGENTS.md" "$HOME/.codex/AGENTS.md"
  # Codex subagents (sisyphus, oracle, hephaestus, etc.) -> this repo's agents/
  if [ -d "$HARNESS_DIR/agents" ]; then
    for agent_file in "$HARNESS_DIR"/agents/*.toml; do
      name="$(basename "$agent_file")"
      link "../../.agents/agents/$name" "$HOME/.codex/agents/$name"
    done
  fi
fi

if [[ "$LINK_CLAUDE" == "1" ]]; then
  claude_dir="$HOME/.claude"
  claude_md="$claude_dir/CLAUDE.md"
  desired="../.agents/AGENTS.md"
  mkdir -p "$claude_dir"
  if [[ -L "$claude_md" && "$(readlink "$claude_md")" == "$desired" ]]; then
    echo "already linked: $claude_md -> $desired"
  else
    if [[ -e "$claude_md" || -L "$claude_md" ]]; then
      backup="$claude_md.bak.$(date +%Y%m%d-%H%M%S)"
      [[ -e "$backup" ]] && backup="$backup-$$"
      mv "$claude_md" "$backup"
      echo "backed up: $backup"
    fi
    ln -s "$desired" "$claude_md"
    echo "linked: $claude_md -> $desired"
  fi
fi

echo "done."
