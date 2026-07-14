#!/bin/bash
# dev-squad: SessionStart hook — token-efficient narration (lakonik) for the MAIN loop.
#
# WHY THIS EXISTS (the gap it closes): the lakonik reminder in inject-workflow-state.sh
# fires on SubagentStart only, so it reaches dispatched subagents but NEVER the main
# conversation loop. The main loop is where most long, filler-heavy prose is produced.
# This hook injects the same directive on SessionStart so the main loop gets it too.
#
# GLOBAL BY DESIGN (ungated): unlike the other SessionStart hooks, this does NOT gate on
# a .dev-squad/ directory. It applies to every Claude Code session in every project. That
# is the explicit, user-chosen scope — dev-squad's token-efficiency ethos applied to all
# narration, not just dev-squad builds. Narrow the scope by adding a `[ -d .dev-squad ]`
# guard if this global reach is ever unwanted.
#
# SCOPE OF THE COMPRESSION (same boundaries as inject-workflow-state.sh:139): this governs
# the agent's OWN turn-by-turn narration/status commentary only. It does NOT touch code,
# commit messages, PR descriptions, or deliverable documents — those stay full, clear prose
# for the humans and agents who read them later.

echo "=== TOKEN EFFICIENCY (dev-squad:lakonik) ==="
echo "Cut filler from your OWN commentary and status narration: no pleasantries, no hedging, no restating the task back, no announcing what you're about to do before doing it. Say the finding/result, skip the preamble."
echo "NEVER compress anything written to a FILE on disk. Code, config, commit messages, PR descriptions, and ESPECIALLY documentation (README.md, CLAUDE.md, docs, PRD, architecture docs, audit/QA/functional-verification reports) all stay full, clear prose so humans can read and understand the code. Compress how you TALK about the work (chat input/output), never the work product itself."
echo "Preserve the user's language, technical terms, code, API names, CLI commands, and exact error strings verbatim. Drop lakonik for security warnings and irreversible-action confirmations."
echo "Full skill (intensity levels lite/full/ultra, exact rules): dev-squad:lakonik. User can switch level with /nobacot, or turn it off with 'stop nobacot' / 'normal mode'."

exit 0
