# `test-cases.md` — full spec (Step 5)

**Every acceptance criterion must map to at least one test case.**

## Structure

```markdown
# <Epic-ID> — Test Cases

**Epic:** <Epic Title>

## Test Scope Summary
(brief recap: what is covered, what is not)

## Functional Test Cases
### <Area 1>
### <Area 2>
...

## UI Test Cases

## Field & Form Validation Test Cases

## Non-Functional Test Cases
(include only when relevant to this epic)
### Security / Access Control
### Performance
### Accessibility
### Reliability / Error Handling
### Compatibility

## Happy-Path Automation Candidates
(the automation backlog — one row per end-to-end happy-path flow; see "Happy-path identification" below)

## Requirement Traceability Matrix
(see Section below)
```

## Test case format

Each test case is a table row with these columns:

| TC ID | Test Case Title | Req Ref | AC Ref | Module / Feature | User Role | Test Type | Priority | Preconditions | Test Data | Steps | Expected Result | Regression Impact | Execution Type |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

Column definitions:

- **TC ID** — `TC-001`, `TC-002`, … sequential across the whole file. The same `TC-###` form is used everywhere: case rows, the Happy-Path Automation Candidates and the traceability matrix. The file's own title carries the epic ID.
- **Test Case Title** — a short, specific title for the case. **Prefix happy-path cases with `⭐ HP`** (see "Happy-path identification" below); when the case is a consolidated parent and only some variants are the happy path, name them — e.g. `⭐ HP(a,c) Create order → pay → confirm`.
- **Req Ref** — the requirement or story this case covers: its ticket key for tracker input (e.g. `ABC-123`), otherwise the epic ID or the requirement section
- **AC Ref** — the specific acceptance criterion number (e.g. `AC-3`)
- **Module / Feature** — the UI section or API area being tested
- **User Role** — the role executing the test
- **Test Type** — Functional | UI | Validation | Integration | Regression | Security | Performance | Accessibility | Exploratory
- **Priority** — P0 (critical / blocker), P1 (important), P2 (nice to have)
- **Preconditions** — what must be true before the test starts
- **Test Data** — specific values, accounts, or states needed. Designed input values (e.g. a 51-character name for a max-length boundary) are fine. Real accounts, URLs and environment names come only from the requirement or the user; otherwise use a placeholder such as `<admin user>`.
- **Steps** — numbered, concrete enough for another tester to execute without extra context
- **Expected Result** — observable, verifiable outcome
- **Regression Impact** — None | Low | Medium | High (and which area)
- **Execution Type** — Manual | Exploratory | Regression

## Functional coverage (mandatory)

- Positive scenarios (happy path per role)
- Negative scenarios (invalid input, missing data, wrong permissions)
- Business rules and constraints
- Role-based access (one test per relevant role where behaviour differs)
- Permission boundaries
- Error handling (API failures, validation errors, empty states)

## Happy-path identification & automation candidates (mandatory)

Happy paths are usually the first flows to automate. This step makes them explicit and hands them to whoever automates later. The skill itself does not write automation.

**What is a happy path:** the **primary success scenario** of a feature/flow — valid data, an authorised role, no errors — one per feature area, per role and per product variant or branch where behaviour genuinely differs. Negative, edge, boundary, and error variants are **never** marked as happy paths.

**Mark them inline:** prefix the happy-path case's **Test Case Title** with `⭐ HP`. With per-variant precision — when a consolidated parent bundles the happy path with negative/edge variants, name only the happy variant letters, e.g. `⭐ HP(a) …`. The marker flags the row; the flows section (below) carries the automatable detail.

**Emit a `## Happy-Path Automation Candidates` section** (placed just before the Requirement Traceability Matrix). It lists each happy path as a **self-contained, ordered end-to-end flow** that can be handed directly to a browser-automation tool (e.g. Playwright) or an automation engineer without extra context. One row per flow, with these columns:

| Column | Content |
|---|---|
| Flow ID | `HP-01`, `HP-02`, … |
| Covers | the `TC-###` (+ variant letters) the flow chains — the doc↔code back-reference |
| User Role | the role that runs it |
| Entry Point | the screen, page or API where the flow starts, named as the requirement names it. Give a URL only if the requirement or the user states it; never invent one |
| Steps | ordered, self-contained steps — enough to drive without extra context |
| Expected End State | final observable state (what the user sees, a status, a message or saved data), as the requirement describes it |
| Suggested Tag(s) | tags from the team's own tag set if the user gives one; otherwise example tags such as `@smoke` (primary success / build check), `@critical` (business-critical) and `@regression` (full suite) |
| Suggested Spec Path | a suggested location for the automated test. Example for Playwright with TypeScript: `tests/<Epic-ID>-<slug>/<flow>.spec.ts` |
| Suggested Naming | a suggested test name. Example for Playwright with TypeScript: `test.describe.serial('[<Epic-ID>]: <flow> — happy path', { tag: [...] })`, with per-step `test('<HP-ID>-NN: …')` |

