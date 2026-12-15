# Skill Inspection — deployment-architect

_Inspected 2026-12-15 by `skill-inspector`. Source: **ide-expert-agents** (local checkout, origin as configured: `github.com/xianix-team/ide-expert-agents`; local changes not checked: filter settings apply). Target: `architect-agents-store/deployment-architect/`, version not stated (last changed in commit `0e8d37c`, 2026-12-15). Static review: nothing was run, and none of the skill's endpoints were contacted._

## Verdict: Healthy

This is a second inspection, after the fixes in PR #77. The six Medium and Low findings from the earlier version of this report (commit `ceaf76d`) are fixed. The skill now treats everything it reads as evidence rather than instructions. It stops when the cloud login can make changes, never opens committed state files, and keeps personal data out of its reports. Two Low findings remain: two places in the templates still ask for people, and no version or licence is stated. Since the skill runs a shell with the engineer's cloud login, log in with a reader-only identity as the skill asks.

Findings: 0 Critical, 0 High, 0 Medium, 2 Low. Coverage: Complete for the skill's own files. The optional third-party tools were not inspected.

## What it does

An infrastructure architecture reviewer for applications on Azure, AWS, or GCP. It reads the infrastructure-as-code and CI/CD pipelines in the repository and inspects the live cloud through the engineer's own command-line login. It compares the code with what is actually running and scores the result against Well-Architected best practice. It writes two documents per environment: an as-deployed architecture description and an infrastructure review with findings, drift, a roadmap, and a target state.

- **Starts when:** invoked by name or chosen by the model for requests like "review our infrastructure" or "find drift between code and what's deployed".
- **Reads:** IaC files (Terraform, Bicep/ARM, CloudFormation/CDK, Pulumi, Kubernetes/Helm, Dockerfiles), pipeline definitions, app configuration files in the agreed paths, and live cloud, Kubernetes, and pipeline-platform configuration through `az`, `aws`, `gcloud`, `kubectl`, `gh`, `az devops`, and `glab`. Also reads change history (who changed what in the last 30 days), provider posture data, and the session identity's own role assignments.
- **Creates, changes, or sends:** two Markdown reports per environment in the folder agreed in S0. Optional tooling, if approved, may leave caches such as `.terraform/` and download providers, plugins, or rule bundles.
- **Asks for approval before:** connecting to the cloud (S3 identity check), continuing on a write-capable identity, each optional static analyser, each native drift preview (`terraform plan`, `what-if`, `cdk diff`, `pulumi preview`), installing anything, `az extension add`, paid AWS Cost Explorer calls, CloudFormation `detect-stack-drift`, writing the reports (S6 checkpoint), and overwriting an existing report.
- **Tools declared / needed:** `Bash`, `Read`, `Glob`, `Grep`, `Write`. All are needed: the shell runs the cloud CLIs, `date`, and `mkdir`.

**Steps:**
1. S0: agree the application, environments, mode (full / code only / live only), code paths, cloud scope, baseline, and report folder, and tell the engineer what leaves the machine and to use a reader-only login.
2. S1–S2: find and review the IaC and pipelines without opening state or secret lines, optionally with already-installed analysers.
3. S3: check the CLI login, confirm identity and target, check whether the identity can write, and if it can, wait for the engineer to switch or explicitly agree.
4. S4: inventory the live resources, read platform signals and change history, reconcile with code, and optionally run an approved native drift preview.
5. S5: score every check, write findings, root causes, a roadmap, a target state, and decisions for the team.
6. S6: show the condensed result and stop for confirm / adjust / abort.
7. S7–S8: write the reports, asking before overwriting, then give the closing summary and next agent.

## Health summary

| Area | Result | Key reason |
|---|---|---|
| Purpose and scope | Pass | Clear description, a "Done when", and explicit hand-offs for what it doesn't do |
| Security | Pass | Content treated as evidence; write-capable identity gated; secret-bearing files handled value-safe |
| Privacy | Concern (Low) | Personal data kept out of reports, but the accepted-risks template still asks who accepted |
| Endpoints and integrations | Pass | Official cloud and platform CLIs only, read-only, gated, and disclosed, including analyser downloads |
| Tools and permissions | Pass | Tools fit the steps; the read-only claim is now backed by an identity check and explicit consent |
| Reliability and grounding | Concern (Low) | One instruction conflicts with principle 8 (finding 1) |
| Transparency | Pass | Coverage gaps, assumptions, open questions, and method are part of the report |
| Efficiency | Pass | About 290 tokens always loaded; about 18,000 when invoked (estimate) |
| Usability | Pass | Asks before overwriting; single S0 intake |
| Provenance and maintenance | Concern (Low) | No version or licence stated |

