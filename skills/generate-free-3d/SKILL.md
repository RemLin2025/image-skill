---
name: generate-free-3d
description: FREE 3D image rendering with no AI image model. Builds a real three.js scene (PBR materials, studio image-based lighting, soft area-light shadows) and renders one photographic still to PNG in headless Chrome, then critiques and refines it. Use for 3D product shots, objects, isometric or low-poly scenes, 3D icons, and wallpapers or thumbnail backgrounds with depth, or when the user types /generate-free-3d. Costs nothing and runs locally. Not for flat graphic design or logos (/generate-free-image) or photoreal people, food or complex organic scenes (/generate-image, paid).
---

# generate-free-3d

Write a three.js scene and render one frame. `lib/studio.js` handles the parts that make it look real, so the scene file only has to describe objects, materials and composition:
- image-based lighting
- a long-lens camera
- 64-frame accumulation for soft shadows and clean edges
- Neutral/AgX tone mapping, a vignette and grain

## Setup (first run only)

```bash
python3 -m pip install playwright pillow numpy
python3 -m playwright install chromium
```

`SKILL_DIR` = this folder. The first render installs three.js into `~/.cache/claude-image-skills/generate-free-3d/` (needs Node/npm); this folder itself is never written to. Renders use the real GPU on a Mac. On a GPU-less Linux box they fall back to software WebGL2, which takes about 20 s per 1080² still.

## Workflow

1. **Brief.** Settle the hero object(s), the mood and the format. Load preferences (see **Learning from feedback**).
   - Decide whether code geometry can make a convincing silhouette.
   - Turned, extruded and boxy objects work well: cups, bottles, cans, boxes, plinths, simple tech, abstract forms.
   - People, animals, food close-ups, plants and fabric don't. Say so and suggest /generate-image.
2. **Plan the shot.**
   - The light: key-light direction and softness.
   - The lens: 70–100 mm for products, 35–50 mm for scenes.
   - The angle: 15–30° above the subject for products.
   - The backdrop colour.
   - Materials with real-world values.
   - One focal object filling 60–75% of the frame height.
3. **Write the scene** as a standalone HTML file. Start from `examples/coffee-cup.html`. Render it:
   ```bash
   python3 SKILL_DIR/scripts/render.py scene.html out.png --size 1080x1080 --scale 1
   ```
   Use `--scale 2` for the final render (2× pixels). The script prints any page errors; fix them first.
4. **Proof and critique.**
   ```bash
   python3 SKILL_DIR/scripts/proof.py out.png -o proof.png
   ```
   Look at the PNG and the stats (a warning for flat or clipped images), then check it against the **Critique checklist**.
5. **Refine** for 2–3 passes. Change one class of thing per pass: **lighting → materials → camera/composition → post**. Stop when the checklist passes.
6. **Deliver** the final PNG with a one-line summary and the `Applied / Skipped` line. Share the scene code only if asked.

## Learning from feedback (follow `SKILL_DIR/../image-prefs/FEEDBACK.md`)

- **Before building:**
  - Write a one-line brief and save it as `<name>.brief.md`.
  - Run `python3 SKILL_DIR/../image-prefs/scripts/prefs.py show --skill generate-free-3d`.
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

## Scene skeleton

```html
<!doctype html><html><head><meta charset="utf-8">
<style>html,body{margin:0;overflow:hidden;background:#000}</style>
<script type="importmap">{"imports":{"three":"/node_modules/three/build/three.module.js","three/addons/":"/node_modules/three/examples/jsm/"}}</script>
</head><body><script type="module">
import { THREE, createStudio, lensCamera, frame, keyLight, shadowCatcher, contactShadow,
         gradientBackdrop, noiseTexture, random, renderStill } from '/lib/studio.js';
const { renderer, scene } = createStudio({ toneMapping: 'neutral', exposure: 1.0, environmentIntensity: 0.9 });
scene.background = gradientBackdrop('#efe7dc', '#cfc3b3');
// ... build meshes (castShadow/receiveShadow = true), add to a Group `hero` ...
shadowCatcher(scene, { opacity: 0.4 });
contactShadow(scene, { radius: 1.1, opacity: 0.5 });
keyLight(scene, { azimuth: -50, elevation: 48, intensity: 2.6, size: 1.6, target: [0, 0.4, 0] });
const cam = lensCamera(85);
frame(cam, hero, { azimuth: -18, elevation: 24, fill: 0.7 });
await renderStill(renderer, scene, cam, { frames: 64 });   // sets window.RENDER_DONE
</script></body></html>
```

