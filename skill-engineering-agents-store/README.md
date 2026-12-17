# Skill Engineering Agents Store

Agents that work on AI skills and agents themselves: inspecting what a skill does, what it can reach, and whether it is healthy enough to use, and localizing a skill to fit the project it is used in.

All agents in this store are served via the repository's MCP server. See [mcp-server/README.md](../mcp-server/README.md) for setup instructions.

---

## Available Agents

<!-- generated:agents:start — edit catalog.json or runbooks/*.md, then run `npm run docs` in mcp-server/ -->
| Agent | Prompt name | Autonomy | Human judgement | When to use |
|---|---|---|---|---|
| **Skill Inspector** | `skill-inspector` | High | Medium | Before installing, adopting, or publishing an AI skill or agent, or when someone asks what one does or connects to — takes a local copy, a GitHub or other Git repository, or a link to a skill file, explains it in plain language, then checks security, privacy, every endpoint and external system it can interact with, tools and permissions, reliability, transparency, efficiency, usability, and maintenance. Produces a report with a verdict, an endpoint register, data flows, evidence, and prioritised fixes, says whether the skill comes from ide-expert-agents or a third party, and leaves a section where people add their own inspection notes and testimonials. Read-only; never runs the skill or contacts its endpoints, and downloads a remote skill only to a temporary folder. For an application built with agents, use `agentic-ai-reviewer` |
| **Skill Comparator** | `skill-comparator` | High | Medium | When you have your own skill or agent and want to know how it measures up to one from this library, or are deciding whether to keep it or switch — compares it with a reference skill you name, or suggests the closest ones, by static rubric, an optional walk-through of agreed scenarios, or outputs from runs you make yourself. Writes a dated report that states the method and gives a scorecard on ten dimensions, a coverage matrix of what the reference does that yours does and doesn't, your skill's strong points and weak points with evidence, and prioritised fixes. Read-only on both skills; never runs either. To check whether a skill is safe to use, run `skill-inspector`; to fit one to your project, run `skill-localizer` |
| **Skill Localizer** | `skill-localizer` | Medium | Medium | After installing a generic skill or agent in a project, or when someone asks to customize one for their project — analyses the project's code, documents, and configuration, asks only what it can't find, then edits the skill to use the project's own paths, commands, stack, terms, and conventions. Adds `-localized` to the skill's name, stamps it with the date, time, and person who localized it, and lists any manual cleanup. Edits only the skill and references to its name, after approval, and never weakens its safeguards. To check whether a skill is safe to use, run `skill-inspector` first |
<!-- generated:agents:end -->

---

## Adding an agent

1. Create a folder here with an `agent.md` file, starting from [templates/AGENT_TEMPLATE.md](../templates/AGENT_TEMPLATE.md). It needs `name` (equal to the folder name) and `description` in YAML frontmatter.
2. Rebuild the MCP server (`npm run build` in `mcp-server/`).
3. Add the agent to [catalog.json](../catalog.json) under this store, with a display `title` and `whenToUse` text, then run `npm run docs` in `mcp-server/` to regenerate the table above. Don't edit the table by hand.
4. The agent appears automatically on the next server restart.
