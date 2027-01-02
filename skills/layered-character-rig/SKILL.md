---
name: layered-character-rig
description: Builds a 2D character as flat layers floating in 3D that line up from the front, split apart when the camera orbits, and move with springy head tilts, blinks and hair follow-through (Live2D or 2.5D paper-doll look), delivered as an interactive web page. Covers studying a reference video, making the parts with a PAID image model (about 3 images) or in code, then cutting, sharpening, aligning and animating them for free. Use only when the user types /layered-character-rig. Not for a single still image (/generate-image, /generate-free-image) or sprites (/generate-free-pixel).
disable-model-invocation: true
---

# Layered character rig

The result is one web page. Head-on it looks like a single drawing. When the camera swings round, you see it is a stack of flat cutouts. Each layer is pre-scaled by its depth, so the front view always lines up exactly.

`SKILL_DIR` is this folder. Work in a fresh folder, never in this one.

| File | What it is |
|---|---|
| `assets/index.html` | The engine. Copy it; don't edit it |
| `assets/rig.example.js` | A finished 22-part character. Copy to `rig.js` and change the numbers |
| `scripts/cut_parts.py` | Cuts sheets into pieces and finds where each one goes |
| `scripts/upscale.py` | Free 4x sharpening for line art, on the CPU |
| `scripts/rigkit.py` | Fitting, trimming, eye splitting, touch-ups, export |
| `scripts/film.py` | Frames to look at, plus automatic checks |
| `scripts/reel_probe.js`, `scripts/fit_spring.py` | Measure motion in a reference video |

## Setup (first run only)

```bash
python3 -m pip install opencv-python-headless numpy scipy scikit-image torch playwright
python3 -m playwright install chromium
```

The sharpening model (18 MB) downloads itself to `~/.cache/claude-image-skills/` on first use. Run any Python script with no arguments for its usage.

## 1. Settle the character

- **With a reference:** watch it before building. Look for what moves, when, and in what order. If springy motion is the point, read `references/motion.md` and measure it.
- **If the reference is someone's character,** copy the technique and design an original one. Say so in one sentence.
- **Get the look from the user's words or reference.** Ask at most one question, and only if the character is wide open.

## 2. Make the art

Read `references/art.md` for prompts that worked and how to lay out the sheets.

1. Pick an image model and check the price: a connected image tool, or `/generate-image`'s `scripts/generate.py` (`--ref` passes the reference). Tell the user the total and wait for a yes before generating. Expect 3 images: the full character, a body sheet, a head sheet.
2. Generate the **full character** first. Look at it properly, because everything after copies it.
3. Generate the **part sheets** with the full character as the reference image.

With no image model, draw the parts in code as SVG or canvas paths. Tell the user it will look cleaner and stiffer.

## 3. Cut, sharpen, fit

```bash
python3 "$SKILL_DIR/scripts/cut_parts.py" base.png "body.png=hairBack,pack,torso/armL,jackL,jackR,armR" "head.png=face,faceShut,bangs/lockL,lockR"
python3 "$SKILL_DIR/scripts/upscale.py" p_*.png
```

Then write a short `build.py` for this character with `rigkit` (its docstring shows the order of calls). Rules that came from redoing this work:

- **One complete painting per layer.** Bend the painted piece to match the drawing with `fit`. Don't paste strips of the original over a painted fill: every join shows as a seam once the layer moves. If a small area must come from the original, such as a fine seam line, cut along existing ink lines.
- **Leave front hair out of every other part's visible area** (`exclude=` in `regions`). Otherwise hair gets stamped on the clothes and the fit bends wildly.
- **Pieces marked WEAK need `landmarks`:** 3 or more matching points, read off an enlarged picture with a grid.
- **Connected things get layered in the right order.** A clip that hangs from a belt loop needs the loop as its own piece in front of it, and both at nearly the same depth.
- **Fill what the camera will reveal:** neck up behind the face, inside back of a jacket, hair roots tucked under the bangs.
- **Keep the neck as its own straight piece** with vertical sides running up behind the face. Set `rigid` on it so the body lean can't slant it.

Look at `compare.png` (original beside rebuild) and `parts.png` at full size after every build.

## 4. Animate

Copy `assets/index.html` and `assets/rig.example.js` (as `rig.js`) next to `parts/`. Replace the boxes with what `export` printed, and the body points with this character's. `references/motion.md` explains every field and how to tune the feel.

For publishing, also set the real name in the `<title>` of `index.html` and update its description tag.

## 5. Check

```bash
python3 "$SKILL_DIR/scripts/film.py" site strip.jpg 1 2.3 5 8.1 12 13
python3 "$SKILL_DIR/scripts/film.py" site --check
```

Zoom into the front view, both side views and the close-up at 2x. The usual leftovers:

- hair tips or specks that look detached
- a soft dark fringe, or a raw edge with no ink line
- a shadow or outline of one part painted onto another
- irises peeking out under the lower lid
- the neck's top corner showing beside the jaw at full tilt
- a hard outline where the drawing had a faint seam

If the user wants a second opinion, give a fresh agent the page, the original drawing and this list, and ask for findings ranked by how visible they are. In this skill's first project that caught 12 real problems the maker had missed.

## 6. Hand over

Publish `index.html`, `rig.js` and `parts/` together as one artifact. In the reply: what it is, what to try (drag, tap, the depth slider), credits spent, and honest weak spots. Headless checks can't show real phone smoothness, so say so and ask the user to try it on their phone.

## Learning from feedback (follow `SKILL_DIR/../image-prefs/FEEDBACK.md`)

- **Before building:** run `python3 SKILL_DIR/../image-prefs/scripts/prefs.py show --skill layered-character-rig` and check each entry against this brief.
- **With the result:** add one line, `Applied: … · Skipped: … (why)`.
- **When the user reacts:** sort it into defect, intent, direction, taste or unclear, fix it first, then store it as narrowly as FEEDBACK.md says.
