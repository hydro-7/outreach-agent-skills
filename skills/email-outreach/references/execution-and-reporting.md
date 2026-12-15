# Execution And Reporting

## 11. Prepare a safe batch plan

Build an explicit contact-level plan for only the companies the user selected. If selection came from an interactive interface and the actual selected values are unavailable, do not assume all items were selected. Ask for the selected names or recover the actual submitted selection before sending. If the user authorized all eligible contacts within named companies, apply the checks individually; if scope is unclear, do not expand it. Never contact a different company simply because it was recommended earlier.

Suggested internal plan fields:

```yaml
sender_account: verified-account
as_of: actual-date-and-time
selected_companies: []
contacts:
  - company: verified-company
    name: verified-name
    email: verified-or-user-supplied-address
    address_status: verified-or-previously-used
    last_sent: date-or-null
    latest_reply_status: no-reply-or-supported-status
    company_excluded: false
    current_thread_id: real-id-or-null
    thread_message_count: actual-count-or-null
    latest_reply_message_id: real-id-or-null
    action: reply-or-new-or-draft-or-skip
    subject: actual-subject
    resume: actual-file-reference-or-null
    rationale: short-evidence-based-reason
    execution_status: planned
```

Before execution, recheck for recent replies, previous sends, duplicate recipients, delivery failures, active application status and company exclusions. If any eligibility check fails, skip that item and report why. Use individual emails, not a mass CC/BCC email, and limit the batch to the user's authorized scope. Use respectful frequency; do not evade sending limits, spam protections or account restrictions. If a user asks only for recommendations, return the plan without writing to their mailbox.


## 12. Drafting, sending and verifying through available tools

Use whichever authorized email connector is actually available. Discover and follow its current action schema. Do not hard-code a specific account identifier, file URI, Gmail message identifier or connector command into future requests. Do not use fake tool results, speculate about tool permissions, or claim a write succeeded without confirmation.

### Draft mode

When the user asks to write or save emails in drafts, create drafts without sending. Populate the actual To field with the intended verified or user-approved address; do not merely list addresses in the chat. Set the subject and complete body, attach the correct actual resume, and return the draft link or identifier. For multiple recipients, create separate drafts. Check for existing drafts to avoid duplicates. Verify the stored recipient, attachment filename and draft status when the tool supports it. If an attached draft cannot be edited in place, explain the limitation. Only recreate or replace it within the user's authorization, preserve its body and attachment, verify the replacement first, and remove the old draft only with permission and a supported action. Never send a draft merely because it was created.

### Send mode

If the user explicitly requests sending, verify the sender, recipient, mode, subject, body, attachments and latest eligibility. For a new email, attach the current role-appropriate resume. For a reply, use the correct existing message reference and respect the four-message rule. Send only the approved messages, one individually addressed email per recipient. Keep the action scope deterministic and avoid duplicate sends after retries. If a tool requires approval, respect the approval flow. If it is denied, unavailable, fails, or returns an ambiguous result, stop that action; do not retry through another route to bypass the denial. Check sent history before retrying an uncertain send. Do not mark a message sent unless the integration confirms it or the sent folder verifies it. A confirmed send is not guaranteed delivery, and does not confirm an opening or a reply.

### Tracker updates

If the user authorized updating their outreach tracker, record actual confirmed actions with the correct contact, company, local date/time, subject, thread link/ID, resume version, and send or draft status. Do not mark drafts as sent. Do not overwrite unrelated columns or histories. Record negative replies and exclusions at the company level and preserve the evidence date. If an existing tracker has limited columns, update only the appropriate cells and use a separate notes field or proposed status column only when authorized. If the tracker cannot be edited, report that it remains unchanged. Never fabricate dates or backfill an assumed action.


## 13. Report the result clearly

For a recommendation-only task, present companies due for follow-up, excluded companies with evidence, recently contacted companies to hold, and any special cases. Link to the relevant authorized mailbox or tracker records where available. Indicate the search date and scope. Do not claim that a company is currently hiring merely because no negative reply was found.

For a sending or drafting task, summarize the actual result in a compact table:

| Company | Replies sent | New emails sent | Drafts created | Skipped/failed | Notes |
|---|---:|---:|---:|---:|---|
| [Company] | [confirmed count] | [confirmed count] | [confirmed count] | [count] | [reason or link] |

Include the actual sender account, which resume versions were used, any unverified addresses, exclusions, failures, tracker update status, and what remains to be reviewed. Offer a reasonable next follow-up date subject to replies, not an automatic promise to send later. If the user requests ongoing reminders or automated checks, use an available authorized scheduling feature; otherwise do not promise background monitoring. Keep the user informed of real blockers and assumptions.


## 15. Final preflight checklist

- [ ] Correct candidate and sender account selected; no other account's personal information reused.
- [ ] Current request interpreted correctly: research, write, draft, send, or update.
- [ ] Selected company and contact scope verified; no unrelated recipients added.
- [ ] Company-level negative replies, campus restrictions, active offers and interview status checked.
- [ ] Latest sent messages, incoming replies, existing drafts, bounced addresses and duplicate aliases reviewed.
- [ ] Contact is due for follow-up; recipient preferences and stated timelines respected.
- [ ] Actual thread message count verified; reply will not increase an outreach thread above four messages.
- [ ] New thread used only when eligible and justified, not to bypass an exclusion.
- [ ] Accurate recipient name, address, company, role, duration, subject and application status.
- [ ] Message is specific, natural, concise, respectful and grounded in genuine relevant experience.
- [ ] No invented achievements, completed research, hiring responsibility or job vacancy.
- [ ] Correct latest role-specific resume resolved and actually attached when required.
- [ ] No unresolved placeholders or unsupported attachment claims in outgoing text.
- [ ] Explicit sending permission exists for the intended action; draft-only requests remain unsent.
- [ ] Results verified; actual send/draft status, skips and failures reported honestly.
- [ ] Tracker updated only if authorized and using confirmed action dates.

**Overall principle:** Send fewer, better, relevant emails. Match the candidate's real experience to the recipient's actual work, respect hiring feedback, preserve accurate records, and never let a follow-up schedule or thread limit override the user's intent or the recipient's boundaries.
