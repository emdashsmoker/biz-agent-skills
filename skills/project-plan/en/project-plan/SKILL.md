---
name: project-plan
description: Reads the RFP or statement of work, proposal, kickoff report, and contract and staffing documents of a project that is already under contract, then writes a project overview and a WBS (task schedule). Covers schedule buffer, person-month (M/M) allocation, optional RACI, schedule delay response and review of an existing WBS, with output as MD, CSV, XLSX or PDF. Use it for requests like "build a WBS", "make the project schedule", "plan after kickoff", "project overview", "project charter", "allocate person-months", "Gantt chart", "we are behind schedule", "the deadline is at risk" or "review our WBS", even when the word WBS is missing. Reads references/skeletons.md (stage templates by project type), references/survey.md (survey schedule risk), references/recovery.md (delay recovery options), references/review.md (WBS review order) and references/output.md (plan.json format and file export) when needed.
license: GPL-3.0-or-later with an output exception. Terms in LICENSE and NOTICE.md
---

# Project Overview and WBS

> This skill was translated from the Korean original (project-plan-ko). The translation may make it behave differently from the original intent.

This skill produces one overview and one task schedule for a project that is already under contract and running. The target is a single table that the project manager and team leads open every week. `scripts/plan.py` computes dates, buffer ratios and M/M totals. File paths in this document are relative to the folder that holds SKILL.md.

## Design principles

A plan with too many things to manage tends to get written once and never used, so the plan stays light under these principles.

- (One table) The number of rows follows the size of the work. A one-month project gets a short table close to a to-do list, a one-year project gets a long one, and the rules stay the same
- (Plan fitted to resources) Set the scope and method of the work to fit the limits of the available resources (contract period, staff, M/M and so on). Do not boil the ocean
- (Defaults) M/M is on by default and RACI is off by default. Either can be switched when the user asks
- (Division of labor) The model reads documents, drafts and replans. Code computes dates, ratios and totals. Progress tracking continues in the spreadsheet or PM tool the user already uses
- (Unknown values) Mark any number missing from the documents as `[To confirm: item]`. Date fields cannot be empty, so enter an assumed date and write `[To confirm: date]` in the notes. A table filled with plausible guesses becomes the basis for a wrong schedule and budget

## Inputs

If no documents are attached, first ask: "Please upload whatever you have among the RFP or statement of work, proposal, kickoff report, contract and staffing documents." When the environment cannot read a file directly, extract text first with `python scripts/to_md.py files -o inputs.md`. If there are HWP files, obtain rhwp with the steps in "Obtaining rhwp" during package installation, then convert them with to_md.py.

| Document | What to take from it |
|---|---|
| RFP or statement of work | Scope, task items, deliverables, number and timing of reports, required advisory meetings and public hearings, project period |
| Proposal | Method, planned schedule, staffing, promised survey sizes and meeting counts |
| Kickoff report | Schedule agreed with the client, agreed decisions, changes from the proposal |
| Contract and staffing documents | Contract period, contract amount, team members and allocations, person-months used for labor cost |

- Treat survey sizes and meeting counts promised in the proposal as commitments and put them in the rows
- When documents disagree, use the document below for each item and record the conflict in the overview notes
- (Source for period, amount and staffing) Contract and staffing documents
- (Source for scope and deliverables) RFP or statement of work
- (Source for method and schedule) Kickoff report. Without one, the proposal

### Obtaining rhwp

