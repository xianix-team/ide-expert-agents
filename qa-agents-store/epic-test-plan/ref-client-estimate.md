# Client estimate justification — rules (Step 6b, on request only)

The client document is `qa-estimate.md` (the internal estimate) grouped into a few categories that a non-technical client can follow. **Never invent a number for the client directly**: the client document is always derived from an internal estimate that exists first. Short and plain is the goal, but nothing that changes the client's risk may be left out.

## Grouping

- Group the internal estimate rows into **3–5 client categories that fit this epic**. Typical categories are new feature testing, security, data migration (only if the epic has one) and testing of existing features (regression). Use the categories the epic actually needs; don't force a fixed set.
- State depth honestly inside a category ("read-only screens get a light pass").
- Requirement study, test design, environment setup, sign-off evidence and the buffer are included in the category rows rather than listed as their own lines. **Say so in the document** (see Format), so the client knows the hours cover them.

## Cuts

- **Cut by naming items from the internal estimate, never by shaving percentages.**
- Log every cut in the risk-transfer register (section 6 of `qa-estimate.md`): the item, the hours saved and the risk the client takes on by removing it.
- **Show every cut in the client document too**, in the "Assumptions and what is not covered" section, in plain language: what is not tested and what could go wrong as a result. The client can only accept a risk they are shown.

## Format

- Markdown. Title `Testing Estimate Justification — <Epic-ID> (N hours)`.
- One table per category. Column headers: `What we test | Coverage | Hours`. Bold subtotal row per table. Keep tables short; fold small internal activities into broader rows.
- One line under the title: "Category hours include requirement study, test design, environment preparation, re-testing and a buffer of <X>% for defects and blockers."
- End with a short section **"Assumptions and what is not covered"**, as plain-language bullets:
  - every cut from the risk-transfer register, with its risk;
  - the assumptions that the hours depend on (for example the number of testers, or test environments being available);
  - open requirement points that could change the hours, stated as assumptions ("This estimate assumes X; if that changes, the hours change").
- Avoid a story-count column; it invites line-item haggling without adding information.
- The client document goes wherever the user asks (typically a local folder, as `.md` or printed to PDF) and is **not committed to a repo by default**.

## Language rules

- **Plain language.** Any non-technical reader must understand every row. No table or column names, no schema jargon, no internal class names. Write "check that totals match before and after the change", not "reconcile orphaned records"; "users only see their own data", not "row-level access enforcement".
- **The client's own vocabulary is fine** as row labels (their product or module names). Plain language means no *internal* jargon.
- **Only state what `requirements.md` supports.** Don't add reassurances or compliance claims the requirement doesn't back up. If a compliance topic (for example GDPR) is in scope, name it as the requirement does.
- **Clear, not hedged.** Write in a settled tone, without ⚠ markers or scattered caveats in the tables. Uncertainty belongs in the "Assumptions and what is not covered" section, stated once and plainly; it is not removed.
- **Reads as human-written.** No em-dash chains, no parallel triads, no storytelling. Short sentences.
- Precedent incidents (earlier defects that justify the effort) are strong arguments, but they belong in the covering email or the meeting, not in the tables.

## Verify before handing over

- Every subtotal and the grand total reconcile, in both documents, independently.
- The client totals trace back to internal estimate rows plus named cuts in the register: no orphan numbers.
- Every cut in the register appears, with its risk, in "Assumptions and what is not covered".
- Every scope claim matches `requirements.md` (and a design document, if the user supplied one).
- Read your own output for jargon leaks: table names, `_Id`, enum values, internal codenames.
