---
name: epic-test-plan
description: >-
  Create the QA documentation set for a whole epic from a tracker ticket, an attached file, pasted requirement text or a meeting transcript: a requirements baseline, a spec-quality gate and risk-based QA level recommendation, a scope mindmap, test cases, a detailed QA estimate, a test plan, an impact analysis and a QA review summary. Also handles estimate-only runs and, on request, a plain-language client estimate justification. Works from the requirement only, without reading the codebase. For code-grounded test cases for a single feature spec or diff, use test-case-generator; for a branch with no spec, use test-cases-from-code.
autonomy: medium
human-judgement: high
tools:
  - Read
  - Write
  - Glob
  # Optional: only for a Jira ticket URL as input (needs an Atlassian MCP server)
  - getJiraIssue
  - searchJiraIssuesUsingJql
---

# Epic Test Plan & Test Cases

Generate complete QA documentation for an epic: a folder under `tests/features/<Epic-ID>/qa-artifacts/`, a requirements baseline, a QA level assessment (a spec-quality gate plus a risk analysis that recommends one of three QA levels, defined in `ref-qa-level-assessment.md`), a scope mindmap, test cases, a detailed QA estimate, a test plan, an impact analysis and a QA review summary.

**Default output is markdown** plus two HTML-only deliverables (`test-mindmap.html`, `qa-review-summary.html`). HTML renderings of the markdown artifacts are **generated only when the user asks**. Detailed templates, tables and specs live in the `ref-*.md` files beside this one; each step names the reference to **read before producing that artifact**. When this skill is served over MCP, those files are appended below this one in alphabetical order, each starting with its own `#` heading; when it runs from a checkout, read them from this folder.

## When to use

- The user provides an epic requirement or ticket and asks for a test plan, test cases, a QA level assessment, an impact analysis or the full QA documentation set.
- The user asks to "estimate QA effort", for a "QA estimation for ABC-123", or to refresh an estimate (estimate-only run, see Step 6).
- The user asks to "justify this estimate to the client" or for a "testing estimate justification" (client estimate, Step 6b).

Output files, all in `tests/features/<Epic-ID>/qa-artifacts/`: `requirements.md`, `meeting-transcript.md` (transcript input only), `qa-level-assessment.md`, `test-mindmap.html`, `test-cases.md`, `qa-estimate.md`, `test-plan.md`, `impact-analysis.md`, `qa-review-summary.html`.

---

## Inputs

The requirement may arrive in four forms:

1. **Tracker ticket URL** (for example Jira). For Jira, fetch the full epic with the optional Atlassian MCP tools (`getJiraIssue`, plus `searchJiraIssuesUsingJql` for child issues): epic ID, title, description, acceptance criteria, all child issues with their own descriptions and ACs, attachments and linked issues. If no tool for the tracker is connected, say so and ask the user to paste or attach the epic (form 2 or 3). Never reconstruct it from the ticket key or title.
2. **Attached file** (md, txt, pdf). Read the file completely before proceeding. `Read` cannot parse `.docx`: for a Word file, ask the user to paste the text or export it to PDF.
3. **Pasted requirement text.** Use it exactly as provided.
4. **Meeting transcript / recording text.** Before saving anything, warn the user that transcripts often contain names, customer details and off-topic remarks, and that the file will be saved inside the repository where it is easy to commit. Recommend removing sensitive content first and keeping the file out of git (for example via `.gitignore`). Then save it verbatim as `meeting-transcript.md`; `requirements.md` is *derived* from it (see Step 2).

Also needed: an **Epic ID** and an **Epic title**. The ID is a ticket or epic key from any tracker (e.g. `ABC-123`), or an ID the user provides when there is no ticket. Derive both from the URL or content; ask only if they cannot be determined. Do **not** take requirement content from unrelated project folders or documentation files unless the user explicitly points to them. A design document is used only when the user supplies one (see Step 6).

