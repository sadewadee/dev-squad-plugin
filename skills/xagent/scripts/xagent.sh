#!/bin/bash
# dev-squad:xagent — delegate a coding/analysis subtask to an EXTERNAL agentic CLI
# (opencode+GLM, Codex, or a user-defined custom command) instead of a Claude subagent.
#
# Why isolated worktrees: dev-squad's safety net (guard-dangerous-ops, guard-unsafe-code,
# auto-lint, check-component-reuse, observe-learning) is all PreToolUse/PostToolUse hooks
# that only see tool calls made by the IN-SESSION agent. An external CLI running under Bash
# is a black box to every one of those hooks. So this script NEVER lets the worker touch the
# live working tree: it always runs inside a throwaway/kept git worktree, and the in-session
# dev-squad agent reviews the resulting diff (where the hooks DO apply) before anything merges.
#
# Auth is the caller's responsibility and lives outside this script:
#   - opencode: `opencode auth login` (GLM via Z.AI / Zhipu already configured on this machine)
#   - codex:    ChatGPT login (~/.codex/auth.json) or CODEX_API_KEY in the environment
#
# Usage:
#   xagent.sh --mode <review|implement> --task "<text>" [--profile <name>] [--base <ref>]
#
#   --mode review     Read-only intent: run the worker in a throwaway worktree, print its
#                     output (findings/diagnosis), then discard the worktree. Any stray edits
#                     the worker made are thrown away with it — the live tree is never touched.
#   --mode implement  Run the worker in a KEPT worktree on a new branch, then print the diff
#                     plus the worktree path and merge instructions. Nothing is merged here.
#   --task            The instruction passed verbatim to the external worker (required).
#   --profile         Which tool profile from .dev-squad/xagent.json to use. Omit = config
#                     "default", or auto-detect (opencode > codex) if there is no config.
#   --base            Git ref to branch the worktree from (default: HEAD).
#
# Config (optional): .dev-squad/xagent.json in the project root. See xagent.example.json.
# No config = auto-detect an installed tool with sane defaults.

set -euo pipefail

MODE=""
TASK=""
PROFILE=""
BASE="HEAD"

while [ $# -gt 0 ]; do
  case "$1" in
    --mode)    MODE="${2:-}"; shift 2 ;;
    --task)    TASK="${2:-}"; shift 2 ;;
    --profile) PROFILE="${2:-}"; shift 2 ;;
    --base)    BASE="${2:-}"; shift 2 ;;
    *) echo "xagent: unknown argument '$1'" >&2; exit 2 ;;
  esac
done

# --- validate inputs ---------------------------------------------------------
case "$MODE" in
  review|implement) ;;
  *) echo "xagent: --mode must be 'review' or 'implement' (got '${MODE}')" >&2; exit 2 ;;
esac
if [ -z "$TASK" ]; then
  echo "xagent: --task is required" >&2; exit 2
fi

# Must be inside a git repo — the whole isolation model depends on worktrees.
if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "xagent: not inside a git repository. This skill isolates external workers in git worktrees; initialize git first." >&2
  exit 2
fi
REPO_ROOT=$(git rev-parse --show-toplevel)
CONFIG="$REPO_ROOT/.dev-squad/xagent.json"

