# Skill Inspections

Reports from [`skill-inspector`](../../skill-engineering-agents-store/skill-inspector/agent.md) on AI skills, from this library and elsewhere. Read one before you try a skill, to see what it does, what it can reach, and what to watch for.

**An inspection isn't an approval.** Nothing is run, so a report can't show how a skill behaves in use. Each one covers only the version listed. If yours is different, inspect it again.

| Skill | Verdict | Version inspected | Date | Report |
|---|---|---|---|---|
| [graphify](https://github.com/Graphify-Labs/graphify) | **Fix before use** | 0.9.129, commit `10e7522` | 2026-12-11 | [Report](graphify-skill-inspection.md) (shortened) |
| [conversational-agent-integrator](../../feature-agents-store/conversational-agent-integrator/agent.md) | **Usable with care** | Commit `292facf` | 2026-12-10 | [Report](conversational-agent-integrator-skill-inspection.md) |

## What the verdicts mean

| Verdict | Meaning |
|---|---|
| **Do not use** | At least one Critical finding |
| **Fix before use** | At least one High finding |
| **Inconclusive** | Nothing Critical or High found, but something important couldn't be checked |
| **Usable with care** | Nothing Critical or High found, but there are Medium findings, or some checks are incomplete |
| **Healthy** | No significant issues found |

## Adding a report

1. Run `skill-inspector`, and save its report here.
2. If it has unfixed Critical or High findings in someone else's skill, tell the maintainers privately first. Leave out details that would help an attacker.
3. Remove personal details, client names, and local paths.
4. Add a row to the table above.