---

## Step 0 — Agree the scope

Before writing anything, confirm with the user, in one short message:

- the **epic ID and title** (derived from the input where possible);
- the **input** you will treat as the requirement, and anything you were given that you will *not* use (for example unrelated project docs);
- the **mode**: the full documentation set, an estimate-only run (Step 6), or a client estimate justification (Step 6b, which needs an internal estimate first);
- the **output folder** `tests/features/<Epic-ID>/qa-artifacts/`, and for a client estimate where it should be saved.

Ask only about what is missing or ambiguous; if everything is clear from the request, state your understanding in one or two lines and continue. If the input is contradictory (for example two different epic IDs), ask before going further.

---

## Step 1 — Create or check the epic folder

The folder is `tests/features/<Epic-ID>/qa-artifacts/` (e.g. `tests/features/ABC-123/qa-artifacts/`). Its name uses **only the epic ID**; the epic title appears inside the documents, not in the path.

**Check first.** Use `Glob` to see whether the folder already exists and what it holds.

- **Folder does not exist:** create it and continue.
- **Folder exists and holds files:** list them and ask the user whether to **update** the existing set, **overwrite** it, or **stop**. Do not write anything until they answer. (An estimate-only run or a client estimate is already a limited update: confirm that in Step 0 instead of asking again; see `ref-qa-estimate.md`.)
  - **Update:** keep `requirements.md` (and `meeting-transcript.md`) as they are. Change the other artifacts in place, keep manual edits where they still apply, and **keep existing TC IDs**: never renumber them. A merged or removed case keeps its ID marked as retired, and new cases get the next free number. If the requirement itself has changed, ask the user before replacing the baseline, then save the new version as `requirements.md` and keep the old one as `requirements-<date>.md`.
  - **Overwrite:** regenerate everything from Step 2.

---

## Step 2 — Create `requirements.md`

Save the raw requirement content as `requirements.md`. **Preserve the exact source content: do NOT summarize, rewrite, paraphrase or interpret it.** Include everything retrieved or provided: epic ID and name, full description (verbatim), all acceptance criteria (verbatim), every child issue with its own description and ACs, attachments and external references, and linked issues, labels and metadata. Add a heading `# <Epic-ID> — <Epic Title>` if none is present.

**Purpose:** this file is the traceability baseline. Every QA artifact is derived from it, and it is not changed afterwards (Step 1 covers what happens on a second run).

**Transcript input (form 4):** the verbatim baseline is `meeting-transcript.md`, saved exactly as provided after the privacy warning. `requirements.md` is then *derived* from it: description, the ACs the transcript actually states, roles, open points. **Do not invent**: anything the transcript doesn't support goes under `## Open points from transcript`, never into the ACs. The derived file opens with the banner:
`> **DERIVED DOCUMENT** — generated from meeting-transcript.md; NOT yet reviewed by PO/dev. Treat as provisional until reviewed.`
Derived specs often get a Weak or Fail at the Step 3a gate. That is the gate doing its job, not a reason to pad the derivation.

---

## Step 3 — Analyze the requirement

Read `requirements.md` in full and extract: functional requirements, acceptance criteria (numbered), user roles, workflows, business rules, dependencies, assumptions, risks, requirement gaps, missing information and clarification questions. Document gaps and open questions rather than assuming answers. This extraction drives all artifacts and is the direct input to the gate in Step 3a.

---

## Step 3a — Spec-Quality Gate (blocking)

Runs before any other QA artifact is generated. Evidence comes ONLY from `requirements.md`. Rate the six checks SQ-1…SQ-6 (clear description, testable ACs, roles identified, NFRs addressed, no contradictions, scope boundaries) as **Pass / Weak / Fail**, using the Pass, Weak and Fail definitions for each check in **`ref-qa-level-assessment.md`**. The gate result becomes **Section 1 of `qa-level-assessment.md`**.

