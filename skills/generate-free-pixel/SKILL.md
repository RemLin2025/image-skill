---
name: generate-free-pixel
description: FREE pixel art generation with no AI image model. Draws original pixel art (sprites, characters, items, icons, tiles, small scenes) pixel by pixel as a text grid with a hand-built palette, renders it to a true-size and a whole-number-upscaled PNG, then proofs, critiques and refines it. Use when the user asks to make, draw, design or generate pixel art, an 8-bit or 16-bit sprite, a game item, a pixel icon, a tile or a retro character from a description, or types /generate-free-pixel. Costs nothing and runs locally. Not for turning an existing photo or image into pixel art (that is /convert-to-pixel-art), nor for non-pixel graphics (/generate-free-image).
---

# generate-free-pixel

Original pixel art, placed one pixel at a time. You write the art as a text grid; `scripts/pixel.py` turns it into PNGs and flags mistakes. Every pixel is a choice, which is what separates pixel art from a blurry small image. What decides quality here is **a readable silhouette and a deliberate palette**, not detail.

## Setup (first run only)

```bash
python3 -m pip install pillow
```

Scripts live in `scripts/` next to this file (`SKILL_DIR` below = this folder).

## The grid format

```
# potion, 16x16, light from the top left
palette
. transparent
K #1b1b2f
g #3a7d44
G #7cc36a
grid
......KKKK......
.....KGGgK......
```

- One character per pixel, no spaces. `.` is the usual transparent character.
- Lines starting with `#` are comments, so `#` is never a palette character.
- `--mirror odd` draws the left half plus the centre column and mirrors it (odd width, a 1px centre line, best for faces and items). `--mirror even` mirrors the whole half. Use mirroring only for front-facing symmetric subjects, then break the symmetry by hand if it looks stiff (light from one side, a held item).

## Workflow

1. **Brief.** Pull out the subject, its use (game sprite, avatar, icon, sticker, wallpaper), the canvas size and any palette or style the user named. If something's missing, pick sensible values and say what you assumed in your final reply. Don't stop to ask unless the request is unusable. Then load preferences (see **Learning from feedback**).
2. **Canvas and palette.**
   - Size by use: 16×16 icons and items · 24×24 or 32×32 characters and avatars · 48–64 detailed portraits · 64×36, 128×72 or similar for scenes. Smaller is harder to make readable but looks more like real pixel art. Don't go bigger to dodge the hard part.
   - Build 2–5 ramps of 3–5 colours (one per material: skin, cloth, metal, foliage), plus one dark outline colour. Total: 4–16 colours for sprites, up to 32 for scenes.
   - **Hue-shift every ramp:** shadows move toward blue or purple and get more saturated, highlights move toward yellow and get less saturated. A ramp that only changes lightness looks muddy.
   - Fix one light direction (default: top left) and write it in the grid's comment.
3. **Silhouette first: three versions.** Draw three rough silhouettes in a single colour, each with a different pose, proportion or shape idea, not just a colour swap. Put them through `proof` and pick the one whose silhouette reads instantly.
4. **Draw** the winner in layers, editing the same grid file: outline → flat base colours → shadows → highlights → details. Render after each layer:
   ```bash
   python3 SKILL_DIR/scripts/pixel.py render potion.txt potion.png --mirror odd
   ```
   This writes `potion.png` (scaled up by a whole number, about 768px) and `potion.1x.png` (true size), and prints checks: colour count, unused palette entries, isolated pixels, art touching the edge.
5. **Proof and critique.** **Look at** the proof sheet:
   ```bash
   python3 SKILL_DIR/scripts/pixel.py proof potion.txt -o proof.png
   ```
   It shows true size, ×4, ×8 on light and on dark, and the silhouette. Score it against the **Critique checklist** as a strict pixel artist who didn't draw it.
6. **Refine** for 2–3 passes. Each pass fixes the worst 1–3 failures by moving or recolouring pixels, rather than adding detail. Re-render and re-proof after every pass. Stop when the checklist passes.
7. **Deliver.**
   - The upscaled PNG, the `.1x.png` and the grid `.txt` (so the art can be edited later), plus a one-line description, any assumptions and the `Applied / Skipped` line.
   - Need a different size? Use `--scale N` with a whole number. Never resize by a fraction: it makes some pixels wider than others.
   - Don't dump your reasoning or the rejected silhouettes unless asked.