**`studio.js` API**
- `createStudio({toneMapping:'neutral'|'agx'|'aces', exposure, environmentIntensity, background})` → `{renderer, scene}`, with the RoomEnvironment IBL already applied.
- `lensCamera(focalMM)`: a camera with a real focal length.
- `frame(cam, object, {azimuth, elevation, fill, lookOffsetY})`: aims and distances the camera automatically.
- `keyLight(scene, {azimuth, elevation, intensity, color, size, target, shadowSpan})`: `size` is the softbox radius. Bigger means softer shadows.
- `shadowCatcher(scene, {y, opacity})`: an invisible floor that only shows shadows, so the object sits on a seamless backdrop.
- `contactShadow(scene, {radius, x, z, opacity, scaleZ})`: a dark, tight occlusion blob where the object touches the ground.
- `gradientBackdrop(inner, outer, center)`: a seamless radial backdrop texture.
- `noiseTexture({repeat})`: a tileable noise map for `roughnessMap` / `bumpMap`.
- `random()`: seeded. Never use `Math.random()`, so re-renders match.
- `renderStill(renderer, scene, cam, {frames, vignette, grain})`: accumulates the frames, tone-maps and signals done. You can add lights or a few `Lightformer`-style emissive planes yourself.

## Rules that make it look real (three.js docs and forum, Khronos, pmndrs; see the research report)

**Light**
- IBL is always on, because reflections are what make materials read.
- One shadow-casting key light from the side and above (azimuth 30–60°, elevation 35–60°) gives shape. A light from the camera's direction flattens everything.
- Soft products: softbox `size` 1–2. Hard sunlight: `size` 0.1–0.3 with `toneMapping:'agx'`.
- A rim or back light (a second `DirectionalLight`, no shadow, behind the subject) separates a dark subject from a dark backdrop.

**Tone and colour**
- `neutral` for products and true brand colours. `agx` for filmic and moody.
- Tune `exposure` between 0.8 and 1.4 after looking at the render.
- Never pick colours that are pure #ffffff or #000000. White ceramic is around `#f2efe9`.

**Materials (MeshPhysicalMaterial with real values)**
- Glazed ceramic: `roughness 0.3, clearcoat 1, clearcoatRoughness 0.05`.
- Plastic: `roughness 0.4–0.6`.
- Brushed metal: `metalness 1, roughness 0.3–0.45`.
- Glass: `transmission 1, thickness 0.3–1, roughness 0.02–0.1, ior 1.5`.
- Fabric: `sheen 1, sheenRoughness 0.5`.
- Add `roughnessMap: noiseTexture()` on large surfaces. Perfectly uniform roughness is the "CG plastic" tell.
- **Flat dark liquids or dark gloss facing up**: set `envMapIntensity` to 0.1–0.2, or they mirror the bright studio ceiling and turn grey. Learned the hard way.

**Geometry**
- No perfectly sharp edges. Use `LatheGeometry` profiles with rounded lips (100+ segments), `RoundedBoxGeometry` (radius 2–5% of the object's size, from `three/addons/geometries/RoundedBoxGeometry.js`) and `TubeGeometry` for handles. Bevels catch highlights.
- Model the real details that sell scale: a foot ring, a rim, a saucer well, a seam, a label inset.

**Camera and composition**
- Use a long lens for products. Wide lenses distort them.
- The subject fills 60–75% of the frame height.
- Give the subject breathing room, and put it slightly off-center when the format is wide.
- The backdrop should be seamless with a gentle falloff, and its colour should be chosen to complement the subject, not a default grey.

**Post**
- Keep `renderStill`'s defaults: vignette 0.18 and grain 0.018. Don't add bloom unless something actually glows.

**Assets**
- If the silhouette needs more than about 3 primitives, lathes or extrusions, consider a CC0 glTF from Poly Haven or the Khronos glTF sample assets, loaded with `GLTFLoader` from `three/addons/loaders/GLTFLoader.js`. Download it into `~/.cache/claude-image-skills/generate-free-3d/.work/` and reference it as `/.work/model.glb`.
- Tell the user where the asset came from.

## Critique checklist (yes/no, looking at the render)

1. Do glossy surfaces show reflections and highlights, and does the shape read?
2. Is the contact shadow dark and tight where the object meets the ground, with a soft penumbra further out? Does anything look like it's floating?
3. Do edges and rims catch highlights? Is the silhouette clean, with no jaggies, shadow acne or light leaks?
4. Do materials read correctly: ceramic vs plastic vs metal, roughness variation, liquids not grey?
5. Is the exposure right? Is anything clipped white or crushed to black (see the proof stats)? Are colours faithful?
6. Does the composition work: long lens, subject at 60–75% of the frame, nothing cut off unintentionally, clean backdrop?
7. Would this pass as a studio product photo or a deliberate stylized 3D render, rather than "default three.js"?

Stop after 3 passes. Deliver the best result and say what still falls short.

## Gotchas

- Page errors print after the render. A timeout means the scene threw before `renderStill` ran.
- `/lib/...` loads from `SKILL_DIR`; `/node_modules/...` and `/.work/...` load from `~/.cache/claude-image-skills/generate-free-3d/`.
- Keep shadow-casting lights to 1–2. Each one is re-rendered for every frame.
- Use `frames: 16` while iterating and 64 for the final render.

## Guardrails

Don't make real brands' logos or trademarks on products, copyrighted characters, or replicas of real people.
