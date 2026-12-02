# Replace defaults with decisions to kill AI-look

**Bottom line:** the coffee-shop logo looked generic mostly because the skill let defaults make the decisions: no concept, no named palette, no chosen typeface, no grid, and no step where the agent looked at the render and criticized it. Pillow was a smaller cause. The fix has the same shape for all three approaches. First, write a short brief that fills every "default slot": the concept, a palette of 4–6 named colors, 1–2 named fonts, the grid and margins, and a single focal point. Second, render in a medium that can carry those decisions: HTML/CSS or SVG in headless Chromium for 2D; Three.js with image-based lighting, AgX or Neutral tone mapping and physical materials for 3D; and, for AI models, a current model picked for the job, replacing the 2024-era flux-1-schnell. Third, run a capped render → look → critique → fix loop against a written checklist and a list of banned defaults. Research on loops of this kind shows large gains over one-shot generation, with diminishing returns after about 3 rounds. The upgrades worth the most, in order: a concept step and a ban list in SKILL.md; HTML/SVG + Playwright in place of Pillow; Recraft V4.1 Vector for logos and GPT Image 2.6 / Nano Banana 2.1 for raster work; and a critique loop that includes a 32 px thumbnail test.

> **How to read this report:** a claim followed by a link is sourced. Text marked **[Inference]** is synthesis, practitioner heuristics or training-data recall that no fetched source confirmed. Treat inferred numbers as starting values to tune, not facts.

## The coffee logo failed on concept before it failed on pixels

The design literature is blunt about why a cup built from ellipses looks like clip art. David Airey's *Logo Design Love* lists the elements of an iconic mark: **keep it simple, make it relevant without literally showing the product, avoid trends, work in black and white first, make it work at about 1 inch, and focus on one distinguishing feature**. BMW's logo isn't a car and Hawaiian Airlines' isn't a plane. Distinctive marks "are almost always simple enough that they can be easily described" ([Logo Design Love ch. 3](https://ptgmedia.pearsoncmg.com/images/9780321660763/samplechapter/LogoDesignLove_c3.pdf)). Chermayeff & Geismar & Haviv add that a mark needs **one unusual "hook" in a simple form**, and that marks which depend on shading and fine detail break across media ([Salon](https://salon.com/2011/09/23/chermayeff_geismar_imprint)). A literal cup fails three ways at once: it shows the product, it has no hook, and it disappears at favicon size.

