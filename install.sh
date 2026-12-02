#!/bin/sh
# BANGER installer: links skills/banger into every agent it finds on this machine.
#   curl -fsSL https://raw.githubusercontent.com/7etsuo/banger/main/install.sh | sh
#   MODE=copy sh install.sh      copy instead of symlink (Windows, or agents that don't follow links)
#   sh install.sh --project      install into ./.agents/skills and ./.claude/skills of the current project
#   sh install.sh --uninstall    remove the links it made
# Update later with: git -C ~/.banger pull
set -eu
REPO=${BANGER_REPO:-https://github.com/7etsuo/banger.git}
HOME_DIR=${BANGER_HOME:-$HOME/.banger}
MODE=${MODE:-link}
here=$(cd "$(dirname "$0")" 2>/dev/null && pwd || echo "")
if [ -n "$here" ] && [ -f "$here/skills/banger/SKILL.md" ]; then
  ROOT=$here
else
  command -v git >/dev/null 2>&1 || { echo "banger: git is needed" >&2; exit 1; }
  if [ -d "$HOME_DIR/.git" ]; then git -C "$HOME_DIR" pull -q --ff-only; else git clone -q --depth 1 "$REPO" "$HOME_DIR"; fi
  ROOT=$HOME_DIR
fi
SRC=$ROOT/skills
put() {
  mkdir -p "$1"
  for s in "$SRC"/*/; do
    s=${s%/}; d=$1/${s##*/}
    [ -L "$d" ] && rm "$d"
    if [ -e "$d" ]; then echo "  skip $d (exists)"; continue; fi
    if [ "$MODE" = copy ]; then cp -R "$s" "$d"; else ln -s "$s" "$d"; fi
    echo "  + $d"
  done
}
unput() { for s in "$SRC"/*/; do s=${s%/}; d=$1/${s##*/}; [ -L "$d" ] && rm "$d" && echo "  - $d"; done; return 0; }
has() { for m; do [ -e "$HOME/$m" ] && return 0; done; return 1; }
if [ "${1:-}" = --project ]; then
  MODE=copy; put "$PWD/.agents/skills"; mkdir -p .claude/skills
  for s in "$SRC"/*/; do n=$(basename "$s"); [ -e ".claude/skills/$n" ] || ln -s "../../.agents/skills/$n" ".claude/skills/$n"; done
  echo "banger: installed into this project"; exit 0
fi
act=put; [ "${1:-}" = --uninstall ] && act=unput
echo "banger: $act from $ROOT"
has .agenc .codex .gemini .copilot .cursor .config/opencode .config/goose .config/amp .roo .factory .config/devin .agents \
  && $act "$HOME/.agents/skills"
has .grok && $act "$HOME/.grok/skills"
has .claude && $act "$HOME/.claude/skills"
has .cline && $act "$HOME/.cline/skills"
has .kiro && $act "$HOME/.kiro/skills"
has .gemini/config .gemini/antigravity && $act "$HOME/.gemini/config/skills"
echo "banger: done. Restart your agent, then ask it to write a song."
