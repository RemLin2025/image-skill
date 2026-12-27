# Claude image skills

Claude Code skills for making images. Four are free and run on your machine; one is paid and uses the best AI image models.

| Command | Cost | How it works | Use it for |
|---|---|---|---|
| `/generate-free-image` | Free | Claude designs in HTML/CSS/SVG, renders to PNG in headless Chrome | Logos, wordmarks, posters, quote cards, social graphics, covers |
| `/generate-free-3d` | Free | Claude builds a three.js scene with studio lighting, renders one still | 3D product shots, objects, 3D icons, wallpapers |
| `/generate-image` | Paid (~$0.01–0.21/image) | Claude writes the prompt and picks a model via OpenRouter (GPT Image, Nano Banana, FLUX, Seedream, Recraft SVG) | Photoreal, people, food, illustration, editing a photo |
| `/generate-free-pixel` | Free | Claude places every pixel in a text grid with a hand-built palette, renders it to PNG | Original sprites, game items, pixel icons, tiles, small scenes |
| `/convert-to-pixel-art` | Free | Converts your image to true pixel art (equal square pixels, limited colors) in Python | 8-bit/16-bit versions of photos, pixel stickers, sprites from a photo |
| `/image-prefs` | Free | Review what the skills have learned; forget, narrow, promote or demote it | Keeping Claude's memory of your taste honest |

Two skills are manual and only run when you type them: `/generate-image`, so Claude never spends money on its own, and `/generate-free-image`.

## Why these look better than "AI-generated"

Every skill runs the same loop: **concept → build → render → look at it → critique against a checklist → refine (2–3 passes)**. The free design skill compares ideas in words, builds the best one, then spends its passes on finishing it, and checks for the usual AI defaults such as purple gradients, Inter and thin border frames. The research behind the rules is in `docs/research.md`.

## Learning from your feedback (without overfitting)

When you react to a result, Claude sorts the reaction into one of five categories and stores it as narrowly as possible:

| You say | Category | What gets stored |
|---|---|---|
| "the gradient has stripes" | defect | A lesson for that skill (after you accept the fix) |
| "it's for a wedding, too techy" | intent | This piece's brief only. Never a preference |
| "make it white" | direction | Claude asks "why?" once, then re-sorts |
| "I just don't like gradients" | taste | A log entry only. Becomes a **project** preference after repeating 2× in the project, and **global** only after 2+ projects and your yes |
| "something's off" | unclear | Nothing. You get contrasting variants to pick from |

Each preference records **when it applies, when it doesn't, and why (in your words)**. Before every job, Claude checks each one against the new brief. A global preference is never applied silently to a project with a different look. Every result ends with an `Applied: … · Skipped: …` line, and "ignore my prefs" turns it off for one request. Design and evidence: `docs/feedback-research.md` and `skills/image-prefs/FEEDBACK.md`.

## Install (as a plugin)

**Claude Desktop / claude.ai:** Customize → Plugins → **+** → Add marketplace → `RemLin2025/image-skill`, then install **image-skill**. It's saved to your account, so it also syncs to Claude Code.

**Claude Code:**
```
/plugin install image-skill --marketplace RemLin2025/image-skill
```

Then, once per computer, install the rendering tools (the skills run them on your machine):
```bash
python3 -m pip install playwright pillow numpy        # add --break-system-packages if Homebrew Python refuses
python3 -m playwright install chromium
echo 'export OPENROUTER_API_KEY=sk-or-...' >> ~/.zshrc  # only for the paid skill
```
three.js installs itself on the first 3D render (needs Node). `/convert-to-pixel-art` also needs `python3 -m pip install scipy opencv-python-headless scikit-learn`, plus `"rembg[cpu]"` for cutouts. Plugin skills are namespaced: `/image-skill:generate-free-image`, `/image-skill:generate-free-3d`, `/image-skill:generate-image`, `/image-skill:generate-free-pixel`, `/image-skill:convert-to-pixel-art`, `/image-skill:image-prefs`. For the non-manual skills, asking normally ("render a 3D mug…") works too.

Updating the plugin never touches what it learned: lessons, preferences and the log all live in `~/.claude/` (see below), and three.js lives in `~/.cache/claude-image-skills/`.

## Examples

- `/generate-free-image a minimalist logo for a coffee shop`
- `/generate-free-image quote card, 9:16: "Build quietly. Let the work make the noise."`
- `/generate-free-3d a matte black water bottle on a stone plinth, 4:5`
- `/generate-image a cozy bookstore café on a rainy evening, 16:9`
- `/generate-free-pixel a 32x32 knight sprite holding a lantern`
- `/convert-to-pixel-art make my dog photo into a pixel sticker`

## Layout

```
skills/
  generate-free-image/  SKILL.md · scripts/render.py, proof.py · fonts/ (15 curated OFL families)
  generate-free-3d/     SKILL.md · lib/studio.js · scripts/render.py, proof.py · examples/coffee-cup.html
  generate-image/       SKILL.md · scripts/generate.py (OpenRouter, stdlib only)
  generate-free-pixel/  SKILL.md · scripts/pixel.py (+ test_pixel.py)
  convert-to-pixel-art/ SKILL.md · scripts/pixel.py, style.py (+ test_pixel.py)
  image-prefs/          SKILL.md · FEEDBACK.md (protocol) · scripts/prefs.py (+ test) · evals/feedback-cases.md
```
What the skills learn lives outside the plugin: `~/.claude/image-lessons/<skill>.md` (mistakes), `~/.claude/image-prefs.md` (global taste), `<project>/.claude/image-prefs.md` (project taste), `~/.claude/image-feedback-log.md` (evidence).

Inspired by [hassancs91/claude-image-generation](https://github.com/hassancs91/claude-image-generation), rewritten from scratch. Bundled fonts are SIL OFL 1.1 (see `fonts/OFL.txt`).