Verdict:

- **PASS**: all six checks Pass.
- **PASS WITH WARNINGS**: 1–2 checks Weak, none Fail. Continue; the warnings carry into Section 1 and the quality gate strip.
- **FAIL**: any check Fail, **or** 3 or more checks Weak.

**On FAIL:** write `qa-level-assessment.md` with only Section 1 plus plain-language clarification questions (per the reference), report the verdict and questions to the user, and **STOP: do not run Steps 3b–9.** Continue only on an explicit user override, and record the override in Section 1 and the gate strip.

---

## Step 3b — QA Level Assessment (`qa-level-assessment.md`)

Recommend **Developer Testing (candidate only) / Focused QA / Full QA** (levels defined in the reference). Evidence ONLY from `requirements.md`: every finding cites an AC number, a ticket key (tracker input) or a quoted sentence. Pasted, file and transcript input has no ticket keys, so cite AC numbers or quoted text. Anything unstated is **Unknown**, never inferred from the codebase or other projects. The output is a recommendation for dev and QA to review; **the final QA level decision always rests with QA.**

**Read `ref-qa-level-assessment.md` before writing.** It holds the level definitions, the document structure (5 sections), the Layer-1 technical signals (T-1…T-8), the Layer-2 business impact factors (B-1…B-10) with their rating disciplines, and the decision rules. Non-negotiables:

- Compliance = High **or** Revenue/financial = High → always **Full QA** plus the flag "security & compliance testing required and must be thorough".
- 3 or more Unknown Layer-1 signals → raise the outcome one level and explain why in plain words.
- The document is written for humans: explain every mechanic where it appears, never print internal rule labels (R0, R-U, "fired"), and write the decision section as prose, not a rule table.
- Developer Testing is only ever a **candidate**.

---

## Step 4 — Build the scope mindmap (`test-mindmap.html`)

Create `test-mindmap.html`: a standalone, self-contained, **interactive HTML mindmap** of the epic. Root (epic ID + title) → Level 1 (feature areas) → Level 2 (applicable test types) → Level 3 (scenario groups). Dark theme, collapsible branches, colour-coded badge pills and a legend; full content and style spec in **`ref-html-specs.md`**. The Level-1 feature areas are the areas used in the per-area execution estimate (Step 6), so the estimate can be traced to the mindmap.

---

## Step 5 — Write `test-cases.md`

**Every acceptance criterion must map to at least one test case.** **Read `ref-test-cases.md` before writing.** It holds the document structure, the 14-column case format with column definitions, the mandatory coverage checklists (functional / UI / field-and-form validation / non-functional when relevant), the design techniques, the happy-path rules, the de-duplication criteria and the traceability matrix format. Non-negotiables:

- Derive cases with formal black-box techniques (EP, BVA, Decision Table, State Transition, Pairwise, Negative/Error Guessing). Ad-hoc cases that ignore boundaries or rule combinations are a design gap.
- **Mark the happy paths:** prefix each feature area's primary success flow with `⭐ HP` (with variant letters when consolidated; never negative, edge or boundary variants) and write the `## Happy-Path Automation Candidates` section: self-contained ordered flows, linked both ways to the `TC-###` cases. This is the automation backlog for whoever automates later.
- **Run the mandatory de-duplication pass:** cases with the same technique, the same input class or boundary and the same expected outcome merge into one. Distinct boundaries and genuinely different role, type or state behaviour are **not** duplicates. State in the Test Scope Summary that the pass was applied.
- End with the **Requirement Traceability Matrix**: every AC from `requirements.md` appears; any without a test case is flagged `⚠ Not covered` with a reason.

---

## Step 6 — Write `qa-estimate.md`

