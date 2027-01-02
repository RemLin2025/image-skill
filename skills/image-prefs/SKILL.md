---
name: image-prefs
description: Review and manage what the image skills have learned. Covers skill lessons (objective mistakes), project and global taste preferences, and the feedback log. Use when the user types /image-prefs, asks what Claude remembers about their image or design taste, or says to forget, change, promote or demote an image preference or lesson. The image skills also use this folder's FEEDBACK.md and scripts/prefs.py.
---

# image-prefs

`PREFS` = `python3 SKILL_DIR/scripts/prefs.py`. All data is plain markdown the user can edit by hand:

| What | Where | Scope |
|---|---|---|
| Skill lessons (defects) | `~/.claude/image-lessons/<skill>.md` (IDs `IMG-`, `3D-`, `AI-`, `PX-`, `RIG-`) | One skill, all projects |
| Project preferences | `<project>/.claude/image-prefs.md` (`P-`) | This project only |
| Global preferences | `~/.claude/image-prefs.md` (`G-`) | All projects |
| Feedback log | `~/.claude/image-feedback-log.md` | Evidence for promoting preferences |

## /image-prefs (no arguments): review

1. Run `PREFS review` and summarise it **by scope** in a short list. Lead with the flags:
   - `harmful > helpful`
   - unused for more than 180 days
   - dormant or superseded entries
   - proven lessons (`helpful ≥ 3`) worth moving into that skill's SKILL.md checklist
   - preferences that seem to conflict with each other (for example a project "no gradients" vs a global "soft gradients")
2. **Propose** specific edits: demote, narrow, forget, or promote a lesson into SKILL.md. **Change nothing until the user agrees.** Then apply each one with a single command (`status`, `narrow`, `move`, `forget`).
3. To promote a proven lesson into SKILL.md, add one line to that skill's checklist, then run `PREFS status ID superseded`.

## Plain-language commands

| User says | Do |
|---|---|
| "what do you remember about my style?" | `PREFS review`, summarised in plain words |
| "forget P-02" / "forget the gradient thing" | Find the entry, confirm which one if it's ambiguous, then `PREFS forget ID` |
| "that's only for this project" | `PREFS move G-xx project` |
| "always do that" | `PREFS move P-xx global`, or `add --scope global` |
| "not for this kind of piece" | `PREFS narrow ID --not-when "…"` |
| "ignore my prefs for this one" | The image skill skips loading them for this request; nothing is changed |

## Rules

- Never delete or demote a **global** entry without the user's okay. Project entries can be narrowed without asking, but say so in one line.
- One command per entry. Don't rewrite files wholesale.
- How classification and promotion work: `FEEDBACK.md`.
- Self-test for the script: `python3 SKILL_DIR/scripts/test_prefs.py`.
