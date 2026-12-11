# Outreach Agent Skills

A shared collection of portable, independently installable [Agent Skills](https://agentskills.io/specification) for job intelligence and professional outreach. Install only the skill you need, or use multiple skills together when your agent supports it.

**Repository:** https://github.com/hydro-7/outreach-agent-skills

## Available skills

| Skill | What it does | Status |
| --- | --- | --- |
| [International Job Intelligence](skills/international-job-intelligence/) | Research overseas tech employers, immigration pathways, professional contacts and verified recent job openings. | Available |
| [Email Outreach](skills/email-outreach/) | Reserved for a contributor's email outreach skill. Capabilities and setup will be documented by its author. | Pending — not installable yet |

Each completed skill has its own `SKILL.md`, documentation and supporting files. The repository itself is a collection, not a single skill. The international skill is currently v1.0.0; its offline validation utilities are tested, but live agent research depends on the host and sources.

## 1. Quick start — give your agent this link

Copy this prompt into your preferred agent. Change the skill name if you want a different available skill.

```text
Set up the international-job-intelligence skill from:
https://github.com/hydro-7/outreach-agent-skills

Read the repository README.md and AGENTS.md and inspect the selected skill.
Detect my agent platform and install the COMPLETE selected skill folder in
its supported skills location. Prefer the native installer; otherwise use
the documented skills CLI or a manual copy. Use a user-level installation
if supported and approved; otherwise use a private project/workspace.
Preserve existing installations and approval prompts.

If native installation is unavailable, set up the skill as a workspace
reference instead. Verify the skill is readable, discoverable and its
supporting files are present. Run its documented offline tests if possible.
Check its runtime prerequisites and tell me exactly what succeeded, what
is blocked, and how to invoke it. Do not start a live job search or send
outreach yet. Do not claim persistent installation if you cannot verify it.
```

A tool-enabled agent can perform the supported setup steps. A link alone does not grant shell access, permission to install, or access to a private filesystem. Browser-only hosts may need a manual import; see Section 3. Do not install a skill marked pending. See [AGENTS.md](AGENTS.md) for agent-facing setup instructions.

## 2. Install via terminal (optional)

The open [skills CLI](https://github.com/vercel-labs/skills/blob/main/docs/commands.md) supports GitHub repositories and explicit skill selection. This route requires Node.js/npm, network access and a supported host. Review the source and any installer prompts before accepting.

```bash
# Discover the currently available skills
npx skills add hydro-7/outreach-agent-skills --list

# Install only the international job intelligence skill
npx skills add hydro-7/outreach-agent-skills --skill international-job-intelligence
```

Select your actual agent and installation scope when prompted. Examples for user-level installation on specific hosts:

```bash
npx skills add hydro-7/outreach-agent-skills --skill international-job-intelligence -a claude-code -g
npx skills add hydro-7/outreach-agent-skills --skill international-job-intelligence -a codex -g
```

Once the contributor publishes a valid `skills/email-outreach/SKILL.md` with `name: email-outreach`, it can be installed independently:

```bash
# Only after the email skill is published
npx skills add hydro-7/outreach-agent-skills --skill email-outreach
```

To choose both after both are available:

```bash
npx skills add hydro-7/outreach-agent-skills --skill international-job-intelligence --skill email-outreach
```

Use `npx skills list` to inspect installed skills. Confirm discovery in your host as well. For reproducible installs, use `hydro-7/outreach-agent-skills@<published-tag-or-full-commit-sha>` in place of the repository identifier. Do not invent a release tag. The CLI is optional third-party tooling; no unattended install or audit-bypass flags are required.

## 3. Native installation and manual fallback

When the CLI is unavailable, use the host's documented installer or copy the entire chosen directory. Clone the collection or download it via GitHub **Code → Download ZIP**:

```bash
git clone https://github.com/hydro-7/outreach-agent-skills.git
```

From `outreach-agent-skills/skills/`, copy only `international-job-intelligence/` (or another completed skill), keeping its directory name and all contents. Do not copy the collection root into a single skill location. Typical native locations, subject to host version and policy:

| Host | Personal / project skill directory |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/` or `.claude/skills/` |
| [Codex](https://developers.openai.com/codex/skills) | `~/.agents/skills/` or `.agents/skills/` |
| [GitHub Copilot](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/add-skills) | `.github/skills/` in a project; supported local hosts may also support `~/.copilot/skills/` |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | `~/.gemini/skills/` or `.gemini/skills/` |
| Cursor, OpenCode and others | Check current host documentation or select the recognized host in the skills CLI. |

The paths are relative to the home directory (`~`) or project root. Check the current host documentation if these paths differ. After copying, reload or restart if required and verify discovery. Keep the supporting directories next to `SKILL.md`.

### Browser / desktop agents

For hosts that support uploading custom skills, download the repository and ZIP the **individual skill folder**, not the whole repository. The archive for the international skill should contain `international-job-intelligence/SKILL.md` plus its references, schemas, scripts, assets, examples and tests. A standalone ZIP may also be available under [Releases](https://github.com/hydro-7/outreach-agent-skills/releases) if a maintainer publishes one.

If native imports are unavailable, use an accessible private workspace or a file-capable session. Provide the complete selected skill folder and explicitly ask the agent to follow its `SKILL.md` and references. This is a workspace/session fallback, not necessarily a permanent installation. A web-only agent that cannot retrieve supporting files cannot run the full skill reliably.

## 4. Verify setup and use the international skill

Live research requires permitted public web search and page reading. Python 3.10+ is optional for the bundled deterministic tools; there are no additional Python packages required by those tools. The skill is a research workflow, not an automated web scraper or hosted service. The email skill may have different prerequisites once published.

Run these from the cloned repository root, or equivalent installed skill path:

```bash
cd skills/international-job-intelligence
python -m unittest discover -s tests -v
python scripts/engine.py validate examples/empty-report.json
python scripts/engine.py window --as-of 2026-12-11
```

Version 1.0.0 expects 38 offline tests to pass, successful validation of the empty fixture, and a date range of 2026-11-28 through 2026-12-11 for that fixture. The fixture date is deliberately fixed; actual searches use the current execution date. Use `python3` or `py -3` if appropriate. These tests do not verify live websites, immigration facts or real-world hiring outcomes. If tests cannot run, report that explicitly and follow the manual validation fallback in the skill.

Once ready, tell your agent to use `international-job-intelligence` and provide a simple request:

```text
Germany
Netherlands + Booking.com
Japan + PayPay — English-speaking roles
Ireland — SDE, 2 years of experience
Finland — deep research, include startups
```

Country only = employer discovery. Country plus company = independent contact and vacancy research, immigration intelligence and recommended next steps. Relevant jobs must pass the skill's strict original-posting-date, status and matching checks. Unknowns remain unknown. No automatic outreach is sent by this skill.

Read the [international skill documentation](skills/international-job-intelligence/README.md) and [entry point](skills/international-job-intelligence/SKILL.md) for the full workflow, source registry, validation commands and limitations. The skill includes 25 country playbooks and 183 discovery source entries. These entries are research starting points, not necessarily currently verified sources.

### Setup receipt

An installing agent should confirm the platform, installed skill name(s), native/project/workspace scope, path, revision if known, registration or explicit read access, supporting file access, runtime prerequisites, tests passed/failed/skipped and remaining steps. If live access is blocked, it must not fabricate current findings.

## 5. Repository structure

```text
outreach-agent-skills/
├── README.md                        # Collection overview & installation
├── AGENTS.md                        # Agent-facing setup and contribution rules
├── CONTRIBUTING.md                  # Maintainer collaboration workflow
├── .gitignore                       # Shared safety and local-file exclusions
├── .github/workflows/
│   └── offline-tests.yml             # International skill CI
└── skills/
    ├── international-job-intelligence/
    │   ├── SKILL.md                  # Your agent's entry point
    │   ├── README.md                 # Skill-specific documentation
    │   ├── references/
    │   ├── schemas/
    │   ├── scripts/
    │   ├── assets/
    │   ├── examples/
    │   └── tests/
    └── email-outreach/
        └── README.md                 # Placeholder until contributor adds skill
```

Additional skills go in `skills/<skill-name>/`, each self-contained. A placeholder without `SKILL.md` is deliberately not discoverable by native skill installers. See [CONTRIBUTING.md](CONTRIBUTING.md) for adding a skill and opening a pull request.

## 6. Privacy, security and maintenance

The repository is public. Keep resumes, candidate profiles, email lists, outreach history, research reports, credentials, API keys, access tokens, databases and local configuration in a private workspace, not in Git. `.gitignore` helps avoid accidental commits but is not a substitute for review. Never store production secrets in examples or tests. Inspect any third-party skill before installing or executing its scripts; respect user approval and platform access restrictions. Drafting, research and external communication are separate actions: sending messages or submitting applications requires explicit authorization.

Each author owns the documentation and tests of their skill. Check [CONTRIBUTING.md](CONTRIBUTING.md) and run the relevant tests before merging. Licensing terms must be agreed by the maintainers; no repository-wide license has been selected yet.