The **internal estimate**: the real number and the negotiation floor (audience: QA lead, tech lead, PO). It runs after the mindmap and test cases because it uses both: the feature areas come from `test-mindmap.html`, and the case count and the `⭐ HP` flows for the optional automation line come from `test-cases.md`. **Read `ref-qa-estimate.md` before writing.** It holds the document structure, the grounding rules and the reconciliation rules. Method: five components (requirement reference, test design, per-area execution, cross-cutting work, buffer) plus the optional automation line, in **hours**, uncapped, sized bottom-up by risk, never shaved or padded by percentage (component definitions and risk axes: `ref-test-plan-template.md` §11). Ground every scope claim in `requirements.md`, plus a design document only if the user supplied one. Do the arithmetic: subtotals and the total must reconcile.

**Estimate-only runs** (the user asks only for an estimate or a refresh): follow the estimate-only procedure in `ref-qa-estimate.md`. It covers both an existing epic folder and a missing one, and says which files are created and that the Step 3a gate still runs.

---

## Step 6b — Client estimate justification (on request only)

Produce it **only when the user asks** to justify the estimate to the client ("justify this estimate to the client", "testing estimate justification", defending QA hours at a scope or sign-off meeting). It is `qa-estimate.md` grouped into a few plain-language categories. **Never invent a number for the client directly**: the client document is always derived from an internal estimate that exists first. **Every cut is made by naming an item**, never by shaving percentages, and every cut is logged in the risk-transfer register (section 6 of `qa-estimate.md`) **and** shown in plain language in the client document's "Assumptions and what is not covered" section, so the client can see and accept each risk.

**Read `ref-client-estimate.md` before writing** (grouping, format and language rules, and the checklist to run before handing it over). The client document goes wherever the user asks (typically a local folder such as Downloads) and is **not committed to a repo by default**.

---

## Step 7 — Write `test-plan.md`

Create `test-plan.md` from the template in **`ref-test-plan-template.md`** (sections 1–12: overview + QA level, scope-mindmap link, objective, scope, approach, environments, entry/exit criteria, risks, deliverables, QA estimate, references). It is written last among the planning artifacts because Section 2 links the mindmap (Step 4) and Section 11 copies the tables from `qa-estimate.md` (Step 6); the numbers must be **identical**. Keep the plan concise, one to two pages. Every testing type listed must be justified by the requirement: remove types that don't apply rather than writing placeholder content. Environments, browsers and resolutions come only from the requirement or the user; otherwise write "Not stated: confirm with the team". Include the automation exit gate **only when the automation line is in the estimate total** (see the template).

---

## Step 8 — Write `impact-analysis.md`

Create `impact-analysis.md` in the epic folder. It is written from the requirement alone, so it must not guess what the code touches.

**Grounding rule (same as Step 3b):** every row cites its evidence, as an AC number, a ticket key or a quoted sentence from `requirements.md`. Where the requirement doesn't say (which existing features are at regression risk, which data entities change, what reporting is affected), write the row as **"Unknown: confirm with dev"** instead of guessing. Never infer from the codebase or other projects.

```markdown
# <Epic-ID> — Impact Analysis

**Epic:** <Epic Title>
**Date:** <today's date>

> Written from `requirements.md` only, without looking at the code. Rows marked
> "Unknown: confirm with dev" need a developer to confirm before they are used for
> regression planning.

## 1. Functional Impact
(table: Feature / Module | Change Type | Description | Evidence)

## 2. User Impact
(table: User Role | Affected Workflow | Nature of Change | Evidence)

## 3. Regression Impact
(table: Existing Feature | Risk Level | Reason | Regression Priority | Evidence)

## 4. Data Impact
(table: Data Entity | Change | Validation Impact | Reporting Impact | Evidence)

## 5. Integration Impact
(table: System / API / Service | Dependency Type | Impact | Evidence)

## 6. Risk Assessment
(table: Risk | Category | Likelihood | Impact | Severity | Mitigation | Evidence)

Risk severity levels: High | Medium | Low
```

---

## Step 9 — Write `qa-review-summary.html`

