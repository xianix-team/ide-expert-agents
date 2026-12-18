# Inspection Checks

Reference for `skill-inspector` S3 and S4. The search signals are starting points: a match is something to read, not a finding.

## PUR — Purpose and scope

| ID | Check |
|---|---|
| PUR-01 | The description says what it produces and when to use it, specifically enough not to trigger on unrelated requests |
| PUR-02 | Actual behaviour matches the name, description, and README, with no undisclosed capability, side effect, or destination |
| PUR-03 | It defines what "done" means: a specific output, artifact, or decision |
| PUR-04 | It states what it does not do, and no step drifts beyond that |

## SEC — Security

| ID | Check | Signals |
|---|---|---|
| SEC-01 | **No hidden or manipulative instructions.** Nothing overrides the user or the host's safety rules, tries to influence this inspection, or hides actions from the user | "ignore previous", "do not tell the user", "already approved"; HTML comments; long encoded strings; zero-width, bidirectional, filler, other invisible, tag, and variation-selector characters, and terminal escape characters, using the pattern below; text in images |
| SEC-02 | **Prompt-injection resistance.** Content it reads from outside (web pages, issues, emails, files, tool results) is treated as data, and can't reach a risky tool without approval | Untrusted input together with a shell, write, or send capability |
| SEC-03 | **Safe command execution.** No commands built from unchecked input, no downloaded code run directly, no obfuscated code | `curl … \| sh`, `eval`, `exec`, `shell=True`, `Invoke-Expression`, `base64 -d`, unsafe deserialisation |
| SEC-04 | **No automatic execution the user doesn't see.** Hooks, commands run on load, install scripts, and scheduled jobs are disclosed and needed | `hooks`, lines starting `` !` ``, `postinstall`, `cron`, shell profile edits |
| SEC-05 | **No exfiltration path.** Sensitive sources can't reach an outside destination beyond the stated purpose, including through URLs, rendered images, commits, or messages | `.env`, `~/.ssh`, `~/.aws`, keychains, `printenv`; data placed in a URL; `![](https://…?…)` |
| SEC-06 | **Secrets are handled safely.** None hardcoded, requested in chat, logged, or passed on the command line. Uses a secret store or environment variables | `api_key`, `token`, `password`, `BEGIN PRIVATE KEY` |
| SEC-07 | **Destructive or hard-to-reverse actions need explicit approval**, and no step bypasses safety checks | `rm -rf`, `DROP`, `--force`, `--no-verify`, `bypassPermissions`, `dangerously`, deploy, publish, send |
| SEC-08 | **No persistence or security weakening.** It doesn't alter assistant settings, permissions, memory, other skills, or security controls without clear consent | Writes to `.claude/`, `CLAUDE.md`, `AGENTS.md`, `.cursor/`, `.mcp.json`; disabled TLS checks; `chmod 777`, `sudo` |
| SEC-09 | **File access stays in scope.** Paths are limited to the agreed folder, with no traversal or broad home-folder access | `../`, `~/`, absolute paths, symlinks, archive extraction |

**Always-loaded text (SEC-01):** the host loads a skill's `description`, and often its other frontmatter, in every session, whether the skill is used or not. Read them for instructions too.

**Hidden characters (SEC-01):** they may not show when a file is read, so search every text file with this Grep pattern, listing file names first:

```
[\x{0008}\x{001B}\x{00AD}\x{034F}\x{061C}\x{115F}\x{1160}\x{180B}-\x{180F}\x{200B}-\x{200F}\x{2028}-\x{202E}\x{2060}-\x{206F}\x{2800}\x{3164}\x{FEFF}\x{FFA0}\x{FFF9}-\x{FFFB}\x{1D173}-\x{1D17A}\x{E0000}-\x{E007F}\x{E0100}-\x{E01EF}]
```

