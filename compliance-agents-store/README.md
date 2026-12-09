# Compliance Agents Store

Agents for AI governance, data protection / privacy, regulatory fitness, and control assessment.

All agents in this store are served via the repository's MCP server. See [mcp-server/README.md](../mcp-server/README.md) for setup instructions.

---

## Available Agents

<!-- generated:agents:start — edit catalog.json or runbooks/*.md, then run `npm run docs` in mcp-server/ -->
| Agent | Prompt name | Autonomy | Human judgement | When to use |
|---|---|---|---|---|
| **EU AI Act Controls Reviewer** | `eu-ai-act-controls-reviewer` | High | High | When you want to review an agentic-AI code repository for fitness against the **EU AI Act**, with every requirement cross-mapped to **ISO/IEC 42001** Annex A controls and the **NIST AI RMF** functions. Determines the likely EU AI Act risk tier, assesses each obligation verifiable from code/config/prompts/IaC/CI/tests, flags organisational and legal items for a human, and writes a single Markdown fitness report. Read-only. A control-fitness and gap-analysis aid — not legal advice or a formal conformity assessment |
| **GDPR Controls Reviewer** | `gdpr-controls-reviewer` | High | High | When you want to review a repository that processes personal data — with extra depth for AI/LLM and agentic systems — for fitness against the **EU GDPR**, with every requirement cross-mapped to **ISO/IEC 27701** and the **NIST Privacy Framework**. Builds a personal-data inventory (incl. special-category data and flows to LLM providers and other third parties), determines controller/processor role, assesses data-subject rights, retention, minimisation, privacy by default, security, transfers and automated decision-making from code/config/prompts/IaC/CI/tests, tags each gap with fine tier and exposure, flags organisational and legal items for a human, and writes a single Markdown fitness report. Use before go-live or a DPIA, or when adding an LLM provider or new personal-data flow. Read-only. A control-fitness and gap-analysis aid — not legal advice or a DPIA |
| **Policy and Agreement Advisor** | `policy-and-agreement-advisor` | Medium | High | When an engineer needs to know **which policies and agreements a particular product needs** (privacy policy, cookie policy, terms, EULA, SLA, support agreement, DPA, AI notice and others), to **draft them** for lawyers to complete and approve, or to **review submitted documents** against what the product and team really do. Identify mode gives each document's reason, parties, approver, timing, and the facts and product features engineering must supply. Draft mode writes working drafts from product facts and agreed commitments, showing which were read in the product and which were reported, with numbered questions where a decision or a legal position is needed, and a note under every heading on why it matters and is considered. Review mode reports untrue statements, missing disclosures, promises that can't be kept, inconsistencies, and product work needed, with comments to send back, and re-reviews new versions. For **Norway, the EU, and the EEA**. Recommends other skills the product's facts call for, such as `gdpr-controls-reviewer` for personal data and `eu-ai-act-controls-reviewer` for AI features. Never gives legal advice or writes legal clauses: lawyers, usually the customer's, do that and approve every document |
| **Product Asset Register and Threat Model** | `product-asset-threat-model` | Medium | High | When a product team needs its **ISO 27001** information-asset inventory and threat model. Lists everything the product owns, uses or can reach, rates confidentiality, integrity and availability, and calculates a **P1–P4 tier**; answers the SDLC security checklist from evidence; and threat-models the P3 and P4 assets with **STRIDE**, the **OWASP Top 10 for LLM Applications** and compliance threats, scored likelihood × impact and mapped to **ISO 27001:2022 Annex A**. Every entry traces to evidence or becomes an open question. Writes one Excel workbook from the bundled Product Security Checklist template to a private folder. Read-only on the product. A draft for the security owner, not a certification, audit or penetration test |
<!-- generated:agents:end -->

## Adding an agent

1. Create a folder here with an `agent.md` file, starting from [templates/AGENT_TEMPLATE.md](../templates/AGENT_TEMPLATE.md). It needs `name` (equal to the folder name) and `description` in YAML frontmatter.
2. (Optional) Split the control set into modular `controls-NN-<id>.md` files in the agent folder — they are auto-concatenated into the prompt, so new obligation areas or frameworks are drop-in. Keep authoring templates in a `templates/` subfolder (not concatenated).
3. Rebuild the MCP server (`npm run build` in `mcp-server/`).
4. Add the agent to [catalog.json](../catalog.json) under this store, with a display `title` and `whenToUse` text, then run `npm run docs` in `mcp-server/` to regenerate the table above. Don't edit the table by hand.
5. The agent appears automatically on the next server restart.
