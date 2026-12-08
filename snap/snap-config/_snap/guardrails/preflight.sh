#!/bin/sh
# Snap Guardrails — preflight. Is snap-guard installed and able to do what Snap needs?
#
# Exit 0: yes (or snap.guard / SNAP_GUARD is "off", the person's explicit opt-out).
# Exit 2: no. A message that says how to install it is printed on stderr.
#
# Exit 2 is on purpose: Claude Code treats it as "block this and show the message".
# No version numbers are compared. "Too old" means it fails the two quick tests below.

[ -n "$CLAUDE_PROJECT_DIR" ] && cd "$CLAUDE_PROJECT_DIR" 2> /dev/null

mode=${SNAP_GUARD:-}
[ -n "$mode" ] || mode=$(git config --get snap.guard 2> /dev/null)
[ "$mode" = off ] && exit 0

# snap-guard on this machine: the project's copy, else the one on PATH.
if [ -x node_modules/.bin/snap-guard ]; then
  guard=node_modules/.bin/snap-guard
elif command -v snap-guard > /dev/null 2>&1; then
  guard=snap-guard
else
  echo "Snap needs snap-guard (Snap Guardrails), and it is not installed on this machine." >&2
  echo "Install it, then start again:" >&2
  echo "    npm install -g @snap/guardrails" >&2
  echo "Snap will not continue without it." >&2
  exit 2
fi

# Quick tests: it runs, and it knows the `hook` command (an old build exits 2 for it).
if ! "$guard" --version > /dev/null 2>&1 || ! "$guard" hook < /dev/null > /dev/null 2>&1; then
  echo "snap-guard is installed but too old for this Snap (it does not support what Snap needs)." >&2
  echo "Update it, then start again:" >&2
  echo "    npm install -g @snap/guardrails@latest" >&2
  exit 2
fi
exit 0
