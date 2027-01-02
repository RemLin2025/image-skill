# Motion

## Why it feels alive

Measured frame by frame from a reference reel. Each move runs in this order:

1. **Hold.** Almost still for a second or more, only breathing.
2. **Wind-up.** The head dips the wrong way, about 12% of the move, for a fifth of a second. A blink starts here.
3. **Snap.** The head swings about 11 degrees, most of it in 0.3 seconds.
4. **Overshoot.** About 19% too far, then it settles.
5. **Follow-through.** Side hair swings on for a second or so after the head stops. The chest shifts the other way at the same time as the head.

The fifth does most of the work: every part is late by a different amount. Smooth sine-wave drifting alone looks dead, however many parts move.

## Springs

`springs` in `rig.js` holds `[speed, damping]` for each group.

- **Speed** (rad/s): higher reacts faster. One swing takes about 6.3 / speed seconds.
- **Damping:** how quickly it stops. 1 has no overshoot, 0.5 overshoots about 16%, 0.1 keeps ringing.

| Group | Value | Source |
|---|---|---|
| head | 5.1, 0.53 | fitted to the reel (0.47), then damped a little because idle motion adds to it |
| lock (side hair) | 7.1, 0.12 | fitted |
| ahoge (stray hair) | 10.6, 0.2 | fitted |
| bangs, back, ant, cable, arm, bob, tip | see the example | set by eye |

Too bouncy: raise damping first. Too sluggish: raise speed. Too strong overall: lower the tilt values in `poses`.

## Fields in rig.js

Every number is a pixel position in the full drawing. The engine's own constants expect a character about 2048 px tall, so scale the drawing to that first.

- `poses`: `[second, head tilt in radians]`. Put moves where the camera faces the front, with at least 1.2 s between them. Alternate sides.
- `camera`: `yaw` in radians (0 is the front, stay within 1.3) and `zoom` (0 to 1) as `[second, value]` pairs. Start and end on the same value so the loop joins.
- `acting`: during the close-up, `window` fades the scripted face in, `gaze` moves the eyes up to 10 px, `smile` closes the eyes and swaps the mouth.
- `lids`: copy the line that `face()` prints. Without an eye split, use `lids:[]` and leave out the eye parts.
- `parts`, one line each. `z` is the depth: about -190 for back hair, 0 for the body, 155 for the bangs.

| Flag | Effect |
|---|---|
| `head:1` | tilts with the head |
| `breathe:1` / `chest:1` | rises with breath / widens slightly |
| `arm:[x,y]` | hangs from that shoulder point |
| `swing:[x,y]` | swings from that point (cable, charm, lantern) |
| `hang:[x,y,length,sway]` | bends from a root; negative length grows upward |
| `lag:['lock',0.5]` | how far it trails its spring; `whip` adds extra lag at the tip |
| `hem:[y,length]` | the lower edge flutters below that height |
| `ant:[y,length]` | whips above that height |
| `rigid:y` | moves as one stiff piece (the neck) |
| `bend:[x,half width]` | shares one curve; give every face part the same values |
| `eye`, `gaze`, `lids`, `smile` | used by the pieces from `face()` |

Eyes: when she blinks, the open eye squashes down to the lower lid line, then swaps to the closed drawing. Don't cross-fade the two, because see-through lids look like a ghost.

## Measuring a reference video

1. Open the video in a browser where you can run JavaScript, and paste in `scripts/reel_probe.js`. Use a page that plays normally for the user. If a site refuses a download, don't work around it.
2. Check the real frame rate. Most reels are 30 per second, so sampling at 60 only gives duplicates.
3. `probe.grab(start, end)` on one front-facing stretch, `probe.show` to find points, `probe.track` to follow them. Good points are corners with contrast: top of the head, hair tips, chin, shirt print, sleeve hem, a charm. Flat areas and thin lines get lost.
4. Save the result as `track.json` and run `fit_spring.py` around a single move. It prints values ready for `springs`.
5. Afterwards, track your own page the same way and compare wind-up, peak and settle.

Separate camera movement from character movement first: points on the chest and the floor tell you what the camera is doing.
