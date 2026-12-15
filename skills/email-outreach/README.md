# Personalized Career Outreach

An account-independent AI skill for researching recruiters, writing personalized internship and job outreach emails, selecting role-specific resumes, and managing respectful follow-ups using a mailbox and an outreach tracker.

The aim is to send fewer, better, relevant emails — not to maximize outreach volume. The skill adapts to the current candidate's actual qualifications, target roles, previous conversations and preferences.

## Overview

[`SKILL.md`](./SKILL.md) contains the core operating instructions and links to detailed reference files for an AI assistant. It covers the entire workflow, from identifying relevant hiring contacts to checking email history, preparing drafts, sending authorized messages and reporting the outcome.

| Capability | Description |
| --- | --- |
| Recruiter research | Identify relevant university recruiters, hiring managers, technical leaders and researchers using current, reliable evidence. |
| Personalized emails | Connect a candidate's genuine experience with the recipient's team, research or engineering work. |
| Resume selection | Choose the latest suitable resume for each role instead of attaching the same resume everywhere. |
| Follow-up planning | Compare an outreach tracker with actual sent messages, incoming replies and drafts. |
| Company exclusions | Stop generic outreach across a company when a relevant contact confirms that suitable openings are unavailable. |
| Thread management | Limit continued cold outreach threads to four total messages, including genuine incoming replies. |
| Drafting and sending | Create individual emails with the correct recipient, subject, body and attachment; send only with explicit authorization. |
| Reporting | Provide confirmed outcomes, skipped contacts, failures and tracker update status. |

## Getting started