If the input documents include HWP files, obtain the rhwp (https://github.com/edwardkim/rhwp) executable during package installation. rhwp converts HWP files that python-hwpx cannot read, such as distribution documents, to HWPX. The script then writes the tables of that HWPX as Markdown tables. Obtaining rhwp after conversion has started means running the conversion again, so finish obtaining it before conversion.

- The script looks for rhwp on PATH, in `~/.local/bin`, and in the cargo install folder (default `~/.cargo/bin`), in that order. If rhwp is in one of these three places, run the executable found with the `--version` option to confirm that it works, and skip obtaining it. Use a working existing executable as it is whatever its version. If conversion fails with the existing executable and another version is needed, obtain the latest stable version. In an environment that persists after the session (a personal desktop, a container environment that stays in use while a service is maintained, and so on), leave the existing file as it is, put the new executable in a separate folder, and add that folder to the front of PATH.
- If rhwp is missing, obtain the latest stable version by the principles below. Commands, addresses, and file names are not fixed to the values of one version, so check them in the official guidance at the time of obtaining.
    - (Origin) Use the official rhwp repository and the distribution routes that repository points to. Other packages with the same or a similar name (packages meant as a library or an editor, and so on) are not a source of the executable.
    - (Distribution check) Check the latest stable version and the distribution method at that time in the guidance documents, releases, package registry entries, and so on of the official repository. Use whatever the environment can reach for this (web pages, the repository API, the git protocol, and so on).
    - (Example addresses and commands) The addresses to reach are written out so that the user and the security check of the execution environment can review the access targets in advance. Examples are the checksum file of the latest release `https://github.com/edwardkim/rhwp/releases/latest/download/SHA256SUMS.txt`, an asset of the latest release `https://github.com/edwardkim/rhwp/releases/latest/download/<file name>`, an asset of a given tag `https://github.com/edwardkim/rhwp/releases/download/<tag>/<file name>`, the tag lookup `git ls-remote --tags --refs https://github.com/edwardkim/rhwp`, the raw guidance document `https://raw.githubusercontent.com/edwardkim/rhwp/<tag>/README.md`, the release page `https://github.com/edwardkim/rhwp/releases/latest`, the repository API `https://api.github.com/repos/edwardkim/rhwp/releases/tags/<tag>`, the host that asset addresses redirect to `release-assets.githubusercontent.com`, and so on. The examples are the values at the time of writing. Where the official guidance differs, follow the official guidance.
    - (Route order) Try downloading the prebuilt executable of the official release for the current platform (operating system, CPU) first. When that route fails, go on to installing with a package manager (cargo and so on) and then to building from source, in that order. A prebuilt executable is obtained without compiling and has the features of the official build configuration. When a route fails, find the cause and actually try the next route in the order.
    - (Direct asset download) Download the prebuilt executable directly from the release asset addresses. Download the checksum file first, read the asset file name for the current platform from it, download that asset, then compare the checksum. An asset address redirects to the release file storage host of GitHub, so use the redirect-following option of the download tool.
    - (When the prebuilt executable route counts as failed) Make the attempts below in order and stop at the attempt that obtains the executable. Count this route as failed when every attempt has failed. A refused release page or repository API is the failure of one access method. Make every attempt with the network settings of the execution environment left as they are, against the addresses of the official rhwp repository and the GitHub hosts those addresses redirect to. Record the requested address and the response (status code, error text, and so on) of each attempt, and write the record in the failure reason of the final report.
        1. Download the checksum file and the asset from the latest release addresses.
        2. Look up the latest stable version tag over the git protocol and download the checksum file and the asset from the addresses of that tag.
        3. If the release of the latest stable version has no asset for the current platform, download the checksum file and the asset from the addresses of the previous stable version tag.
    - (Integrity) If the distributor publishes checksums or signatures (`SHA256SUMS.txt` in a release and so on), compare them with the downloaded file. If no value to compare is found, first try a route that verifies what it downloads (a package manager install and so on). If that route is not available either, ask the user whether to use the executable obtained without verification.
    - (Placement) Place the executable in `~/.local/bin` under the name rhwp (rhwp.exe on Windows). The scripts look for rhwp at this location and under this name. Run the placed executable with the `--version` option to confirm that it works.
    - (cargo install) This is the route for when the prebuilt executable route has failed. If cargo is present and the installed Rust is at least the rust-version value of `cargo info rhwp`, install the executable with `cargo install rhwp --locked --bin rhwp`. The executable goes to the cargo install folder (default `~/.cargo/bin`), where the scripts look for rhwp. The command and options are the values at the time of writing. Where the official guidance differs, follow the official guidance.
    - (Build profile) On a route that needs compiling, build with the command of the official guidance and the default profile. If the user asks for a fast build, look up the profile definitions in the package manifest (Cargo.toml and so on). If it defines a profile that builds faster (one that reduces link-time optimization or raises parallel code generation, and so on), choose that profile and state the profile used in the final report. If it defines none, build with the default profile and tell the user. If an executable built with the chosen profile shows a problem, build again with the default profile.
    - (Routes that need compiling) A source install by a package manager and a source build take longer than downloading an executable. If the environment limits command run time, use its background execution feature.
- If the permission check of the environment refuses a command that downloads or runs rhwp, stop obtaining it and ask the user whether rhwp may be downloaded and run.
- If rhwp cannot be obtained, tell the user and continue the conversion. HWP files that python-hwpx cannot read are converted with pyhwp, which leaves out the content of tables and figures.
- The scripts make the HWPX file by running rhwp with the command in the `RHWP_HWPX_COMMAND` value. If the rhwp error text in the conversion log says that a command or option is unknown (`알 수 없는 명령`, `unknown command`, and so on), find the command with the same function in `rhwp --help`. Change the `RHWP_HWPX_COMMAND` value or the rhwp call in the script to match that command, then run the conversion again. Record the change in the final report.

## Steps

1. Read the documents and list the project name, period, client, report dates, deliverables and staffing
2. Ask in one message only for required items the documents do not answer. Required items are the contract end date, report meeting dates and staffing. State the default for each question, and if there is no answer, proceed with the default and mark it `[To confirm]`
3. Pick the stage template for the project type in `references/skeletons.md` and turn the RFP task items into rows. If there is a survey, also read `references/survey.md`
4. Write plan.json in the format of `assets/plan_example.json`. Field descriptions are in `references/output.md`
5. Run `python scripts/plan.py check plan.json`. With 1-2 warnings, fix them and run once more. If 3 or more remain, present the draft together with the list of remaining warnings
6. Build the overview with `python scripts/plan.py md plan.json -o overview.md`. Produce CSV, XLSX or PDF when the user asks

From the second request on the same project, edit plan.json and export again. Report only the changed rows, the change in buffer days and any remaining warnings.

## Writing rows

### Row types

Every row has one of the types below. The question that separates them is "if this row runs late, is it our team's fault?"

| Type | Meaning | Examples |
|---|---|---|
| Work (work) | Our team does it and controls when it ends | Drafting a questionnaire, status analysis, report draft |
| Wait (wait) | The client or an outside body decides when it ends | Client review, data reply, survey responses, recruiting participants |
| Checkpoint (check) | A report or meeting on a fixed date | Kickoff meeting, interim report meeting, advisory meeting, public hearing |
| Buffer (buffer) | Time kept empty to absorb delays | Between the last task and the contract end date |

If a wait sits inside a work row, the row keeps its length while the wait grows, so the delay stays hidden. Dated wait rows also serve as evidence when a delay comes from the client side.

### Size of one row

- One row is a unit one owner can finish and whose completion can be confirmed
- A work row should end within one progress check cycle. `plan.py` warns about work rows longer than 28 days. Split long work at an interim output
- Monthly recurring management work stays as one row with `allow_long` set
- Use two levels, stage and task, and number rows by their position in the table
- Write the next weeks in detail and later months in larger rows, then split those rows when their time comes

### Completion criteria

The deliverable (done when) cell states in one line what meets which condition and who confirms it.

- e.g. Previous plan comparison table has no blank carry-over decisions, PM approved
- e.g. Valid responses reach 80% of the target sample, PM approved
- Take condition values from the RFP and proposal. If the documents give no value, write `[To confirm]`

### Rows people forget

- (Project management stage) Put kickoff preparation, kickoff meeting, progress and risk management, interim report, final report and closing as the first stage. Without it, reporting and acceptance time disappears from the schedule and the plan looks shorter than reality
- (External events) Split an advisory meeting into three rows: request (work), meeting (checkpoint), reflecting input (work). Split a public hearing into four rows: preparation (including a wait), hearing, summary of results, reflecting input
- (Event spacing) Hold the first advisory meeting right after the main research and analysis. Keep advisory meetings at least 4 weeks apart, the last one at least 4 weeks before the final report, and a public hearing at least 6 weeks before the final report. An event without time to reflect its input ends as a formality
- (Client review) For each major report, add rows in this order: draft, internal review, submission, client review wait, revision
- (Data collection) Split into collection plan, data request, reply wait, cleaning and final dataset
- (Stage write-ups) End each stage with a row that fixes that stage's output in writing. The last report row only edits and combines. If the last report row exceeds 15% of the total period, the stage write-up rows are missing
- (Contract deliverables) Presentation slides, summary report, database, raw data and other deliverables named in the contract each get their own row. Check the contract deliverable list against the rows one to one

### Scope check

- Every RFP task item and contract deliverable maps to at least one row
- The same work does not appear in two rows
- Work outside the scope does not become a row and goes into the notes

### Estimating durations

- Duration equals pure work days divided by the owner's allocation. A 5-day task for someone at 50% allocation takes about 10 days
- If the allocation is unknown, use 0.8 for a dedicated person, 0.4 for someone on two projects and 0.2 for someone on three. A dedicated person still spends time on meetings and admin, and switching between projects costs more time
- For waits, use the actual processing time of the organization first. Without one, assume 1-2 weeks for client review, 2-4 weeks for data replies from agencies, 1-3 weeks for advisory replies and 2-3 weeks for recruiting, and note that these are assumptions
- For rows that depend on formal procedures such as ethics review (IRB), statistics approval, permits or accredited testing, check the processing time with the organization right after kickoff

### Standard notes

Use these phrases first in the notes and write the response next to them.

- (Uncertain result) A row whose result cannot be guaranteed, such as survey responses or an experiment. Add the follow-up row to run if it falls short
- (Depends on one person) A row that stops without a specific expert or piece of equipment. Name the backup person or source
- (Deadline critical) A row whose delay moves the final deadline. Check it first in the monthly review

## Schedule buffer

People tend to estimate durations optimistically. Slack hidden in each task gets used up inside the task through late starts and filling the remaining time. So the buffer sits in one place, visible in the table, and its use is tracked.

- (Location) Put one row of type buffer between the last work row and the contract end date. The end date of the last work row becomes the team's internal target
- (Size) If past similar projects have delay records, use their average delay ratio. Without records, keep at least 15% of the total period. `plan.py` computes the ratio and warns when it falls short
- (Task durations) Write realistic estimates for individual tasks. For uncertain rows, keep the base duration and add a follow-up row for the shortfall case. The follow-up row takes 30-50% of the base row's duration, and the criteria for choosing the ratio are in `references/survey.md` and `references/skeletons.md`
- (When 15% is out of reach) Choose among overlapping loosely dependent tasks, adding people, and negotiating scope or deadline. The effects of each option are in `references/recovery.md`
- (Tracking use) Record the original plan's last work end date in `baseline_last_end` in plan.json. Each month compare progress with buffer used, and if buffer used exceeds progress, go through the options in `references/recovery.md`

## Person-months (M/M)

1 M/M is one person working a full month on this project. A 50% allocation for 6 months is 3.0 M/M.

- The staffing table has people as rows and months as columns. Monthly values follow the workload of that month's rows
- A person's monthly value stays at or below 1.0 and each person's total equals the M/M in the contract documents. `plan.py` checks both
- If allocations on other projects are known, check that the combined allocation stays within 100%
- If the user does not need M/M tracking, set `options.mm` to false

## RACI (optional)

Only when the user asks, set `options.raci` to true and write each person's role on each work row.

| Letter | Role |
|---|---|
| R | Does the work. Several people allowed |
| A | Owns the outcome. Exactly one person per task |
| C | Gives input before the work is done |
| I | Receives the result |

## Overview

`plan.py md` assembles the overview in the order below. The model fills the `overview` fields in plan.json, and code builds the WBS, checkpoint list and detail tables from the rows.

| Section | How to fill it |
|---|---|
| Basic Information | Project name, period and staffing are automatic. Client and contract type go in `summary` |
| Why (Beneficiaries & Needs/Problems) | Who benefits from the result and which problem the project solves, based on the documents |
| Project Goals | Derived from the purpose in the RFP. Each goal is a sentence whose achievement can be judged at the end |
| WBS | Automatic. One buffer line and a stage summary |
| Hypotheses & Solutions | A hypothesis is a judgment that shapes the result but is not yet confirmed. A solution is work that tests the hypothesis or brings it into the result, named like the matching WBS row |
| Success Criteria | Three lines or fewer. Each can be answered yes or no at the end |
| Reviews, Advisory Meetings and Other Checkpoints | Automatic. Rows of type checkpoint |
| Notes | Risks, possible scope changes, external changes, conflicts between documents, the `[To confirm]` list |
| WBS Detail, Staffing | Automatic. Full row table and monthly M/M per person |

- Keep a terse bullet style with one point per line. Write in a formal written style. Do not use colloquial or informal register, and avoid a colloquial or informal tone in endings, word choice, and phrasing. Replace a phrasal verb that has a formal one-word equivalent with that word, such as reduce for cut down and identify for figure out. Do not use placeholder nouns such as "thing" or "part" (in Korean 것, 곳, 거, 셈, 부분), and name the referent with a concrete noun. Write each sentence so that adding back the omitted words restores it to a natural, complete sentence with the same meaning. Make the predicate agree naturally with its subject, object, and adverbials. Match the tense of each predicate to the time of the event it describes. Give items at the same level the same grammatical form, and do the same for parts joined by "and" or "or". Prefer a direct statement or a noun phrase to a relative clause that modifies a noun (for example "Approval steps overlap" rather than "A structure in which approval steps overlap"). Write titles, headings, and sub-labels of the overview as noun phrases or compact statements with no relative clause (for example "Market environment change" rather than "The market environment that is changing")
- In the overview body, keep formality through word choice and sentence endings. Do not overuse jargon beyond the reader's level or engineering and software-design phrasing (input value, output, mapping, interface, and so on). Describe organic and complex matters such as the work, actions, procedures, and guidelines of individuals, organizations, and society through the actor and the actual action. Do not depict them as the workings of a computer, machine, or software architecture (input, processing, output, pass, gate, function-like code schemes, and so on). Plain writing must not underestimate the reader's level or compromise the accuracy of the content through oversimplification. State specialized and technical content accurately and clearly, without distorting its meaning
- Keep grammar correct regardless of how technical or plain the text is
- When the overview refers to a WBS task, another section, a source, and so on, write the task name and the needed content in the sentence itself so the reader does not have to consult it. Do not replace content with codes, numbers, abbreviations, or summary labels, and so on. Such a replacement can answer "So what does it mean?" and "Why can you say that?" only after the reader consults the original or that location
- Cite a provision of a domestic or foreign rule that sets compliance duties, such as a statute, an administrative rule, a guideline, or a certification standard, only after comparing it with the current original text obtained in this task. Compare the name of the rule and the provision number (article, paragraph, subparagraph, and so on) with those of the original provision that holds the supporting wording. Use string matching in code to confirm that the key terms the citing sentence relies on (the party, requirement, effect, figure, and so on) appear in the original text of that provision. A provision number or its wording becomes a different fact when a single character differs, just as a figure does. Correct a citation that does not match so that it follows the original. Do not write a provision whose original text cannot be obtained or any statement that rests only on that provision
- Dates and numbers in the overview must match plan.json, so take any number added to a sentence from plan.json
- A number draws the reader's eye first in a sentence and carries a stronger message than qualitative wording, so one minor number can shift the direction of the message the overview conveys. Before writing a number in an overview sentence, identify which part of the message it supports, and confirm that it fits the content of the whole overview and that deleting it would weaken the message. Write only numbers that meet these conditions

## Export commands

```bash
python scripts/plan.py check plan.json            # checks only
python scripts/plan.py md   plan.json -o overview.md
python scripts/plan.py csv  plan.json -o wbs.csv   # also writes wbs_mm.csv when M/M is on
python scripts/plan.py xlsx plan.json -o wbs.xlsx
python scripts/md2pdf.py overview.md -o overview.pdf
```

- Before installing, check the version and operation of the packages and programs that the execution environment already has. Use an install that meets the conditions of the items below (version range and so on) as it is and skip installing it.
- In an environment that persists after the session, leave an existing install that does not meet the conditions as it is and install the required version in an isolated environment for the work (a virtual environment, a conda environment, and so on). Replacing the existing version can break other work that depends on it.
- `check`, `md` and `csv` need no packages. `xlsx` needs openpyxl, PDF needs fpdf2 and markdown-it-py, and document conversion needs markitdown. HWPX conversion optionally uses python-hwpx and python-hwpx-automation (`pip install "python-hwpx>=7.3.1,<8" "python-hwpx-automation>=8.3.1,<9"`). Both packages remove public names only at a major boundary, and to_md.py was verified with the lower bounds. If the two packages are missing or outside the range, to_md.py prints a `[WARN]` line and falls back to built-in XML extraction, and tables then do not come out as Markdown tables. If conversion fails with a python-hwpx error while the installed versions are inside the range, install the lower bounds with `pip install "python-hwpx==7.3.1" "python-hwpx-automation==8.3.1"` and run again. In an environment that persists after the session, change the version of a package that was already there only inside an isolated environment. If the output shows DeprecationWarning lines, continue the work and quote that text unchanged in the final report. Output converted with the two packages escapes body characters that overlap with Markdown syntax (`R&amp;D`, `3\~5`, `\- item`, `&lt;Table 1&gt;` and so on), so read them as the original characters
- HWP conversion tries python-hwpx-automation to_markdown, then the HWPX conversion by rhwp, then pyhwp. The first two methods keep tables as Markdown tables. Install pyhwp with `pip install --use-pep517 pyhwp six`. pyhwp needs six to run but does not install six as a dependency. If pyhwp converts the file, to_md.py prints a `[WARN]` line. The content of tables and figures is then replaced by `<표>` and `<그림>`. If the log shows `rhwp executable not found`, rerun the steps in "Obtaining rhwp" and run the conversion again. If tables still do not come out, ask for a copy saved as HWPX or PDF.
- The XLSX has one WBS sheet, plus one staffing sheet when M/M is on. Black text, thin borders and a gray header only. Gantt headers run horizontally. The upper row has one merged white cell per month, such as "Mar 2026", and the row below shows the Monday date of each week. Gantt cells are formulas, so the marks move when dates change
- CSV is saved as UTF-8 with BOM so spreadsheet programs read non-English text correctly. Use it to move the plan into another PM tool
- The PDF script finds an installed font. If none is found, pass `--font path/to/font`
- In environments with a file delivery feature, deliver the files. Otherwise give the file paths

## Delays and crises

When the user says the project is behind or the deadline is at risk, or when buffer used exceeds progress, read `references/recovery.md` and present options. First update plan.json to the current state, compute the remaining buffer with `plan.py check`, then compare the options.

## Reviewing an existing WBS

When the user asks for a review of a WBS or schedule they already have, follow the order in `references/review.md`. Look at the items that make the schedule itself wrong first and at completeness items after.

## Before delivery

- Does every RFP task item and contract deliverable map to a row?
- Are waits separated from work rows?
- Are the `plan.py check` warnings fixed, or reported to the user?
- Is there a buffer row and does its ratio meet the target?
- Are the `[To confirm]` items collected in the notes?
- Do the dates and numbers in the overview match plan.json?
- Does every number in the overview sentences support a specific part of the message, fit the content of the whole overview, and remain necessary for delivering the message?
