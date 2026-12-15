# Skill Inspections

Reports from [`skill-inspector`](../../skill-engineering-agents-store/skill-inspector/agent.md) on AI skills, from this library and elsewhere. Read one before you try a skill, to see what it does, what it can reach, and what to watch for. Each report also says whether the skill comes from this library or a third party.

**An inspection isn't an approval.** Nothing is run, so a report can't show how a skill behaves in use. Each one covers only the version listed. If yours is different, inspect it again.

When you share these, call them **inspected skills**, with their verdict and version, not "verified", "approved", or "safe" skills. A skill from this library can still have findings.

| Skill | Source | Verdict | Version inspected | Date | Report |
|---|---|---|---|---|---|
| [deployment-architect](../../architect-agents-store/deployment-architect/agent.md) | ide-expert-agents | **Usable with care** | Commit `ceaf76d` | 2026-12-15 | [Report](deployment-architect-skill-inspection.md) |
| [aca-sandboxes](https://github.com/microsoft/azure-container-apps/blob/fd3ffe3bfbcd748820562f09e82dd8e22df28b17/plugin/skills/aca-sandboxes/SKILL.md) | Third party | **Usable with care** | 0.0.5-beta, commit `fd3ffe3` | 2026-12-14 | [Report](aca-sandboxes-skill-inspection.md) |
| [frontend-design](https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md) | Third party | **Usable with care** | Commit `c82f95b` | 2026-12-14 | [Report](frontend-design-skill-inspection.md) |
| [mcp-security-audit](https://github.com/qianniuspace/mcp-security-audit) | Third party | **Usable with care** | 1.0.4, commit `f8caea6` | 2026-12-14 | [Report](mcp-security-audit-skill-inspection.md) |
| [graphify](https://github.com/Graphify-Labs/graphify) | Third party | **Fix before use** | 0.9.129, commit `10e7522` | 2026-12-11 | [Report](graphify-skill-inspection.md) (shortened) |
| [conversational-agent-integrator](../../feature-agents-store/conversational-agent-integrator/agent.md) | ide-expert-agents | **Usable with care** | Commit `292facf` | 2026-12-10 | [Report](conversational-agent-integrator-skill-inspection.md) |

## Sources

| Source | Meaning |
|---|---|
| **ide-expert-agents** | From this library's repository, unchanged |
| **ide-expert-agents (modified)** | From this library, but changed, such as by `skill-localizer` |
| **Third party** | From anyone else, including forks of this library |
| **Unknown** | Where it came from couldn't be confirmed |

The source says where a skill comes from, not whether it's safe. Check the verdict too.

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
2. If it has unfixed Critical or High findings in someone else's skill, leave out details that would help an attacker. Consider telling the maintainers privately.
3. Remove personal details, client names, and local paths.
4. Add a row to the table above, with the source from the report.

## Human notes and testimonials

Each report ends with a section for people, not the inspector. Add to it with a pull request. When `skill-inspector` inspects a skill again, it keeps this section as it is.

- **Inspection notes** are for anyone who checks a skill themselves: a manual review, a test run, or a disagreement with a finding. Say what you did, what you found, and the evidence, such as a file and line.
- **Testimonials** are for anyone who has used the skill: what you used it for and how it went, good or bad.

For both:

- **Give the version** you checked or used. A note about an older version can mislead readers of a newer report.
- **Write about your own experience.** Don't call a skill "safe", "verified", or "approved".
- **Name yourself only if you want to.** A role, such as "Developer", is enough. Don't name clients, and don't include personal or confidential details.
- **Leave out details that would help an attacker** exploit an unfixed issue. Say that you found one, and consider telling the maintainers privately.
- **Notes don't change the verdict.** If a finding is wrong, add an inspection note with the evidence and ask a maintainer to inspect the skill again.
- **Replace the `_None yet._` row** with your first entry, and add new rows at the bottom.
- **Maintainers review each entry**, and may decline promotional, unverifiable, or off-topic ones.
- **To remove your entry,** open a pull request or ask a maintainer. It will be taken out.
