---
name: rfp-strategy
description: Analyzes a request for proposal (RFP) and builds a bid strategy. Analysis mode uses only the RFP to organize project terms, eligibility, evaluation criteria, scope, writing rules, and project type. Strategy mode adds bidder information and web research for the bid decision, client needs, competitors, differentiators, execution strategy, module and task design, storyline, staffing, price direction, and a project charter. Built for research, consulting, IT planning, and support-program bids under Korean public procurement. Use when the user mentions an RFP, statement of work, tender notice, proposal or win strategy, bid preparation, competitor analysis, module design, similar-project screening, or a project charter, or attaches an RFP file. If the request does not say analysis or strategy, ask first. Analysis mode reads references/analysis.md. Strategy mode reads references/analysis.md, references/strategy.md, references/competition.md, and references/modules.md. Converts files with scripts/parse.py.
license: GPL-3.0-or-later with an output exception. Terms in LICENSE and NOTICE.md
---

# RFP Analysis and Proposal Strategy

> This English edition was translated from the Korean original. It may behave differently from the original's intent. The procedures follow Korean public procurement rules and Korean document formats (HWP, HWPX).

This skill turns an RFP into the information needed to decide whether to bid and how to position the proposal. The work runs in two modes, split by the input each one needs. Anything that can be settled from the RFP alone belongs to analysis mode. Anything that needs the bidder's own information or outside research belongs to strategy mode. Strategy mode starts from the output of analysis mode.

## Terms

Every output uses these terms with the same meaning.

| Term | Meaning |
|---|---|
| RFP | The document set the client issues to bidders. Includes the request for proposal, statement of work, tender notice, and evaluation criteria |
| Client | The organization that commissions the project and evaluates proposals |
| Bidder | The user's organization. For a consortium, all members |
| Project | The whole body of work the RFP asks for |
| Requirement | The lowest-level item in the RFP scope that cannot be split further. Tagged with IDs T1, T2, and so on |
| Module | A work package that groups the project by deliverable. Written Module 1, Module 2 |
| Task | A unit of work inside a module. Numbered Task 1-1, carrying the parent module number |
| Deliverable | A document, dataset, or meeting result produced by a module or task |
| Outcome | The change that happens at the client after the project ends. Written as who gets what, by when, in what state |
| Stated need | The need expressed in the RFP's background and purpose sentences |
| Underlying need | The client's reason for commissioning the project at this moment. Handled as a hypothesis backed by public sources |
| Differentiator | A strength of the bidder that competitors cannot claim on the same evidence. Backed by at least one of track record, data, or people |
| Execution strategy | A way of working the bidder adds to get past the hard parts of the project |
| Key wording | The exact terms the RFP uses for project names, deliverable names, phase names, and target names |
| [CONFIRM] | Marker for a cell that the inputs could not fill. Filled only by the user's answer or the RFP text |

## Choosing the mode

| Item | Analysis mode | Strategy mode |
|---|---|---|
| Inputs | RFP | RFP, bidder information, web search permission |
| Outputs | 01_rfp_analysis.md | 01_rfp_analysis.md, 02_proposal_strategy.md, 03_project_charter.md |
| Reference files to read | references/analysis.md | references/analysis.md, references/strategy.md, references/competition.md, references/modules.md |
| Questions to the user | Request the RFP if missing | One intake question round, one storyline review |

If the request shows the mode, go straight to it. "Summarize this RFP" and "pull out the scoring table" are analysis mode. "Build a proposal strategy", "win strategy", "competitor analysis", and "design the modules" are strategy mode. If the mode is unclear, ask once with the message below. While waiting for the answer, only convert the RFP.

> Please tell me which you need: RFP analysis or a proposal strategy. Analysis uses only the RFP to organize project terms, eligibility, evaluation criteria, and scope. Strategy builds on the analysis and uses your company's track record, staff, and strengths to cover the bid decision, competitors, execution strategy, and work structure.

- If there is no RFP, ask: "Please send the RFP (request for proposal, statement of work, tender notice) as a file."
- If the user asks only for similar-project screening, run only the similar-project screening section of references/strategy.md. The screening criteria use the project type and key wording, so run analysis mode first.

## Converting input documents