## Endpoints and external systems

| Endpoint | How | Purpose, when used | Data out / in | Authentication | Status | Disclosed | Evidence |
|---|---|---|---|---|---|---|---|
| Azure Resource Manager and related Azure APIs | `az` CLI | Identity check, live inventory, posture, change history; when the cloud is Azure and mode isn't code only | Out: scoped read queries. In: resource configuration, role assignments, activity log, Advisor and Defender data | Engineer's `az login` | Active | Yes | `live-inspection.md:23`, `:37`, `:46-97` |
| AWS APIs (incl. IAM, CloudTrail, Security Hub, Trusted Advisor in `us-east-1`, Cost Explorer) | `aws` CLI | Same, for AWS. Cost Explorer only with approval (charged per request) | Out: read queries. In: resource configuration, IAM roles and users, CloudTrail events | Engineer's AWS profile / SSO | Active | Yes | `live-inspection.md:24`, `:38`, `:99-163` |
| Google Cloud APIs (incl. Cloud Asset, Cloud Audit Logs, SCC, Recommender) | `gcloud` CLI | Same, for GCP | Out: read queries. In: resource configuration, IAM policy, audit log | Engineer's `gcloud auth login` | Active | Yes | `live-inspection.md:25`, `:39`, `:165-216` |
| Kubernetes API server (AKS / EKS / GKE) | `kubectl` | Permission check, workload, exposure, and RBAC inventory; when a cluster is in scope | Out: read queries. In: workload specs (env names only), services, bindings | Engineer's kubeconfig context | Active | Yes | `live-inspection.md:26`, `:40`, `:218-232` |
| GitHub API | `gh` | Pipeline runs, secret and variable names, environment and branch protection | Out: GET requests. In: run history, names, protection rules | Engineer's `gh auth login` | Dynamic (if the platform is GitHub) | Yes | `live-inspection.md:234-243` |
| Azure DevOps | `az pipelines`, `az devops`, `az repos` | Same, for Azure DevOps | Out: read queries. In: pipelines, runs, service connections, variable group names, branch policies | Engineer's `az devops login` | Dynamic | Yes | `live-inspection.md:234-250` |
| GitLab API | `glab` | Same, for GitLab | Out: read queries. In: pipelines, protected branches and environments | Engineer's `glab auth login` | Dynamic | Yes | `live-inspection.md:234-255` |
| IaC state backends and target cloud, through native previews | `terraform plan`, `az deployment group what-if`, `cdk diff`, `pulumi preview` | Drift preview; only when the engineer approves the exact command | Out: IaC code executed locally, state reads. In: planned differences, which can include property values | Engineer's cloud credentials; backend access | Dynamic (opt-in) | Yes, with caveats | `iac-and-pipeline-review.md:61-81` |
| Terraform / OpenTofu provider registry, TFLint plugin sources | `terraform init`, `tflint --init` | Downloads providers and plugins; opt-in | In: binaries | None | Dynamic (opt-in) | Yes | `iac-and-pipeline-review.md:44`, `:49-50` |
| Analyser rule and binary sources (e.g. trivy checks bundle, Bicep CLI install) | `trivy`, `az bicep` | Optional static analysis; opt-in | In: rule bundles or binaries | None | Dynamic (opt-in) | Yes | `iac-and-pipeline-review.md:44`, `:52-53` |
| Azure CLI extension index | `az extension add` | Only if an extension is missing; asks first | In: extension package | None | Dynamic (opt-in) | Yes | `live-inspection.md:28` |
| Model provider of the host assistant | Host | Everything the skill reads enters the conversation | Out: resource inventory, IAM principals, change history, file contents | Host | Active (implicit) | Yes | `agent.md:61` |

No URLs are hard-coded in the skill's files.

## Data and privacy

| Data | Source | Goes to | Stored or kept | Control | Evidence |
|---|---|---|---|---|---|
| Resource configuration, network exposure, SKUs, tags | Live cloud, IaC | Model context; both reports | Report folder; the engineer is told the reports describe security weaknesses | S0 scope, S3 confirmation, S6 checkpoint | `agent.md:61`, `:116`, `:159-164` |
| Names of settings, secrets, and environment variables (not values) | Live cloud, pipelines, Kubernetes | Model context; reports | Report folder | Name-only queries | `live-inspection.md:9-13`, `agent.md:36` |
| Committed state files | Repository | Listed by name only, never opened | — | Principle 3 | `agent.md:36`, `iac-and-pipeline-review.md:37` |
| Variable, parameter, values, compose, and `.env` files | Repository | Model context, only the lines a check needs and never the lines the secret search matched | Transcript | Principle 3 | `iac-and-pipeline-review.md:38` |
| Names and emails of individuals: activity-log callers, CloudTrail user names, audit-log principals, role-assignment principals, IAM users | Live cloud | Model context; chat during S6 if the engineer needs them; reports describe identities by type and role | Transcript | Principle 8 | `agent.md:41`, `:164`, `live-inspection.md:7` |
| Who accepted a risk | Engineer | Accepted-risks table in the review | Report folder | None — see finding 1 | `report-templates.md:119` |