Extract the entire `personalized-career-outreach` directory, preserving `SKILL.md` and `references/`. This package follows the [Agent Skills specification](https://agentskills.io/specification). Use the supported skill installation procedure in your agent host. For Codex, place the directory under `.agents/skills/` in the repository or the user-level skills directory; see [OpenAI's build skills documentation](https://learn.chatgpt.com/docs/build-skills). For Claude Code, place it under `.claude/skills/` in the project or `~/.claude/skills/` for personal use. For hosts with file upload but no native skills, upload the core file and all four reference files together. No programming or API key is required simply to use the writing instructions.

```text
personalized-career-outreach/
  SKILL.md
  README.md
  references/
    profile-and-research.md
    email-writing.md
    follow-up-policy.md
    execution-and-reporting.md
```

The agent should load only the relevant references for read-only tasks and all four before a mailbox write.

Provide the candidate's latest resumes, target opportunities and preferred writing style. If you want the assistant to check previous correspondence, create drafts, send emails or update an outreach tracker, connect the corresponding mailbox and file or spreadsheet service using the platform's authorized integrations.

The skill does not contain a hard-coded candidate identity, account ID, recipient list or resume filename. It uses the current candidate's supplied information and authorized sources. It does not grant mailbox access or sending permissions by itself.

### Recommended inputs

| Input | Purpose |
| --- | --- |
| Candidate profile | Name, education, graduation date, relevant experience and signature. |
| Target opportunities | Preferred roles, locations, internship dates and duration, or full-time availability. |
| Resume files | Current, candidate-approved versions for relevant technical domains. |
| Mailbox | Previous outreach, substantive replies, drafts, delivery failures and thread counts. |
| Outreach tracker | Contact records, last emailed dates, companies, statuses and notes. |
| Preferences | Email tone, subjects, follow-up interval, and permission to update records. |

For example, a candidate can supply this context alongside the skill:

```text
Use SKILL.md for all my career outreach.
Candidate: [Name]
Target: [Role, season, duration, location]
Resume files: [Latest versions attached]
Outreach tracker: [File or link]
Email account: [Intended sender]
Use my actual qualifications and email history. Do not invent experience,
addresses, application status or hiring activity. Draft by default and
send only when I explicitly request it.
```

## How the workflow works

```mermaid
flowchart TD
    A[Identify candidate and requested action] --> B[Research relevant company and contacts]
    B --> C[Check tracker and mailbox history]
    C --> D{Company or contact excluded?}
    D -->|Yes| E[Skip and report reason]
    D -->|No| F{Outreach justified and due?}
    F -->|No| E
    F -->|Yes| G[Select role-appropriate resume]
    G --> H{Existing thread count}
    H -->|No prior thread| I[New personalized email]
    H -->|1 to 3 messages| J[Reply in existing thread]
    H -->|4 or more messages| I
    H -->|Unknown| K[Verify thread before proceeding]
    I --> L[Review recipient, content and attachment]
    J --> L
    L --> M{Explicit sending authorization?}
    M -->|No| N[Prepare draft or recommendation as requested]
    M -->|Yes| O[Send individual authorized email]
    O --> P[Verify result and report]
    N --> P
    P --> Q[Update tracker only if authorized]
```

## Resume selection

The assistant reads the actual resume content before selecting the most relevant version. Filenames alone are not sufficient evidence of role suitability.

| Role | Recommended emphasis |
| --- | --- |
| Software engineering | Backend, full-stack, APIs, databases, platform engineering and algorithms. |
| Generative AI engineering | LLM applications, RAG, retrieval systems, agent implementation and deployment. |
| Agentic AI research | Agent reliability, retrieval supervision, distillation, efficient LLMs and research evaluation. |
| Machine learning and data science | Modeling, datasets, experiments, deep learning, forecasting and quantitative results. |
| Hybrid or general engineering | The resume that best matches the primary responsibilities and recipient's focus. |

Attach one relevant current resume to a new email unless the candidate requests otherwise. A normal reply can refer to the resume in the original message if it is still appropriate. A fresh email after the thread limit includes the appropriate resume. If a needed attachment is unavailable, report the limitation instead of claiming it was attached.

## Email writing style

Emails use concise, natural and professional English. They introduce the candidate and purpose early, explain a genuine technical connection, present relevant experience, and make a specific respectful request. Claims about company initiatives, job openings, completed research and prior applications must be grounded in evidence.

The default cold outreach subjects are `An Email Worth Noticing` and `Related to [Company Name] Opportunities`. Alternate them when appropriate. A specific application may call for a descriptive subject and job ID. Replies preserve the actual thread subject. The skill includes complete recruiter, technical-leader and follow-up examples.

### Example prompt for a new email

```text
Find relevant early-careers recruiters and technical hiring managers at
[Company] for [Role]. Check my previous outreach first. Write individual,
personalized emails using my actual experience and the most relevant
resume. Save them as drafts with the recipient addresses filled in.
Do not send anything.
```

## Follow-up policy

The default follow-up interval is seven calendar days after the last relevant outreach, subject to replies, recipient-requested timelines, holidays, repeated unanswered emails and the user's instructions. This is a review interval, not a requirement to send a new message every week. Use actual sent dates rather than relying solely on tracker dates.

### Company-level exclusion

When even one relevant contact confirms no suitable internships, no applicable openings or closed hiring, exclude the entire company from generic follow-ups for the relevant campaign. Do not email a different recruiter merely to circumvent the response. Record the source, date and scope of the reply.

| Situation | Action |
| --- | --- |
| No suitable openings or hiring closed | Exclude the company from generic follow-ups. |
| Campus-only or other eligibility restriction | Exclude the campaign if the candidate is ineligible. |
| Team-specific negative reply or individual rejection | Hold generic company outreach conservatively; record the actual scope. |
| Accepted offer or active onboarding | Stop cold outreach; handle requested onboarding correspondence separately. |
| Active interview or assessment | Use process-specific correspondence only when appropriate. |
| Asked to wait | Respect the requested timeline. |
| Resume forwarded or under review | Consider a restrained follow-up when appropriate; this is not a rejection. |
| Bounce, blocked address or opt-out | Do not resend to the affected address. |
| Out of office | Wait until a reasonable time after the recipient returns. |

### Four-message thread limit

Count actual messages in the existing cold outreach thread, including the original message and incoming replies. Quoted email history does not count as separate messages.

| Current message count | Next action, if otherwise eligible |
| ---: | --- |
| 0 | New email with the relevant resume. |
| 1 | Reply in the same thread; resulting count is 2. |
| 2 | Reply in the same thread; resulting count is 3. |
| 3 | Reply in the same thread; resulting count is 4. |
| 4 or more | Do not extend the thread. Start a new personalized email with the relevant resume only if further outreach is justified and authorized. |
| Unknown | Verify the thread before proceeding. |

A new thread must never be used to bypass a negative hiring response, opt-out, or repeated lack of interest. Interview, offer and onboarding discussions are separate from cold outreach and should retain their necessary conversation history.

## Example commands

| Task | Prompt |
| --- | --- |
| Audit outreach | `Check my tracker and email history. Tell me which companies are due for follow-up today, and which companies should be excluded.` |
| Research contacts | `Find relevant recruiters and engineering leaders at [Company]. Check whether I have already contacted them and verify their professional contact details.` |
| Draft outreach | `Write personalized emails to the eligible contacts at [Company] and save them as Gmail drafts with suitable resumes attached.` |
| Send selected follow-ups | `Send follow-ups to [explicit company names]. Apply the company exclusions, four-message rule and role-specific resume policy.` |
| Review existing drafts | `Check my saved drafts for correct recipients, subject lines, attachments, personalization and duplicate messages.` |
| Update the tracker | `Update my outreach tracker with confirmed sends, replies and company exclusions. Do not mark drafts as sent.` |
| Handle an active application | `Review my correspondence about [role or company] and draft a respectful update request based on the actual process status.` |

## Permissions and safety

Researching, writing and drafting are not authorization to send. The assistant must verify the intended account and selected recipients before executing any authorized sending action. If the actual selection from an interactive checklist cannot be retrieved, the assistant must obtain the selected company names rather than assume the entire list was selected.

Use verified, previously used or candidate-approved professional email addresses. Guessed addresses must be identified as unverified and must not be silently used to send personal documents. Avoid duplicate emails, bulk CC/BCC outreach, invalid addresses and attempts to bypass mail-provider restrictions. Respect permission denials and verify uncertain sending results before any retry.

The assistant should report successful sends, drafts, skipped contacts and failures separately. A successful send is not proof of delivery, a reply or a job opening. Tracker updates require authorization and must reflect actual confirmed actions.

## Files and customization

| File | Purpose |
| --- | --- |
| [`SKILL.md`](./SKILL.md) | Core instructions and links to the detailed reference files. |
| [`README.md`](./README.md) | Setup guide, workflow, usage examples and operating policies. |

Customize candidate information through the supplied profile and resumes, not by embedding one user's private information in the reusable skill. The default subject pattern, tone, follow-up cadence and target role preferences can be changed through explicit user instructions. The skill is designed to work with different accounts and assistants, provided the necessary tools and permissions exist.

## Limitations

This is an instruction-based skill, not a standalone email automation program. It does not install connectors, authenticate accounts, verify email ownership automatically, guarantee access to historical messages or run in the background. Features such as sending, saving drafts, editing drafts with attachments, and spreadsheet updates depend on the host assistant's available integrations. If a capability is missing, the assistant should provide a useful alternative and clearly state what has not been completed.

The skill cannot guarantee recruiter responses, interviews or offers. Its purpose is to make outreach more relevant, accurate, organized and respectful.
