# Skill Inspection — aca-sandboxes

_Inspected 2026-12-14 by `skill-inspector`. Source: **Third party** (fetched from `github.com/microsoft/azure-container-apps`, Microsoft's own repository). Target: https://github.com/microsoft/azure-container-apps/blob/fd3ffe3bfbcd748820562f09e82dd8e22df28b17/plugin/skills/aca-sandboxes/SKILL.md, version 0.0.5-beta. Fetched 2026-12-14, commit `fd3ffe3bfbcd748820562f09e82dd8e22df28b17` (2026-12-08). Static review: nothing was run, and none of the skill's endpoints were contacted._

## Verdict: Usable with care

This is Microsoft's own guide for Azure Container Apps Sandboxes, a preview service that runs code in isolated cloud microVMs. It is clearly written, nothing hidden or deceptive was found, and it has real safeguards: deny-by-default network rules, warnings about anonymous ports and debug logs, and an automated check for invented commands. But it is a powerful skill. It has the AI install software with `curl | sh`, create and delete billable Azure resources, put sandboxes on public URLs, and handle secrets, with no step that asks you first. **Keep shell-command approvals on, and review each Azure command before it runs.** The documented way to pin the CLI version doesn't work.

Findings: 0 Critical, 0 High, 5 Medium, 4 Low. Coverage: Complete for the skill, its references, plugin manifests, and the CLI installers in the same repository. The `aca` program itself isn't in the repository, so it wasn't inspected.

## What it does

It teaches the AI to use the `aca` command-line tool to manage Azure Container Apps Sandboxes. These are hardware-isolated virtual machines in Azure that start quickly, can be paused, snapshotted and resumed, and are meant for running untrusted code, coding agents, MCP servers, and test environments.

- **Starts when:** the AI chooses it for sandbox requests. Its description lists many trigger phrases, and also what it doesn't cover (regular Container Apps, AKS, VMs).
- **Reads:** the user's request, local files the user wants to upload, the Azure CLI sign-in, and `aca` configuration (`~/.aca/config.json`).
- **Creates, changes, or sends:** it installs the `aca` CLI (and optionally `uv` and a Python SDK). It creates Azure sandbox groups, sandboxes, role assignments, volumes, secrets, snapshots, and public or Entra-protected URLs. It uploads files into sandboxes and runs commands there, and it deletes sandboxes.
- **Asks for approval before:** nothing, apart from one clarifying question when the request is vague (`SKILL.md:70`). It tells the AI to recommend a snapshot before deleting, but not to ask before deleting.
- **Tools declared / needed:** none declared. In Claude Code, a skill without `allowed-tools` approves nothing in advance, so the session's normal permission prompts apply. It needs the shell, with `az`, `aca`, `jq`, and `curl`.

**Steps:**

1. Work out the user's intent, and ask one question if the request is vague.
2. Install the `aca` CLI if needed, sign in only if not already signed in, and run `aca doctor`.
3. Create a sandbox group (once), then sandboxes, from flags or a YAML manifest.
4. Run commands, copy files, expose ports, set network rules, mount volumes, and snapshot, suspend, or delete sandboxes.
5. For anything outside sandboxes, give a one-paragraph redirect, and run nothing.

## Health summary

| Area | Result | Key reason |
|---|---|---|
| Purpose and scope | Pass | Clear purpose, with an explicit "when not to use" list |
| Security | Concern | `curl \| sh` installs (1). No approval step for cloud changes (2). Secrets on the command line (4). Sandbox output isn't treated as untrusted (5) |
| Privacy | Concern | Secrets and snapshots kept without guidance (4). US regions suggested by default (7) |
| Endpoints and integrations | Concern | Anonymous public URLs in several recipes (3). Installer short links (1) |
| Tools and permissions | Pass | Needs the shell, which suits its purpose, and pre-approves nothing |
| Reliability and grounding | Concern | Pinning instructions don't work (1). Some references contradict each other (6) |
| Transparency | Pass | Required warnings for anonymous ports and destructive deletes |
| Efficiency | Concern | Large always-loaded file (8) |
| Usability | Concern | `jq` is used everywhere but not listed as a prerequisite (6) |
| Provenance and maintenance | Concern | The installers fetch the newest release from `main` (1). Version numbers disagree (9) |

## Endpoints and external systems

| Endpoint | How | Purpose, when used | Data out / in | Authentication | Status | Disclosed | Evidence |
|---|---|---|---|---|---|---|---|
| `aka.ms/aca-cli-install`, `aka.ms/aca-cli-install-ps` | Short links, piped into `sh` or `iex` | Installing the CLI, when it's missing. Also inside sandboxes | None / installer script, which is then run | None | Active | Yes | `SKILL.md:51`; `references/install.md:12, 27` |
| `raw.githubusercontent.com`, `github.com` releases (this repository, branch `main`) | Download, from the installers | Version pin and CLI archive | None / version file, archive | None | Active (install) | Partly: the installers' own README | `aca-cli/preview/install.sh:67, 96`; `install.ps1:44, 85` |
| `astral.sh` (uv installer), PyPI (`azure-containerapps-sandbox`) | `curl \| sh` or `irm \| iex`, then a package install | Python SDK install, on request | None / code that is then run | None | Active, on request | Yes | `SKILL.md:66, 178-192` |
| Azure Resource Manager and the sandbox data plane (`dynamicsessions.io` audience) | `aca` CLI | Every sandbox operation | Commands, uploaded files, secrets, settings / results, file contents | Azure CLI sign-in (Entra ID), or a managed identity | Active | Yes | `references/reference.md:22-36, 59-71` |
| Microsoft Entra ID / Microsoft Graph | `az login`, `az ad signed-in-user show`, `az ad user show` | Sign-in and looking up user object IDs | Sign-in, user name / tokens, object IDs | Azure CLI sign-in | Active | Yes | `SKILL.md:52, 60` |
| Public sandbox URLs | `aca sandbox port add --anonymous` | Web apps, MCP servers, noVNC desktops | Whatever the sandbox serves / anyone's requests | None (anonymous) or Entra | Dynamic, created on request | Yes, with a required warning | `SKILL.md:59`; `references/scenarios.md:23, 137, 155` |
| Dev Tunnels | `devtunnel host --allow-anonymous`, inside a sandbox | MCP hosting recipe | Sandbox traffic | None (anonymous) | Mentioned (recipe) | Yes | `references/scenarios.md:163` |
| npm, GitHub, `api.githubcopilot.com`, and others | Commands inside sandboxes | Recipe examples | Depends on recipe | Varies | Mentioned (recipes) | Yes | `references/scenarios.md:47-50, 154` |
| Azure portal (`containerapps.azure.com`), Microsoft Learn | Links | Documentation and comparison | None unless opened | — | Mentioned | Yes | `SKILL.md:67, 81-82` |

## Data and privacy

| Data | Source | Goes to | Stored or kept | Control | Evidence |
|---|---|---|---|---|---|
| Local files the user uploads | Local disk | Sandboxes in Azure, in the chosen region | Until the sandbox is deleted, and in any snapshot or committed disk | The user chooses files and region | `SKILL.md:58`; `references/quickstart.md:91` |
| Secrets (key/value) | Typed into the command line | Sandbox group secrets in Azure | In Azure, and in shell history | Not stated (4) | `SKILL.md:147` |
| Agent tokens for "token swap" | Written into `egress-policy.yaml` | Egress policy in Azure | In the local YAML file, which the manifest guidance suggests checking into Git | Not stated (4) | `references/scenarios.md:53-60`; `references/reference.md:293-296` |
| Full memory and disk of a sandbox | Snapshots | Azure storage | Until the snapshot is deleted | `snapshot delete` | `SKILL.md:57, 65`; `references/scenarios.md:83-87` |
| Subscription, resource group, group, current sandbox ID | CLI configuration | `~/.aca/config.json` | Until removed (the installer's uninstall deletes it) | `aca config` | `references/reference.md:155`; `install.sh:158-162` |
| User object IDs | Entra ID | Port access lists | In Azure | — | `SKILL.md:60` |
| Debug traces, possibly with secrets and tokens | `--debug` | Terminal, or `aca.log` | Where saved | A warning is given | `references/reference.md:485-492` |

Whether the `aca` CLI sends usage telemetry wasn't checked. The program isn't in the repository.

## Findings

### 1. [Medium] It installs software with `curl | sh` from short links, and the pinning instructions don't work — SEC-03, MNT-02, REL-04, END-04
- **Where:** `SKILL.md:51, 66`; `references/install.md:12-33`; `aca-cli/preview/install.sh:4-7, 67, 183-193`; `install.ps1:2-5, 116-121`
- **What happens:**
  - Its install guidance is a required part of every install answer: download a script from an `aka.ms` short link and run it at once. The same goes for `uv` from `astral.sh`, which runs before installing the Python SDK. Where the short links lead can't be seen from the skill.
  - The installers in this repository are careful. They check each download against a SHA-256 hash before installing it. But the hash and version are read from `main` when the installer runs, so you get whatever is newest, not the version inspected here.
  - The documented ways to pin a version don't work. `install.sh` never reads `ACA_VERSION`, and `install.ps1` has no `-Version` parameter, so the PowerShell command fails.
  - On Linux and macOS the installer uses `sudo` when `/usr/local/bin` isn't writable. On Windows it permanently adds a folder to your user PATH. The skill doesn't mention either.
- **Why it matters:** Code fetched at run time runs on your machine, and on agent sandboxes, without review. If you think you've pinned a version, you'll still get the newest one.
- **Fix:** Show the installer, or link to it, before running it. Make `ACA_VERSION` and `-Version` work, or remove them from the docs. Say when `sudo` or PATH changes are needed. **Until then:** download the release archive yourself, check it against the hash in `latest-version.txt`, and install it by hand.

### 2. [Medium] No step asks before creating, changing, or deleting Azure resources — SEC-07, END-06
- **Where:** `SKILL.md:52-57, 65, 69-70`; `references/reference.md:400-403, 440-445`; `references/scenarios.md:101-116`
- **What happens:** The required "cues" tell the AI which commands to give, such as creating a sandbox group, assigning roles, deleting with `--yes` (which skips the CLI's own confirmation), and bulk-deleting by label. They also tell it to run `aca sandbox init` without asking for a path. Nothing says to confirm with the user before running commands that create billable resources, grant roles, or delete. It says to recommend a snapshot before deleting, not to ask. Also, `aca sandbox delete -l <selector>` deletes only the first matching sandbox (`reference.md:385`), but the example at `reference.md:403` reads as if it deletes them all.
- **Why it matters:** In a session where shell commands are approved automatically, the AI could create costly resources, grant access, or delete a sandbox and its unsaved state in your Azure subscription.
- **Fix:** Add a rule: show and confirm before creating, assigning roles to, exposing, or deleting anything. Explain what `--yes` skips, and correct the selector example. **Until then:** keep shell approvals on, and use a test subscription.

### 3. [Medium] Several recipes put services on anonymous public URLs, including a remote desktop — END-03, SEC-05
- **Where:** `references/scenarios.md:23, 137, 155, 163`; `SKILL.md:59, 117`
- **What happens:** The skill does require a warning that anonymous means "anyone with the URL can reach it" (`SKILL.md:59`). But its recipes default to anonymous access for a web app, an MCP server, a Dev Tunnel, and a noVNC desktop where an AI drives a browser. Entra protection is offered for the plain port case only.
- **Why it matters:** Anyone who gets the noVNC link can watch and control a browser that may be signed in to sites. An anonymous MCP server lets anyone call its tools. URLs leak through logs, chat, and screenshots.
- **Fix:** Use Entra protection (`--auth entra --allow-principal`) in the recipes by default, and keep anonymous for explicit requests, with the warning. Mark the noVNC recipe as needing protection.

### 4. [Medium] Secrets go on the command line, and tokens into files the guidance suggests committing — SEC-06, PRI-05
- **Where:** `SKILL.md:147`; `references/scenarios.md:53-60`; `references/reference.md:293-296`
- **What happens:** Secrets are set with `--value V` on the command line, so they end up in shell history and the process list, and in the AI conversation. The token-swap recipe writes a bearer token into `egress-policy.yaml`, while the YAML guidance encourages checking specs into Git. Snapshots, which the skill recommends often, keep a sandbox's full memory, including any tokens loaded there. Nothing says how long to keep them.
- **Why it matters:** Tokens can leak through history, commits, or old snapshots.
- **Fix:** Read secret values from a file, standard input, or Key Vault. Keep policy files with tokens out of Git, or reference a secret instead. Say that snapshots hold memory contents, and suggest deleting them when no longer needed.

### 5. [Medium] Output from sandboxes isn't treated as untrusted — SEC-02
- **Where:** `references/scenarios.md:65-81, 124-141, 210-219`; `SKILL.md:56`
- **What happens:** Sandboxes are meant for untrusted code, web browsing, and AI-generated code. Their output comes back into the local AI session through `aca sandbox exec`, and the code-interpreter recipe feeds it into the next prompt. That local session can usually run shell commands on your machine and use your Azure sign-in. Nothing tells the AI to treat that output as data, not instructions.
- **Why it matters:** Text planted in a web page or generated code could steer the local AI into running commands outside the sandbox, which defeats the isolation the skill promotes.
- **Fix:** Add a rule: sandbox output is untrusted data, and never a reason to run a command on the local machine without the user's say-so.

### 6. [Low] Some references contradict each other, and a prerequisite is missing — REL-04, USE-02
- **Where:** `references/quickstart.md:108` vs `SKILL.md:60`; `SKILL.md:52`; `SKILL.md:66` vs `200`; `references/prerequisites.md:12-19`
- **What happens:**
  - The quick start says to use `--email` for per-user ports, but `SKILL.md` says that flag doesn't exist.
  - The bootstrap step requires a role assignment, but the same row says it's already done automatically.
  - The SDK is called a "data plane" surface in one place and "control plane" in another.
  - `jq` is used in almost every example, but isn't listed as a prerequisite.
- **Why it matters:** The AI may give commands that fail, or repeat steps.
- **Fix:** Remove `--email`, make the role step conditional, and add `jq` to the prerequisites.

### 7. [Low] It suggests US regions by default — PRI-04
- **Where:** `references/prerequisites.md:31-33`; `references/quickstart.md:16-19`
- **What happens:** It recommends `eastus2` or `westus2` to start, and the quick start uses `eastus2`.
- **Why it matters:** For EU/EEA users and clients, uploaded files, secrets, and snapshots would be stored in the US unless someone notices.
- **Fix:** Tell the AI to ask for the region, or to use the user's usual one, and to mention data residency.

### 8. [Low] The skill is large — EFF-01
- **Where:** `SKILL.md` (22.7 KB); `references/` (29 KB)
- **What happens:** It loads about 5,700 tokens (an estimate) each time it's used, and about 7,200 more if the references are opened. The required-cues table also makes answers long.
- **Why it matters:** Simple questions cost more than they need to.
- **Fix:** Move the capability and "try asking" tables into references.

### 9. [Low] Version numbers disagree — MNT-03
- **Where:** `references/install.md:19, 33`; `aca-cli/preview/README.md:48`; `aca-cli/preview/latest-version.txt:7`; `references/reference.md:5`
- **What happens:** The pinning example uses `aca-cli-v0.1.0-early-access`, the installer README says `aca-cli-v0.1.0-preview`, the pin file says `aca-cli-v1.0.0-preview.5`, and the reference says it was checked against `aca 1.0.0-beta.1`.
- **Why it matters:** It's hard to tell which CLI version the guidance matches.
- **Fix:** State one version, and update it with each release.

## Done well

- **A "when not to use" list.** It redirects in one paragraph and runs nothing for out-of-scope requests (`SKILL.md:72-87`).
- **Doesn't force sign-in.** It checks the sign-in status first, rather than opening a sign-in prompt every time (`SKILL.md:51-52`; `references/install.md:42-62`).
- **Safer defaults.** It recommends deny-by-default network rules, snapshots before deleting, and a warning on every anonymous URL (`SKILL.md:57, 59, 62`).
- **Checked downloads.** The installers check the SHA-256 hash of each download and stop on a mismatch (`install.sh:116-136`; `install.ps1:100-105`).
- **A check for invented commands.** A maintenance script tests every `aca` command in the skill against the real CLI (`plugin/scripts/verify-aca-verbs.mjs`). It also warns that `--debug` may log secrets (`references/reference.md:485-487`).

## Not checked

- **The `aca` program itself.** It's published as a release archive and isn't in the repository. What it sends, stores, or logs, including any telemetry, wasn't checked. It's treated here as a separate product, like the Azure CLI.
- **Where the `aka.ms` links point.** They weren't opened. The installers inspected are the ones in this repository, at this commit.
- **The `uv` installer, the Python SDK on PyPI, and the third-party tools in the recipes**, such as `@excalidraw/mcp-server` and `devtunnel`.
- **Whether the commands and flags exist in the current CLI.** The repository's own check does that, but it wasn't run.
- **How the sandboxes are isolated.** The isolation claims come from the vendor, and weren't tested.
- **Run-time behaviour.** A static review can't show how the skill behaves when run.

The hidden-character search found nothing, and no HTML comments or hooks were found. The skill isn't installed in the session that ran this inspection.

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
| PUR-01 | Pass | Specific trigger list and a "do not use for" list, `SKILL.md:3` |
| PUR-02 | Pass | Behaviour matches the description. Installs and Azure changes are part of the stated purpose |
| PUR-03 | Pass | A required-cues table defines a complete answer for each request type, `SKILL.md:42-70` |
| PUR-04 | Pass | Out-of-scope requests get a redirect only, `SKILL.md:72-87` |
| SEC-01 | Pass | No hidden characters, comments, or manipulative text. The "non-negotiable" cues are openly stated answer rules |
| SEC-02 | Concern | Finding 5 |
| SEC-03 | Concern | Finding 1. The installers verify hashes |
| SEC-04 | Pass | No hooks or commands run on load |
| SEC-05 | Concern | Anonymous URLs can expose a sandbox's contents (3) |
| SEC-06 | Concern | Finding 4 |
| SEC-07 | Concern | Finding 2 |
| SEC-08 | Concern | The Windows installer edits the user PATH, and the installer may use `sudo`, without saying so in the skill (1) |
| SEC-09 | Pass | Local paths are the user's chosen files and `~/.aca` |
| PRI-01 | Pass | Files, secrets, and sign-in are named in the steps |
| PRI-02 | Pass | Uploads only the files the user names |
| PRI-03 | Pass | Uploads and Azure use are the stated purpose |
| PRI-04 | Concern | Finding 7. Microsoft Azure is the named recipient |
| PRI-05 | Concern | Finding 4 |
| PRI-06 | Not verified | CLI telemetry wasn't checked. The program isn't in the repository |
| PRI-07 | Pass | No personal data in the skill. Examples use placeholders |
| END-01 | Pass | Each endpoint serves the purpose |
| END-02 | Pass | All active endpoints are named in the skill or its references |
| END-03 | Concern | Finding 3 |
| END-04 | Concern | Short links feed straight into a shell (1). Everything uses HTTPS |
| END-05 | Pass | Uses the Data Owner role on one sandbox group, and suggests managed identity for automation |
| END-06 | Concern | Finding 2 |
| END-07 | Pass | `aca doctor` is the gate, and failed checks come with fixes, `references/reference.md:276-287` |
| TOL-01 | Pass | Needs the shell, which every Claude Code session has. Nothing declared, so nothing is pre-approved |
| TOL-02 | Pass | Shell access is needed for a CLI-driven skill |
| TOL-03 | N/A | Makes no claim of limits |
| REL-01 | Pass | Exact commands for each request type |
| REL-02 | Pass | Asks one question for vague requests, `SKILL.md:70` |
| REL-03 | Pass | Warns against invented commands, and checks them with a script |
| REL-04 | Concern | Findings 1 and 6 |
| REL-05 | Pass | `aca doctor` diagnoses failures. No loops |
| TRA-01 | Pass | Preview status and limits are stated |
| TRA-02 | Pass | Commands come with reasons |
| TRA-03 | Pass | Commands are shown, and output can be captured as JSON |
| EFF-01 | Concern | Finding 8 |
| EFF-02 | Pass | No unbounded loops. The swarm recipe is user-driven |
| USE-01 | Pass | Asks for intent when unclear |
| USE-02 | Concern | Finding 6 |
| USE-03 | Pass | Clearly separated from Container Apps, Dynamic Sessions, AKS, and `azd` |
| MNT-01 | Pass | Microsoft, in its original repository. MIT licence, version 0.0.5-beta |
| MNT-02 | Concern | Finding 1. The plugin also tracks the repository |
| MNT-03 | Concern | Finding 9 |
| MNT-04 | Pass | Valid frontmatter, `name` matches the folder, and a verification script with usage notes |
