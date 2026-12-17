# Skill Comparisons

Reports from [`skill-comparator`](../../skill-engineering-agents-store/skill-comparator/agent.md), each benchmarking one skill against a reference skill from this library. Read one to see where a skill is stronger than the reference, where it falls short, and what to change.

**A comparison is a structured review, not an independent benchmark.** The comparator and the reference come from the same library, nothing is run by the comparator, and each report covers only the versions and date it lists. It says nothing about whether a skill is safe to use: for that, see [Skill Inspections](../skill-inspections/README.md).

| Candidate | Reference | Method | Scorecard (candidate / reference) | Date | Report |
|---|---|---|---|---|---|
| _None yet._ | | | | | |

## Methods

| Method | What it means |
|---|---|
| **Static rubric** | Both skills' files were read and scored on the same ten dimensions, with a file and line for every score. Always used |
| **Scenario walk-through** | Two to five agreed tasks were traced through each skill's instructions, without running either |
| **Output comparison** | Someone ran each skill in a fresh session on the same task, and the comparator graded the two outputs |

## Adding a report

1. Run `skill-comparator`, and save its report here.
2. Remove personal details, client names, and local paths, and leave out anything confidential about the candidate skill.
3. Add a row to the table above, replacing the `_None yet._` row with the first one.
4. To track progress after fixing a skill, compare it again to the same reference and keep the older report.

## Human notes

Each report ends with a section for people, not the comparator. Add to it with a pull request, for example to disagree with a score and give the evidence. Notes don't change the scores: ask a maintainer to compare again instead. When `skill-comparator` compares the same pair again, it keeps this section as it is.
