# Skill Engineering Agents Store

Agents that work on AI skills and agents themselves, starting with inspection: what a skill does, what it can reach, and whether it is healthy enough to use.

All agents in this store are served via the repository's MCP server. See [mcp-server/README.md](../mcp-server/README.md) for setup instructions.

---

## Available Agents

<!-- generated:agents:start — edit catalog.json or runbooks/*.md, then run `npm run docs` in mcp-server/ -->
| Agent | Prompt name | Autonomy | Human judgement | When to use |
|---|---|---|---|---|
| **Skill Inspector** | `skill-inspector` | High | Medium | Before installing, adopting, or publishing an AI skill or agent, or when someone asks what one does or connects to — explains it in plain language, then checks security, privacy, every endpoint and external system it can interact with, tools and permissions, reliability, transparency, efficiency, usability, and maintenance. Produces a report with a verdict, an endpoint register, data flows, evidence, and prioritised fixes. Read-only; never runs the skill or contacts its endpoints. For an application built with agents, use `agentic-ai-reviewer` |
<!-- generated:agents:end -->

---

## Adding an agent

1. Create a folder here with an `agent.md` file, starting from [templates/AGENT_TEMPLATE.md](../templates/AGENT_TEMPLATE.md). It needs `name` (equal to the folder name) and `description` in YAML frontmatter.
2. Rebuild the MCP server (`npm run build` in `mcp-server/`).
3. Add the agent to [catalog.json](../catalog.json) under this store, with a display `title` and `whenToUse` text, then run `npm run docs` in `mcp-server/` to regenerate the table above. Don't edit the table by hand.
4. The agent appears automatically on the next server restart.
