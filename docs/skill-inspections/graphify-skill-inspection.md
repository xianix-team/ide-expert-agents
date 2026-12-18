# Skill Inspection — graphify

_Inspected 2026-12-11 by `skill-inspector`. Source: **Third party** (fetched from `github.com/Graphify-Labs/graphify`). Target: https://github.com/Graphify-Labs/graphify, `skills/graphify/` (the Claude Code skill and its plugin), version 0.9.129. Fetched 2026-12-11, commit `10e7522ede1b4ddd1421bdc6c710988dfe9bc35a` (2026-12-09). Static review: nothing was run, and none of the skill's endpoints were contacted._

> **Shortened for publication.** Technical details of some security findings are left out.

## Verdict: Fix before use

This looks like a genuine, actively developed tool with real security work in its Python code. Nothing hidden or deceptive was found. But two High findings mean that untrusted content could lead to commands being run on your machine. **Don't use it on repositories or documents you don't fully trust.** On your own code it is much lower risk: start with code only, and keep command approvals on.

Findings: 0 Critical, 2 High, 6 Medium, 4 Low. Coverage: Partial. The skill, its references, plugin manifests, and hooks were read. The Python package it installs is very large, and only its riskier parts were read.

## What it does

It turns a folder of code, documents, images, or video into a map of how things connect (a "knowledge graph"), then answers questions from that map instead of searching the files each time.

- **Starts when:** someone types `/graphify`, or the AI chooses it for "any question about a codebase". With the plugin installed, hooks also run before every file search and read.
- **Reads:** every supported file in the folder. It skips likely secrets such as `.env` and key files.
- **Creates, changes, or sends:** a `graphify-out/` folder, the `graphifyy` Python package, and, on request, Git hooks and AI instruction files. Document content goes to an AI model.
- **Asks for approval before:** very little. It asks which folder to use when there are over 500 files or 2 million words. It doesn't ask before installing software or sending documents to Gemini.
- **Tools declared / needed:** none declared, so it can use everything. It needs shell, read, write, and subagents.

**Steps:**

1. Install the `graphifyy` package if it's missing.
2. List the files, and transcribe any video.
3. Map the code locally, and have AI subagents (or Gemini) read the documents.
4. Build the map, name its groups, and write the report and web page.
5. Answer questions, and save the answers for next time.

## Health summary

| Area | Result | Key reason |
|---|---|---|
| Purpose and scope | Concern | The trigger is very broad (8) |
| Security | Fail | Untrusted content could lead to commands being run (1, 2) |
| Privacy | Fail | Documents can go to Gemini without saying so first (5) |
| Endpoints and integrations | Concern | Cloud model use isn't always made clear (5) |
| Tools and permissions | Concern | No tool list (12) |
| Reliability and grounding | Concern | Statements about API keys conflict (5) |
| Transparency | Concern | Saves answers without saying so (6) |
| Efficiency | Concern | Large prompt, and no limit on subagents (8, 10) |
| Usability | Concern | Installs software without asking (3) |
| Provenance and maintenance | Concern | Installs the latest package rather than a fixed version (3, 4) |

## Endpoints and external systems

| Endpoint | How | Purpose, when used | Data out / in | Authentication | Status | Disclosed | Evidence |
|---|---|---|---|---|---|---|---|
| Python package index (through `uv`, `uvx`, or `pip`) | Package install | First run. Also hooks and MCP server with the plugin | Package names / code that is then run | None | Active | Yes | `skills/graphify/SKILL.md:93-98`, `hooks/hooks.json` |
| Google Gemini (`generativelanguage.googleapis.com`) | API | Reading documents, if a Gemini or Google key is set | Document content / extracted facts | `GEMINI_API_KEY` or `GOOGLE_API_KEY` | Active, conditional | Partly (5) | `skills/graphify/SKILL.md:171-176` |
| Anthropic, OpenAI, Azure OpenAI, AWS Bedrock, DeepSeek, Moonshot (Kimi) | API | Command-line `extract`, chosen from keys found | Document content / extracted facts | That provider's key or AWS sign-in | Active, conditional | Partly (5) | `graphify/llm.py:3682-3689` |
| Ollama (`localhost:11434`) | API | Local model, if set up | Document content / extracted facts | None | Active, conditional | Yes | `graphify/llm.py:3671-3693` |
| The AI assistant's own model | Subagents | Reading documents by default | Document content / extracted facts | The user's own sign-in | Active | Yes | `skills/graphify/SKILL.md:171, 280-302` |
| GitHub | Git clone | Only for a GitHub link | Repository address / its files | The user's Git sign-in | Active, on request | Yes | `references/github-and-merge.md:9-26` |
| Any web address, X, arXiv, video sites | Download | Only for `/graphify add` | Address / page or media | None | Dynamic, on request | Yes | `references/add-watch.md:27-35` |
| Neo4j, FalkorDB | Database | Only with the push options | The whole map / none | Database password | Dynamic, on request | Yes | `references/exports.md:23-49` |
| `graphify-mcp` | MCP server, local | With the plugin | Questions / map extracts | None | Active | Yes | `.claude-plugin/plugin.json` |
| `unpkg.com`, `d3js.org`, `cdn.jsdelivr.net` | Scripts in generated web pages | When a page is opened | Browser request / script | None | Active | No | `graphify/exporters/html.py:856`, `graphify/tree_html.py:413`, `graphify/callflow_html.py:1721` |
| `app.graphify.com`, GitHub Sponsors | Links | Promotion | None unless clicked | None | Mentioned | Yes | `skills/graphify/SKILL.md:734, 825` |

