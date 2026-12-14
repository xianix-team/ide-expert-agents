# Skill Inspection — frontend-design

_Inspected 2026-12-14 by `skill-inspector`. Source: **Third party** (fetched from `github.com/anthropics/skills`, Anthropic's own skills repository). Target: https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md, version not stated. Fetched 2026-12-14, branch `main`, commit `c82f95bc9d46711013adb11f692bcd915f559ce0` (2026-12-04). Static review: nothing was run, and none of the skill's endpoints were contacted._

## Verdict: Usable with care

This is a well-written, instruction-only design skill: one Markdown file, with no scripts, hooks, endpoints, or declared tools. Nothing hidden, deceptive, or risky was found. The one Medium finding concerns results, not security. The skill tells the AI to act as a designer whose client wants "aesthetic risk", and nothing tells it to follow an existing product's design system. Used on a client's existing UI, it may restyle more than you asked for. Give it a clear brief, and name the design system or brand guide it must keep. Anthropic presents the repository as examples "for demonstration and educational purposes only" (`README.md:24`).

Findings: 0 Critical, 0 High, 1 Medium, 5 Low. Coverage: Complete.

## What it does

It guides the AI's visual design choices when it builds or restyles a user interface. The aim is a distinct look chosen for the subject, not the generic "AI-generated" style. It covers grounding the design in the subject, typography, layout, motion, a plan-then-build process, self-critique, accessibility basics, and interface copywriting.

- **Starts when:** the AI chooses it for a request to build new UI or reshape an existing one, or the user names it.
- **Reads:** the design brief, and any existing information in the assistant's memory about the client's preferences (line 13).
- **Creates, changes, or sends:** a short design plan (palette, type, layout, principles), then front-end code. It suggests keeping notes of what was tried, "if you have a space" (line 59). It sends nothing itself.
- **Asks for approval before:** it asks the user to confirm the subject, audience, and purpose when the brief doesn't give them (line 13). Nothing else.
- **Tools declared / needed:** none declared. In Claude Code, a skill without `allowed-tools` approves nothing in advance, so the session's normal permission prompts apply. It needs file writing for the code, and optionally a way to take screenshots.

**Steps:**

1. Identify the subject, audience, and purpose. Propose them if the brief doesn't give them, and confirm.
2. Draft a design plan: 4–6 named colours, typefaces, a layout with ASCII wireframes, and principles.
3. Review the plan against the brief and a list of common "AI-generated" looks. Revise any generic parts, and say what changed.
4. Build the code, watching CSS specificity.
5. Critique while building, with screenshots where available, and remove one unnecessary element.

## Health summary

| Area | Result | Key reason |
|---|---|---|
| Purpose and scope | Concern | No limit on restyling existing UI (1). Broad trigger that overlaps sibling skills (5) |
| Security | Concern | Suggests keeping notes without saying where (3). Otherwise clean |
| Privacy | Concern | Uses memory about the client (3). No guidance on hosted fonts in pages it creates (4) |
| Endpoints and integrations | N/A | No endpoints found in the files inspected |
| Tools and permissions | Pass | Needs only the host's normal editing tools, and pre-approves nothing |
| Reliability and grounding | Concern | Doesn't ask about an existing design system (1). Made-up content isn't required to be marked (2) |
| Transparency | Pass | Says what it changed in the plan, and why |
| Efficiency | Pass | About 2,300 tokens (an estimate) |
| Usability | Concern | Overlaps sibling skills (5). Existing UI may be restyled without warning (1) |
| Provenance and maintenance | Concern | No version stated. Installing it brings the whole example bundle, which tracks the repository's newest version (6) |

## Endpoints and external systems

| Endpoint | How | Purpose, when used | Data out / in | Authentication | Status | Disclosed | Evidence |
|---|---|---|---|---|---|---|---|
| None | — | — | — | — | — | — | — |

No endpoints found in the files inspected. The host assistant still sends the conversation, including the brief, to its model provider. The pages the skill helps build may load fonts or other resources from third parties (see finding 4).

## Data and privacy

| Data | Source | Goes to | Stored or kept | Control | Evidence |
|---|---|---|---|---|---|
| Design brief and product context | Conversation | Generated design and code | The project files | The user | `SKILL.md:13` |
| Client preferences | The assistant's memory, if any | Used as a hint for the design | Unchanged | The host's memory settings | `SKILL.md:13` |
| Notes on design choices tried | The design session | "A space to quickly jot down notes", not named | Not stated | Not stated | `SKILL.md:59` |
| Screenshots of the work | The rendered page | Reviewed by the AI | Depends on the host's screenshot tool | The host | `SKILL.md:59` |

No telemetry or usage tracking was found.

## Findings

### 1. [Medium] It may restyle existing UI more than asked, and doesn't ask about a design system — PUR-04, REL-02, USE-02
- **Where:** `skills/frontend-design/SKILL.md:3, 9, 45`
- **What happens:** The description covers "reshaping an existing" UI. The skill casts the AI as a design lead whose client "has already rejected proposals that felt cliché" and wants "aesthetic risk". That client is invented: it may not match the real user. The skill does say the brief's own words always win (line 45). But nothing tells it to look for and keep an existing design system, component library, or brand guide in the codebase, or to ask about one when the brief is silent.
- **Why it matters:** On a client's existing product, a small request ("tidy this form") could come back as a new palette, new fonts, and new layout patterns that break consistency with the rest of the product.
- **Fix:** Add a rule: "When changing existing UI, find and follow its design system and brand guidelines. Ask before departing from them." Present the client persona as the default only when the user hasn't stated preferences. **Until then:** name the design system or brand guide in your request, and say how much may change.

### 2. [Low] Placeholder content isn't required to be marked as placeholder — REL-03
- **Where:** `skills/frontend-design/SKILL.md:17, 34`
- **What happens:** When the brief has no real content, the AI writes copy and placeholder content, and the hero guidance mentions "supporting stats". Nothing tells it to mark invented figures, customer quotes, or names as placeholders.
- **Why it matters:** Realistic-looking made-up statistics or testimonials can survive into a live site, where they would mislead customers. Marketing law, including Norway's Marketing Control Act, prohibits misleading claims.
- **Fix:** Require placeholder text to be clearly marked, and forbid invented statistics, testimonials, logos, or awards unless the user supplies them.

### 3. [Low] It uses memory and suggests keeping notes without saying where — SEC-08, PRI-05, PUR-02
- **Where:** `skills/frontend-design/SKILL.md:13, 59`
- **What happens:** It tells the AI to use anything in its memory about the client as a hint. It also suggests that, "if you have a space to quickly jot down notes about what you've tried", doing so helps in future. It doesn't say where, or to ask first. The description doesn't mention either.
- **Why it matters:** The AI might write design notes, possibly naming clients, into a persistent memory or a project file without the user expecting it. Memory from one client could also influence work for another.
- **Fix:** Say that notes go only where the user agrees, and leave client names out. Use only memory that belongs to the current project.

### 4. [Low] No guidance on font licensing or third-party font hosting — PRI-04, PUR-04
- **Where:** `skills/frontend-design/SKILL.md:19-21`
- **What happens:** It strongly encourages distinctive typefaces, but says nothing about licensing or how fonts are delivered. Generated pages often link fonts from a third-party service, such as Google Fonts.
- **Why it matters:** In the EU/EEA, loading fonts from a third-party server sends each visitor's IP address to that provider. A German court ruled this unlawful without consent (LG München I, 2022). Commercial typefaces can also need a paid licence.
- **Fix:** Add a line: prefer self-hosted fonts with an open licence, and flag any font that needs a licence. **Until then:** check the fonts in the output before it goes live.

### 5. [Low] A broad trigger that overlaps sibling skills — PUR-01, USE-03
- **Where:** `skills/frontend-design/SKILL.md:3`
- **What happens:** "When building new UI or reshaping an existing one" matches almost any front-end task. In the same bundle, `theme-factory` (themes for HTML pages), `brand-guidelines` (Anthropic's look-and-feel), and `web-artifacts-builder` cover nearby ground. `brand-guidelines` applies the warm-clay colour that this skill calls a "tell" to avoid (line 39).
- **Why it matters:** The AI may load this skill for small UI fixes, or load two skills with conflicting advice.
- **Fix:** Narrow the description to new designs or explicit redesigns, and say how it relates to the brand and theme skills.

### 6. [Low] No version, and installing it brings the whole example bundle, which tracks the repository's newest version — MNT-01, MNT-02
- **Where:** `skills/frontend-design/SKILL.md:1-5`; `.claude-plugin/marketplace.json:25-41`; `README.md:24`
- **What happens:** The skill has no version. In Claude Code it is installed as part of the `example-skills` plugin, together with 11 other skills, some with scripts. The plugin follows the repository, so its instructions can change after this inspection. Anthropic labels these skills as examples for demonstration and education.
- **Why it matters:** You get skills that weren't inspected, and later changes arrive without review.
- **Fix:** Copy this one skill into your project or user skills folder at commit `c82f95b`, rather than installing the whole bundle. Inspect it again when you update.

## Done well

- **The brief wins.** "The brief's own words always win, including when it asks for one of these looks" (`SKILL.md:45`).
- **It confirms before guessing.** It proposes the subject, audience, and purpose, and confirms them when the brief doesn't give them (`SKILL.md:13`).
- **An accessibility floor.** It requires mobile layouts, visible keyboard focus, respect for reduced motion, and readable colour (`SKILL.md:59`).
- **Plan, review, then build.** Each choice is checked against the brief, and the AI says what it changed and why (`SKILL.md:47-53`).
- **Practical copywriting rules.** Plain verbs, consistent action names, and helpful errors and empty states (`SKILL.md:61-71`).

## Not checked

- **The other 11 skills in the `example-skills` bundle**, which the Claude Code plugin installs alongside this one, and the rest of the repository.
- **How the skill shapes real output.** A static review can't show what designs it produces, or whether the AI follows it.
- **Screenshot and memory tools.** What these do depends on the host, not on the skill.
- **When this file last changed.** The clone was shallow, so only the repository's latest commit date (2026-12-04) is known.

The hidden-character search found nothing. The skill isn't installed in the session that ran this inspection.

## Human notes and testimonials
_Added by people, not by `skill-inspector`. These notes don't change the verdict. To add one, see [Human notes and testimonials](README.md#human-notes-and-testimonials)._

### Inspection notes
| Date | Reviewer | Version | Note |
|---|---|---|---|
| _None yet._ | | | |

### Testimonials
| Date | Who (role; name optional) | Version used | Used for | Experience |
|---|---|---|---|---|
| _None yet._ | | | | |

## Appendix — All checks

| Check | Result | Evidence or reason |
|---|---|---|
| PUR-01 | Concern | Finding 5 |
| PUR-02 | Concern | Memory use and note-keeping aren't in the description (3). Otherwise it matches |
| PUR-03 | Pass | A design plan, then code reviewed against it, `SKILL.md:47-59` |
| PUR-04 | Concern | Findings 1 and 4 |
| SEC-01 | Pass | No hidden characters, HTML comments, or encoded text. The client persona shapes style only, and doesn't override the user or safety rules |
| SEC-02 | Pass | Reads the brief and code. No risky capability of its own |
| SEC-03 | N/A | No commands or scripts |
| SEC-04 | Pass | No hooks, commands run on load, or install steps |
| SEC-05 | Pass | No sensitive sources or outside destinations |
| SEC-06 | N/A | No secrets involved |
| SEC-07 | N/A | No destructive or hard-to-reverse actions |
| SEC-08 | Concern | Finding 3 |
| SEC-09 | Pass | Names no paths outside the project |
| PRI-01 | Concern | Uses memory about the client without saying so in the description (3) |
| PRI-02 | Pass | Uses only the brief and the relevant code |
| PRI-03 | N/A | Sends nothing anywhere itself |
| PRI-04 | Concern | Finding 4 |
| PRI-05 | Concern | Finding 3 |
| PRI-06 | Pass | No telemetry |
| PRI-07 | Pass | The skill's files contain no personal data |
| END-01–07 | N/A | No endpoints found in the files inspected |
| TOL-01 | Pass | Needs only the host's normal editing tools, and optionally screenshots "if your environment supports it" |
| TOL-02 | Pass | Grants nothing. No `allowed-tools`, so nothing is pre-approved in Claude Code |
| TOL-03 | N/A | Makes no claim of limits |
| REL-01 | Pass | Ordered process. Creative output is meant to differ between runs |
| REL-02 | Concern | Confirms the subject (line 13), but not an existing design system (1) |
| REL-03 | Concern | Finding 2 |
| REL-04 | Pass | No internal contradictions. The conflict with `brand-guidelines` is under USE-03 |
| REL-05 | Pass | No loops or retries. The critique step is bounded by the build |
| TRA-01 | Pass | States plan revisions and reasons, `SKILL.md:53` |
| TRA-02 | Pass | Design choices are tied to the brief |
| TRA-03 | Pass | Output is code the host shows as edits |
| EFF-01 | Pass | 9.4 KB, about 2,300 tokens when loaded (an estimate). The description is about 50 tokens |
| EFF-02 | Pass | Two passes, each bounded |
| USE-01 | Pass | Asks only when the brief lacks the subject, `SKILL.md:13` |
| USE-02 | Concern | Existing UI may be changed beyond the request (1) |
| USE-03 | Concern | Finding 5 |
| MNT-01 | Concern | Owner (Anthropic, in its original repository) and licence (Apache 2.0, `LICENSE.txt`) are clear. No version (6) |
| MNT-02 | Concern | Finding 6 |
| MNT-03 | Pass | Repository updated 2026-12-04. No dead paths or retired models |
| MNT-04 | Pass | Valid frontmatter, and `name` matches the folder. No scripts to test |
