#!/bin/sh
# Entry point for Snap's Claude Code hooks (see hooks.json).
#   run.sh prompt         blocks /snap-build and /snap-build-auto when snap-guard is missing
#   run.sh session-start  tells the person if snap-guard is missing (never blocks)
#   run.sh pre-tool | post-tool   passed on to `snap-guard hook <event>`
#
# Only a missing or too-old snap-guard blocks, and only the two build skills. Anything else
# that goes wrong here exits 0, so a Snap script problem never stops normal work.

event=$1
here=$(CDPATH= cd -- "$(dirname -- "$0")" 2> /dev/null && pwd)
preflight="$here/../preflight.sh"

case "$event" in
  prompt)
    # Claude Code sends the prompt as JSON on stdin: {"prompt": "...", ...}
    input=$(cat)
    if printf '%s' "$input" | grep -Eq '"prompt"[[:space:]]*:[[:space:]]*"[[:space:]]*/(snap:)?snap-build(-auto)?([^A-Za-z0-9_-]|"|\\)'; then
      [ -f "$preflight" ] && { sh "$preflight" || exit 2; }
    fi
    exit 0
    ;;
  session-start)
    if [ -f "$preflight" ]; then
      msg=$(sh "$preflight" 2>&1) || echo "$msg"
    fi
    ;;
esac

# Hook events handled by snap-guard itself (session-start also tells the agent it is active).
[ -n "$CLAUDE_PROJECT_DIR" ] && cd "$CLAUDE_PROJECT_DIR" 2> /dev/null
if [ -x node_modules/.bin/snap-guard ]; then
  guard=node_modules/.bin/snap-guard
elif command -v snap-guard > /dev/null 2>&1; then
  guard=snap-guard
else
  exit 0
fi
# An old build exits 2 for `hook`, which Claude Code would treat as a block.
"$guard" hook "$event" || true
exit 0
