---
name: generate-free-image
description: FREE image generation with no AI image model. Designs logos, wordmarks, posters, quote cards, social graphics, covers, banners and wallpapers by writing HTML/CSS/SVG and rendering it to PNG in headless Chrome, then critiquing and refining the render. Use only when the user types /generate-free-image. Costs nothing and runs locally. Not for photos or realistic scenes (that is /generate-image, which is paid) 3D renders (/generate-free-3d) or pixel art (/generate-free-pixel).
disable-model-invocation: true
---

# generate-free-image

Designed graphics built from code: HTML/CSS for type-heavy pieces, inline SVG for drawings and marks. Two things decide quality: **an idea people get at first glance, and enough craft that it looks finished.** A clever idea drawn thinly loses to an ordinary idea drawn well. Clean but empty is a failure too.

## Setup (first run only)

```bash
python3 -m pip install playwright pillow numpy
python3 -m playwright install chromium
```

Scripts live in `scripts/` next to this file (`SKILL_DIR` below = this folder).

## Workflow

1. **Brief.** Pull out the subject, the literal text, the format and size, and any constraints. If something is missing, choose sensibly and say so at the end. Don't stop to ask unless the request is unusable. Then load preferences (see **Learning from feedback**).
2. **Ideas, in words only.** Write 3 one-sentence ideas that differ in idea, not colour. Don't build them all: save the effort for finishing one. Pick with these tests:
   - **Instant:** would a stranger name the subject from the picture alone, in one second?
   - **Specific:** does it use facts only this brief has (its name, number, date, place)? The more facts the picture itself carries, the better.
   - **No wrong reading:** what else could it look like (another symbol, a sign, a letter)? If something else comes to mind first, drop it.

   A literal picture of the subject is fine, and often best, when one twist makes it this brief's own. Plain subject with no twist is generic. Twist with no recognizable subject is a puzzle.
3. **Build** the chosen idea as one HTML file from the template below. If two ideas are truly tied, rough out both and choose by looking.
   ```bash
   python3 SKILL_DIR/scripts/render.py page.html out.png --size 1080x1080 --scale 1
   ```
   `--scale 1` gives exactly the size asked for. Use `--scale 2` only when no exact pixel size was given. Add `--transparent` for logos on no background.
4. **Look at the full render**, not only a thumbnail. Zoom into the focal element. Repeat the **No wrong reading** test on the drawing, since some only appear once it's drawn.
5. **Fix, then finish.** Up to 3 passes:
   - First fix anything broken: see **Mistakes to catch**.
   - Then ask "what still looks unfinished?" and work on that. The answer may be to add, redraw or remove. Default to improving the weakest part, not deleting it.
   - Stop when the **Final check** passes.
6. **Deliver.** The PNG, a one-line concept, any assumptions and the `Applied / Skipped` line. For logos, also a transparent PNG and the `.svg`. Don't dump your reasoning.

## Finish: what separates done from flat

Match the finish to the piece. Posters, covers, wallpapers and social graphics need all of this; logos need only the logo rules.

- **Draw the focal element properly.** Build it in layers: base shape → parts → a shadow tone → a highlight → small true details. Use the things a person would notice if they were missing (a guitar has frets and tuning pegs, a leaf has a midrib).
- **Vary natural things.** Repeated items (leaves, stones, clouds, petals) need uneven size, angle and spacing. Perfect rings and grids look machine-placed. Man-made things stay exact.
- **Make detail carry meaning.** Prefer detail that adds a fact or strengthens the idea over decoration.
- **Give large flat areas something quiet to do** when they feel empty: a tonal shift, a pattern taken from the subject, a texture, a crop. Leave the space alone when it frames the focal point.
- **Use the canvas.** The focal element usually fills 50–80% of the width, or is cropped on purpose. A small object in the middle of a plain field looks like a placeholder.
- **Rank the facts.** After the title, give the one fact that would make someone act (free, the date) more weight or the accent colour. Don't set every fact the same.
- **Shading and gradients are allowed** when they describe light, material or depth. Keep them in one style: two or three crisp tones usually beat heavy shadows and fake texture on every object, which look dated.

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

