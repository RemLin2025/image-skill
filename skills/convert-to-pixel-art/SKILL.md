---
name: convert-to-pixel-art
description: FREE image to pixel art converter with no AI image model. Turns a photo, drawing or logo into true pixel art (equal square pixels, limited colors) with presets for a faithful conversion, a black-outlined cutout, a die-cut sticker and a game sprite, can take its colors from a reference image or palette, and can copy another pixel art's line style (colored inner lines, rim lines, feature contours). Use when the user wants to pixelate an image, make pixel art, an 8-bit, 16-bit or retro version of a picture, a pixel sticker, or a sprite from a photo, or types /convert-to-pixel-art. Not for inventing new pixel art from a text description (that is /generate-free-pixel).
---

# convert-to-pixel-art

`scripts/pixel.py` does the conversion. Your job is the part a script can't do: ask for the right inputs, look at the cutout and the result, and fix what's wrong. `SKILL_DIR` is this folder.

## Setup (first run only)

```bash
python3 -m pip install pillow numpy scipy opencv-python-headless scikit-learn
python3 -m pip install "rembg[cpu]"   # only for cutouts; downloads about 350 MB of models on first use
```

## Presets

| Preset | Result | Default |
|---|---|---|
| `default` | Faithful: whole picture, original colors, no enhancement | 96px, 32 colors |
| `photo` | Original, pixelated: whole picture, each block averaged, no color limit (like most online pixelators). Keeps gradients, eye color and glows; looks more like a low-res photo than drawn pixel art | 128px, unlimited |
| `outline` | Subject cut out, 1px black outline, transparent background | 96px, 32 colors |
| `sticker` | `outline` plus a 2px white ring | 96px, 32 colors |
| `sprite` | `outline` on an exact square canvas, standing on the bottom edge | 64px, 16 colors |

`--size` is the longest side in art pixels, borders included.

## Workflow

1. **Ask once, in one message, only for what's missing.** Skip anything already said. If they say "just do it", use `default`. If they want it to look like the original, just pixelated, use `photo`.
   - Which preset?
   - Any reference image to take colors from?
   - What size? Offer a number or a preview of their own image at each size.
2. **Check the cutout first** (every preset except `default` and `photo`). Everything after it inherits its mistakes.
   ```bash
   python3 SKILL_DIR/scripts/pixel.py mask photo.jpg mask.png
   ```
   Look at `mask.png`. Follow the green line all the way round and compare it with the real edge. Check where two objects meet, and where subject and background have similar colors, because models lose pieces there. Crop and zoom in when unsure.
   Patch mistakes using the yellow source-pixel numbers, then look again. Both flags can repeat:
   - missing piece: `"--add=poly:128,98 150,83 182,67 182,90"` or `"--add=ellipse:cx,cy,rx,ry,degrees"`
   - leftover background: `--cut=…` with the same shapes
   - busy scene, wrong objects picked up: `--only=…` around the subject, drawn loosely

   Pass the same mask flags to every later command.
3. **Size preview**, if they haven't chosen a size. Send the sheet and let them pick.
   ```bash
   python3 SKILL_DIR/scripts/pixel.py sizes photo.jpg sizes.png --preset outline
   ```
4. **Convert.**
   ```bash
   python3 SKILL_DIR/scripts/pixel.py convert photo.jpg out.png --preset outline --size 96
   ```
   This writes `out.png` (enlarged by a whole number) and `out-WxH.png` (true size, for games and editors).
5. **Look at the result beside the original** and go through the checklist. Fix the worst problem and convert again, three rounds at most.
6. **Deliver both files** and say the size and color count. Mention anything still weak.

## Checklist

| Look for | Fix |
|---|---|
| Background color on the subject's edge | Recheck the mask there; `--cut` it |
| A curve that is round in the photo but flat or dented here | `--add` the missing piece to the mask |
| An important color gone (eyes, logo) | More `--colors`, or the `photo` preset |
| Noisy, speckled texture | Fewer `--colors` or a smaller `--size` |
| Eyes or other key detail unreadable | Bigger `--size` |
| Dull or too dark, and the user agrees | `--contrast`, `--saturation`, `--brightness` (-100 to 100). Leave at 0 otherwise: the default promise is faithful |

Before calling something leftover background, zoom into the photo. It may be a real highlight or reflection.

## Colors from a reference

`--palette ref.png` takes colors from any image: exact colors when it has 64 or fewer, otherwise 24 sampled ones. `--palette "0d2b45 544e68 d08159 ffecd6"` takes hex codes, such as a palette copied from Lospec. Outline black and sticker white are added on top.

For a set of sprites, convert the first one, then pass its true-size file as `--palette` for the rest so they all match.

What a reference can't give: this copies color only. It doesn't read a reference's pixel size, outline or shading, so look at the reference and set `--size`, `--colors` and `--preset` to match. How an artist draws (big eyes, chibi proportions) can't be copied by any setting. Say so instead of promising it.

## Match another pixel art's line style

When the user gives a pixel art and wants the result "in that style", color is only a small part of it. Measure it:

```
python3 scripts/pixel.py fingerprint REF.png ref.json          # also writes ref.png: its lines at full brightness
python3 scripts/pixel.py convert IN OUT.png --preset outline --like ref.json --feature "poly:x,y x,y ..." --feature "ellipse:..."
```

What `--like` copies (all from the reference, none of its colors):
- Line color follows the fill beside it: a darker, more saturated, slightly hue-shifted copy, never one black. The amount depends on how light the fill is.
- Inner lines between regions, not only the outside. Dark fills get a light rim line on the lit side instead, because a dark line cannot show on them.
- `--feature` shapes (sword, helmet, a hand) get their own contour so they read at small size. Name the 1-3 features that matter; coordinates come from `mask`.
- Lines are 1 px, with no 2x2 blocks and no L-corners.

After converting it prints a pass/fail table against the reference and writes `OUT-lines.png`. Look at the picture first: the table's tolerances are guesses, and a very dark subject (a night scene) fails "near-black" and "inner share" honestly, because its fills are already near black.

What this cannot copy: hand-drawn shapes, face and hair design, hand-placed highlights, and which edges the artist left out.

## Never resize the output

Resizing by anything but a whole number makes some pixels wider than others, and it stops being pixel art. For a bigger file use `--scale N`. Build comparison images from the true-size file with whole-number, nearest-neighbor scaling.

## Guardrails

Convert images the user supplies. Don't recreate copyrighted characters or someone else's artwork from a description.