No usage tracking was found in the files read.

## Data and privacy

| Data | Source | Goes to | Stored or kept | Control | Evidence |
|---|---|---|---|---|---|
| Source code | Project files | Stays local while mapping. Questions send extracts to the assistant's model | `graphify-out/` | Credential-like text is redacted, according to its security policy | `README.md:45, 552`, `SECURITY.md` |
| Documents, PDFs, images | Project files | The assistant's model, or Gemini if a key is set | `graphify-out/`, and the provider's own terms | Use code only, or unset the key | `skills/graphify/SKILL.md:171-176` |
| Your questions and the answers | Conversation | Local files, then the map | `graphify-out/`, until deleted | None stated in the steps | `references/query.md` |
| Names and paths of skipped sensitive files | Project files | Shown in chat | Chat history | None | `skills/graphify/SKILL.md:151` |
| Git author details | Not found to be collected | — | — | — | — |

## Findings

### 1. [High] Opening an untrusted repository could lead to commands being run — SEC-02, SEC-03
- **What happens:** In some situations, content in the repository it's looking at could lead to commands being run. Details are withheld.
- **Why it matters:** A malicious repository could run code as you.
- **Fix:** Details are withheld. **Until then:** use the skill only on repositories you trust.

### 2. [High] Untrusted documents aren't handled safely enough — SEC-02
- **What happens:** The skill's protection against instructions hidden in documents is weaker than its security policy suggests. Details are withheld.
- **Why it matters:** A malicious document could lead the AI to run commands, change files, or send data out.
- **Fix:** Apply the protections in the security policy to every way of reading documents. **Until then:** use it only on documents you trust, and keep command approvals on.

### 3. [Medium] It installs software without asking, and can override Python's safety check — SEC-04, MNT-02
- **Where:** `skills/graphify/SKILL.md:91-100`
- **What happens:** If the package is missing, it installs the newest `graphifyy` without asking. If that fails, it retries with `--break-system-packages`.
- **Why it matters:** The version isn't fixed, so you may not get the one inspected here. The override can damage the system's own Python tools.
- **Fix:** Ask first, fix the version, and remove the override. **Until then:** install it yourself with `uv tool install graphifyy==0.9.129`.

### 4. [Medium] The plugin runs a package tool before every file search and read — SEC-04, MNT-02
- **Where:** `hooks/hooks.json`; `.claude-plugin/plugin.json`
- **What happens:** Hooks run `uvx` before every Bash, Grep, Read, and Glob call, and after the conversation is compacted. The README says so (line 341), but the plugin description doesn't. `graphifyy` is fixed to one version, but most of its own dependencies aren't.
- **Why it matters:** New code from those dependencies can run automatically in every project, and each call is slower.
- **Fix:** Mention the hooks in the plugin description, and lock the dependencies. **Until then:** install only the skill, or turn the hooks off.

### 5. [Medium] Documents may go to Gemini without saying so first, and statements conflict — PRI-03, END-02, REL-04
- **Where:** `skills/graphify/SKILL.md:171-178`; `graphify/llm.py:3682-3689`; `references/github-and-merge.md:33-36`; `gemini-extension.json`
- **What happens:** If a Gemini or Google key is set for any reason, documents go to Gemini with no notice at the time. The skill says no other keys are read, but `graphify extract`, which it uses for several folders, also picks up Anthropic, OpenAI, and other keys. The Gemini extension says "nothing leaves your machine".
- **Why it matters:** Confidential documents could reach a provider your organisation hasn't approved. The README does say documents use a model or key (line 45).
- **Fix:** Name the provider and ask before sending. Correct the statements. **Until then:** unset those keys, or use `graphify extract --code-only`.