- **Type-heavy pieces:** HTML + CSS grid. Use `letter-spacing`, `text-wrap: balance`, `font-variation-settings`, `linear-gradient(in oklch, …)`, `mix-blend-mode`.
- **Illustrations:** inline SVG. Generate repeated or irregular parts with a short seeded script in the page (never plain `Math.random()`), and use `clipPath` to keep shading inside shapes. Many shapes are fine when they form one believable object with one light direction.
- **Text on a curve or tilt** must stay easy to read, with clear space from the lines around it.

## Logo rules

- **One idea, seen instantly.** For a small business, a passer-by should know the trade from the mark. A recognizable object with one clever change usually beats an abstract symbol.
- **Join the mark and the name.** They should feel like one idea, not a picture placed beside a word. If a joined lockup still isn't working after one pass, go back to a simple mark beside clear type.
- **Test the wrong readings** (currency signs, warning signs, other brands, unintended letters). Read the name aloud exactly as drawn: a changed letter must still read as that letter.
- **Flat and solid:** no gradients or shadows, no slivers, no shapes tapering to nothing. The mark alone works in one colour and at 32px (the full lockup needn't).
- Fill the canvas with confidence: the lockup spans about 65–80% of the width.
- Render the mark alone with `--transparent` and check that file with `proof.py`, which trims the empty space.
- In the `.svg`, turn text into outlines so it doesn't depend on the font. Reading the bundled woff2 files with fontTools needs `pip install brotli`.

## Phone wallpaper rules

- Keep the top third calm for the clock and the bottom tenth clear for controls. Calm means low contrast, not blank.
- Words sit in the middle band, at least 8% from each side.

## Typography

- The title is the largest thing, at least 2× the next size, and usually spans most of the text width.
- Large display type: tracking 0 to −3%, line-height 0.85–1.05. All-caps small text: +5–12%.
- Reading text: line-height 1.2–1.45. Phone-viewed pieces: nothing under about 2.5% of the canvas width.
- Margins at least 6% of the short side, unless something bleeds off on purpose.
- Curly quotes, real dashes and the … character. Hang the opening quote mark on quote cards.
- One family, or two that are clearly different. Pick by mood and don't reuse the same favourite.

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

Don't reach for the same favourite every time. Pick by mood.

## Colour

- 3–6 main colours, plus shades of them for shading. Work in **OKLCH**.
- Take hues from the subject, then push one: a confident background beats a pale, safe one.
- One accent colour, used where you want the eye to go.
- Text contrast at least 4.5:1 (3:1 for display type).

## Mistakes to catch

- **AI look:** purple-to-blue gradients, neon on near-black, glow on everything, glassmorphism, sparkles, a thin border frame, icon-over-heading-over-caption.
- **Default choices:** Inter, Roboto, Arial or system fonts, unmodified beige backgrounds.
- **Accidents:** clipped shapes, shadows or descenders, stray specks, near-miss alignments, text touching lines or edges, parts that hide other parts.
- **Wrong facts:** check every word, number and date against the request. Don't invent facts.
- **Logic slips:** if the picture shows a quantity, map or scale, it must agree with the text.

Break any of the style items when the brief calls for it.

## Final check (yes/no, looking at the full-size render)

1. Would a stranger name the subject in one second, with no wrong reading?
2. Does the picture carry something only this brief has?
3. Does the focal element look finished when you zoom in?
4. Is there any area that looks empty rather than calm?
5. Can you list the facts in order of importance just from their size and colour?
6. Is every word exact, readable and clear of the edges and lines?
7. Put next to a good designer's version, what would lose? Fix that if you have a pass left.

If something still fails after 3 passes, deliver the best version and say what's weak.

## Sizes (CSS px for `--size`)

Square 1080x1080 · portrait post 1080x1350 · story or phone 1080x1920 · slide or desktop 1920x1080 · poster 1200x1800 · link preview 1200x630

## Guardrails

Don't make real brands' logos or trademarks, copyrighted characters, or copies of existing artworks. When asked, design an original take and say so in one line.