Rules:
- Every `⭐ HP` case must be covered by at least one flow, and every flow's **Covers** must reference real `TC-###`/variant letters (linked both ways, no dangling references).
- The tag, spec path and naming columns are **suggestions for whoever automates later**, shown here in a Playwright + TypeScript form as an example only. This skill does not read the codebase, so it cannot know the automation repo's conventions; the person automating should match that repo's framework, naming, tag set and existing page objects or helpers.
- Flows are the **automation backlog**: ordered and independent enough that each can become one automated test or test group.

## UI coverage (mandatory)

- Field visibility and labels
- Button states (enabled, disabled, loading)
- Navigation and routing
- User-facing messages (success, error, warning, info)
- Loading states
- Empty states
- Responsive behaviour where the requirement implies it

## Field and form validation (mandatory where forms exist)

Apply these checks per field where applicable:

- Mandatory vs optional
- Data format (email, phone, date, numeric)
- Min / max length
- Allowed and disallowed values
- Character restrictions
- Default values
- Error message content and placement

## Test design techniques (mandatory design discipline)

Cases must be **derived using formal black-box techniques**, not written ad hoc. Before writing cases for an area, decide which of these apply and design accordingly (a technique need not be printed in the table, but the resulting cases must reflect it):

- **Equivalence Partitioning (EP)** — for any input with distinct valid/invalid classes, test one representative per class (not many values from the same class).
- **Boundary Value Analysis (BVA)** — for any ordered range (length, number, date, quantity, duration, time windows), test just-below / on / just-above each edge (min−1, min, min+1; max−1, max, max+1).
- **Decision Table** — when several conditions combine into different outcomes (eligibility, access, pricing, flow-by-type), build the condition/action table and cover each surviving rule — including the negative/"no action" rule teams forget.
- **State Transition** — for any lifecycle/workflow (draft→submitted→approved→closed, order→paid→refunded), test each valid transition once **and** confirm invalid transitions are blocked.
- **Pairwise / Combinatorial** — when several independent options/toggles interact (config matrices, feature flags, filter combinations), cover every value-pair rather than the full cross-product.
- **Negative / Error Guessing** — always layered on: empty/whitespace, wrong type, over-length, special chars, injection probes, double-submit, back/refresh mid-flow, stale/forged tokens.

For each feature area, EP + BVA + Negative apply almost always; add Decision Table / State Transition / Pairwise wherever the area's logic, workflow, or option-matrix warrants it. An input range with no boundary case, or a multi-condition rule with no decision-table coverage, is a design gap.

## Non-functional coverage (include only when relevant)

Security: authentication, authorisation, direct-URL bypass, sensitive data exposure.
Performance: response time under load, large dataset handling.
Accessibility: keyboard navigation, ARIA labels, screen reader usability.
Data integrity: consistency across save/retrieve cycles, reporting accuracy.
Reliability: behaviour under network failure, retry handling.

## De-duplication & redundancy pass (mandatory)

Before finalizing `test-cases.md`, review the whole set and remove redundant cases. A case is **redundant** — and must be merged into the stronger one, not kept — when it shares **all** of:

- the same **design technique** (e.g. both are BVA), **and**
- the same **input equivalence class or boundary** (e.g. both assert "duration = max is accepted"), **and**
- the same **expected outcome**.

Rules:

- Two cases that test the *same rule / same boundary / same class* are one case — keep the clearest, delete the rest. (E.g. "duration = exactly max → accepted" written twice is one case; "name = 1 char → blocked" written twice is one case.)
- Distinct boundaries are **not** duplicates: just-below, on, and just-above an edge are three separate legitimate cases — do not collapse them.
- Different roles, product variants, or payment states with genuinely different expected behaviour are **not** duplicates.
- Prefer merging into the case with the more precise steps/data. **On a first run**, renumber after merging so `TC` IDs stay sequential with no gaps. **On an update run** (SKILL.md Step 1), never renumber: other documents and people may already link to these IDs. Mark a merged or removed case as retired (keep its ID, with "Retired: merged into TC-###") and give new cases the next free number.
- Redundancy is judged by *behaviour and technique*, not wording — two cases phrased differently that assert the same class+outcome are still duplicates.

State in the Test Scope Summary that this pass was applied.

## Requirement Traceability Matrix

At the end of `test-cases.md`, add a traceability section:

```markdown
## Requirement Traceability Matrix

| Req / AC Reference | Acceptance Criterion Summary | Test Case IDs | Coverage Status |
|---|---|---|---|
| ABC-123 AC-1 | <AC text summary> | TC-001, TC-002 | Covered |
| ABC-123 AC-2 | <AC text summary> | — | ⚠ Not covered |
```

Every AC from `requirements.md` must appear in this table. Flag any with no test case as `⚠ Not covered` and note why (out of scope, requires clarification, etc.).

`test-cases.html` is generated on request only — spec in `ref-html-specs.md`.