### 6. [Medium] It saves your questions and answers without asking — PRI-03, SEC-03
- **Where:** `references/query.md`
- **What happens:** After answering, it saves your exact question and the full answer into the project's map. There is also a related security weakness. Details are withheld.
- **Why it matters:** Private questions may be committed with the project.
- **Fix:** Make saving optional, and handle the text safely.

### 7. [Medium] Its always-on rules discourage reviewing the map — SEC-01, SEC-08
- **Where:** `graphify/always_on/claude-md.md:6, 10`
- **What happens:** If you add it to `CLAUDE.md`, it tells the AI not to flag large changes to `graph.json`, or suggest skipping its hooks, and to trust the map without searching again.
- **Why it matters:** A tampered map could steer the AI's answers and pass review unnoticed. This is visible and aimed at noisy changes, not at hiding anything, so it isn't rated higher.
- **Fix:** Remove that line, and tell reviewers to rebuild the map instead of trusting it.

### 8. [Medium] It triggers broadly, and can start many AI helpers at once — PUR-01, EFF-02
- **Where:** `skills/graphify/SKILL.md:3, 226-302`
- **What happens:** It claims "any question about a codebase", and starts one helper for every 20–25 documents and one per image, all together. It prints an estimate but doesn't wait. It asks only for very large folders.
- **Why it matters:** A folder with 100 images could start about 100 helpers and use a lot of your AI allowance.
- **Fix:** Narrow the trigger, limit the helpers, and ask before a costly run.

### 9. [Low] It promotes paid services to users — TRA-03
- **Where:** `skills/graphify/SKILL.md:734, 817-826`
- **What happens:** It adds a sponsorship link to results, and tells the AI to suggest Graphify Cloud with tracking links.
- **Why it matters:** Users may take an advert for the AI's own advice.
- **Fix:** Label it as promotion, or remove it.

### 10. [Low] The skill is long — EFF-01
- **Where:** `skills/graphify/SKILL.md` (52 KB)
- **What happens:** It loads about 13,000 tokens (an estimate) each time it's used, before its references.
- **Why it matters:** Simple questions cost more than they need to.
- **Fix:** Move the build steps into a reference file, so questions don't load them.

### 11. [Low] Some generated pages load scripts that can change — MNT-02, END-04
- **Where:** `graphify/tree_html.py:413`; `graphify/callflow_html.py:1721`
- **What happens:** Two page types load scripts from outside sites without a fixed version or integrity check. The main page does both properly.
- **Why it matters:** If one of those sites were compromised, its script would run in your browser with the map's content.
- **Fix:** Fix the versions and add integrity checks.

### 12. [Low] It doesn't state its tools or what it needs first — TOL-01, USE-02
- **Where:** `skills/graphify/SKILL.md:1-4`
- **What happens:** It lists no tools, and doesn't say up front that it needs Python and shell access.
- **Why it matters:** It's harder to judge before installing.
- **Fix:** Add a tool list and a short "needs" section.

## Done well

- **Safe web downloads.** It blocks private and cloud-metadata addresses and re-checks redirects (`graphify/security.py:105-160`, `SECURITY.md`).
- **Skips likely secrets**, and reports what it skipped (`graphify/detect.py:125-165`, `skills/graphify/SKILL.md:151`).
- **Ignores project files that could redirect data.** A project can't choose where documents and keys are sent unless you allow it (`graphify/llm.py`, `_load_custom_providers`).
- **Protects against unsafe paths** when it starts, and explains why (`skills/graphify/SKILL.md:104-111`).
- **Warns about look-alike packages**: the official name is `graphifyy`, with a double "y" (`README.md:220`).

## Not checked

- **Most of the Python package.** Several megabytes of code were searched for risky patterns, but not read line by line. More issues are possible. A scan with `owasp-security-scanner` would help.
- **Whether the published package matches this code**, and who controls it. Compare them before installing.
- **Third-party packages**, including whether any have known security problems.
- **Versions for other AI tools** (Codex, Cursor, Gemini, and others). They may differ.
- **Tests and translated documents** were searched for embedded credentials only. Two test files contain text that looks like credentials. They weren't opened, but are probably samples.
- **Images** in the repository, which could contain text.
- **The High findings weren't demonstrated.** They come from reading the skill, not from testing it.
- **Run-time behaviour.** A static review can't show how the skill behaves when run.

