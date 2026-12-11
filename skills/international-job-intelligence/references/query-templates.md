# Query templates and adaptive search

Replace [C] country, [E] exact employer/alias, [L] city/local office, [R] role synonyms, [V] native route/visa terms, [S] source domain, [ID] requisition, [D] dates. Quote phrases only where helpful; tool date filters discovery only, never proof of original date. Combine one or two terms per query to avoid brittle matching.

| Lane | Example queries |
|---|---|
| Official | `[C] official work permit skilled worker India`; `site:[government domain] [V] salary occupation employer register`; `[C] consulate India work visa application`; `[C] sponsor register / accredited employers / permits issued companies` |
| Reverse | `[C] [R] visa sponsorship relocation`; `site:[local board] [R] [V]`; `[C] machine learning international recruitment`; `[C] [R] apply from abroad`; local language equivalents |
| Hidden | `[E] [L] engineering expansion funding new office hiring`; `[C] [R] startup funding hiring`; `[E] graduate programme international applicants`; `[C] university research engineer vacancies` |
| Entity | `[E] [L] legal entity registration`; `[E] [C] careers office engineering`; `[E] [C] subsidiary operating name` |
| Visa | `[E] [C] work permit relocation`; `[E] [C] visa support applicant`; `[E] does not provide visa sponsorship`; `[E] [L] must already have right to work`; `[E] [V]` |
| Jobs | `[E] careers [R] [C]`; `site:[ATS discovered domain] [E] [R] [L]`; `"[ID]" [E]`; `"[job title]" [E] posted`; `[E] [R] hiring [L] after:[D]` |
| Recruiters | `[E] technical recruiter [C]`; `site:linkedin.com/in [E] talent acquisition [C]`; `[E] international hiring mobility recruiter`; `[E] campus recruiter early careers` |
| Managers | `[E] engineering hiring manager [L] [R]`; `[E] [R] engineering manager team blog`; `site:linkedin.com/in [E] [R] manager [L]` |
| Recent hires | `[E] recently joined software engineer [L]`; `site:linkedin.com/posts [E] "excited to join" [L]`; `[E] relocated from India [L]` (self-disclosure only); `[E] [R] "thank" recruiter` |
| Shared background | `[E] [candidate university] [L] engineer`; `[E] [candidate past employer] [R] [L]`; only when supplied by same candidate |
| Verify | `"[person name]" [E] [L]`; `"[person name]" former / previous / joined [other company]`; `"[ID]" closed`; `[E] [L] [R] no sponsorship`; retrieve original URLs |

Iterate: broad search -> extract candidates/entities -> source restricted -> role + location -> negative search -> independent corroboration -> record and stop after budget/diminishing returns. Search diverse sources rather than repeat same snippet; canonical original source per syndicated item. Use search engines available in host only. Do not automate logged-in LinkedIn or bypass restrictions. Record query, time, source family, results reviewed, new viable entities and block reason.