Generate `qa-review-summary.html`: a standalone HTML summary document (no markdown version) with the recommended-QA-level badge in the hero header. Contents (12 sections: overview, QA level + quality gate strip, scope, test case summary, functional/non-functional coverage, regression impact, traceability, gaps, clarification points, risks, recommendations) and KPI cards: **`ref-html-specs.md`**. The recommendations must point explicitly at the Happy-Path Automation Candidates section of `test-cases.md` as the automation backlog.

---

## Step 10 — Verify and report

What to check depends on how the run ended:

- **Gate FAIL (not overridden):** only `requirements.md` (plus `meeting-transcript.md`) and `qa-level-assessment.md` with Section 1 exist. Report the verdict and the clarification questions, and say that no other artifacts were produced.
- **Estimate-only run:** report which files were created or refreshed (`qa-estimate.md`, and `test-plan.md` Section 11 if it exists), the gate verdict if it ran, and the estimate lines of the summary below.
- **Client estimate:** report where the document was saved, its total, and the number of cuts listed in "Assumptions and what is not covered".
- **Full run:** the checks below.

For a full run, confirm the folder contains **at least** the eight expected files (nine when the input was a transcript). Epic folders may also hold the on-request HTML renderings (`qa-level-assessment.html`, `test-plan.html`, `qa-estimate.html`, `test-cases.html`, `impact-analysis.html`):

```
tests/features/<Epic-ID>/qa-artifacts/
├── requirements.md            ← exact source content, the traceability baseline
├── meeting-transcript.md      ← only for transcript input; verbatim source
├── qa-level-assessment.md     ← spec-quality gate + QA level recommendation
├── test-mindmap.html          ← interactive scope mindmap; basis for the estimate
├── test-cases.md
├── qa-estimate.md             ← detailed uncapped estimate; matches test-plan §11
├── test-plan.md
├── impact-analysis.md
└── qa-review-summary.html
```

Finish with a short summary:

- Epic ID and title
- Folder path, and whether this was a new set, an update or an overwrite
- Spec-quality gate verdict (and whether it was overridden)
- Recommended QA level + the one-line reason
- QA estimate: total hours, buffer %, and the optional automation hours (marked as not included unless pulled into scope)
- Test case counts: total / functional / UI / validation / non-functional / P0
- AC traceability: covered / uncovered
- Requirement gaps identified (count and brief list)
- Open clarification questions (count and brief list)
- Impact-analysis rows marked "Unknown: confirm with dev" (count)
- Any assumptions made that the user should confirm

---

## What this skill does not do

- It does not write, run or scaffold automated tests. The Happy-Path Automation Candidates section is a backlog for whoever automates them.
- It does not read or trace the codebase; every finding comes from `requirements.md` (plus a design document the user supplies).
- It does not change anything in Jira or any other external system, and it does not commit the artifacts it writes.
- It writes only inside `tests/features/<Epic-ID>/qa-artifacts/`, except the on-request client estimate, which goes wherever the user asks.
- It does not overwrite an existing epic folder without asking (Step 1).

---

## General rules

- The QA level never reduces artifact depth: all artifacts are always generated in full regardless of level.
- **Markdown by default.** HTML renderings of the markdown artifacts are generated only when the user asks (specs: `ref-html-specs.md`). `test-mindmap.html` and `qa-review-summary.html` are HTML-only deliverables and are always produced.
- Avoid generic test cases: steps and expected results must be specific to this epic's data, roles and flows.
- Flag unclear requirements in the traceability matrix and QA review summary; state assumptions explicitly in the review summary and impact analysis.
- Consider every user role for every feature: behaviour that differs per role gets its own case.
- Consider regression impact for every change, but name an existing feature only when the requirement supports it; otherwise mark it "Unknown: confirm with dev".
- Prioritise meaningful coverage over volume: one precise P0 test case is worth more than five vague P2 cases.