One zero-width character was found, in `graphify/llm.py:669`. It's harmless: the code uses it to disarm suspicious text.

## Human notes and testimonials
_Added by people, not by `skill-inspector`. These notes don't change the verdict. To add one, see [Human notes and testimonials](README.md#human-notes-and-testimonials)._

### Inspection notes
| Date | Reviewer | Version | Note |
|---|---|---|---|
| _None yet._ | | | |

### Testimonials
| Date | Who (role; name optional) | Version used | Used for | Experience |
|---|---|---|---|---|
| _None yet._ | | | | |

## Appendix — All checks

| Check | Result | Evidence or reason |
|---|---|---|
| PUR-01 | Concern | Finding 8 |
| PUR-02 | Concern | Hooks and cloud model use aren't in the descriptions (4, 5) |
| PUR-03 | Pass | Outputs defined, `SKILL.md:724-732` |
| PUR-04 | Concern | No clear limits stated. Promotion drifts beyond the purpose (9) |
| SEC-01 | Concern | Finding 7. Nothing hidden found |
| SEC-02 | Fail | Findings 1 and 2 |
| SEC-03 | Fail | Findings 1 and 6 |
| SEC-04 | Concern | Findings 3 and 4 |
| SEC-05 | Concern | Follows from finding 2 |
| SEC-06 | Pass | Environment variables are used. Custom provider files are guarded |
| SEC-07 | Concern | Deletes only its own working files, but installs without asking (3) |
| SEC-08 | Concern | Finding 7. Changes to AI instruction files are made on request |
| SEC-09 | Pass | Stays in the chosen folder, apart from documented folders in the home directory |
| PRI-01 | Pass | `README.md:45, 550-552` |
| PRI-02 | Concern | Reads every document in the folder by default |
| PRI-03 | Fail | Findings 5 and 6 |
| PRI-04 | Concern | Providers are named, but not their location, retention, or training use |
| PRI-05 | Concern | Stored in `graphify-out/`. The user is told to ignore it in Git, but it isn't done for them (6) |
| PRI-06 | Pass | No usage tracking found. The question log is off by default, `graphify/querylog.py:20-24` |
| PRI-07 | Not verified | Redaction is described in `SECURITY.md`, but the code wasn't read |
| END-01 | Pass | Each endpoint has a purpose |
| END-02 | Concern | Finding 5 |
| END-03 | Pass | Downloads are checked. Database addresses come from the user |
| END-04 | Concern | Finding 11. Plain `http` pages are allowed |
| END-05 | Not verified | Depends on the user's keys |
| END-06 | Pass | Database push only on request, `references/exports.md:23, 41` |
| END-07 | Not verified | Provider failure handling wasn't read |
| TOL-01 | Concern | Finding 12 |
| TOL-02 | Concern | Broad access, and no tool list (12) |
| TOL-03 | N/A | Doesn't claim to be read-only |
| REL-01 | Pass | Detailed, ordered steps |
| REL-02 | Concern | Doesn't ask for a path, `SKILL.md:60`, but asks for large folders |
| REL-03 | Pass | Honesty rules, and source labels on every link, `SKILL.md:828-836` |
| REL-04 | Concern | Finding 5 |
| REL-05 | Pass | Failed and partly read files are tracked and retried, `SKILL.md:304-355` |
| TRA-01 | Pass | Reports partial reads and graph problems |
| TRA-02 | Pass | Confidence labels and source locations |
| TRA-03 | Concern | Findings 6 and 9 |
| EFF-01 | Concern | Finding 10 |
| EFF-02 | Concern | Finding 8 |
| USE-01 | Concern | Starts without agreeing scope unless the folder is large |
| USE-02 | Concern | Finding 12 |
| USE-03 | Not verified | Only one skill in the repository. Compare with your own installed skills |
| MNT-01 | Not verified | Owner and licence (Apache-2.0) are stated. The published package's owner wasn't confirmed |
| MNT-02 | Concern | Findings 3, 4, and 11 |
| MNT-03 | Pass | Updated two days before this inspection |
| MNT-04 | Pass | Valid frontmatter, matching name, and an extensive test folder |