# --- resolve tool profile (config-driven, else auto-detect) ------------------
# Emits three lines: TYPE, MODEL (opencode only), CMDTEMPLATE (custom only).
resolve_profile() {
  if [ -f "$CONFIG" ]; then
    python3 - "$CONFIG" "$PROFILE" <<'PY'
import json, sys
cfg_path, want = sys.argv[1], sys.argv[2]
try:
    cfg = json.load(open(cfg_path))
except Exception as e:
    print("ERR:config is not valid JSON: %s" % e); sys.exit(0)
profiles = cfg.get("profiles") or {}
name = want or cfg.get("default") or ""
if not name:
    print("ERR:no --profile given and no \"default\" in xagent.json"); sys.exit(0)
p = profiles.get(name)
if not p:
    print("ERR:profile '%s' not found in xagent.json (have: %s)" % (name, ", ".join(profiles) or "none")); sys.exit(0)
t = p.get("type", "")
if t not in ("opencode", "codex", "custom"):
    print("ERR:profile '%s' has invalid type '%s' (want opencode|codex|custom)" % (name, t)); sys.exit(0)
print("TYPE:%s" % t)
print("MODEL:%s" % (p.get("model") or ""))
print("SANDBOX:%s" % (p.get("sandbox") or "workspace-write"))
print("CMD:%s" % (p.get("command") or ""))
PY
  else
    # No config: auto-detect. opencode first (installed + GLM auth here), then codex.
    if command -v opencode >/dev/null 2>&1; then
      printf 'TYPE:opencode\nMODEL:\nSANDBOX:workspace-write\nCMD:\n'
    elif command -v codex >/dev/null 2>&1; then
      printf 'TYPE:codex\nMODEL:\nSANDBOX:workspace-write\nCMD:\n'
    else
      echo "ERR:no external agentic CLI found (looked for: opencode, codex) and no .dev-squad/xagent.json to define a custom one"
    fi
  fi
}

RESOLVED=$(resolve_profile)
if printf '%s' "$RESOLVED" | grep -q '^ERR:'; then
  echo "xagent: $(printf '%s' "$RESOLVED" | sed -n 's/^ERR://p')" >&2
  exit 2
fi
TYPE=$(printf '%s\n' "$RESOLVED" | sed -n 's/^TYPE://p')
MODEL=$(printf '%s\n' "$RESOLVED" | sed -n 's/^MODEL://p')
SANDBOX=$(printf '%s\n' "$RESOLVED" | sed -n 's/^SANDBOX://p')
CMD=$(printf '%s\n' "$RESOLVED" | sed -n 's/^CMD://p')

# Verify the resolved tool is actually installed (graceful degrade, plugin convention).
case "$TYPE" in
  opencode) command -v opencode >/dev/null 2>&1 || { echo "xagent: profile needs 'opencode' but it is not installed (https://opencode.ai)." >&2; exit 2; } ;;
  codex)    command -v codex    >/dev/null 2>&1 || { echo "xagent: profile needs 'codex' but it is not installed (npm i -g @openai/codex)." >&2; exit 2; } ;;
  custom)   [ -n "$CMD" ] || { echo "xagent: custom profile has no 'command' template." >&2; exit 2; } ;;
esac

# --- create the isolated worktree -------------------------------------------
# Slug is derived from a monotonic-ish tag: git object of the task + PID. No Date.now()
# needed; uniqueness comes from the branch-name collision check below.
SLUG=$(printf '%s' "$TASK" | tr '[:upper:]' '[:lower:]' | tr -cs 'a-z0-9' '-' | cut -c1-32 | sed 's/-*$//')
[ -n "$SLUG" ] || SLUG="task"
SEQ=1
BRANCH="xagent/$SLUG"
while git show-ref --verify --quiet "refs/heads/$BRANCH" 2>/dev/null; do
  SEQ=$((SEQ + 1)); BRANCH="xagent/$SLUG-$SEQ"
done
WORKDIR="$REPO_ROOT/.dev-squad/xagent-work/${BRANCH#xagent/}"
mkdir -p "$REPO_ROOT/.dev-squad/xagent-work"

cleanup_worktree() {
  git -C "$REPO_ROOT" worktree remove --force "$WORKDIR" >/dev/null 2>&1 || true
  git -C "$REPO_ROOT" branch -D "$BRANCH" >/dev/null 2>&1 || true
}

echo "xagent: tool=$TYPE mode=$MODE base=$BASE" >&2
echo "xagent: creating isolated worktree at $WORKDIR (branch $BRANCH)" >&2
git worktree add -b "$BRANCH" "$WORKDIR" "$BASE" >/dev/null

# review mode always discards the worktree; implement keeps it on success.
if [ "$MODE" = "review" ]; then
  trap cleanup_worktree EXIT
fi

# --- run the external worker -------------------------------------------------
# The task text is passed to workers via the XAGENT_PROMPT environment variable, never
# interpolated into a shell string — so nothing in --task can be interpreted as a command.
export XAGENT_PROMPT="$TASK"
export XAGENT_DIR="$WORKDIR"