Practitioner "AI slop" catalogs describe the same root cause in different words. The test pixelslop applies to every element is **"did a person choose this, or did a default get applied?"** It scores 22 tells by severity, among them gradient text, glow-on-dark, cyan-on-dark, glassmorphism, everything centered and uniform spacing. Its thresholds run from 0–1 CLEAN to 7+ TERMINAL ([pixelslop catalog](https://cdn.jsdelivr.net/npm/pixelslop@0.3.8/dist/skill/resources/ai-slop-patterns.md)). impeccable names the "AI palette": cyan on dark, purple→blue gradients, neon, glowing dark mode. It also names the overused fonts: Inter, Roboto, Arial, Open Sans and system defaults ([impeccable](https://www.mintlify.com/pbakaus/impeccable/concepts/anti-patterns)). Anthropic's own frontend-design skill bans more: **cream background + terracotta accent, near-black + one acid accent, tinted near-blacks like #0B0B0B used as fake black, and decorative gradient washes**. It also requires a written design plan that is checked for generic defaults *before* any code is written ([frontend-design SKILL.md](https://raw.githubusercontent.com/anthropics/skills/main/skills/frontend-design/SKILL.md)). Anthropic's canvas-design skill writes the philosophy first, asks for precise geometry, a limited palette and a "subtle conceptual reference", and makes the final pass refine existing elements rather than add new ones ([canvas-design SKILL.md](https://raw.githubusercontent.com/anthropics/skills/main/skills/canvas-design/SKILL.md)).

**[Inference]** Static-graphics tells to ban in the skill (these catalogs mostly target web UI, so this adaptation is ours):
- a literal pictogram of the subject
- objects built from stacked primitives with no construction logic
- a default font at default tracking
- a thin border frame around a centered composition
- beige or cream chosen by default
- drop shadows or glows used for "depth"
- sparkles
- more than one focal idea
- straight quotes or "--" in quote cards
- detail that vanishes at 32 px

Concepts for the coffee shop that pass the describability test:
- a bean whose crease forms a "C"
- steam that draws the initial
- a cup counter set inside an "o"

## Code-drawn 2D: Chromium-rendered HTML/SVG beats Pillow on every axis that matters

Pillow's own docs call ImageDraw **"simple 2D graphics"** and point to aggdraw for anything more advanced. Drawing replaces pixel values, alpha has no effect in RGB mode, and OpenType features (kerning control, ligatures, stylistic sets) **require libraqm** ([Pillow ImageDraw docs](https://pillow.readthedocs.io/en/stable/reference/ImageDraw.html)). The docs cover antialiasing only for text, so **[Inference]** expect jagged shape edges unless you supersample. Benchmarks point the same way. In VGBench, GPT-4 understood raw SVG at ~55%, against ~81% for TikZ and ~84.5% for Graphviz, and the authors blame SVG's low-level primitives ([VGBench](https://arxiv.org/html/2407.10972v2)). In SVGenius (22 models), **every model degrades as SVG complexity rises**, and reasoning helps more than scale ([SVGenius](https://arxiv.org/abs/2506.03139v1)). Agents that draw by writing programs handle structure and precise constraints well but are "limited in perceptual richness", and the result depends on the drawing interface ([AgentDrawBench, arXiv 2610.19025](https://arxiv.org/abs/2610.19025)). No study compares Pillow, SVG and HTML head-to-head for design quality.

| Job | Use | Why |
|---|---|---|
| Posters, quote cards, social/OG images | HTML/CSS → Playwright Chromium screenshot | Real typography: kerning on, variable fonts, `font-feature-settings`, `text-wrap: balance`, OKLCH gradients, blend modes, SVG filter grain **[Inference: CSS feature list from training knowledge]** |
| Logos/marks | Hand-written SVG (few paths, `<mask>`/`<clipPath>` for negative space), rendered in the same Chromium page or with resvg | Exact geometry. Keep it simple, because SVG quality falls with complexity ([SVGenius](https://arxiv.org/abs/2506.03139v1)) |
| Grain, compositing, export | Pillow/numpy as a post-process only | Its drawing primitives are the weak link ([Pillow docs](https://pillow.readthedocs.io/en/stable/reference/ImageDraw.html)) |

Playwright gotchas from a production OG-image pipeline ([dev.to](https://dev.to/morinaga/what-i-learned-generating-og-images-for-articles-with-playwright-and-zero-api-cost-31o4)):
- **Wait for `document.fonts.ready`.** Capturing at DOM-ready can render the fallback font.
- **Set the viewport to the exact output size and pass an explicit `clip`.** This avoids a 1 px edge artifact.
- **Bundle font files locally** rather than loading them from a CDN.
- **Reuse one browser.** Expect about 2 s per image and about 500 ms to start the browser.

resvg supports only the static subset of SVG and has about 1,600 regression tests ([resvg](https://github.com/linebender/resvg)). Our sources conflict on whether it renders text, so convert text to paths or use Chromium.

**[Inference]**
- Render at `device_scale_factor=2–3`.
- If the skill must stay on Pillow:
  - draw at 4× and downsample with LANCZOS
  - install libraqm
  - composite RGBA layers with `alpha_composite`

### Typography and color rules you can encode as numbers

Sourced rules from Butterick ([Practical Typography](https://practicaltypography.com/summary-of-key-rules.html)):
- **Line spacing 120–145%.**
- **Line length 45–90 characters.**
- **5–12% extra tracking on caps, none on lowercase.**
- Kerning always on.
- Avoid system fonts and "most free fonts".
- Center text sparingly.
- Use curly quotes and real dashes.

frontend-design adds ([SKILL.md](https://raw.githubusercontent.com/anthropics/skills/main/skills/frontend-design/SKILL.md)):
- one or two families, "clearly distinct" if two
- a deliberate type scale
- **a 4–6 color named palette**

For color, OKLCH keeps perceived lightness stable across hues, which HSL does not. Black text works on any background with L ≥ ~87% ([Evil Martians](https://evilmartians.com/chronicles/oklch-in-css-why-quit-rgb-hsl)). Put darker shades of the background's own hue on colored backgrounds, never gray text ([impeccable](https://www.mintlify.com/pbakaus/impeccable/concepts/anti-patterns)). The sources disagree on neutrals: impeccable says to tint neutrals, while Anthropic bans tinted near-blacks. The reconciled rule is to use true black or a clearly colored dark, and to avoid the #0a0a0a–#111 band.

**[Inference]** Starting values:
- Type and layout:
  - modular scale 1.333 or 1.5
  - poster headline at 6–12% of canvas width
  - quote lines of 35–60 characters
  - −1 to −3% tracking on large display type
  - margins ≥ 6–8% of the short side
  - hang the opening quote mark into the margin
- Color:
  - one hue family taken from the subject (roasted coffee → deep brown-red, not beige)
  - at most one accent
  - verify contrast numerically (WCAG 4.5:1, or 3:1 for large text) before rendering
- Grain:
  - σ ≈ 2–4% of range, blended at 3–8% opacity
  - never on small text

These numbers are common practice; none was sourced.

## Three.js: Chromium WebGL2 plus image-based lighting turns clay into product shots

**Verified in this workspace (coordinator test):**
- Headless Google Chrome, launched via Playwright with `--use-angle=swiftshader --enable-unsafe-swiftshader`, reported **WebGL 2.0 (ANGLE over Mesa llvmpipe), MAX_SAMPLES 8 and EXT_color_buffer_float**.
- It rendered a current **three.js r187** scene with RoomEnvironment PMREM, AgX tone mapping, MeshPhysicalMaterial and VSM soft shadows to PNG in **about 4 seconds**.

That settles the backend question for raster stills here. headless-gl is the bottleneck to drop: it targets **WebGL 1.0.3**, offers WebGL2 only behind an experimental flag, has a short extension list, and cannot load image elements ([headless-gl README](https://github.com/stackgl/headless-gl)). Since Chrome 139–141, WebGL **no longer falls back to SwiftShader automatically**, so `--enable-unsafe-swiftshader` is mandatory ([blink-dev](https://groups.google.com/a/chromium.org/g/Blink-dev/c/yhFguWS_3pM)). Microlink measured `--use-angle=gl` (llvmpipe under Xvfb with `LIBGL_ALWAYS_SOFTWARE=1`) at about 6 s against about 24 s for SwiftShader on a 3D chart. Without a display, WebGL can **silently fall back to flat 2D**, and heavy shader pages can render a black first frame ([Microlink](https://microlink.io/blog/webgl-without-a-gpu)). Avoid WebGPU in a GPU-less container for now. Headless capture of a WebGPU canvas is unsupported upstream on Linux, `drawImage` can read back transparent black, and three's WebGPURenderer silently falls back to WebGL2 when no adapter is found ([agent-browser](https://agent-browser.dev/webgpu)). That rules out the new WebGPU-only path tracer as well. three-gpu-pathtracer v0.0.25 deprecated `WebGLPathTracer` in favor of a WebGPU version, and the README now says the project "requires WebGPU" ([releases](https://www.github.com/gkjohnson/three-gpu-pathtracer/releases)). The WebGL tracer still ships, but nobody has measured its time to converge on software GL.

The biggest single quality lever is **`scene.environment` from `PMREMGenerator.fromScene(new RoomEnvironment())`**. Without it, glossy and metal surfaces have nothing to reflect ([three.js docs](https://threejs.org/docs/pages/RoomEnvironment.html)). For custom studio "lightformers", render emissive planes with a CubeCamera into a HalfFloat cube target ([three.js forum](https://discourse.threejs.org/t/r3f-lightformers-in-vanilla-three-js/48495)).

Color management is on by default. Annotate color maps `SRGBColorSpace` and data maps `NoColorSpace`, and put **`OutputPass` last** when postprocessing. A scene that comes out too dark or too light usually means a missing or doubled sRGB conversion ([color management manual](https://threejs.org/manual/en/color-management.html)). Pick the tone mapper deliberately:
- **NeutralToneMapping** (Khronos PBR Neutral) reproduces base colors faithfully and is built for product and e-commerce shots ([GameDev.net](https://gamedev.net/news/khronos-pbr-neutral-tone-mapper-released-for-true-to-life-color-rendering-of-3d-objects-r2733)).
- **AgX** deliberately looks low-contrast, so grade it afterwards.
- **ACES** shifts hues.

Switching mappers changes how the scene responds to light intensity, so retune your lights afterwards ([forum overview](https://discourse.threejs.org/t/tone-mapping-overview/75204)).

For ambient occlusion, **N8AO** needs WebGL2. `aoRadius` should be "one or two magnitudes below scene scale", with intensity ~2 for soft and ~5 for strong. **Hardware MSAA doesn't work with AO**, so add SMAA ([N8AO](https://github.com/N8python/n8ao)). Soft grounded shadows come from accumulating frames with jittered lights, which is what drei's AccumulativeShadows does with a default of 40 frames ([drei](https://drei.docs.pmnd.rs/staging/accumulative-shadows)).

**[Inference]** Starting recipe (recalled API values, so tune them by looking at the PNG):
- **Lighting:**
  - key DirectionalLight at about 45° azimuth and 35–50° elevation
  - shadow map 2048–4096
  - `normalBias` ≈ 0.02
  - `environmentIntensity` 0.6–1.0
  - a seamless cyclorama or gradient backdrop
- **Materials:** MeshPhysicalMaterial everywhere.
  - Ceramic: `roughness 0.35, clearcoat 1, clearcoatRoughness 0.05`.
  - Coffee: color `#2a1508`, roughness 0.05.
  - Add a procedural value-noise `DataTexture` as the roughness map (10–20% variation) and as the bump map (`bumpScale` ≈ 0.002).
  - Bevel every edge, using LatheGeometry with rounded lips or RoundedBoxGeometry.
- **Camera:**
  - `setFocalLength(85)`
  - camera 15–30° above the subject
  - subject filling 60–70% of the frame
  - subtle BokehPass
- **Anti-aliasing and noise:**
  - render at 2× and downsample with Lanczos
  - or average 32–64 jittered frames for AA plus soft shadows
- **Finish:**
  - vignette 0.3–0.5
  - grain 0.02–0.04 after tone mapping
  - bloom only on emissives
- **Capture:**
  - set `window.__done = true` after the final render
  - read the canvas with `toDataURL` in the same task, or set `preserveDrawingBuffer: true`
  - assert `capabilities.isWebGL2` and log the renderer string

## Paid models: GPT Image 2.6 tops the arena, Recraft owns vector logos

flux-1-schnell is a 2024 distilled model and appears nowhere near current top lists. The Artificial Analysis text-to-image arena (fetched Dec 2026) ranks the following ([AA leaderboard](https://artificialanalysis.ai/text-to-image/arena/leaderboard-text)):

| Rank | Model | Elo | $/1k images |
|---|---|---|---|
| 1 | GPT Image 2.6 Sunburst (max) | **1266** | $210.72 |
| 4 | MAI-Image-2.7 | 1215 | $34.82 |
| 8 | Nano Banana 2.1 | 1172 | **$33.60** |
| 11 | MAI-Image-2.7-Flash | 1161 | **$10.24** |
| 14 | Seedream 5.5 | 1133 | $20 |

Ideogram and Recraft are not in the top 20. They are specialists, not arena favorites. On text rendering, the most recent board found is from **April 2026**. It ranks Google #1, #2 and #4, OpenAI #3 and Reve #5 ([arena.ai](https://arena.ai/leaderboard/text-to-image/text-rendering)). Treat that ranking as stale. **Midjourney (V8.2) still has no official API**, and third-party wrappers violate its ToS ([Unifically](https://unifically.com/blogs/midjourney-api)).

| Job | Default | Premium | Key prices |
|---|---|---|---|
| Logo / brand mark | **Recraft V4.1 Vector (native SVG)** | V4.1 Pro Vector | $0.088 / $0.33 direct ([Recraft](https://www.recraft.ai/pricing?tab=api)); $0.30 on Cloudflare ([CF](https://developers.cloudflare.com/ai/models/recraft/recraftv4-1-pro-vector/)) |
| Raster poster / wordmark | Ideogram 4.6 Medium | GPT Image 2.6 high/max | Ideogram 4.6: $0.03 / $0.06 / $0.10 at Low / Med / High ([Ideogram](https://ideogram.ai/api-pricing/)) |
| Accurate text, photoreal | Nano Banana 2.1 | GPT Image 2.6 max, Nano Banana Pro | NB 2.1: $0.0336 at 1K, half that in batch; Pro: $0.134 ([Google](https://aistudio.google.com/docs/pricing)) |
| Cheap drafts | FLUX 3 Klein, gpt-image-2.5 low | n/a | Klein $0.009 at 1K ([BFL](https://bfl.ai/pricing)); gpt-image-2.5 1024²: low $0.0059, **high $0.0527**, max $0.2107 ([Apidog](https://apidog.com/blog/gpt-image-2-5-flare-vs-sunburst-vs-gpt-image-2/)) |

Price caveats:
- **OpenAI prices conflict between sources.** The pricing page lists 2.6 at $30/M output tokens and 2.5 at $15/M ([OpenAI](https://developers.openai.com/api/docs/pricing)). Check the live calculator before hard-coding.
- **Google lists no free tier for any image model.**
- **Cloudflare's 10k free neurons/day apply only to its own models**: flux-2-dev, flux-2-klein and leonardo/lucid-origin, all newer than schnell ([CF pricing](https://developers.cloudflare.com/workers-ai/platform/pricing/)).

On access: one `OPENROUTER_API_KEY` reaches GPT Image, Gemini, FLUX.2, Recraft SVG, Seedream and MAI via `POST /api/v1/images`, and returns `usage.cost` per call. The cost spread across models was about 22× ([OpenRouter](https://openrouter.ai/blog/insights/image-generation-models-compared/)). fal marks some models up, for example Nano Banana 2 at $0.08 vs $0.067 direct ([fal](https://fal.ai/pricing)).

**[Inference]** Routing:
- OpenRouter as the single key.
- Recraft directly for volume logo work.
- Ideogram is not confirmed on OpenRouter.

### Prompting rules every current vendor agrees on

- **Write prose, not tag lists.** Google: "A simple list of keywords won't cut it" ([Nano Banana guide](https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-nano-banana)).
- **Put the subject first.** FLUX.2 "pays more attention to what comes first", and 30–80 words is "usually ideal" ([BFL](https://docs.bfl.ai/guides/prompting_guide_flux2)).
- **Use concrete physical description and drop hype adjectives.** Recraft: "avoid stacking dramatic or evaluative adjectives" ([Recraft V4](https://www.recraft.ai/docs/prompt-engineering-guide/prompting-with-recraft-v4.md)). No vendor guide recommends "4k/masterpiece" tokens. Calling them harmful is **[Inference]**.
- **FLUX.2 and FLUX 3 have no negative prompts.** Phrase constraints positively, e.g. "solid flat fills only" ([BFL](https://docs.bfl.ai/guides/prompting_unified_reference.md)).
- **Tie each hex color to an object** ([BFL](https://docs.bfl.ai/guides/prompting_guide_flux2)). Recraft also accepts `controls.colors` ([CF Recraft](https://developers.cloudflare.com/ai/models/recraft/recraftv4-1-pro-vector/)).
- **Text:**
  - quote the exact words
  - keep them short and front-loaded
  - spell unusual names letter by letter
  - state how many times the text appears
  - ask for no extra text
  - **check the spelling in the output** ([OpenAI guide](https://developers.openai.com/api/docs/guides/image-prompting))
- **Logos:**
  - strong silhouette and flat shapes
  - "strict two-tone palette"
  - no gradients, shadows or outlines
  - avoid texture language
  - real transparency (check the alpha channel, since a drawn checkerboard isn't transparency) or SVG output ([OpenAI](https://developers.openai.com/api/docs/guides/image-prompting); [Recraft V4](https://www.recraft.ai/docs/prompt-engineering-guide/prompting-with-recraft-v4.md))
- **Photoreal: fill the slots models would otherwise default.** Golden-hour glow, dead-center framing, unmotivated bokeh, poreless skin and over-detail with no focal point are what models produce when the prompt leaves those slots open ([OpenArt](https://openart.ai/blog/visual-cliches-that-scream-made-by-ai/)). Name the light source and direction, the framing, the aperture and the materials. Real camera, lens and film-stock names work as appearance cues ([BFL](https://docs.bfl.ai/guides/prompting_guide_flux2)). Keep "octane render"/"unreal engine" out, because they push a CG look ([BFL](https://docs.bfl.ai/guides/prompting_unified_reference.md)).
- **Raster logos without a vector model:** trace them to SVG with `vtracer` (spline mode, speckle filter) ([VTracer](https://github.com/visioncortex/vtracer)). Run `--help` first, because flags changed in 1.0.

**[Inference]** Example rewrite: *Flat vector logo mark for "Ember & Oak", a neighborhood coffee roaster. A single geometric coffee bean whose center split forms a flame through negative space. Strict two-color palette: espresso brown #3B2418 on flat cream #F4EBDD. Bold geometric sans wordmark "EMBER & OAK" below, generous letter spacing. Clean edges, uniform line weight, solid flat fills, readable at favicon size.* The agent should invent and show the name, concept, palette and type class, never pass "minimalist logo" through as-is. Watch the beige: cream + brown is close to a banned default, so justify it or pick something else.

## A critique loop with hard gates, capped at three rounds

Evidence that the loop pays:
- **Idea2Img** (generate N prompts → drafts → VLM picks the best → VLM writes the main discrepancy → revise, max 3 rounds): user preference went from **13.5% (manual prompt) to 56.7% (iterative)** ([Idea2Img](https://ar5iv.labs.arxiv.org/html/2310.08541)).
- **Iterative edit-refinement beats parallel best-of-N at equal budget**: 69.6% vs 52.1% on ConceptMix ([arXiv 2601.15286](https://arxiv.org/html/2601.15286v1)). The same paper found gains on color and texture were small, repeated edits over-stylize, and a weaker critic lowers the gains.
- For layout, **VFLM** found that seeing the render and revising "consistently outperforms" code-only baselines ([arXiv 2603.22187](https://arxiv.org/abs/2603.22187)).

Implication: the loop fixes composition, text and missing elements. Most of the "AI sheen" has to be prevented up front by the brief and the ban list.

Automated pre-checks, before the model looks (**[Inference]**):
- the PNG is not blank, black or flat (luminance std dev above a threshold)
- mean luminance 0.25–0.7
- under 1% of pixels clipped
- text-contrast ratio computed
- for 3D: WebGL2 confirmed

**[Inference]** Critique rubric. The model answers yes/no while viewing the full-size PNG, a **32 px thumbnail** and a **black-and-white** version:
1. One idea, describable in one sentence?
2. Still reads at 32 px and in pure black and white (logos)?
3. Any literal clip-art element?
4. Type deliberate: kerning on, caps tracked, display tightened, curly quotes, quoted text spelled exactly and shown exactly N times?
5. One dominant element, at least 2:1 over the next?
6. Nothing touching or crossing the margins, no accidental tangents?
7. At most 6 colors, contrast checked?
8. Slop-list score ≤ 1?
9. Edges crisp, no aliasing?
10. 3D only: environment reflections, a tight contact shadow, AO in creases, beveled highlights, roughness variation, no clipping?
11. Would a designer believe a person chose each element?

Loop mechanics:
- Generate **3–4 concept-distinct options**, not reworded duplicates, on one contact sheet.
- Pick one.
- Fix the 1–3 worst failures per pass, preferring subtraction (canvas-design's "refine, don't add").
- Choose the next action (from [arXiv 2601.15286](https://arxiv.org/html/2601.15286v1)):
  - edit if the base is good
  - restart if the concept is wrong
  - backtrack if an edit made things worse
- For 3D, change one variable class per round: lighting, then materials, then post.
- **Stop at all-pass or 3 rounds.**
- Have the model critique as a separate "art director" persona, because self-critique tends to rationalize **[Inference; self-preference bias was not researched]**.

## Conclusion

The rendering library was a smaller problem than the absence of decisions. A skill that forces the agent to commit to a concept, named colors, named fonts and a grid, and then makes it look at a 32 px thumbnail, will beat a better renderer driven by a vague prompt. Pair that with the cheap stack upgrades: Chromium for 2D and 3D, already proven to run WebGL2 and r187 PBR in about 4 s in this workspace; Recraft SVG for logos; and a current model replacing schnell. Together those cover most of the gap for cents per image.

Two things remain unproven:
- No study measures whether a VLM critic reduces *perceived AI-lookingness*, as opposed to improving prompt fidelity.
- No one has timed the WebGL path tracer on software GL.

Treat both as things to measure in this repo rather than assume, for example by A/B-rendering the coffee logo with and without the brief + loop.
