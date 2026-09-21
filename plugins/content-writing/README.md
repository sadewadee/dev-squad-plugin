# content-writing plugin

Article production (keyword research → brief → writing → CMS publish) and content-audit flow (classify → decide → re-measure), with a copywriting-quality layer on top.

## Contents

| Path | What |
|---|---|
| `skills/content-writing/SKILL.md` | The skill. Written repo-neutrally; each project's concrete paths live in the project's own memory or CLAUDE.md. |
| `skills/content-writing/references/copywriting-quality.md` | Detailed heuristics: message brief, framework selection (AIDA/PAS/SCQA/PEEL), leads, benefits, objections, CTAs, proof safeguards. |
| `skills/content-writing/scripts/validate_content_writing_copy.py` | 49-test validator: em-dash gate, single-H1, 80-word prose floor, hierarchy, numeric-claim advisory, message-brief gate, stale-series advisory. Stdlib only. |
| `skills/content-writing/tests/test_validate_content_writing_copy.py` | Regression suite. Run: `python3 -m unittest skills.content-writing.tests.test_validate_content_writing_copy` from the plugin root. |

## Repo-specific bindings

The skill references repo-relative paths (`scripts/`, `docs/marketing/`, `dist/`) from the Mordenhost site it was extracted from. When using it in another project, bind those in your project's memory:

- where briefs and drafts live
- where the validator script is expected
- where the CMS/media pipeline commands are
- which MCP servers provide keyword, Search Console, and GA4 data

## Provenance

Extracted from `template-morden` (mordenhost-site) after a 13-commit run: paired old-vs-new evaluation, two verification passes, whole-branch review (9 findings), and three residual-fix rounds. Test count went 7 → 49. The development worktree and its process notes were discarded after extraction — this plugin ships the result, not the process.
