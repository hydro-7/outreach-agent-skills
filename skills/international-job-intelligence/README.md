# International Job Intelligence — Agent Skill v1.0.0

A reusable, evidence-first research workflow for overseas technical employment. Designed for Indian candidates applying from India, with profile details configurable and unknowns explicit. Built in the portable [Agent Skills format](https://agentskills.io/specification), rather than assuming a particular agent vendor. This is a research skill plus deterministic offline utilities, not a web scraper or a hosted recruitment service.

## Install and use

1. Extract the archive. Keep the `international-job-intelligence/` directory name and `SKILL.md` at its root.
2. In a skills-compatible agent, import/register the folder in the platform's supported skills location; if it accepts a ZIP, use this archive. If the host has no formal skills feature, attach or add the directory to its workspace and tell the agent to read `SKILL.md` and follow its referenced files. Do not upload sensitive candidate data to a shared workspace.
3. Ensure the agent has permitted public web search/page-reading capability for actual research. Python 3.10+ and a writable workspace are optional for offline scripts and persistence. No external packages, tokens, hardcoded search APIs, automated LinkedIn scraping, outreach bots or credentials are bundled.
4. Optionally supply the candidate's own resume or fill in `assets/default-config.json` (copy to a candidate-specific workspace, not shared code). Never use a different person's profile.
5. Invoke with a short prompt:

```
Germany
Netherlands + Booking.com
Japan + PayPay — English-speaking roles, deep research
Ireland — software engineering and ML, 2 years experience
```

Country alone invokes Mode A (rank employers). Country and company invokes Mode B (people and recent jobs independently). The last 14 calendar dates are strict: e.g. on 2026-12-11, 2026-11-28 through 2026-12-11 inclusive. If the candidate's experience or skills are unknown, jobs may be reported as uncertain leads but never verified matches. No need to fill every profile field before starting research.

## Included components

- `SKILL.md` — entrypoint and execution stages; references loaded progressively.
- `references/` — immigration, source authority, employer discovery, company intelligence, contact and vacancy pipelines, ranking, query templates, validation, persistence and runtime instructions.
- `references/country-playbooks/` — 25 country files plus extension template. 14 have build-time retrieved official-source leads; 11 additional countries are research seeds, not verified country assessments.
- `references/source-registry.json` — 183 entries, including 35 retrieved pages (build date 2026-12-11), 2 URLs that could not be retrieved, and other name-only research leads. These are starting points; do not copy as live evidence. Names-only entries have null URLs by design. Registry includes earlier research (IND, UK register, Make it in Germany, Work in Finland, Workindenmark, Relocate.me, The Stack) plus Japan-specific filters, Danish Fast-track and New Zealand accreditation.
- `assets/default-config.json` — default role families, blank candidate-specific fields, budgets and weights.
- `schemas/` — JSON Schema contracts for candidate, request, evidence and report.
- `scripts/` — offline validation, date arithmetic, canonical URL/dedup candidate detection, evidence-aware ranking and optional SQLite snapshots.
- `examples/` — request shapes, empty report and actual source-use walkthrough; no fabricated employer/contact/vacancy outputs.
- `tests/` — executable deterministic tests and separate live evaluation scenarios.

## CLI (from the skill directory)

```bash
python scripts/engine.py window --as-of 2026-12-11
python scripts/engine.py duplicates examples/empty-report.json
python scripts/engine.py validate examples/empty-report.json
python scripts/engine.py rank examples/empty-report.json --out ranked.json
python -m unittest discover -s tests -v
```

The research agent constructs the report by using its actual browser/search tools. It then invokes the scripts; the scripts themselves never retrieve URLs. The URL check is syntax only. The agent must open sources and verify the semantic claims independently. A `validate` success is not proof a job or person exists. Dedup detects exact keys and flags fuzzy candidates for manual resolution; it does not blindly merge rows. Scoring reports uncertainty bounds and evidence coverage, not chances of getting hired. JSON is the machine-readable intermediate; user output is readable tables with sources and an audit.

Optional SQLite cache only when user authorizes it and `request.persist=true`:

```bash
python scripts/engine.py save REPORT.json --db /your/private/path/intel.sqlite
python scripts/engine.py latest --db /your/private/path/intel.sqlite --country NL --company 'Booking.com' --as-of 2026-12-11 --out cache.json
python scripts/engine.py mark-outreach --db /your/private/path/intel.sqlite --id person-id --status reviewed --as-of 2026-12-11 --note 'User reviewed'
```

Snapshots retain the research record, not a global entity warehouse. No encryption is implemented; use a private workspace, avoid unnecessary personal details, and delete the DB with host filesystem controls when needed. Cached records are discovery leads until refreshed. Outreach state is user supplied; no messages are sent.

## Extending or changing

Add country metadata and source entries (record retrieval/access accurately), add a country playbook using `_template.md`, and update `references/country-index.md`. Do not change the core pipeline. Adapt tool invocation to your host; `SKILL.md` intentionally does not name APIs it cannot guarantee. Adjust weights in request JSON; exact positive factors must sum to 100. Weights are heuristic. Candidate experience, language and work rights are never assumed.

## Quality and limits

Offline tests were actually executed; see `tests/TEST-RESULTS.txt`. The build also rechecked 35 source pages through web research. The live end-to-end evaluation suite has not been executed against a deployed agent. Link availability, date authenticity, real-world immigration eligibility, source interpretation, outreach relevance, search coverage and prompt-injection resistance remain host-dependent and require live review. Treat this as a tested initial implementation suitable for pilot use, not a certified production deployment. In particular, the validator cannot discover hidden contradictions, verify claimed source excerpts, or make legal decisions. No hardcoded visa salary thresholds because they can change. Report inaccessible sources and uncertainty, and do not fabricate. A host without web access can produce only a research plan, not verified current findings.
