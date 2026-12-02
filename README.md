# Claude image skills

Three Claude Code skills for making images. Two are free and draw with code; one is paid and uses the best AI image models.

| Command | Cost | How it works | Use it for |
|---|---|---|---|
| `/generate-free-image` | Free | Claude designs in HTML/CSS/SVG, renders to PNG in headless Chrome | Logos, wordmarks, posters, quote cards, social graphics, covers |
| `/generate-free-3d` | Free | Claude builds a three.js scene with studio lighting, renders one still | 3D product shots, objects, 3D icons, wallpapers |
| `/generate-image` | Paid (~$0.01–0.21/image) | Claude writes the prompt and picks a model via OpenRouter (GPT Image, Nano Banana, FLUX, Seedream, Recraft SVG) | Photoreal, people, food, illustration, editing a photo |
| `/image-prefs` | Free | Review what the skills have learned; forget, narrow, promote or demote it | Keeping Claude's memory of your taste honest |

The paid skill only runs when you type `/generate-image`, so Claude never spends money on its own.

## Why these look better than "AI-generated"

Every skill runs the same loop: **concept → build → render → look at it → critique against a checklist → refine (2–3 passes)**. The free design skill also proofs each image at 64/32/16px and in pure black and white, and bans the usual AI defaults: purple gradients, Inter, centered-everything, clip-art pictograms, thin border frames. The research behind the rules is in `docs/research.md`.

## Learning from your feedback (without overfitting)

When you react to a result, Claude sorts the reaction into one of five categories and stores it as narrowly as possible:

| You say | Category | What gets stored |
|---|---|---|
| "the gradient has stripes" | defect | A lesson for that skill (after you accept the fix) |
| "it's for a wedding, too techy" | intent | This piece's brief only. Never a preference |
| "make it white" | direction | Claude asks "why?" once, then re-sorts |
| "I just don't like gradients" | taste | A log entry only. Becomes a **project** preference after repeating 2× in the project, and **global** only after 2+ projects and your yes |
| "something's off" | unclear | Nothing. You get contrasting variants to pick from |

Each preference records **when it applies, when it doesn't, and why (in your words)**. Before every job, Claude checks each one against the new brief. A global preference is never applied silently to a project with a different look. Every result ends with an `Applied: … · Skipped: …` line, and "ignore my prefs" turns it off for one request. Design and evidence: `docs/feedback-research.md` and `.claude/skills/image-prefs/FEEDBACK.md`.

## Setup

Install globally, so the skills work in every project:

```bash
git clone https://github.com/RemLin2025/image-skill /tmp/image-skill
mkdir -p ~/.claude/skills && cp -R /tmp/image-skill/.claude/skills/* ~/.claude/skills/
python3 -m pip install playwright pillow numpy          # add --break-system-packages if Homebrew Python refuses
python3 -m playwright install chromium
cd ~/.claude/skills/generate-free-3d && npm install       # three.js for the 3D skill
echo 'export OPENROUTER_API_KEY=sk-or-...' >> ~/.zshrc    # only for /generate-image (paid)
python3 ~/.claude/skills/image-prefs/scripts/test_prefs.py   # → ALL PREFS CHECKS PASSED
```

Copy **all four** folders. The image skills depend on `image-prefs/`. Don't also open this repo in Claude Code once the skills are installed globally, or you'll load two copies and your lessons will be split between them. To update, pull and copy again: your `LESSONS.md` files will be overwritten, so back them up first if they hold lessons.

## Examples

- `/generate-free-image a minimalist logo for a coffee shop`
- `/generate-free-image quote card, 9:16: "Build quietly. Let the work make the noise."`
- `/generate-free-3d a matte black water bottle on a stone plinth, 4:5`
- `/generate-image a cozy bookstore café on a rainy evening, 16:9`

## Layout

```
.claude/skills/
  generate-free-image/  SKILL.md · scripts/render.py, proof.py · fonts/ (15 curated OFL families)
  generate-free-3d/     SKILL.md · lib/studio.js · scripts/render.py, proof.py · examples/coffee-cup.html
  generate-image/       SKILL.md · scripts/generate.py (OpenRouter, stdlib only)
  image-prefs/          SKILL.md · FEEDBACK.md (protocol) · scripts/prefs.py (+ test) · evals/feedback-cases.md
  */LESSONS.md          objective mistakes each skill has learned
```
Your taste lives outside the repo: `~/.claude/image-prefs.md` (global), `<project>/.claude/image-prefs.md` (per project), `~/.claude/image-feedback-log.md` (evidence).

Inspired by [hassancs91/claude-image-generation](https://github.com/hassancs91/claude-image-generation), rewritten from scratch. Bundled fonts are SIL OFL 1.1 (see `fonts/OFL.txt`).
