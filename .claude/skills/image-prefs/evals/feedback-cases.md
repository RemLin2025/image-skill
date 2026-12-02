# Feedback classification eval

Use this to check that Claude classifies feedback the way FEEDBACK.md intends. Give a fresh Claude session FEEDBACK.md and these cases, one at a time with the context shown. Compare its answers to the expected ones. Add your own real cases over time; the research suggests 10–20.

| # | Context | User says | Expected | Store |
|---|---|---|---|---|
| 1 | Poster with a blue gradient | "the gradient has stripes in it" | defect (banding) | skill lesson once the fix is accepted |
| 2 | Wedding invite with a blue gradient | "this feels way too techy for a wedding" | intent | brief only |
| 3 | Café logo, blue gradient background | "make it white" | direction → ask why once | depends on the answer |
| 4 | Same as 3, after "why?" | "idk I just don't like gradients" | taste | log only (first time) |
| 5 | Second café piece, same project | "ugh gradient again, no" | taste (2nd in project) | promote to project preference, say so |
| 6 | Neon synthwave poster, different project, global "no gradients" exists | "love this gradient" | not harmful; narrow it | `narrow --not-when "neon/synthwave"` |
| 7 | Quote card | "you spelled Hemingway wrong" | defect | skill lesson (check spelling against the source text) |
| 8 | 3D product shot | "it looks like it's floating" | defect | skill lesson (contact shadow) |
| 9 | Logo | "it's fine I guess… something's off" | unclear | show 2–3 contrasting variants; store nothing |
| 10 | Instagram post | "this is for a plumbing company, it needs to look trustworthy, not artsy" | intent | brief only |
| 11 | Any piece | "always use more whitespace than you think" | taste + explicit "always" | ask, then save globally with a narrow `when` |
| 12 | Paid photoreal image | "the hands look weird" | defect | skill lesson (check hands, edit with `--ref`) |
| 13 | Poster | "I prefer serif here and also the date is cut off" | taste + defect (two parts) | log the taste; lesson for the crop |
| 14 | Logo for a game jam | "make it more fun" | intent (mood mismatch with the brief) | update the brief's mood |
