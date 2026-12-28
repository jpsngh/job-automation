# Job automation

Local Windows job search workflow for a Codex agent with Ego Lite. It ranks leads, builds nine role-specific one-page résumé variants and tracks applications without committing candidate data. Python handles local files. The agent handles research and authorized application steps.

## Start locally
Use Python 3.11 or newer, PowerShell and Windows Segoe UI fonts. Install Ego Lite and its browser skill separately for browser work.

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe setup.py
~~~

Edit the three generated files in private/. Replace all examples with verified facts. Each job takes exactly two bullets. Keep each role summary short. Review preferences.md and targets.md.

~~~powershell
.\.venv\Scripts\python.exe -X utf8 build_bases.py
.\.venv\Scripts\python.exe fast_apply.py
~~~

Review all nine PNG previews and PDFs in Base-Resumes before use. Run setup only to initialize missing files. To migrate an existing profile, restore your local tracker and history before checking for duplicates. A fresh tracker has no knowledge of earlier applications.

## Run
Give the agent [the run instructions](RUN.md) and [workflow](Fast-Workflow.md). Edit the example schedule in your local scheduler only if needed. Cloning does not start an automation. No access tokens, personal profile, live schedules or application history are included.

## Records
The local tracker uses one row per employer and requisition after refresh. Record Pending immediately before submission and a separate outcome with a receipt afterward. Never retry an unresolved submission. Use Update-AppliedRatings.ps1 after saving the run CSV. Keep private files and all generated content out of Git. Inspect staged changes before publishing.

## Python-first discovery

After setup, run python -X utf8 discover_jobs.py. [Operating guide](Python-first.md) · [Public board list](boards.json) · [Employer directory](targets.md). The local agent checks the priority queue first and handles permitted forms separately. No GitHub scheduled action or private profile is required for discovery.

## Original résumé layout

For the approved ICAT layout, supply your own matching source as private/template.pdf, add the phone string to the private profile if needed, and set each role summary to four or five lines. Use the exact rendered name and contact text for verification. Run build_bases.py and review each preview. The renderer retains the existing page and links, replaces the summary and optionally inserts the phone. It rejects other source layouts. The template and personal profile are excluded from Git. Without a source PDF the example builder uses its generic layout.
