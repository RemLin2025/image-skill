# Feedback protocol (shared by all image skills)

The image skills follow this file before building and whenever the user reacts to a result. The research behind it is in `docs/feedback-research.md`.

**Core rule:** the risk isn't forgetting, it's applying a stored preference where it doesn't belong. In the research, memory systems over-personalized 26–61% more than having no memory at all. So save little, scope it narrowly, and check every item before using it.

`PREFS` = `python3 SKILL_DIR/../image-prefs/scripts/prefs.py`

---

## A. Before building (every request)

1. **Skip this whole section** if the user said "ignore my prefs", "fresh", "no preferences" or similar. Mention that you skipped it.
2. **Write the brief in one line and show it with the first result.**
   Example: `Reading this as: logo for a neighbourhood café · warm, friendly · used on signage + Instagram.`
   Save it next to the output as `<name>.brief.md`, with purpose, audience, mood, style tags and key decisions. On every revision, **re-read the original brief**, not just the latest comment, so the work doesn't drift.
3. **Load** with `PREFS show --skill <this-skill>`.
4. **Relevance check, one entry at a time.** For each entry, decide apply or skip:
   - Does `when` match this brief? Does any `not_when` match? Does the project's declared style contradict it?
   - **Skill lessons** (defects): apply whenever `when` matches.
   - **Project preferences:** apply as a soft default.
   - **Global preferences when the project's look differs** (neon vs minimal, playful vs corporate): **don't apply silently.** Make one variant with the preference and one without, or ask in one line.
   - **The current request always wins:** explicit request > this piece's brief > project prefs > global prefs.
5. **New project, first round:** if you make several variants, at least one ignores stored taste. This stops every project looking alike. In the paid skill, only do this if `-n ≥ 2` was already planned. Never spend extra just for it.
6. **Show what was used, after each result:**
   `Applied: IMG-02 dither gradients, P-01 no blue gradients. Skipped: G-03 muted palette (this project is neon).`
   If nothing is stored, say nothing.

## B. When the user reacts

### 1. Classify (run the checks in order; stop at the first match)

| # | Signal | Category |
|---|---|---|
| 1 | Checkable without knowing the goal: typo, artifact, banding, low contrast, cropped or missing element, wrong count, ignored a supplied palette or size, fails the skill's own checklist | **defect** |
| 2 | Mentions purpose, audience, venue, brand, the brief, or "I said / I wanted / it's for…" | **intent** |
| 3 | Prescribes a fix with no reason ("make it red") | **direction**. Ask one short "why?", or infer the reason if the context makes it obvious, then re-run checks 1–2 |
| 4 | Still a bare like or dislike after one "why" | **taste** |
| 5 | Vague ("meh", "off", "not it") | **unclear**. Make 2–3 clearly contrasting variants and let them point |

- **At most one question per round.** If the user is clearly away, don't ask. Take the most likely category and say which one you chose.
- **Say the category back in a few words**, so the user can correct it: `Treating this as taste (just this piece). Say "always" to make it a preference.`
- **One message can contain several categories.** Handle each part separately.

### 2. Fix the image first, then store

| Category | Fix now | Store |
|---|---|---|
| **defect** | Fix it. | After the user accepts the fix: `PREFS add --scope skill --type defect …` with a `--check` describing how to detect it next time. Defects are the only category that gets stored straight away. |
| **intent** | Rewrite the brief, then rebuild. Don't just patch. | Update `<name>.brief.md` only. **Never** turn intent into a preference. |
| **direction → taste** / **taste** | Change it. | Only `PREFS log --type taste --tags … --said "<their words>"`. **No preference yet.** One reaction is noise; even expert designers barely agree on aesthetics. |
| **unclear** | Show contrasting variants. | Nothing. Log it once they pick. |

**Log every classified reaction:** `PREFS log --skill S --type T --tags a,b --said "…" --piece NAME`.
- Tags are short visual nouns: `gradient, blue, serif, centered, glow, dense, grain, lighting, background`.
- Always use the user's own words.

### 3. Promote taste only with evidence

After logging taste, run `PREFS history --tags <same tags>`. The script works out what's eligible.

- **2+ taste events in this project**, or the user says "for this project": tell the user in one line, then `PREFS add --scope project --type taste …`
- **Taste in 2+ unrelated projects**, or the user says "always": **ask first.** `Save "no saturated gradients behind text" as a preference for all projects?` Only on yes, `PREFS add --scope global …` (or `PREFS move P-xx global`).
- **When writing an entry:**
  - `when` is the narrowest condition the evidence supports. "Background behind body text in minimal pieces", not "always".
  - `why` is in the user's words.
  - `not_when` lists any exceptions already seen.
  - `applies_to` lists the skills it plausibly covers.

### 4. Update entries after the outcome

- **The user approves a result that used entries:** `PREFS mark ID helpful` for each one.
- **The user rejects something an entry caused:** `PREFS mark ID harmful`.
  - **Different-looking project:** don't count it as harmful. Narrow it instead: `PREFS narrow ID --not-when "<this context>"`.
  - **Same context:** the newest feedback wins. Mark the old entry `harmful`, propose `PREFS status ID superseded`, and add the new one.
- **harmful > helpful:** propose demoting it (global → project, project → dormant). **Never delete or demote a global entry without the user's okay.**

## C. Hard rules

- **One entry per command.** Never rewrite a whole prefs or lessons file to "clean it up". That collapses context and drops lessons.
- **Never store** the user's intent for one piece, guesses about their personality, or anything they didn't say or approve.
- **Every write gets one visible line.** `Saved P-02 (project): …` and `Logged taste: gradient`.
- **Keep files short.** If one passes about 150 lines, suggest `/image-prefs` review.
