# `qa-estimate.md` — detailed estimate spec (Step 6)

The detailed estimate behind test-plan Section 11, built with the same method (five components plus the optional automation line, hours, no caps, sized by risk; the method and component definitions are in `ref-test-plan-template.md`, Section 11). This is the **internal estimate**: the real number and the negotiation floor. Audience: QA lead, tech lead, PO. Markdown by default (`qa-estimate.html` only on request; spec in `ref-html-specs.md`).

It is written after `test-mindmap.html` (Step 4) and `test-cases.md` (Step 5): the feature areas come from the mindmap, and the case count and the `⭐ HP` flows for the optional automation line come from the test cases. `test-plan.md` Section 11 is filled in afterwards (Step 7) by copying these tables.

**Ground before writing numbers.** Every scope claim comes from `requirements.md`. Use a design document **only when the user supplies one**: then cross-check every scope claim against its latest decisions, and tell the user (not the document) about any item the design moved out of scope. **Only for tracker input** (for example a Jira URL), also check that the child issues in `requirements.md` still match the tracker, and tell the user about any that were added, removed or moved.

## Estimate-only runs

When the user asks only for a QA estimate (or an estimate refresh), not the full documentation set:

An estimate-only run on an existing folder **is** an update in the sense of SKILL.md Step 1, limited to `qa-estimate.md` and `test-plan.md` Section 11. Say that in the scope agreement (Step 0) instead of asking the update / overwrite / stop question again.

- **Epic folder exists with `test-mindmap.html` and `test-cases.md`:** the gate has already passed (or was overridden), so it does not run again unless `requirements.md` has changed. Take the feature areas from the mindmap and the counts and `⭐ HP` flows from the test cases. Refresh `qa-estimate.md` rather than starting over, then update `test-plan.md` Section 11 if `test-plan.md` exists. Do not regenerate the other artifacts.
- **Epic folder exists but the mindmap or the test cases are missing** (for example an earlier run stopped at a failed gate): keep `requirements.md`, run the Step 3a gate again on it, and continue as in the next bullet from the decomposition onwards.
- **Epic folder does not exist:** run Steps 1–3a. That creates the folder and `requirements.md` (plus `meeting-transcript.md` for transcript input), and the **spec-quality gate still runs**, because an estimate built on a failing spec is not reliable. Write the gate result to `qa-level-assessment.md` (Section 1 only; Sections 2–5 marked "Not assessed: estimate-only run"). On FAIL, stop as usual unless the user overrides. Then split the requirement into feature areas yourself and write `qa-estimate.md`. No other files are created: no mindmap, test cases or test plan, so there is no Section 11 to update. In the **Basis** line write "requirement decomposition (no mindmap or test cases yet)", size the optional automation line from the primary success flow of each feature area, and add to section 5 that the numbers should be revisited once test cases exist.

## Structure

```markdown
# <Epic-ID> — QA Estimate

**Epic:** <Epic Title>
**Date:** <today's date>
**Unit:** hours
**Basis:** scope mindmap (`test-mindmap.html`) + test cases (`test-cases.md`, <N> cases)

## 1. Scope basis
(the feature areas, one line of scope each, and where they came from; name excluded/deferred areas)

## 2. Execution breakdown (per feature area)
(table: Feature Area | Hours, with a bold Execution subtotal row)

## 3. Cross-cutting work
(table: Item | Hours, with a bold Cross-cutting subtotal row)

## 4. Estimate summary
(table: Activity | Basis | Hours: the five components, a bold Total row, then the italicized
optional automation row outside the total)

## 5. Assumptions and exclusions
(resourcing: how many QA people; which environments, product variants or user groups are
covered; deferred stories; whether the optional automation line is in or out; open decisions
that can move the numbers)

## 6. Risk-transfer register
(empty at creation; filled only when a client estimate is produced in Step 6b:
every item cut for the client, by name, with the hours saved and the risk the client takes on
by removing it. Every entry here is also shown in plain language in the client document's
"Assumptions and what is not covered" section.)
```

## Rules

- **Do the arithmetic**: every subtotal and the grand total must reconcile; don't trust the draft.
- The tables in `test-plan.md` Section 11 and this file must show **identical numbers**: they are the same estimate at two levels of detail.
- If the case set in `test-cases.md` changes after estimation, revisit both this file and Section 11.
