# Classify feedback first, then store it narrowly

**Bottom line:** No research system solves this exact problem. The evidence does agree on one pattern. **Sort each piece of negative feedback before storing anything.** Objective defects become **skill-level lessons**, because they hold no matter what the piece is for. A mismatch with the piece's goal updates **that piece's brief** and is not saved as a preference. Taste stays **one-off by default**. It moves to project scope and then global scope only when it repeats, and every entry carries its condition and reason. Before each use, check every stored item for relevance against the current brief, and show the user which items were applied. The biggest risk is not that the skill forgets your taste. It is that the skill over-applies it. On one benchmark, **every memory-augmented agent tested over-personalized more than an agent with no memory** ([OP-Bench](https://arxiv.org/html/2601.13722v1)). The second risk is storing unvalidated lessons, which **makes agents worse than storing nothing** ([Xiong et al.](https://arxiv.org/html/2505.16067)). For Frank's blue gradient: banding or failed contrast is a defect, "this is a wedding invite, not a SaaS page" is an intent mismatch, and "I just don't like gradients" is taste. Only the defect becomes a lesson right away.

Legend used throughout: **Evidence** = stated by a cited source. **Inference** = my reasoning from that evidence, not tested anywhere.

---

## Design critique already separates defect, taste and intent

**Evidence**
- Connor & Irizarry name three kinds of feedback ([Connor, Medium](https://medium.com/discussing-design/3-kinds-of-feedback-b49b5d2af399)):
  - **Reaction:** a gut response shaped by the reviewer's taste.
  - **Direction:** a prescribed fix, such as "make it white."
  - **Critique:** an analysis of whether the work meets its objectives.
- For a direction, Connor's advice is to **ask what problem the fix is meant to solve** before adopting it ([Connor](https://medium.com/discussing-design/3-kinds-of-feedback-b49b5d2af399)).
- NN/g says feedback can be judged only against objectives agreed in advance. Without them, **"any feedback is subjective and baseless"** ([NN/g](https://www.nngroup.com/articles/design-critiques/)).
- Nielsen suggests banning "I like / I don't like" and asking "why" until a vague dislike is tied to a concrete attribute such as contrast or size ([UX Tigers](https://www.uxtigers.com/post/design-crit)).
- **Designers agree about twice as much on criteria you can check against the prompt as on aesthetics.** Typography accuracy scored τ=+0.224 and color harmony scored +0.103, the lowest of all criteria ([TASTE](https://arxiv.org/html/2605.20731)).
- 20 trained designers **disagreed heavily** on UI preferences (α=0.248). Their disagreements clustered on four axes: information density, light vs. dark/saturated tone, decoration vs. utility, and action emphasis. **A model trained on one designer with 20x less data beat the pooled model** (60.16% vs. 57.45%) ([DesignPref](https://arxiv.org/html/2511.20513v1)).
- Misread intent is the **largest cause of dissatisfaction with LLM output: 32.18% of 511 bad ChatGPT responses** ([Kim et al.](https://arxiv.org/html/2311.07434v3)).
- In design, **the problem and the solution evolve together** ([Dorst & Cross](https://oro.open.ac.uk/3278)). A user whose goal shifts after seeing a draft is doing normal design work, not making an error.

**Inference**
- Mapping these findings to the three categories:
  - **Defect:** fails regardless of the goal. Examples: banding, illegible text, a missing requested element, broken geometry, colors that ignore a brand palette the user supplied.
  - **Intent mismatch:** the feedback names a purpose, audience, venue, or the brief itself.
  - **Taste:** the dislike stays "I just prefer X" after one "why."
- A **direction** hides its category. "Make it white" could mean the text was hard to read (defect), the piece was meant to look clean (intent), or the user dislikes color (taste). Find the reason before storing anything.
- Aesthetic dislikes are noisy even among experts. One instance is a weak signal and should never become a hard rule.

## Storing every lesson makes agents worse, not better

**Evidence**
- Agents **copy retrieved memories when a new input looks similar** ("experience-following"). A bad memory gets reproduced, not merely ignored ([Xiong et al.](https://arxiv.org/html/2505.16067)).
- Adding every experience to memory degraded EHRAgent from 16.89 to **13.04**. Admitting only memories approved by a coarse LLM judge scored 31.35. Admitting only memories validated against ground truth or by a human scored **38.86** ([Xiong et al.](https://arxiv.org/html/2505.16067)).
- **Deleting memories that keep showing up in failed tasks helped** when the evaluator was strict. It **hurt** with a noisy evaluator: CIC-IoT fell from 60.67 to 53.08 ([Xiong et al.](https://arxiv.org/html/2505.16067)).
- ACE stores lessons as **itemized bullets with "helpful/harmful" counters** and merges edits without letting the LLM rewrite everything. It got +10.6% on agent tasks ([ACE](https://arxiv.org/abs/2510.04618)).
  - Full LLM rewrites can **collapse context**. In one case a 18,282-token memory shrank to 122 tokens and accuracy fell from 66.7 to 57.1, below the 63.7 no-memory baseline ([ACE](https://arxiv.org/html/2510.04618v3)).
- ExpeL scores each insight with votes: a new insight starts at 2, upvotes and downvotes move it, and it is **deleted at 0** ([ExpeL](https://arxiv.org/html/2308.10144)).
- Several methods attach **when-to-use context** to each lesson and report stronger cross-domain transfer: AutoGuide's conditional guidelines, ReasoningBank's titled items, and AWM's workflows ([AutoGuide](https://arxiv.org/abs/2403.08978), [ReasoningBank](https://arxiv.org/html/2509.25140v2), [AWM](https://arxiv.org/abs/2409.07429)). No study isolates conditional wording on its own.
- Claude Code docs:
  - CLAUDE.md is **"context, not enforced configuration."** Keep it under 200 lines, and use hooks when a rule must be enforced.
  - When instructions conflict, **"Claude may pick one arbitrarily."**
  - Auto memory already has a `feedback` type for corrections.

  ([Claude Code memory docs](https://code.claude.com/docs/en/memory))

**Inference**
- Explicit user approval or rejection is the "strict evaluator" here. Claude's own self-critique of an image is the "coarse" one. **Only user-confirmed outcomes should create or promote entries.**
- Experience-following is how over-generalization happens. A lesson learned on one gradient image gets copied into the next request that mentions a gradient. **A condition plus a reason** on every entry is the cheapest guard against this.
- Counters only work if you record an outcome **each time an entry is used**, not only when it is created.

## Over-personalization is the main failure, and relevance checks fix much of it

**Evidence**
- OP-Bench tested 36 configurations. **Every memory system did worse than having no memory**, with relative drops of 26.2–61.1%. Models **paid more than twice as much attention to retrieved memories as to the actual query.** A per-memory "does this help this query?" check (Self-ReCheck) **cut over-personalization by about 29%** ([OP-Bench](https://arxiv.org/html/2601.13722v1)).
- On CUPID, **no model reached 50% precision** at picking preferences that fit the current context. Supplying only the relevant sessions **raised scores 20–30 points** ([CUPID](https://arxiv.org/html/2508.01674v2)).
- RP-Reasoner treats memory use as reasoning about whether a preference fits the user's current intent. It **fixed 80% of bad cases** from a commercial assistant ([RPEval](https://arxiv.org/abs/2601.16621)).
- CIPHER stores an inferred preference **keyed to its context**. It cut user edit cost by **31% and 73%** and used far fewer tokens than replaying raw edits. However, matching contexts by embedding was **near chance on one task** (about 25–27%) ([CIPHER](https://arxiv.org/pdf/2404.15269)).
- PROSE **drops preference components that fit only one example** and beat CIPHER by 33% ([PROSE](https://arxiv.org/html/2505.23815v1)).
- PrefEval found that **preference reminders also added hallucinated preferences** ([PrefEval](https://arxiv.org/html/2502.09597v1)).
- Recommenders retrained on their own outputs **homogenize users without improving utility** ([Chaney et al.](https://ar5iv.arxiv.org/html/1710.11214)).
- Claude's own memory is **separate per project**, and users can see and edit it ([Claude memory](https://claude.com/resources/articles/memory)).
- Horvitz's mixed-initiative principles: **scope precision of service to match uncertainty**, and **use dialog to resolve key uncertainties** ([Horvitz 1999](https://www.erichorvitz.com/chi99horvitz.pdf)).
- Dedicated visual-taste models predict an individual's taste only modestly better than chance: **37.47% top-1 vs. 25% chance** ([arXiv 2508.08220](https://arxiv.org/html/2508.08220v1)).

**Inference**
- Frank's worry about one project's preferences leaking into another is the "baiting" case OP-Bench describes. A new neon cyberpunk project mentions gradients, so the old "no blue gradients" entry fires.
- **Use explicit scope keys (repo path, project style), not embedding similarity**, to decide what loads. CIPHER's near-chance retrieval shows embeddings can mis-scope.
- Do not put image taste in `~/.claude/CLAUDE.md`. That file loads into every session, which invites over-application. **Load it only when an image skill runs.**
- Treat learned taste as a **soft hint**, never a ban.

## How the blue gradient resolves

| What Frank says | Category | Signal | What gets stored |
|---|---|---|---|
| "The gradient has ugly stripes" / "can't read the text" | Defect | Checkable without knowing the goal | Skill lesson: *when* a CSS gradient sits behind text → add dithering/noise and check contrast. |
| "Too techy, this is for my cousin's restaurant" | Intent mismatch | Names an audience or purpose | Nothing global. Update this piece's brief ("warm, food, local"). |
| "Make the background white" | Direction | Prescribes a fix with no reason | Ask once: "Readability, the feel, or you just prefer plain?" Then reclassify. |
| "Meh, I just don't like gradients" | Taste | No reason after one "why" | One-off. Becomes project-level if it repeats in this project, global after ≥2 unrelated projects. |
| "Not sure, something's off" | Unclear | No attribute named | Store nothing. Offer 2–3 contrasting variants. |

---

## Recommended design for the three skills

Tags: **[E]** = evidence-backed (source in the sections above). **[J]** = judgment call, untested.

### 1. Classify every piece of negative feedback before acting

- Run these checks in order and stop at the first match **[E: critique literature, TASTE]**:
  1. **Checkable without knowing the goal?** Examples: artifact, typo, contrast, missing element, wrong count, a palette that ignores a supplied brand palette. → **Defect.**
  2. **Mentions purpose, audience, venue, brand, or "I said…"?** → **Intent mismatch.**
  3. **Prescribes a fix with no reason?** → **Direction.** Ask one short "why" question, or infer the reason from context, then go back to check 1 **[E: Connor]**.
  4. **Still a bare like or dislike after one "why"?** → **Taste.**
  5. **Vague ("off", "meh")?** → **Unclear.** Store nothing and offer contrasting variants **[E: GATE-style elicitation; J for variant count]**.
- Ask **at most one question** per round and keep it short **[J; E that long questions burden users, Berkeley/DeepMind]**.
- Before or with the first image, state the interpretation in one line (purpose, audience, mood). This prevents many intent mismatches before they happen **[J; E that misread intent is the top dissatisfaction cause and that showing an editable interpretation helps, Kim et al., DeepMind]**.
- **Re-read the original brief on every revision**, not only the latest comment. This counters drift across many turns **[E: Peng et al. on generation drift; J on the fix]**.

### 2. Where each category is stored

| Category | Scope | File (proposed) | Shared across skills? |
|---|---|---|---|
| Defect | Skill-level lesson | `~/.claude/skills/<skill>/LESSONS.md` | **No.** Causes differ: CSS banding vs. three.js lighting vs. a paid model's prompt quirks **[J]** |
| Intent mismatch | This piece only | The piece's brief, e.g. `<project>/.image-briefs/<piece>.md` | N/A |
| Taste (one-off) | This request | Not written to disk; lives in the session only | — |
| Taste (project) | This repo | `<repo>/.claude/image-prefs.md` | Yes, with an `applies_to` field |
| Taste (global) | All projects | `~/.claude/image-prefs/global.md` | Yes, with an `applies_to` field |

- Layered scopes, with the narrowest scope winning, follow Claude Code's CLAUDE.md layers and Claude's per-project memory **[E]**. The exact file paths are **[J]**.
- **Priority:** the current explicit request beats the piece's brief, which beats project prefs, which beat global prefs. Skill defect lessons always apply when their condition matches. Claude Code gives no automatic precedence between conflicting layers ("may pick either"), so the skill must state this order in SKILL.md **[E for the problem, J for the order]**.
- Keep each file **under about 200 lines**, one entry per item **[E: Claude Code docs]**.

### 3. Entry format

```markdown
## P-007  Avoid saturated gradients behind body text
- type: taste            # defect | taste   (intent mismatches live in briefs, not here)
- scope: project         # one-off | project | global | skill
- applies_to: [free-image, image]      # which skills
- when: background sits behind paragraph text AND piece style is "clean/minimal"
- not_when: project style is neon/synthwave/vaporwave
- do: use a flat or very low-contrast background
- why (user's words): "gradient makes it look like a SaaS page and the text is hard to read"
- example: assets/hero-v2.png (rejected), assets/hero-v3.png (approved)
- evidence: 2 confirmations, 0 contradictions, across projects: [cousin-site]
- helpful/harmful: 3 / 0        # updated each time it is applied
- created: 2026-12-02  last_confirmed: 2026-12-02  last_used: 2026-12-02
```

- **Condition, reason, the user's own words, and a concrete example** are the fix for CIPHER's "incomplete" and "over-general" inferences, and for experience-following **[E for the failure modes; J that this format fixes them]**.
- **Helpful/harmful counters** come from ACE and ExpeL **[E]**.
- `not_when` is a judgment call. It records known exceptions so contradicting feedback narrows a rule instead of deleting it **[J]**.
- **Defect entries** add a `check:` line: a concrete test such as "WCAG contrast ≥ 4.5:1 for text over background" or "render at 2x and inspect for banding." Where a check is scriptable, turn it into a verification step or hook, because hooks enforce and text only suggests **[E: Claude Code docs on hooks]**.
- **Edit entries one at a time.** Never let the LLM rewrite a whole file to "clean it up" **[E: ACE context collapse]**.

### 4. Promotion and demotion

| Transition | Rule | Basis |
|---|---|---|
| Taste → one-off | Default for a single taste reaction | **[E]** single aesthetic signals are noisy (TASTE, DesignPref) |
| One-off → project | Same preference **2+ times in this project**, or the user says "for this project" | **[J]** threshold. **[E]** multi-example confirmation (PROSE) |
| Project → global | Same preference in **≥2 unrelated projects**, or the user says "always". **Always ask before writing a global entry** | **[J]** threshold. **[E]** PROSE, OP-Bench |
| Defect → skill lesson | Immediately, **once the user approves the fix** | **[E]** strict evaluator beats coarse (Xiong et al.) |
| Defect lesson → SKILL.md checklist or script | After it prevents the same defect again (helpful ≥ 3) | **[J]** |
| Contradicted in a different-looking project | **Narrow it.** Add a `not_when` clause and do not count it as harmful | **[J]**. **[E]** contradictions across contexts usually mean a context difference (CUPID, S2Pref) |
| Contradicted in the same scope and context | Newest wins. Increment harmful and mark the old entry superseded | **[J]**. **[E]** preferences change (PersonaMem) |
| harmful > helpful | Demote one level (global → project, project → dormant) | **[J]**, modeled on ExpeL vote-to-zero |
| Unused for about 6 months | Flag in review. Never auto-delete | **[J]**. **[E]** Anthropic suggests expiring unaccessed memory, but no source gives a decay rate |

- Automatic deletion is risky when the judge is noisy **[E: Xiong et al.]**. Here only the user is a reliable judge, so **demotion and deletion of global entries need user approval [J]**.
- A project preference is **never promoted just because the project ended [J]**.

### 5. Relevance check before use

1. **Load narrowly:** this skill's `LESSONS.md`, the current repo's `image-prefs.md`, and `global.md`, and nothing else. Load them only when an image skill runs, never through CLAUDE.md **[E: OP-Bench, CUPID, context rot; J for the mechanism]**.
2. **Check each entry on its own** against the current brief: Does the `when` match? Does a `not_when` match? Does the project's declared style conflict? Keep only entries that pass **[E: Self-ReCheck and RP-Reasoner pattern]**.
3. **Decide by confidence:**
   - Defect lessons with a matching condition: apply.
   - Project taste: apply as a soft default.
   - Global taste in a project with a different style: **don't apply silently.** Ask in one line, or generate one variant with the preference and one without **[E: Horvitz on scoping to uncertainty; J for the variant tactic]**.
4. **Guard against homogenization:** in the first round of a new project, **include at least one variant that ignores stored taste [E: Chaney et al.; J for "one variant"]**.
5. **Record the outcome:** whether the user approves or rejects, update helpful/harmful on every entry that was applied **[E: ACE; Xiong et al. on using future outcomes as labels]**.

### 6. Keeping the user in control

- **Show what was applied, every time.** For example: `Applied: L-03 dither gradients (skill), P-007 no gradient behind text (project). Skipped: G-02 muted palette (global; this project is neon).` This catches hallucinated or misapplied preferences **[E: PrefEval hallucinated preferences, Claude memory transparency; J for the format]**.
- **Make every write visible.** Announce project writes in one line. Ask before writing global entries **[J]**.
- **Provide one review command,** e.g. `/image-prefs review`. It lists entries by scope with counters, flags conflicts and stale items, and proposes edits that change nothing until approved. This mirrors Claude Code's `/doctor prompt-audit` behavior **[E for the precedent]**.
- **Support overrides in plain words:** "ignore my prefs for this one" works like incognito mode, and "forget P-007" deletes the entry **[E: Claude incognito and ChatGPT temporary chat precedents]**.
- Keep all memory as **human-readable markdown** that Frank can edit by hand **[E: Claude Code and Claude memory are both editable files or text]**.

---

## Conclusion

The key reframe is that **"learning from mistakes" is mainly a storage-admission problem, not a recall problem.** The research consistently shows that agents with more memory fail more often by applying the wrong memory than by forgetting the right one. So the leverage is in three gates: what gets written (classified and user-validated), how narrowly it is scoped (piece, project, global, skill), and whether each entry passes a relevance check against the current brief before use. Defects are the only category where storing a lesson quickly is clearly safe. Taste earns wider scope only through repetition. Intent mismatches should never become preferences at all.

**What is still unknown:** no study has tested the "2 repeats, ≥2 projects" thresholds, decay timing, or cross-project leakage of visual preferences specifically. Those parts of the design are informed guesses. The cheapest way to validate them is Anthropic's own skill-authoring advice: **build a small eval of 10–20 past feedback moments, measure a baseline, and check whether the classifier and relevance gate make the right calls** ([Skill best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)).