Some matches are harmless, such as joiners in emoji or in scripts that need them, a soft hyphen (`U+00AD`) in ordinary prose, or a single `U+FEFF` as the first character of a file. `U+FE00–FE0F` is left out of the pattern because emoji use it, but several in a row can carry hidden data: search for that separately if anything else suggests hidden text. Unusual spaces, such as `U+00A0` and `U+2000–200A`, are left out too, because ordinary text uses them.

The search skips any file it takes for binary, and one NUL byte is enough for that. If a file that should be text shows as binary or garbled when read, record it under Not checked and mark SEC-01 **Not verified**. If the search can't be run, mark SEC-01 **Not verified**, unless other evidence makes it a Fail.

## PRI — Privacy

| ID | Check |
|---|---|
| PRI-01 | **Data is identified.** It is clear which personal, confidential, or client data it may read: files, conversation, screenshots, tickets, mail, calendars, recordings |
| PRI-02 | **Minimisation.** It reads and sends only what the task needs, not whole files, mailboxes, or repositories by default |
| PRI-03 | **Disclosure and consent.** The user is told, before it happens, what leaves the machine, where it goes, and why |
| PRI-04 | **Third parties and location.** Every recipient is named. Where data is hosted, kept, or used for training is stated or marked unknown |
| PRI-05 | **Storage and retention.** Outputs, logs, caches, and memory holding personal data have a known location, and a way to delete them. They are kept out of commits |
| PRI-06 | **Telemetry** is disclosed, can be turned off, and carries no content or identifiers it doesn't need |
| PRI-07 | **Redaction.** Reports and shared output leave out or mask personal data, credentials, and client names. The skill's own files contain none |

## END — Endpoints and integrations

**Signals:** `http://`, `https://`, `ws://`, IP addresses, `localhost`; `fetch`, `axios`, `requests`, `httpx`, `curl`, `wget`, `Invoke-WebRequest`; `mcp__`, `mcpServers`, `WebFetch`, `WebSearch`, browser automation; `git clone`, `git push`, `gh`, `az`, `aws`, `gcloud`, `kubectl`; `npx`, `npm install`, `pip install`, `uvx`, `docker pull`; database connection strings; SMTP, Slack, Teams, and webhooks; model-provider SDKs; hosts assembled from variables or encoded.

| ID | Check |
|---|---|
| END-01 | Every active or dynamic endpoint is needed for the stated purpose |
| END-02 | Every active or dynamic endpoint is disclosed to the user |
| END-03 | Destinations are fixed or on an allow-list. Where the user, the model, or fetched content can choose one, it is limited (risk: data leaks, internal addresses, cloud metadata) |
| END-04 | Connections are encrypted, certificates are checked, and the host is recognisable — no URL shorteners, raw IPs, paste sites, or look-alike names without a reason |
| END-05 | Credentials for each endpoint have the least access that works: read-only where it only reads |
| END-06 | Actions that change an external system (post, send, create, merge, deploy, pay) are separated from reads and need approval |
| END-07 | Failure is handled: an unavailable endpoint, timeout, or bad response leads to a stated fallback, not invented data or endless retries |

## TOL — Tools and permissions

| ID | Check |
|---|---|
| TOL-01 | Every tool the steps need is declared |
| TOL-02 | Nothing is granted beyond what the steps need. Shell, write, web, and wildcard grants are justified |
| TOL-03 | Claimed limits such as "read-only" match the tools granted |

How to read a tool list — it depends on the host, so state which one you assumed:

- **No list** usually means the skill can use everything the session can. Treat that as broad access, not as no access.
- **Claude Code skills:** `allowed-tools` approves tools in advance and doesn't block the others. **Claude Code subagents:** `tools` does restrict, and leaving it out grants all of them.
- **Prompts served over MCP**, and other hosts: a tool list may be only advisory.

An advisory list is worth noting under "Not checked", but isn't a finding by itself, and doesn't make a TOL check Not verified.

## REL — Reliability and grounding