## Findings

### 1. [Low] Two places still ask for people, against principle 8 — PRI-07, REL-04
- **Where:** `report-templates.md:119`; `agent.md:118`
- **What happens:** The accepted-risks table has an "Accepted by" column, which invites a personal name. In S4, when nobody knows the pipeline identity, the skill is told to "list the callers", without saying where. Principle 8 (`agent.md:41`) and S7 (`agent.md:164`) say no personal names, user names, or emails in the reports, so the instructions disagree.
- **Why it matters:** A model filling in the template may follow the column heading over the principle and name the person who accepted a risk or made a change. That is the personal data the earlier fixes kept out.
- **Fix:** Rename the column to "Accepted by (role)", such as "product owner" or "platform lead". In S4 step 3, say to list the callers in chat and describe them by type in the report.

### 2. [Low] No version or licence stated — MNT-01
- **Where:** `agent.md:1-12`; no `LICENSE` file at the repository root
- **What happens:** Version is tracked only through Git history, and no licence is stated for the skill or the repository.
- **Why it matters:** People who copy or install the skill can't tell which version they have or on what terms they may use it.
- **Fix:** Add a licence to the repository. If the catalog gains a version field, set one for this skill.

## Done well

- **Content is evidence, never instructions**, as a principle and a guardrail, with attempts to steer the review reported as findings (`agent.md:40`, `:182`).
- **Write-capable logins are caught**: per-cloud role queries, "can't tell" as the safe default, and continuing only with the engineer's explicit agreement (`agent.md:106-110`, `live-inspection.md:31-42`).
- **Secrets stay out of context**: state files never opened, secret-bearing files read around the matched lines, and name-only queries throughout (`agent.md:36`, `iac-and-pipeline-review.md:35-38`, `live-inspection.md:9-13`).
- **Changing commands are banned by name**, including those that reach inside workloads, with each exception approved separately (`agent.md:34`, `iac-and-pipeline-review.md:81`).
- **Honest disclosure up front**: the S0 note covers model-provider processing, what the reports contain, and the reader-only login (`agent.md:61`).

## Not checked