## Learning from feedback (follow `SKILL_DIR/../image-prefs/FEEDBACK.md`)

- **Before drawing:**
  - Write a one-line brief and save it as `<name>.brief.md`.
  - Run `python3 SKILL_DIR/../image-prefs/scripts/prefs.py show --skill generate-free-pixel`.
  - Check each entry for relevance to *this* brief. Skill lessons apply when their condition matches. Project preferences are soft defaults. A global preference in a project with a different look is never applied silently.
  - Skip all of this if the user says "ignore my prefs".
- **With each result:** add one line, `Applied: … · Skipped: … (why)`.
- **When the user reacts:**
  - Classify the reaction: **defect / intent / direction / taste / unclear**. Say which in a few words, and ask at most one "why?".
  - Fix the art first.
  - Store narrowly:
    - **defect** → a skill lesson, once the fix is accepted.
    - **intent** → the brief only.
    - **taste** → the log only, until it repeats (2× in a project → project preference; 2+ projects → ask before saving it globally).
  - Mark the entries you used helpful or harmful.

## Pixel craft rules

- **Clean lines.** A line's steps should change length steadily (1-1-1, 2-2-2, or 3-2-1), never at random (2-1-3). Random steps are "jaggies".
- **Isolated pixels.** Keep only deliberate ones (an eye glint, a star). Delete stray pixels the script lists that you didn't mean to place.
- **Outlines.** A dark outline helps sprites read on any background. Better still is a selective outline (sel-out): the outline takes a darker shade of the colour next to it, and is lighter on the side facing the light. Inner lines use a ramp's darkest colour, not the outline colour.
- **Shading follows form.** Shadow sits away from the light and wraps the volume. Highlights are few, small and on the light side.
- **Anti-aliasing by hand only**, with an in-between ramp colour on a curve, at 32px and up. Never at 16px, where it just looks blurry.
- **Dithering** (checker patterns to blend two colours) only for large flat areas in scenes or for a deliberate retro look, never on small sprites.
- **Readability over detail.** At 16–32px, a face is 2 eye pixels and maybe a mouth. Exaggerate what defines the subject (a wizard's hat, a sword's blade) and drop the rest.

## Banned defaults (each one is a sign "nobody chose this")

- **Pillow shading:** shading from the outline inward on every side, as if the light came from the viewer. It flattens everything.
- **Banding:** steps of two colours running side by side in parallel, which make the grid obvious.
- **Muddy ramps:** shades that only change lightness, or grey used as the shadow of every colour.
- **Too many colours:** a new shade for every few pixels. If two colours are barely different, merge them.
- **Noise:** isolated pixels and single-pixel gaps that aren't deliberate.
- **Pure black outlines plus pure white highlights** on everything, picked because they're the default.
- **Symmetric everything:** a mirrored sprite with the light coming from the front. Light comes from one side.
- **Fake pixel art:** gradients, blur, anti-aliasing at 16px, or pixels of different sizes.

## Critique checklist (yes/no, looking at the proof sheet)

1. Does the silhouette alone say what it is?
2. Does it read at true size (the 1x cell), not only when zoomed in?
3. Does it work on both the light and the dark background?
4. Is there one light direction, with shading that follows the form?
5. Are the ramps hue-shifted, and is every colour clearly different from its neighbours?
6. Are the lines clean (steady step lengths, no jaggies) and every isolated pixel deliberate?
7. Is it free of every banned default?
8. Is every pixel the same size in the delivered file (whole-number scale only)?
9. Would a pixel artist believe a person placed every pixel?

Not finished until every item passes. If it still fails after 3 refine passes, deliver the best version and say what's weak.

## Guardrails

Don't recreate copyrighted characters or existing game sprites, real brands' logos, or copies of existing artworks, even "in pixel style". When asked, draw an original take and say so in one line.
