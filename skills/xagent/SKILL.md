---
name: xagent
description: >
  Delegate a coding or analysis subtask to an EXTERNAL agentic CLI (opencode driving
  GLM, OpenAI Codex, or a user-defined custom command) instead of a Claude subagent.
  The external worker always runs inside an isolated git worktree; its diff comes back
  to the in-session dev-squad agent for review before anything merges. Manual invoke only
  (not auto-loaded). Trigger: "/dev-squad:xagent", "delegate this to GLM / codex / opencode",
  "get a second opinion from another model", "run this with an external agent".
---

# xagent — external agentic worker

Hand a self-contained subtask to an **external** coding CLI and bring the result back into
the dev-squad session. Two reasons you'd want this:

1. **Cross-model second opinion / fresh-eyes debugging** — a different model (GLM, GPT/Codex)
   catches bugs and design smells that are blind spots for the in-session model.
2. **Offload grunt work to a cheaper model** — mechanical codegen, boilerplate, or scaffolding
   runs on your GLM quota (via `opencode`) instead of burning Anthropic subscription budget.

This skill is **manual-invoke only**. No agent auto-loads it; nothing runs an external worker
unless you explicitly ask for it in this session.

## Step 0: Mandatory User Consent Gate

**Before you run xagent.sh for ANY task, you MUST ask the user which tool to use.** This step is
blocking and non-negotiable. The user decides whether to delegate to an external worker; the agent
does not unilaterally dispatch it.

**In interactive mode:**
Use AskUserQuestion to present profile options:
- **GLM** (via `opencode`, cheaper quota, preferred if available)
- **Codex** (OpenAI, requires API key or ChatGPT auth, good for GPT-4 second opinion)
- **Custom** (user-defined CLI in `.dev-squad/xagent.json`, if configured)
- **Cancel** (do not run xagent; use an in-session subagent instead)

Record the user's choice and proceed with `--profile <selected>` only if they chose a tool (not Cancel).

**In auto mode (workflow-active with mode="auto"):**
The auto-guard hook will block your AskUserQuestion call and instruct you to infer the choice + log
it. Infer conservatively:
- If `opencode` is installed and authed, default to GLM (confidence: med, rationale: already available on this machine, no new auth needed).
- Else if `codex` is installed, default to Codex (confidence: med).
- Else if `.dev-squad/xagent.json` defines a custom profile, default to that (confidence: med).
- Else cancel xagent and use an in-session subagent instead (confidence: high, rationale: no external tool available).

Log your assumption to `.dev-squad/assumption-ledger.md` per auto-guard rules. Then proceed with
`--profile <inferred>` (or exit with a message if no tool was available).

## The one rule that makes this safe

dev-squad's safety net — `guard-dangerous-ops`, `guard-unsafe-code`, `auto-lint`,
`check-component-reuse`, `observe-learning` — is entirely PreToolUse/PostToolUse **hooks**.
Those hooks only see tool calls made by the in-session agent. **An external CLI is a black box
to every one of them.** So the worker is never allowed to touch the live working tree: it runs
inside a git worktree, and the diff is handed back for the in-session agent (where the hooks do
fire) to review and re-apply/merge. Do not "save time" by pointing a worker at the real tree.

## Prerequisites (auth lives outside this skill)

- **opencode** (installed here): GLM via Z.AI / Zhipu — already authed on this machine
  (`opencode auth list`). Change models with `opencode models | grep glm`.
- **codex** (optional): `npm i -g @openai/codex`, then ChatGPT login (`~/.codex/auth.json`)
  or `CODEX_API_KEY` in the environment.
- **custom**: any CLI you define in config.

## Configuration

Optional. Copy `xagent.example.json` (next to this SKILL.md) to `.dev-squad/xagent.json` in the
project root and edit it. It defines named **profiles** and a `default`. With no config file the
script auto-detects an installed tool (`opencode` first, then `codex`) with sane defaults.

A profile is one of three `type`s:
- `opencode` — set `model` to a `provider/model` id (e.g. `zai/glm-4.7`).
- `codex` — set `sandbox` (`workspace-write` for implement; review is always forced read-only).
- `custom` — set `command`, a template where `{DIR}` is the worktree path and `{PROMPT}` is the
  task (passed as data via env, never interpolated as shell code).

## How to run it

The script lives at `scripts/xagent.sh` next to this SKILL.md. From the project root:

```bash
# Second opinion / debugging — read-only, worktree discarded after:
"${CLAUDE_PLUGIN_ROOT}/skills/xagent/scripts/xagent.sh" \
  --mode review \
  --task "Review src/auth for logic bugs and missing edge cases. Report findings only."

# Offload implementation — kept worktree, prints diff + merge steps:
"${CLAUDE_PLUGIN_ROOT}/skills/xagent/scripts/xagent.sh" \
  --mode implement \
  --profile glm \
  --task "Add a rate-limit middleware to the Express API per docs/architecture.md."
```

Flags: `--mode review|implement` (required), `--task "<text>"` (required),
`--profile <name>` (optional; else config default or auto-detect), `--base <ref>`
(optional; branch the worktree from this ref, default `HEAD`).

## What you (the in-session agent) do with the result

- **review mode**: the worker's findings stream to output; the throwaway worktree is discarded
  automatically. Treat the findings as input, verify the important claims yourself, then act.
- **implement mode**: the script prints the diff, the branch name, and the worktree path. **Do
  not blind-merge.** Read the diff as reviewer/author. Prefer re-applying the changes yourself
  (Edit/Write) so the guard + lint hooks actually fire on them; or `git merge --no-ff <branch>`
  if you've reviewed it and accept that the hooks did not see the original write. Then clean up
  the worktree per the printed instructions.

## When NOT to use this

- A subtask that just needs another Claude context → use a normal dev-squad subagent (Task tool);
  it stays inside the hook-guarded session and inherits project memory/gotchas/design tokens.
- Anything touching secrets, prod credentials, or destructive ops — those belong in-session where
  `guard-dangerous-ops` can see them.

## Notes

- The worker does **not** inherit dev-squad context (workflow state, `.dev-squad/gotchas.md`,
  design tokens). Put everything it needs into `--task` or point it at files by path.
- Requires a git repo (the isolation model is built on `git worktree`). The script refuses
  otherwise.
- This is a deliberate, user-approved extension of the "no headless in the swarm" stance
  (see project memory `dev-squad-automation-no-headless`): it is manual-invoke, isolated, and
  review-gated — not autonomous build/audit/ship automation.