REVIEW_PREFIX=""
if [ "$MODE" = "review" ]; then
  REVIEW_PREFIX="REVIEW/ANALYSIS ONLY. Do not modify files; report findings, diagnosis, or a proposed approach as text. "
  export XAGENT_PROMPT="${REVIEW_PREFIX}${TASK}"
fi

WORKER_RC=0
case "$TYPE" in
  opencode)
    # opencode run reads the message as args; -m selects provider/model, --dir sets cwd.
    if [ -n "$MODEL" ]; then
      opencode run "$XAGENT_PROMPT" -m "$MODEL" --dir "$WORKDIR" || WORKER_RC=$?
    else
      opencode run "$XAGENT_PROMPT" --dir "$WORKDIR" || WORKER_RC=$?
    fi
    ;;
  codex)
    # codex exec: non-interactive. review => read-only sandbox; implement => configured sandbox.
    CX_SANDBOX="$SANDBOX"; [ "$MODE" = "review" ] && CX_SANDBOX="read-only"
    ( cd "$WORKDIR" && codex exec "$XAGENT_PROMPT" --sandbox "$CX_SANDBOX" --skip-git-repo-check ) || WORKER_RC=$?
    ;;
  custom)
    # Custom template: both {DIR} and {PROMPT} are replaced with QUOTED env-var references,
    # not their literal values. This is both injection-safe (the task text stays data inside
    # XAGENT_PROMPT, never re-parsed as shell) and space-safe (a worktree path containing a
    # space expands as a single argument, not two).
    RUN="$CMD"
    RUN="${RUN//\{DIR\}/\"\$XAGENT_DIR\"}"
    RUN="${RUN//\{PROMPT\}/\"\$XAGENT_PROMPT\"}"
    ( cd "$WORKDIR" && bash -c "$RUN" ) || WORKER_RC=$?
    ;;
esac

if [ "$WORKER_RC" -ne 0 ]; then
  echo "xagent: worker exited non-zero (rc=$WORKER_RC)." >&2
  [ "$MODE" = "implement" ] && { echo "xagent: cleaning up worktree after failure." >&2; cleanup_worktree; }
  exit "$WORKER_RC"
fi

# --- report ------------------------------------------------------------------
if [ "$MODE" = "review" ]; then
  # Worker output already streamed above. Warn if it tried to edit despite the read-only ask.
  if [ -n "$(git -C "$WORKDIR" status --porcelain)" ]; then
    echo "" >&2
    echo "xagent: NOTE — worker made edits during a review run; they were discarded with the throwaway worktree (live tree untouched)." >&2
  fi
  echo "xagent: review complete. Worktree discarded." >&2
  exit 0
fi

# implement mode: stage everything so untracked files show in the diff, then report.
git -C "$WORKDIR" add -A >/dev/null 2>&1 || true
DIFF=$(git -C "$WORKDIR" diff --cached "$BASE" 2>/dev/null || true)

echo ""
echo "=== XAGENT IMPLEMENT RESULT ($TYPE) ==="
echo "Branch:   $BRANCH"
echo "Worktree: $WORKDIR"
echo ""
if [ -z "$DIFF" ]; then
  echo "(worker produced no file changes)"
  echo ""
  echo "Empty result — remove the worktree with:"
  echo "  git worktree remove --force \"$WORKDIR\" && git branch -D \"$BRANCH\""
else
  echo "--- DIFF (review before merging; dev-squad hooks apply when YOU re-apply/merge) ---"
  echo "$DIFF"
  echo ""
  echo "--- NEXT STEPS ---"
  echo "1. Review the diff above as the in-session reviewer/author would any change."
  echo "2. If good, merge:   git merge --no-ff $BRANCH"
  echo "   Or cherry-pick individual hunks by re-applying them yourself (so guard/lint hooks fire)."
  echo "3. Clean up:         git worktree remove --force \"$WORKDIR\" && git branch -D $BRANCH"
fi
exit 0
