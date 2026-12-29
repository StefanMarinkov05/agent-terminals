#!/usr/bin/env bash
# Idempotent. Links the commands, installs the DeepSeek config (an existing settings.json
# is kept) and refreshes the three skills. A skill you edited in ~/.claude is kept too.
set -euo pipefail
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BIN="$HOME/.local/bin"
CFG="${DS_CONFIG_DIR:-$HOME/.config/deepseek/claude}"
SKILLS="$HOME/.claude/skills"
command -v tmux >/dev/null || { echo "tmux is missing" >&2; exit 1; }
[ -x "$BIN/claude" ] || echo "note: no Claude Code in $BIN/claude, ds needs it" >&2
command -v codex >/dev/null || echo "note: codex is not installed, igpt needs it" >&2
[ -s "$HOME/.config/deepseek/key" ] || echo "note: no key in ~/.config/deepseek/key, ds needs it" >&2

mkdir -p "$CFG" "$BIN" "$SKILLS"
chmod 700 "$CFG"
cp "$SRC/config/CLAUDE.md" "$SRC/config/tmux.conf" "$CFG/"
[ -e "$CFG/settings.json" ] || cp "$SRC/config/settings.json" "$CFG/settings.json"
# Without this flag the first start shows the login and theme screens.
[ -e "$CFG/.claude.json" ] || (umask 077; echo '{"hasCompletedOnboarding": true}' > "$CFG/.claude.json")

for c in ds dsr igpt igptr agent-usage; do ln -sfn "$SRC/$c" "$BIN/$c"; done
ln -sfn "$SRC/igptr" "$BIN/igpr"

for s in workers deepseek chatgpt; do
  new="$SRC/skill/$s/SKILL.md" old="$SKILLS/$s/SKILL.md"
  if [ -e "$old" ] && ! cmp -s "$new" "$old" && [ "$old" -nt "$new" ]; then
    echo "kept $old (newer than the repo copy; copy it back to skill/$s if you want to keep it)"
  else
    mkdir -p "$SKILLS/$s"
    cp "$new" "$old"
  fi
done
echo "installed ds, dsr, igpt, igptr (igpr), agent-usage and the skills workers, deepseek, chatgpt"