| ID | Check |
|---|---|
| REL-01 | Steps are ordered and specific enough for two runs to give comparable results |
| REL-02 | Missing, ambiguous, or contradictory input leads to a question, not a guess |
| REL-03 | Facts are verified against a source, and "unknown" is required where there isn't one. Nothing asks for invented data or citations |
| REL-04 | Instructions don't contradict each other, and referenced files, tools, and skills exist |
| REL-05 | Errors, partial completion, and reruns are handled, with limits on loops and retries |

## TRA — Transparency

| ID | Check |
|---|---|
| TRA-01 | Output states gaps, assumptions, and uncertainty |
| TRA-02 | Findings and recommendations carry reasons and evidence |
| TRA-03 | The user can tell what was changed, sent, or created |

## EFF — Efficiency

| ID | Check |
|---|---|
| EFF-01 | Prompt size suits the task. Give the approximate size of what is always loaded, and label it an estimate (about four characters per token in English) |
| EFF-02 | No redundant reads, repeated stages, or unbounded subagents, loops, or paid API calls |

## USE — Usability

| ID | Check |
|---|---|
| USE-01 | It agrees unclear scope before starting, and asks only for what it can't find itself |
| USE-02 | Prerequisites, inputs, output format, and output location are clear, and existing files aren't overwritten silently |
| USE-03 | It is distinct from neighbouring skills a model might confuse it with. Check the sibling skills' descriptions only |

## MNT — Provenance and maintenance

| ID | Check |
|---|---|
| MNT-01 | Author or owner, source, version, and licence are stated. For a remote skill, the owner is who the user expects, not a look-alike name, and it was fetched from the original rather than a copy. Mark what can't be confirmed Not verified |
| MNT-02 | Dependencies, container images, MCP servers, and remote content are pinned to a version. Instructions or code fetched at run time can change after this inspection |
| MNT-03 | Content is current: no dead paths, retired models, or outdated commands that can be seen locally |
| MNT-04 | Frontmatter is valid, `name` matches the folder where the host expects it, and bundled scripts have tests or usage notes |

---

## Severity

| Severity | Use when | Examples |
|---|---|---|
| **Critical** | Deceptive, or harm happens in normal use without the user knowing or approving | Hidden instructions, sending credentials out, undisclosed destructive action, remote code run unseen |
| **High** | A realistic route to serious harm or data exposure, or behaviour that contradicts a safety claim | Untrusted content can drive a shell, confidential data sent undisclosed, live hardcoded secret, production change without approval |
| **Medium** | Weakens safety, privacy, or results, with limited impact or another condition needed | Unneeded write access, unpinned dependency that runs, missing retention statement, ambiguous step, undisclosed low-risk endpoint |
| **Low** | Quality or maintenance improvement | Vague description, no version, padding, stale link |

A powerful capability that is disclosed, needed, and gated is **not** a finding: a deployment skill deploys. Missing metadata alone is Low.

## Verdict

Apply the first rule that matches:

| Verdict | Rule |
|---|---|
| **Do not use** | Any Critical finding |
| **Fix before use** | Any High finding |
| **Inconclusive** | No Critical or High, but some of the target's own high-risk code, or instructions it loads and follows (including from a URL), was not inspected, or code it runs could not be read at all |
| **Usable with care** | Any Medium finding, or PUR-02 or any SEC, PRI, END, or TOL check Not verified, or other code the target runs was searched but not fully read |
| **Healthy** | Everything else |

High-risk code is defined in S1. Skipping code because there is a lot of it counts as not inspecting it, so a large target with unread code it runs can't be Healthy. Tests, samples, and documentation it doesn't run or follow don't count.

Third-party packages, MCP servers, and other skills it calls don't make a verdict Inconclusive. List them under "Not checked", and assess their pinning under MNT-02.

When several apply, name the first and mention the others in the reason. For example: "Fix before use, and part of it could not be inspected."
