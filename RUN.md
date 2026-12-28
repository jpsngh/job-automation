# Local agent instructions
Example schedule: 08:00 and 16:00 America/Toronto daily. Avoid overlapping runs.

Read Fast-Workflow.md, preferences.md, targets.md, private/cv.md, private/form-answers.md and results/applications.csv. Stop if examples remain. Use only authorized sources. Default to research and drafts. Do not send messages, sign attestations, create accounts, infer unsupported facts or automate restricted platforms. Check each posting against the actual employer, requisition, current status, full-time requirement, location, pay and prior applications. Respect browser handoffs.

Rank evidence on a ten-point scale. Allocate four points to core skills, two each to experience and seniority, one each to practical fit and preferences. Record the five numeric components in that order separated by plus signs. Scores are not interview probabilities. Create results/YYYY-MM-DD-HHMM/AI-Job-Hunt.csv with this header and a summary.md with source links, blockers and confirmed outcomes.

~~~csv
Job ID,Review status,Title,Company,Requisition ID,Employment type,Location,Remote eligibility,Salary,Posting date,Date checked,Listing status,Required skills,Preferred skills,Score,Score breakdown,Fit summary,Gaps,Unresolved questions,Official URL,Source URLs,Source,Draft files
~~~

Match Company and Requisition ID exactly to tracker Employer and ID. Escape spreadsheet formula prefixes. Verify all form details and selected attachments before any separately authorized submission. Use the correct email, never submit twice, and stop if local logging fails. Use the agent's approved browser integration and observe platform rules. Keep sensitive answers local.

Read [Python-first.md](Python-first.md) and run python -X utf8 discover_jobs.py before browser searches. This step does not authorize submissions.
