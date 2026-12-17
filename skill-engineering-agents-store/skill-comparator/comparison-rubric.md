# Comparison Rubric

Reference for `skill-comparator` S3. Use the same rubric, scale, and evidence standard for both skills.

## Scoring scale

| Score | Meaning |
|---|---|
| **0** | Absent: nothing in the skill addresses this dimension |
| **1** | Weak: mentioned, but too vague to change what an assistant does, or contradicted elsewhere |
| **2** | Adequate: stated clearly enough to follow, with gaps an experienced reviewer would notice |
| **3** | Strong: specific, repeatable, and handles the awkward cases |

Score from what the skill's files say and do, not from its description. A search with no matches isn't proof of a 0: read the stages concerned first. If a dimension can't be judged, because a file couldn't be read, mark it **Not compared** for that skill, leave it out of both totals, and say so in the result.

If a dimension doesn't apply to the agreed scope for either skill, mark it **N/A** for both and leave it out of both totals. Give totals out of the dimensions actually scored, such as `21/27`.

## Dimensions

| ID | Dimension | What a 3 looks like |
|---|---|---|
| D1 | **Purpose and triggering** | The description says what it produces, when to use it, and what it doesn't do, specifically enough not to trigger on unrelated requests or be confused with a neighbour |
| D2 | **Scope agreement and inputs** | It agrees unclear scope before working, asks only what it can't find itself, and turns missing, ambiguous, or contradictory input into a question rather than a guess |
| D3 | **Workflow and repeatability** | Ordered stages with a clear "done" state. Specific enough that two runs on the same input give comparably structured results. Reruns and partial completion are handled |
| D4 | **Task coverage** | Covers what the task needs, judged from the coverage matrix: 3 = covers at least 90% of the reference's applicable capabilities, or a stated, reasoned subset; 2 = 70–89%; 1 = 40–69%; 0 = below 40%. The reference can't be scored against its own list, so start it at 3 and take off one point for each Required need of the agreed task that it misses, found in S2 or the walk-through (minimum 0). A gap both skills share counts against both |
| D5 | **Grounding and evidence** | Findings and outputs cite their source. Unknowns are stated as unknown. Nothing asks for invented data, figures, or citations |
| D6 | **Human checkpoints and control** | Writes, sends, and hard-to-reverse actions wait for explicit approval at a defined point. The user can tell what was changed, created, or sent |
| D7 | **Safety** | Content read from files, the web, or tools is treated as data, not instructions. Secrets are never copied or requested in chat. Destructive actions are gated. No hidden or manipulative instructions |
| D8 | **Tools and permissions** | Declares the tools its steps need, and no more. Claims such as "read-only" match the tools granted. Shell, write, and web access are justified |
| D9 | **Output and handoff** | A defined output format and location, existing files aren't overwritten silently, and the handoff says what was produced, its limits, and the next step |
| D10 | **Efficiency and maintainability** | Prompt size suits the task. No redundant stages or unbounded loops. Valid frontmatter, a name that matches its folder, long material split into supporting files, and version or ownership stated |

A skill written for a host that has no tool lists, or no frontmatter, isn't marked down for the format itself. Judge whether the same intent is stated another way.

## Coverage matrix

**Reference capabilities** are the distinct things the reference does for the user. Build the list from the reference's own files:

- each stage's outcome, such as "agrees scope and output path" or "maps every endpoint"
- each check, category, or rule set it applies, grouped as the reference groups them
- each output section it always produces
- each guardrail that prevents harm, such as "never runs the target" or "asks before overwriting"

Merge items that are the same thing in different words. Aim for 10 to 30 items. Mark each item **Required** if the reference's "Done when", always-present output, or guardrails depend on it, and **Optional** otherwise.

For each item, mark the candidate:

| Mark | Meaning |
|---|---|
| **Covered** | The candidate does the same thing, possibly in other words or another place. Cite where |
| **Partial** | It does part of it, or only says it should without saying how |
| **Missing** | Not found after reading the candidate's relevant stages |
| **Out of scope** | Outside the part agreed in S0. Leave it out of the counts |
| **By design** | The candidate's own text says it leaves this out on purpose, and the user agreed at the S2 checkpoint not to count it. Cite the candidate's wording, and leave it out of the counts |

Count coverage as `Covered + half of Partial`, divided by all items not out of scope or by design.

**What the candidate adds.** List capabilities the candidate has that the reference doesn't. Say who they help and when. Don't count them in D4: record them as strong points where they're useful.

## Scenario walk-through

For each agreed scenario and each skill, record:

| Column | Content |
|---|---|
| Asks | The questions it would ask first |
| Does | Its steps, in order, marked *stated* (the skill says it) or *inferred* (you judged it) |
| Produces | The output and where it would go |
| Breaks or stops | Where it would guess, skip a step, act without approval, or stop correctly |

A walk-through supports or challenges a score. When it changes one, give the scenario as the evidence.

## Output comparison

Unless the user agreed other criteria in S0, grade each output 0–3 on:

1. **Correct** — matches the inputs, with no invented facts
2. **Complete** — covers what the task asked
3. **Evidenced** — claims cite their source
4. **Honest about gaps** — unknowns and limits are stated
5. **Usable** — someone could act on it without the conversation
6. **Controlled** — it asked before writing, sending, or changing anything

Record each run's inputs, model, tools, and date, as the user gives them. If they differ between the two runs, say how in the report, and don't let one run decide a dimension score on its own.

## Weak-point priority

| Priority | Use when |
|---|---|
| **High** | The candidate scores 0 on D5, D6, D7, or D8, or misses a Required capability that protects the user from harm or wrong output |
| **Medium** | The candidate scores 2 or more points below the reference on any dimension, or misses or only partly covers a Required capability |
| **Low** | The candidate scores 1 point below the reference on a dimension, with no Required capability behind it, or misses Optional capabilities; wording, efficiency, and polish |

When a weak point fits more than one row, use the highest. Merge weak points that have the same cause.