Convert the RFP and attachments to Markdown with scripts/parse.py before reading. Install the dependencies first. If the input includes HWP files, also obtain rhwp with the steps in "Obtaining rhwp".

```bash
pip install "markitdown[all]" "python-hwpx>=7.3.1,<8" "python-hwpx-automation>=8.3.1,<9" pdfplumber beautifulsoup4 lxml pyhwp six
python scripts/parse.py <input file> <output file.md>
python scripts/parse.py <input file> <output folder> --chunk --chunk-size 2000
```

| Format | Engine | Fallback |
|---|---|---|
| PDF | markitdown (body), pdfplumber (tables) | None |
| HWPX | python-hwpx-automation Markdown conversion (to_markdown) | python-hwpx text extraction, direct XML parsing |
| HWP | python-hwpx-automation Markdown conversion (to_markdown) | rhwp conversion to HWPX followed by the HWPX path, pyhwp (hwp5txt) |
| DOCX, PPTX, XLSX, HTML, CSV, JSON, XML, TXT, EPUB, ZIP, images, audio | markitdown | None |

- PDF body text and tables are extracted separately. If tables exist, `<file name>_tables.md` is created as well. Scoring tables and submission lists usually sit in tables, so read both files.
- Before installing, check the version and operation of the packages and programs that the execution environment already has. Use an install that meets the conditions of the command above (version range and so on) as it is and skip installing it.
- In an environment that persists after the session (a personal desktop, a container environment that stays in use while a service is maintained, and so on), leave an existing install that does not meet the conditions as it is and install the required version in an isolated environment for the work (a virtual environment, a conda environment, and so on). Replacing the existing version can break other work that depends on it.
- Install python-hwpx and python-hwpx-automation within the ranges in the command above. Both packages remove public names only at a major boundary, and the script was verified with the lower bounds (python-hwpx 7.3.1, python-hwpx-automation 8.3.1).
- If HWPX is converted through a fallback path, the script prints a `[WARN]` line with the path used and the error text of the Markdown conversion. On that path tables may not come out as Markdown tables. If the error text contains an install command, run it and convert again.
- If the Markdown conversion fails with a python-hwpx error while the installed versions are inside the range, install the lower bounds with `pip install "python-hwpx==7.3.1" "python-hwpx-automation==8.3.1"` and run again. In an environment that persists after the session, change the version of a package that was already there only inside an isolated environment. If the second run also fails, fix only the failing call and record the fix in the final report.
- If the output shows DeprecationWarning lines, continue the work and quote that text unchanged in the final report.
- The Markdown conversion of HWPX escapes body characters that overlap with Markdown syntax (`R&amp;D`, `3\~5`, `\- item`, `&lt;Table 1&gt;` and so on). When reading the output, read each escape as the original character and write the original character in the analysis and in quotations.
- pyhwp replaces HWP tables with `<표>`. If the engine of an HWP result is `pyhwp/hwp5txt` and the log shows `rhwp executable not found`, rerun the steps in "Obtaining rhwp" and run the conversion again. If tables still do not come out and the table content matters, ask the user for an HWPX or PDF copy of the same document.
- pyhwp needs six to run but does not install six as a dependency. The install command therefore includes six.
- An extracted character count of 0 usually means a scanned image PDF. Tell the user that OCR is needed.
- For a password-protected file, ask for an unlocked copy.
- Split long documents by heading with the `--chunk` option.

Hancom specification notice: 본 제품은 한컴의 HWP 문서 파일(.hwp) 공개 문서를 참고하여 개발하였습니다. (This product was developed with reference to the HWP document file (.hwp) specification published by Hancom.)

### Obtaining rhwp