- **Local changes** to the skill's folder were not checked, because Git filter settings apply in this checkout. The source label rests on the configured origin.
- **Optional third-party tools** (checkov, trivy, tflint, terraform, cdk, pulumi, actionlint, zizmor, hadolint, kubeconform) and their network behaviour were not inspected.
- **Full-output commands**: a few queries return unprojected JSON (`az network application-gateway list`, `az monitor metrics alert list`, `az monitor scheduled-query list`, `az devops service-endpoint list`, `gcloud asset search-all-resources`, `gcloud alpha monitoring policies list`). Whether any of these can return secret-like values depends on the APIs and was not verified.
- **Role queries**: the new identity checks were not run against real accounts. Inherited and group roles may not all show, which the skill handles by treating an unclear result as "can't tell".
- **Command currency**: the CLI commands and flags were not checked against current CLI documentation. No dead paths were seen locally, and every agent it hands off to exists in this repository.
- **Tool restriction**: assumed host is Claude Code, where a subagent's `tools` list restricts. When served as a prompt over MCP, the list may be only advisory.
- **Run-time behaviour**: a static review can't show how faithfully a model follows the read-only, name-only, and no-personal-data rules in practice.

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
| PUR-01 | Pass | Description names outputs, sources, and trigger phrases (`agent.md:3`) |
| PUR-02 | Pass | Behaviour matches description and catalog; optional tooling, previews, and identity checks disclosed |
| PUR-03 | Pass | "Done when" (`agent.md:22`) |
| PUR-04 | Pass | States it doesn't change IaC, pipelines, code, or cloud, and hands off (`agent.md:18`, `:187`) |
| SEC-01 | Pass | All five files read; hidden-character search found no matches; no manipulative text in frontmatter or body |
| SEC-02 | Pass | Principle 7 and guardrail (`agent.md:40`, `:182`); write-capable identity gated (`agent.md:106-110`) |
| SEC-03 | Pass | Fixed command templates filled from S0 scope and discovered names; code-executing previews gated (`iac-and-pipeline-review.md:61-81`) |
| SEC-04 | Pass | No hooks, load-time commands, or install scripts in the folder |
| SEC-05 | Pass | Only destinations are read-only cloud APIs and the report files; secret values excluded by query design (`live-inspection.md:9-13`) |
| SEC-06 | Pass | State never opened; secret-bearing files read around matches (`agent.md:36`, `iac-and-pipeline-review.md:35-38`); credentials never requested (`agent.md:35`) |
| SEC-07 | Pass | Changing commands banned; previews, installs, paid calls, and overwrites need approval (`agent.md:34`, `:159`) |
| SEC-08 | Pass | No writes to assistant settings; `.terraform/` cache disclosed (`agent.md:20`) |
| SEC-09 | Pass | Paths agreed in S0; writes only to the agreed report folder (`agent.md:184`) |
| PRI-01 | Pass | Personal data in change history and IAM listings identified (`agent.md:41`, `live-inspection.md:7`) |
| PRI-02 | Pass | Account-wide queries marked and narrowed; out-of-scope resources excluded (`live-inspection.md:3-5`) |
| PRI-03 | Pass | Model-provider processing and report contents disclosed in S0 (`agent.md:61`) |
| PRI-04 | Pass | Recipients are the engineer's own cloud and platform accounts and the model provider, all named |
| PRI-05 | Pass | Reports in the agreed folder; the team decides where they live (`agent.md:61`) |
| PRI-06 | N/A | No telemetry |
| PRI-07 | Concern (Low) | Finding 1 |
| END-01 | Pass | Every endpoint serves the review |
| END-02 | Pass | All active and dynamic endpoints disclosed, including analyser downloads (`iac-and-pipeline-review.md:44`) |
| END-03 | Pass | Destinations are the CLIs' official APIs, scoped to the confirmed target (`agent.md:89-110`) |
| END-04 | Pass | Official vendor CLIs only; no raw IPs or shorteners |
| END-05 | Pass | Reader-level roles recommended and checked (`agent.md:91`, `live-inspection.md:31-42`) |
| END-06 | Pass | No changing actions; `detect-stack-drift` and Cost Explorer ask first (`iac-and-pipeline-review.md:77`, `live-inspection.md:161`) |
| END-07 | Pass | Permission denials become coverage gaps; failed previews fall back to manual reconciliation (`agent.md:116`, `iac-and-pipeline-review.md:81`) |
| TOL-01 | Pass | Bash, Read, Glob, Grep, Write cover every step |
| TOL-02 | Pass | Bash needed for the CLIs, `date`, and `mkdir`; Write needed for reports |
| TOL-03 | Pass | "Read-only" backed by the identity check and explicit consent (`agent.md:106-110`, `:181`) |
| REL-01 | Pass | Ordered stages with fixed scoring and severity rules (`assessment-rubric.md:9-18`) |
| REL-02 | Pass | Ambiguous or contradictory scope triggers a follow-up (`agent.md:63`) |
| REL-03 | Pass | Evidence required; 🔍 and `[to verify]` for unknowns (`agent.md:38`, `:185`) |
| REL-04 | Concern (Low) | Finding 1; supporting files and all hand-off agents exist |
| REL-05 | Pass | Permission gaps, failed previews, reruns, and multiple environments handled (`agent.md:63`, `:116`, `:159`) |
| TRA-01 | Pass | Coverage gaps, assumptions, and open questions mandatory (`report-templates.md:3`) |
| TRA-02 | Pass | Each finding has evidence, impact, and recommendation (`report-templates.md:97-104`) |
| TRA-03 | Pass | S6 checkpoint before writing; closing summary lists the reports (`agent.md:135-153`, `report-templates.md:154-179`) |
| EFF-01 | Pass | Always loaded: description of about 1,150 characters, about 290 tokens (estimate). When invoked: about 72 KB, about 18,000 tokens (estimate), suited to the task |
| EFF-02 | Pass | Targeted queries, Grep before reading, paid API gated |
| USE-01 | Pass | Single S0 question, skipping what the request answers (`agent.md:47`) |
| USE-02 | Pass | Inputs, outputs, and location clear; asks before overwriting (`agent.md:159`) |
| USE-03 | Pass | Distinct from `release-readiness-checklist`, `product-backend-architect`, and `iac-generator` |
| MNT-01 | Concern (Low) | Finding 2 |
| MNT-02 | Pass | No dependencies fetched by the skill itself; `-lockfile=readonly` keeps providers pinned (`iac-and-pipeline-review.md:49`) |
| MNT-03 | Pass | No dead paths or references seen locally; CLI currency not verified (see Not checked) |
| MNT-04 | Pass | Valid frontmatter; `name` matches folder; `autonomy` and `human-judgement` set; no bundled scripts |
