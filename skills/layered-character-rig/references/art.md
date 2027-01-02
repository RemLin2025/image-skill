# Making the art

## Money first

Price each call before running it and add them up. In the first project, three 2K images on GPT Image cost about 1,200 ElevenLabs credits (347 for the character, 422 for each sheet). Sharpening with `upscale.py` is free, so never regenerate just because a sheet is blurry.

## Image 1: the full character

Ask for a transparent background, portrait 2:3, 2K. What makes a drawing easy to rig:

- standing upright, facing the viewer, cropped at mid-thigh, nothing touching the left, right or top edge
- arms hanging slightly away from the body, with a clear gap
- things that will swing: side locks, a thin stray hair, a cable, charm, scarf or lantern
- something behind the back (long hair, a backpack), which gives the orbit its depth

Prompt shape: use ("character art for a 2D cutout animation rig, so every part must be clearly readable"), then the character, then key details with colours, then style, then constraints ("one figure only, no text, no ground shadow, no glow, no scenery"). Describe line weight, shadow shape and palette in words. Don't use an artist's name.

## Images 2 and 3: the part sheets

Give the full character as the reference image. `cut_parts.py` needs a truly transparent background, so check that the file has one. Landscape 3:2, 2K, transparent. Ask for:

- "a Live2D-style separated parts sheet", with the exact number of pieces
- pieces listed row by row, left to right, each described by where it sits **in the picture** ("the arm on the image's left side")
- "exactly the same shape, angle, proportions, line work, folds and colours as the reference, all at one common scale, not rotated"
- "where a piece was hidden, paint in the missing area so each piece is complete on its own"
- "wide empty gaps so no piece touches another", no labels, numbers, arrows or shadows

**Body sheet:** back hair as one solid mass, anything worn on the back, body without arms, jacket or head, each arm with its hand, each jacket front without an arm, each hanging item.

**Head sheet** (drawn larger, so the close-up stays sharp): bald head with ears and open eyes; the *identical* head with eyes closed and a small smile; front hair as one cap; each long side lock; the stray hair.

Two heads are needed because blinking and smiling are made from the difference between them.

Use one sheet per body area if sharpness matters most. More than about 8 pieces per sheet makes each one small.

## What usually comes back wrong

| Problem | Fix |
|---|---|
| Jacket front has a spare sleeve attached | `trim` it with everything the drawing shows around it as `covers` |
| Back hair includes the stray hair or a crown that pokes out | `erase` the stray hair; squeeze the crown inward with `render(warp=...)` |
| Root of a side lock lands on the cheek | slide the root up under the bangs with `render(warp=...)` |
| Faint paper grain only on some layers | take every layer from the sheets, so all match |
| Body part has a stub of neck | erase above the collar, draw the collar edge with `stroke`, and use the separate neck |

## Warp example: tuck a hair root under the bangs

```python
def tuck(x, y):
    # 0 at the tip, 1 at the root
    t = np.clip((640 - y) / 290, 0, 1)
    t = t * t * (3 - 2 * t)
    # moves the root 72 px left and 60 px up
    return x + 72 * t, y + 60 * t
k.parts['lockL'] = k.render('lockL', 2, warp=tuck)
```