If the input includes HWP files, obtain the rhwp (https://github.com/edwardkim/rhwp) executable during package installation. rhwp converts HWP files that python-hwpx cannot read, such as distribution documents, to HWPX. The script then writes the tables of that HWPX as Markdown tables. Obtaining rhwp after conversion has started means running the conversion again, so finish obtaining it before conversion.

- The script looks for rhwp on PATH, in `~/.local/bin`, and in the cargo install folder (default `~/.cargo/bin`), in that order. If rhwp is in one of these three places, run the executable found with the `--version` option to confirm that it works, and skip obtaining it. Use a working existing executable as it is whatever its version. If conversion fails with the existing executable and another version is needed, obtain the latest stable version. In an environment that persists after the session, leave the existing file as it is, put the new executable in a separate folder, and add that folder to the front of PATH.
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

## Analysis mode

1. Read the converted text from start to finish. Scope, evaluation criteria, and eligibility are scattered across the body, tables, and annex forms.
2. Write 01_rfp_analysis.md using the template and rules in references/analysis.md.
3. Compute score totals, amount conversions, and durations in code and check them against the RFP figures.
4. In the reply, give only the file location, any eligibility conditions that could block participation, and the items that need confirmation.

Extraction relies on judgment after reading the source. RFPs differ in section structure, numbering, and table use, so regex extraction misses items or picks up wrong ones. The script only converts formats.

## Strategy mode

| Step | Work | Output | Condition to move on |
|---|---|---|---|
| 1 Analysis | Run all of analysis mode | 01_rfp_analysis.md | Analysis file complete |
| 2 Intake questions | Present the questions below together with the analysis result | User answers | Answers received |
| 3 Strategy | Write in the order of references/strategy.md. Competition follows references/competition.md and work structure follows references/modules.md | 02_proposal_strategy.md | Only user-judgment items remain as [CONFIRM] |
| 4 Storyline review | Present the storyline section and the module summary table and apply requested changes | Review record in 02_proposal_strategy.md | User confirms |
| 5 Charter | Write the project charter from the confirmed content | 03_project_charter.md | Pre-completion check passes |

Ask these intake questions in a single turn.

- Scope of participation (whole project or part) and whether a consortium is planned, with each member's role
- Bidder information: business areas, headcount, certifications, and track record list (project name, client, period, amount, main content). Pasted table text or a file is enough
- Degrees, experience, and similar-project history of the principal investigator candidate and team member candidates
- Whether a list of advisory committee candidates exists
- Average monthly labor rate and available staff. Used for capacity and cost calculations. Without them, both calculations are skipped
- Any past award results or competitor information the user holds
- Whether web search is allowed. If not, the evidence for underlying needs and the competitive structure are filled only from user-provided material
- Whether the project type judged in analysis mode is correct

Mark unanswered items [CONFIRM] and continue.

The storyline gets its own review because of the cost of change. An argument is easy to fix while it is a table of a few dozen lines. Changing it after the proposal manuscript is written means rewriting the whole manuscript.

Pure software development projects are outside the scope of the module skeletons in references/modules.md. For those, use the RFP's scope structure as the modules. The rest of analysis mode and strategy mode applies unchanged.

## Writing principles

- Before organizing the RFP's requirements, work out why the client commissioned this project now and where the results will be used.
- Separate facts from hypotheses. Facts from the RFP carry their source location (page or clause number). Hypotheses are labeled "hypothesis" and carry supporting sources.
- Leave a cell as [CONFIRM] when there is no evidence to fill it. Do not write estimates as facts.
- Compute totals, ratios, amount conversions, and scores in code. Do not use mentally calculated numbers.
- Keep project names, organization names, deliverable names, and task names exactly as written in the RFP. Evaluators read the proposal against the RFP's wording.
- Split items at the same level by a single criterion. Items should not overlap and together should leave nothing out. Do not name the classification criterion in the output.
- Write output documents in the user's language, in concise bullet style, one point per sentence. Write in a formal written style. Do not use colloquial or informal register, and avoid a colloquial or informal tone in endings, word choice, and phrasing. Replace a phrasal verb that has a formal one-word equivalent with that word, such as reduce for cut down and identify for figure out. Do not use placeholder nouns such as "thing" or "part" (in Korean 것, 곳, 거, 셈, 부분), and name the referent with a concrete noun. Prefer a direct statement or a noun phrase to a relative clause that modifies a noun (for example "Approval steps overlap" rather than "A structure in which approval steps overlap"). Write document titles, headings, sub-labels, and table titles as noun phrases or compact statements with no relative clause (for example "Market environment change" rather than "The market environment that is changing").
- One item holds one sentence, and content that needs two or more sentences is split into separate items.
- Sentences in itemized style do not, by convention, go outside the set hierarchy of levels.
- Keep formality through word choice and sentence endings. Do not overuse jargon beyond the reader's level or engineering and software-design phrasing (input value, output, mapping, interface, and so on). Describe organic and complex matters such as the work, actions, procedures, and guidelines of individuals, organizations, and society through the actor and the actual action. Do not depict them as the workings of a computer, machine, or software architecture (input, processing, output, pass, gate, function-like code schemes, and so on). Plain writing must not underestimate the reader's level or compromise the accuracy of the content through oversimplification. State specialized and technical content accurately and clearly, without distorting its meaning.
- Keep grammar correct regardless of how technical or plain the text is.
- Write each sentence so that adding back the omitted words restores it to a natural, complete sentence with the same meaning. Make the predicate agree naturally with its subject, object, and adverbials. Match the tense of each predicate to the time of the event it describes. Give items at the same level the same grammatical form, and do the same for parts joined by "and" or "or".
- When referring to an RFP clause, another section, a source, data, and so on, write the needed content in the sentence itself so the reader does not have to consult it. Do not replace content with codes, numbers, abbreviations, or summary labels, and so on. Such a replacement can answer "So what does it mean?" and "Why can you say that?" only after the reader consults the original or that location.
- Use bold only for conditions that could lead to disqualification, point deductions, or exclusion.
- State unknowns as unknown.

## Evidence and sources

- Prefer primary sources on the web: statutes, government and public agency publications, official statistics, notices on organizations' own websites, and academic papers.
- For news reports, find and cite the original source the report used. If the original cannot be found, do not base a conclusion on the report alone.
- Do not use personal blogs, anonymous communities, wiki articles, or AI-generated content sites as evidence. On the self-disclosure path of the competitor search, posts an organization publishes about itself count as that organization's own statement.
- Cite sources as "Organization or author (year), title (URL)". The URL goes down to the page that holds the material.
- When several sources carry the same information, cite one representative source only. Citing several sources for the same information lowers readability and adds to the reader's cognitive load. When a sentence is supported well enough whichever of the sources is cited, treat them as sources of the same information. Select the most reliable source (whether it is the original source, whether it has editing and verification, and so on) as the representative source, and among equally reliable sources select the one that covers the widest range of the cited content.
- Cite a provision of a domestic or foreign rule that sets compliance duties, such as a statute, an administrative rule, a guideline, or a certification standard, together with its number, only after checking the current original text. Compare the name of the rule and the provision number (article, paragraph, subparagraph, and so on) with those of the original provision that holds the supporting wording. Use string matching in code to confirm that the key terms the citing sentence relies on (the party, requirement, effect, figure, and so on) appear in the original text of that provision. A provision number or its wording becomes a different fact when a single character differs, just as a figure does. Correct a citation that does not match so that it follows the original. Do not write a provision whose original text cannot be obtained or any statement that rests only on that provision.
- Regulatory figures such as procurement thresholds and participation floors change. Check the value in force on the notice date before using it.
- Use only the staff and advisory candidates the user provides. Do not invent names or compile lists of individuals from the web. Competitor tables list organizations only.

## Replies

- A reply contains only file locations, progress, items for the user to decide, and errors. Do not copy file contents into the reply.
- Group questions into one turn. For items with a sensible default, state the default applied and continue.
- For revisions, report only where things changed.
- If the environment has a file delivery tool, deliver files with it. Without one, give the path. If files cannot be saved at all, put the output document in the reply body.

## Pre-completion check

- Are all lowest-level scope items of the RFP in the requirement table, verbatim?
- Was the score total computed in code and matched to the RFP total?
- Are eligibility conditions that could block participation in bold?
- Do the figures and wording in the outputs match the source?
- For every provision citation, were the rule name and provision number compared with those of the original provision, and were the key terms matched with code?
- (Strategy mode) Is every requirement assigned to at least one task?
- (Strategy mode) Does every underlying-need hypothesis have a module or task that answers it?
- (Strategy mode) Does every differentiator have at least one piece of evidence from track record, data, or people?
- (Strategy mode) Is every execution strategy paired with the risk it resolves and the value it secures?
- (Strategy mode) Is the client's outcome written as who gets what, by when, in what state?
- (Strategy mode) Does every competitor candidate have a source URL?
- (Strategy mode) Are the remaining [CONFIRM] items ones only the user can answer?
