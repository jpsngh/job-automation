# Job automation

Local Windows job search workflow for a Codex agent with Ego Lite. It ranks leads, builds ten role-specific one-page résumé variants and tracks applications without committing candidate data. Python handles local files. The agent handles research and authorized application steps.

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

Review all ten PNG previews and PDFs in Base-Resumes before use. Run setup only to initialize missing files. To migrate an existing profile, restore your local tracker and history before checking for duplicates. A fresh tracker has no knowledge of earlier applications.

## Run
Give the agent [the run instructions](RUN.md) and [workflow](Fast-Workflow.md). Edit the example schedule in your local scheduler only if needed. Cloning does not start an automation. No access tokens, personal profile, live schedules or application history are included.

## Records
The local tracker uses one row per employer and requisition after refresh. Record Pending immediately before submission and a separate outcome with a receipt afterward. Never retry an unresolved submission. Use Update-AppliedRatings.ps1 after saving the run CSV. Keep private files and all generated content out of Git. Inspect staged changes before publishing.
