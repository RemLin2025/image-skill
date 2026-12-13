---
name: generate-free-image
description: FREE image generation with no AI image model. Designs logos, wordmarks, posters, quote cards, social graphics, covers, banners and wallpapers by writing HTML/CSS/SVG and rendering it to PNG in headless Chrome, then critiquing and refining the render. Use when the user asks to design, make or generate a logo, poster, card, banner, cover or other designed graphic, or types /generate-free-image. Costs nothing and runs locally. Not for photos or realistic scenes (that is /generate-image, which is paid) 3D renders (/generate-free-3d) or pixel art (/generate-free-pixel).
---

# generate-free-image

Designed graphics built from code: HTML/CSS for type-heavy pieces, inline SVG for marks. Crisp text and exact geometry, no model artifacts. What decides quality here is **having an idea and refusing defaults**, not the drawing library. A generic result ("a cup drawn from ellipses + 'Coffee' in a serif + a thin border on beige") is a failure even if it is clean.

## Setup (first run only)

```bash
python3 -m pip install playwright pillow numpy
python3 -m playwright install chromium
```

Scripts live in `scripts/` next to this file (`SKILL_DIR` below = this folder).

## Workflow

1. **Brief.** Pull out the subject, the literal text, the format/size and any constraints. Missing a brand name, palette or style? Invent sensible ones and say what you assumed in your final reply. Don't stop to ask unless the request is unusable. Then load preferences (see **Learning from feedback**).
2. **Three concepts, different in idea.** Write one sentence each, e.g. "a C whose counter is a coffee bean". At least two must not be a literal picture of the product. Colour or font swaps don't count as different concepts.
3. **Spec each concept** (keep it in your head, don't write a file). Fill in:
   - 4–6 named colours in OKLCH
   - 1–2 fonts from the list below
   - grid and margins
   - the single focal element
   Check the spec against **Banned defaults** before writing any code.
4. **Build** each concept as a standalone HTML file from the template below. Render it:
   ```bash
   python3 SKILL_DIR/scripts/render.py concept1.html concept1.png --size 1080x1080
   ```
   Add `--transparent` for logos on no background. The default output is 2× (`--scale 2`).
5. **Proof and critique.** Make a contact sheet, then **look at it**:
   ```bash
   python3 SKILL_DIR/scripts/proof.py concept1.png concept2.png concept3.png -o proof.png
   ```
   - Score every concept against the **Critique checklist** and pick the best one.
   - Judge as a strict art director who didn't make it. Don't defend your own work.
6. **Refine** the winner for 2–3 passes. Each pass fixes the worst 1–3 failures, and it removes or adjusts elements rather than adding new ones. Re-render and re-proof after every pass. Stop when the checklist passes.
7. **Deliver.**
   - Always: the final PNG, plus a one-line concept, any assumptions and the `Applied / Skipped` line.
   - For logos, also: a transparent PNG and the `.svg` source.
   - Don't dump your reasoning or the rejected concepts unless asked. Mention the runner-up in one line if it was close.

## Learning from feedback (follow `SKILL_DIR/../image-prefs/FEEDBACK.md`)

- **Before building:**
  - Write a one-line brief and save it as `<name>.brief.md`.
  - Run `python3 SKILL_DIR/../image-prefs/scripts/prefs.py show --skill generate-free-image`.
  - Check each entry for relevance to *this* brief. Skill lessons apply when their condition matches. Project preferences are soft defaults. A global preference in a project with a different look is never applied silently.
  - Skip all of this if the user says "ignore my prefs".
- **With each result:** add one line, `Applied: … · Skipped: … (why)`.
- **When the user reacts:**
  - Classify the reaction: **defect / intent / direction / taste / unclear**. Say which in a few words, and ask at most one "why?".
  - Fix the image first.
  - Store narrowly:
    - **defect** → a skill lesson, once the fix is accepted.
    - **intent** → the brief only.
    - **taste** → the log only, until it repeats (2× in a project → project preference; 2+ projects → ask before saving it globally).
  - Mark the entries you used helpful or harmful.

## Page template

The renderer serves this skill folder at `/`, so fonts load from `/fonts/fonts.css`. Inline everything else: SVG, CSS, data URIs. The page **must** set `window.RENDER_DONE = true`.

```html
<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="/fonts/fonts.css">
<style>
  :root { --bg: oklch(0.96 0.02 85); --ink: oklch(0.22 0.04 40); --accent: oklch(0.55 0.15 35); }
  html, body { margin: 0; width: 100vw; height: 100vh; overflow: hidden; }
  body { background: var(--bg); color: var(--ink); font-kerning: normal;
         text-rendering: geometricPrecision; -webkit-font-smoothing: antialiased; }
  /* layout with CSS grid; size type in vw/vh so it scales with --size */
</style></head><body>
  <!-- marks: <svg viewBox="0 0 100 100">…</svg> with clipPath/mask for negative space -->
<script>document.fonts.ready.then(() => requestAnimationFrame(() => window.RENDER_DONE = true));</script>
</body></html>
```

Optional grain, only for posters and backgrounds, never on logos or small text: an absolutely positioned layer holding an SVG `feTurbulence` (baseFrequency ≈ 0.8, numOctaves 3), with `mix-blend-mode: multiply` or `soft-light` at 4–8% opacity.

## Medium rules

- **Type-heavy pieces** (posters, quote cards, social posts): HTML + CSS grid. Use real CSS: `letter-spacing`, `text-wrap: balance`, `font-variation-settings`, `linear-gradient(in oklch, …)`, `mix-blend-mode`.
- **Marks and icons**: inline SVG on a 100×100 viewBox.
  - Build from a few circles, arcs and rects whose sizes share a ratio (a construction grid).
  - Make negative space with `<mask>` or `<clipPath>`, not by stacking shapes in the background colour.
  - Use few paths. SVG quality falls apart as complexity rises.
- **Never** draw an object out of many stacked primitives with no construction logic. That is the clip-art look.

## Logo rules (Airey, *Logo Design Love*; Chermayeff & Geismar & Haviv)

- **One idea.** It has to be describable in one sentence and recognizable from its silhouette alone.
- **Relevant but not literal.** BMW's logo isn't a car. For a coffee shop, avoid "a cup with steam". Look for a letterform trick, a metaphor, or a negative-space double meaning.
- **Black and white first.** Colour comes last. The mark must survive the proof sheet's 32px and 16px cells and the black/white cell.
- **Wordmark:** a characterful face, tuned tracking, and ideally one customised detail that ties it to the symbol: a cut, a join, or a swapped glyph. Set a deliberate symbol-to-cap-height ratio in the lockup.
- **Flat.** No shading, gradients or shadows inside the mark.

## Typography (Butterick, *Practical Typography*)

- Kerning is always on.
- All caps: +5–12% tracking (`letter-spacing: 0.08em`). Lowercase: no added tracking.
- Large display type: tighten (−1% to −3%) and set `line-height` to 0.9–1.05.
- Body and quotes: line-height 1.2–1.45, lines of 35–60 characters on cards (45–90 for reading text).
- Use a modular scale (×1.333 or ×1.5). The hero is ≥ 2× the next size.
- Margins are ≥ 6–8% of the short side. Nothing touches or crosses them.
- Use curly quotes “ ” ‘ ’, real dashes – — and the ellipsis character …
- Hang the opening quote mark outside the text block on quote cards.
- Use one family, or two that are clearly distinct. Never combine bold and italic.
- Center text sparingly; left-aligned or asymmetric layouts usually look more designed.

**Bundled fonts** (`font-family` names; all OFL; the variable ones accept any weight from 100–900):

| Font | Character / use |
|---|---|
| Fraunces | soft, warm "wonky" old-style serif; display. Axes: `"opsz"`, `"SOFT" 0–100`, `"WONK" 0–1` |
| Instrument Serif (+italic) | elegant condensed editorial serif; headlines |
| DM Serif Display (+italic) | high-contrast display serif; fashion and luxury |
| Gloock | heavy high-contrast serif; bold posters |
| Young Serif | sturdy, friendly serif; cafés, food, craft |
| Newsreader (+italic) | refined text serif with optical sizes; quotes |
| EB Garamond (+italic) | classic book serif; literary and heritage |
| Bricolage Grotesque | quirky contemporary grotesque; modern brands |
| Familjen Grotesk (+italic) | crisp Scandinavian grotesque; clean modern |
| Instrument Sans (+italic) | neutral precise sans; UI-like, supporting text |
| Archivo (+italic) | workhorse grotesque, many weights; sport and editorial |
| Syne | wide, art-gallery display; experimental |
| Unbounded | wide, rounded geometric display; tech and playful |
| Big Shoulders Display | condensed industrial display; tall posters |
| JetBrains Mono | code only. Don't use mono as a "tech vibe" label |

Don't reach for the same favourite every time. Pick by mood, and justify the pick in the spec.

## Colour

- Build a palette of 4–6 named colours in **OKLCH**, so equal L reads as equal lightness.
- Derive the hue from the subject. Roasted coffee suggests a deep red-brown and a crema gold, not generic beige.
- Text vs background: ΔL ≥ 0.4, and WCAG contrast ≥ 4.5:1 (≥ 3:1 for display type).
- At most one accent colour.
- Use true black, or a clearly coloured dark. Avoid the #0a0a0a–#1a1a1a "fake black" band.
- Don't put grey text on a coloured background. Use a dark shade of the background's own hue instead.

## Banned defaults (each one is a sign "nobody chose this")

- **Palette:** a purple→blue gradient, cyan or neon on near-black, glow effects, gradient text, glassmorphism.
- **Fonts:** Inter, Roboto, Arial, Helvetica, Open Sans, system-ui, or any default font with default tracking.
- **Layout:**
  - a thin decorative border frame
  - a beige or cream background picked because it was the default
  - everything centered and symmetric with uniform spacing
  - icon above heading above caption
  - the big-number hero
- **Imagery:** a literal pictogram of the subject (cup = coffee, bulb = idea), objects stacked from primitives, sparkles, stars, drop shadows "for depth".
- **Copy:** text that repeats what the image shows, all-caps eyebrow labels, "→" decorations, fake 01/02/03 numbering.
- **Quality:** straight quotes or "--", text touching the margins, detail that vanishes at 32px.

## Critique checklist (yes/no, looking at the proof sheet)

1. Is there one clear idea that can be said in one sentence?
2. Does it read at 32px and in pure black/white? (Logos and icons must pass both.)
3. Is it free of literal clip art and of every banned default?
4. Is the type deliberate (face, tracking, kerning, curly quotes) and spelled exactly right?
5. Is the hierarchy clear, with one dominant element ≥ 2× the next?
6. Are the margins intentional, with no accidental tangents or near-misses?
7. Does the palette have ≤ 6 colours, sufficient contrast and at most one accent?
8. Are the edges crisp, the alignment exact and nothing clipped?
9. Would a designer believe a person chose every element?

Not finished until every item passes. If it still fails after 3 refine passes, deliver the best version and say what's weak.

## Sizes (CSS px for `--size`; output is 2×)

| Use | Size |
|---|---|
| Logo / square post | 1080x1080 |
| Instagram portrait | 1080x1350 |
| Story / reel / phone wallpaper | 1080x1920 |
| Slide / YouTube / desktop | 1920x1080 |
| Poster | 1200x1800 |
| OG / link preview | 1200x630 |

## Guardrails

Don't make real brands' logos or trademarks, copyrighted characters, or copies of existing artworks. When asked, design an original take and say so in one line.
