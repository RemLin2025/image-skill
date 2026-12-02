---
name: generate-image
description: PAID AI image generation (costs real money per image) through OpenRouter with the current top models (GPT Image, Nano Banana, FLUX, Seedream, Recraft vector). Claude writes a strong prompt, picks the right model for the job, checks the result and refines it with edits. Use only when the user types /generate-image. Best for photoreal images, people, food, illustration, complex scenes and editing an existing image. For free options see /generate-free-image (design and logos) and /generate-free-3d (3D renders).
disable-model-invocation: true
---

# generate-image (paid)

Every call costs money. The script prints the real cost (`usage.cost`); report the total to the user at the end.

## Setup (first run only)

- Get a key at https://openrouter.ai/keys and add credit.
- Put `OPENROUTER_API_KEY=...` in the project's `.env`.
- No Python packages are needed; the script uses only the standard library.

```bash
python3 SKILL_DIR/scripts/generate.py "<prompt>" -o outputs/<name> [--model M] [--aspect 16:9] [-n 2] [--ref in.png] [--extra '{"quality":"high"}']
python3 SKILL_DIR/scripts/generate.py --list      # live model IDs + pricing; run this if a model ID fails
```

## Spending rules

- Default to `-n 1` with the default model. Use `-n 2` only for the first round of something open-ended.
- Before anything likely to cost more than **$0.50 total**, say the estimated cost and wait for a yes. That includes premium models, 4K, many images and long refine loops.
- At most **3 rounds** per request. End with: images made, models used, total cost.

## Learning from feedback (follow `SKILL_DIR/../image-prefs/FEEDBACK.md`)

- **Before building:**
  - Write a one-line brief and save it as `<name>.brief.md`.
  - Run `python3 SKILL_DIR/../image-prefs/scripts/prefs.py show --skill generate-image`.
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
- **Cost:** never generate an extra image just to test a preference. Ask instead.

## Pick the model (December 2026; prices approximate per 1K image, check with `--list`)

| Job | Model ID | ≈ Cost | Why |
|---|---|---|---|
| Default: photoreal, products, people, general | `google/gemini-nano-banana-2.1` | $0.034 | Near the top of the arenas at a low price; good text; edits with up to 14 refs |
| Best possible quality, hard text, posters | `openai/gpt-image-2.6-sunburst` (+ `--extra '{"quality":"high"}'`) | ~$0.05 high / ~$0.21 max | #1 on the Artificial Analysis arena; strongest text and editing |
| Logos and icons as real **SVG** | Recraft V4.1 Vector (`--list` → search "recraft") | ~$0.08 | Returns editable vector paths |
| Illustration, stylized, cheap volume | `bytedance-seed/seedream-5-5` | ~$0.02 | Good style range, cheap |
| Fast cheap drafts | `black-forest-labs/flux-3-image-klein` | ~$0.008 | Explore ideas before spending on a final |

Midjourney has no official API, so don't use it.

## Write the prompt (OpenAI, Google, BFL, Ideogram and Recraft guides)

- **Full sentences, not tag lists.** Subject first. Aim for 30–80 words.
- No "4k, masterpiece, trending on artstation, octane render". Modern models ignore these, or get pushed toward the CG look.
- **Decide what the model would otherwise default to.** Leaving a choice unmade is where the AI look comes from:
  - **Light:** name it. "Overcast window light from the left", "hard midday sun", "single softbox, dark studio". Not "beautiful lighting".
  - **Camera:** "shot on a 50mm at f/4, eye level", "85mm product shot, slightly above". Ask for off-center framing, not dead center.
  - **Focus:** choose it. "Everything sharp", or "shallow depth of field on the cup handle". Don't default to blurry bokeh.
  - **Texture and imperfection:** "visible ceramic glaze speckles", "natural skin texture, no retouching", "subtle film grain".
  - **Palette:** name the colours and tie each one to an object ("deep red-brown coffee, cream saucer, sage tablecloth").
  - **One focal point.**
- **Text in the image:** put the exact words in "double quotes", and describe the font style and placement.
- **No negative prompts** (FLUX ignores them). Say what you want instead: "sharp focus throughout", not "no blur".
- **Brief missing details?** Invent concrete choices (a name, a palette, a setting) and list them in the reply so the user can change them.

**Logos** (Recraft or GPT Image):
- flat vector, strong silhouette, 1–2 colours, no gradients, shadows or textures
- one concept, for example a negative-space idea, instead of a literal pictogram
- the exact name in quotes, plus the typeface style ("high-contrast serif wordmark")
- on a plain white background

If the result is raster, it can be traced to SVG with `python3 -m pip install vtracer`. Run `vtracer --help` first, because flags vary by version.

**Example.** "a minimalist logo for a coffee shop" becomes:

> Flat vector logo for a coffee shop called "Morrow". A single circular mark: a coffee cup seen from directly above, its dark surface with a small sun rising out of it. Two colours only, deep espresso brown and warm amber, on plain white. Bold simple geometry that still reads at favicon size, no gradients, no shadows. Below the mark, the word "Morrow" in a sturdy friendly serif.

## Check and refine (Idea2Img-style loop)

1. Generate, then **look at every image**. Use the Read tool. To view an SVG, wrap it in a tiny HTML page and render it with `/generate-free-image`'s `scripts/render.py`.
2. Score each image yes/no:
   - Everything requested is present and correct.
   - Text is spelled exactly right.
   - No AI tells: plastic skin, oversaturated HDR, glowing rim light, everything centred, mushy hands or details, fake text.
   - Light and shadows are physically plausible.
   - It has one clear focal point.
   - Logos only: it reads at 32px, has ≤ 2 colours, and is clean enough to trace.
3. **Fix small things by editing** the best image: pass it with `--ref` and describe only the change. Edits keep what already works and cost less than starting over.
   - Regenerate with a rewritten prompt only if the concept itself is wrong.
   - Don't add more adjectives to a failing prompt. Change the actual decision instead (the light, the angle, the concept).
4. Stop when everything passes or after 3 rounds. Deliver the best image or images with the concept in one line, any assumptions, the total cost and the `Applied / Skipped` line.

## Guardrails

- No images of real people in fake situations, no real brands' logos, no copyrighted characters, nothing deceptive.
- Never print or commit the API key.
