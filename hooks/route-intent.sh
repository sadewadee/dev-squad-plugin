#!/bin/bash
# dev-squad: UserPromptSubmit hook
# Deterministic intent routing — surfaces which dev-squad agent fits a prompt's
# shape (debugging / refine-existing-code / scope-new-feature) WITHOUT requiring
# a slash command. Prose in agent descriptions ("Use PROACTIVELY when...") only
# gets picked up by the dispatcher ~50-80% of the time (see CLAUDE.md Rule 12 /
# project memory feedback_dev_squad_hook_enforcement); this makes the suggestion
# fire on every matching prompt instead.
#
# Deliberately advisory, not a mandate: keyword matching cannot distinguish "fix
# this crash" from "explain what this error message means", so the injected note
# always hedges ("if this is a live bug, not just a question...") rather than
# asserting an intent it can't verify. False positives cost one extra sentence
# of context; false negatives cost nothing (the agent still has its own prose
# trigger as a fallback).

PROMPT=$(cat - 2>/dev/null | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('prompt',''))" 2>/dev/null)

[ -z "$PROMPT" ] && exit 0

# Already an explicit slash command — the dispatcher already knows what to do.
case "$PROMPT" in
  /*) exit 0 ;;
esac

LOWER=$(printf '%s' "$PROMPT" | tr '[:upper:]' '[:lower:]')

fires=0

if printf '%s' "$LOWER" | grep -Eq '\b(bug|crash(ed|ing)?|exception|stack ?trace|traceback|broken|not working|doesn.?t work|failing test|500 error|regression|reproduce)\b'; then
  echo "=== INTENT: DEBUGGING (auto-detected, no slash command needed) ==="
  echo "If this describes a live bug/crash to investigate — not just a question about how something works — dispatch dev-squad:qa-engineer (Investigation Mode: boots the app, reproduces, fresh-eyes root-cause) before patching inline."
  echo ""
  fires=1
fi

if printf '%s' "$LOWER" | grep -Eq '\b(refactor|refine|clean ?up|simplify|reduce complexity|tech ?debt|de-?duplicate)\b'; then
  echo "=== INTENT: REFINE EXISTING CODE (auto-detected, no slash command needed) ==="
  echo "If this asks to improve already-working code — not add new behavior — dispatch dev-squad:reviewer first to scope the change, then the owning code-writer agent (dev-squad:backend / dev-squad:frontend) with the simp / code-simplifier skills."
  echo ""
  fires=1
fi

if printf '%s' "$LOWER" | grep -Eq '\b(new feature|add (a |the )?feature|implement [a-z]+ing|build (a|an|out)|explore adding|scope out|what if we)\b'; then
  echo "=== INTENT: NEW FEATURE EXPLORATION (auto-detected, no slash command needed) ==="
  echo "If this is scoping a new feature — not a trivial one-line addition — dispatch dev-squad:architect to think through design/tradeoffs before code is written. For a full greenfield/SaaS-scale build, suggest /dev-squad build instead."
  echo ""
  fires=1
fi

exit 0
