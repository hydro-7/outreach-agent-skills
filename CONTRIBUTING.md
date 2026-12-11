# Contributing to Outreach Agent Skills

Each skill is a self-contained package. Keep author-specific installation instructions, examples, dependencies and tests inside its own directory. The root README is the shared catalog and installation guide; the root AGENTS.md is common agent guidance.

## Add the email outreach skill

After the repository owner pushes the starter files and grants collaborator access, clone the repository and create a branch:

```bash
git clone https://github.com/hydro-7/outreach-agent-skills.git
cd outreach-agent-skills
git switch -c add-email-outreach
```

Copy the complete email skill's contents into `skills/email-outreach/`, replacing the placeholder README with its actual documentation. Do not create an additional nested wrapper folder. If the existing skill has a different canonical frontmatter `name`, either rename the directory to match that name and update the catalog/commands, or deliberately rename the skill and update its own references. Do not change identifiers silently.

The expected minimum is `skills/email-outreach/SKILL.md` with YAML frontmatter, including `name: email-outreach` and a useful `description`, plus a real README that describes setup, permissions, inputs/outputs, supported hosts, test commands and limitations. Include any required relative files such as `references/`, `scripts/`, `assets/`, `examples/` and `tests/`. Do not add fake tests or dummy functionality. Optional directories are needed only if the skill uses them.

Inspect the root README and update the Email Outreach status, description and commands to match the real skill. Update root agent guidance if needed. Add separate CI checks for the new skill if it has executable tests; keep existing international skill CI intact.

```bash
git add skills/email-outreach README.md AGENTS.md
git status
git diff --cached --stat
git diff --cached
git commit -m "Add email outreach agent skill"
git push -u origin add-email-outreach
```

If you also added a CI workflow or renamed the directory, stage those intended changes explicitly. Review staged changes for secrets and personal data. Open a pull request on GitHub from `add-email-outreach` to `main`, then review and merge with the repository owner. Contributors without collaborator access can fork and open a PR instead.

## Update a skill

Start from an up-to-date clean `main` branch:

```bash
git switch main
git pull --ff-only origin main
git switch -c update-international-job-intelligence
```

Edit the relevant skill only, run its tests, review the changes, commit and push the branch. Open a PR. Avoid simultaneous direct edits to the root README on `main`; reconcile catalog changes during review. Never use force pushes to resolve ordinary collaboration conflicts.

## Before merging

- Confirm `skills/<name>/SKILL.md` exists and its frontmatter name matches the directory.
- Confirm relative references resolve, scripts and examples are included, and documented commands are accurate.
- Run actual tests for changed skills; report skipped tests and live integration limits.
- Do not commit credentials, resume files, contact lists, email drafts containing personal data, logs, private research results or databases. Review `git diff --cached` even with `.gitignore`.
- Verify external actions require explicit authorization; document integrations and required secrets without embedding them.
- Update the root catalog when a skill becomes available or its name changes. Do not claim installation or live testing that has not occurred.

A maintainer may optionally publish individual skill ZIPs on the Releases page, with the skill folder at the archive root. Choose repository licensing together before promising redistribution or modification rights.
