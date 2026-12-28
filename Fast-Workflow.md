# Application workflow | updated December 27, 2026

These user-requested changes supersede earlier instructions on draft volume, channel priority and optional materials. Keep the dates, eligibility filters, résumé accuracy rules, privacy, disclosure and submission limits in the profile. A target of ten is a ceiling. Never lower standards to meet it.

## Before browsing
Read preferences.md, targets.md, private/form-answers.md, private/cv.md and results/applications.csv. Check active runs first. Review the last run's outstanding jobs and the local tracker once. Process newly posted roles first across all requested groups. Reuse the last 24 hours of source checks when runs are close together. Refresh changed or new listings. Expand to missed roles from the last 30 days. Skip repeats of closed or blocked posts unless facts change. Do not retry pending or uncertain applications.

## Time and selection
Use the 30-minute browsing budget for a rolling queue, without a listing or employer cap. Begin with a short parallel search across technical, ICAT, Amazon, municipal, rail, transit, union and other entry-level sources. Start applying as soon as a suitable verified listing is found. Avoid consecutive full-board rescans. Give most time to high-fit short applications. Prefer scores of 8+ first, then other eligible matches. Within similar fit prefer the newest, then higher pay and fewer required steps. Check titles, hard requirements, location, pay conflicts, posting date, source legitimacy and application method before preparing a file.

Use permitted routes only. Include Indeed Canada and LinkedIn leads via authorized channels, supplied listings, alerts already available or permitted public search results. No unauthorized scraping, scripted applications or browser automation on those services. Prefer an independently verified employer posting for the same vacancy, and check for cross-posts first. For a board-only job needing human action, save its link and best PDF in the manual list without submitting. Prioritize employer forms that allow automation and have no sign-in, short questions and a reviewable submission. Use public employer job feeds for discovery where permitted, never private submission endpoints. Do not assume a particular platform always allows it.

Run searches concurrently where possible, but submit one at a time. Avoid device location access. Use the city, not a street address, for search. Deny unrelated location requests in advance where supported. If a site requires a new login, account, verification code, CAPTCHA, signature, assessment, personal consent, a long imported history rebuild, or unsupported mandatory answers, park it promptly. Do not spend more than about 90 seconds investigating an obstacle. Do not force a timeout during upload, saving or submission. Respect user takeovers and browser stop instructions. Continue independent permitted work. Keep high-value blocked opportunities in the report. Batch any remaining essential questions at the end. Do not prompt for each ordinary skip.

## Résumés and form answers
Use Base-Resumes/verified.json and the nine active PDFs as the primary library. Select the strongest content match by duties. Helpdesk covers service desk, desktop and IT support. Network covers network admin, junior engineering and CCNA. NOC and SOC cover their own areas. Field covers data centres, cabling and field service. ICAT covers project coordination. Systems covers access control and CCTV. Dispatch covers communications roles. Operations covers rail, transit, municipal and utilities. For a close match use an exact verified copy with a unique job filename. If a material requirement warrants a change, edit a local role profile and rebuild, render and verify the revised version. Never run the bulk regeneration path for individual applications. Do not change verified employers, dates, titles or credentials. Confirm the correct PDF and parsed fields after upload.

Use private/cv.md and confirmed form answers for exact and clearly equivalent questions. Apply judgment to wording and supported work examples. Do not infer duration in a specific tool, medical or legal facts, protected attributes, consents, salary exceptions or security clearances. Only supply the original résumé email and verified phone to legitimate employers. Omit optional unknowns, extra drafts, outreach, optional cover letters and unnecessary profile edits. Tailor a short factual motivation answer when required. No outreach or separate email.

## Local commands and tracking
Use the bundled Python with -X utf8 in the saved profile. Commands below take positional arguments. Use a unique date/time run ID and unique job IDs. Keep secrets and personal answers out of timings.

- fast_apply.py mark RUN J001 discovered
- fast_apply.py check EMPLOYER REQUISITION URL TITLE
- fast_apply.py mark RUN J001 form_open
- fast_apply.py prepare RUN J001 Network EMPLOYER REQUISITION URL TITLE
- fast_apply.py mark RUN J001 blocked or fast_apply.py mark RUN J001 submitted

The helper checks tracker history, source hashes, PDF text, page count and exact copy. Run check before entering a form. On REVIEW, compare the actual requisitions and resolve duplicates before proceeding. A changed CV requires revalidation. Log real stages as they occur. The helper does not submit. Never run an application without checking the board's actual history where visible. For an uncertain submission record pending and do not retry. Preserve the pending write, submission receipt and original policy checks. Append final outcomes immediately. Refresh summary ratings once per batch at the end, not repeatedly during form filling. Keep one current status per application. Maintain the run-level AI-Job-Hunt.csv, scores and dated summary. Report counts, time to first confirmed application, portal blockers, links, any manual items, and next actions. Compare actual results after several runs. No guaranteed throughput.

Read Python-first.md before browsing.
