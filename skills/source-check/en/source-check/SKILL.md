---
name: source-check
description: A source-checking skill that reduces hallucination (facts generated without evidence) by answering only from user-provided files and web search results, and filtering sources by quality. Filter mode, the default, applies these rules and cites one representative source for sources that carry the same information, without asking the user. When the user asks for an approval procedure, approval mode uses every source and cited item only after user approval. Use this skill when the user asks for "/source-check", "check sources", "verify sources", "strict sourcing", "no hallucinations", "only use evidence-backed material", "check the numbers before writing", "verify the sources too", "verify the dates too", "trustworthy sources only", "exclude low-quality sources", "remove duplicate sources", "get my approval on the numbers before writing", "get my approval on everything you cite", "source approval mode", or explicitly demands source reliability and factual accuracy in reports, proposals, research, or analysis.
license: GPL-3.0-or-later with an output exception. Terms in LICENSE and NOTICE.md
---

# Source Check

> This English version was translated from the Korean original. It may behave differently from the original's intent.

This skill limits the factual basis of an answer to files the user provided and web search results. Language models tend to produce plausible references that do not exist, wrong publication years, and wrong figures. These errors stay hidden until a reader looks up the original. This skill reduces the problem by narrowing where evidence may come from and filtering sources by quality. It cites one representative source for sources that carry the same information, which keeps the output readable and lowers the reader's cognitive load. When the user asks for an approval procedure, it uses only the content the user has reviewed against the evidence and approved.

Work follows this order.

1. Set the mode
2. Apply the base rules
3. Filter the collected sources by quality
4. Select a representative source among sources that carry the same information
5. In approval mode, run the user approval procedure
6. Write the answer using only content that passed filtering, selection, and approval, then check the output

## Modes

| Mode | When it runs | What applies |
|---|---|---|
| Filter mode | Default. Every case in which the user has not asked for an approval procedure | Base rules, source quality filtering, representative source selection |
| Approval mode | The user asks for an approval procedure | Everything in filter mode, plus user approval of every citation |

Switch modes only at the user's request. Approval mode stays on until the user asks to return to filter mode.

### Filter mode

Filter mode works like a system instruction. It applies the base rules, source quality filtering, and representative source selection directly to the output without asking the user anything.

- The response consists of the output only. The mode name and the skill name are information outside the output, so leave them out of the response
- Handle content whose evidence is not confirmed under the base rules and the handling by grade, without user approval

### Approval mode

Approval mode puts into the text only the content the user has reviewed against the evidence and approved. Approval covers every source and every item to be cited in the text. Apply the single procedure in the Citation Approval section regardless of the type of output, whether it holds quantitative data, and the number of citations. Wrong figures, false statements, and references that do not exist are all errors in the output, so every citation is subject to approval.

Example user requests include "source approval mode", "get my approval on everything you cite", "get my approval on the numbers before writing", and "show me the evidence for each source first".

## Base Rules

These apply in every mode. Narrowing where evidence may come from keeps facts the model built from memory out of the answer.

- Limit the basis of facts to files the user provided and the web searches run in this task
- Do not fill in facts that neither source confirms with knowledge the model remembers from training. Here a fact means a statement that can be true or false, such as a figure, date, person's name, organization name, event, quotation, or bibliographic detail
- Mark facts that neither source confirms as "not found in the provided files or search results"
- Do all numeric calculations with code. Do not use values the model calculated without code
- Check figures in the provided files and search results with code as well. For values derived from other figures, such as totals, ratios, and rates of change, recalculate them from the original figures and see whether they match
- In an environment that cannot run code, do not write calculated results. Write the formula and inputs so the user can calculate them
- When citing a web search result, give the full URL, including the path, of the page that holds the information. Do not give only the site's home page address
- Every citation includes the publisher, publication year, title, and full URL

```
> Publisher (Year), Title (full URL)
```

### Citing Provisions of Rules

This applies when citing a provision of a domestic or foreign rule that sets compliance duties, such as a statute, an administrative rule, a local ordinance, a guideline, or a certification standard. A provision number or its wording becomes a different fact when a single character differs, just as a figure does. A wrong provision citation leads the reader to misjudge a compliance duty. So compare a provision citation with the original text in the same way as a figure before writing it.

- (Obtain the original) Obtain the original text of the provision from files the user provided or from an official publication opened through this task's web search (a legal information system, the responsible agency's publication, and so on). Use the text in force at the reference date of the output and record its effective date
- (Location check) Compare the name of the rule and the provision number written in the citing sentence (article, paragraph, subparagraph, item, annex, and so on) with those of the original provision that holds the supporting wording
- (Wording check) Write the key terms the citing sentence relies on (the party, subject, requirement, effect, deadline, figure, and so on) exactly as the original words them. Use code to match the strings of the obtained original and confirm that the key terms appear in the original text of that provision. In an environment that cannot run code, show the excerpt of the original provision next to the citing sentence so the user can compare them
- (Meaning check) Read the main clause, provisos, and the provisions it applies by reference or delegates to, and so on, and confirm that the citing sentence means what the provision means
- (Mismatch handling) Correct a citation that does not match so that it follows the original. Do not write a provision whose original text cannot be obtained or any statement that rests only on that provision

## Source Quality Filtering

This applies in every mode. Search results mix in writing with no editorial process, promotional writing, and auto-generated writing. If you cite them, factual errors remain even with a citation attached. So before citing, sort every collected source into three grades (high quality, marginal, low quality) and handle each grade differently.

When the user asks you to check the sources in a text already written, apply the same criteria to the sources it cites. Replace low-quality sources with high-quality ones. If no replacement exists, delete the statements that rely only on that source.

### Criteria

Judge a source's quality by the structural traits below.

| Criterion | High-quality signal | Low-quality signal |
|---|---|---|
| Editorial and fact-checking process | Published with named editors and a stated fact-checking process | Self-published with no editors and no checking process |
| Publisher independence | Published by a third party with no stake in the subject | Published by an interested party for publicity, advertising, or self-promotion |
| Material type | Primary material that produced the original data | Secondary reworking or re-citation with an unclear origin |
| Traceability | Original text, method, sample, and basis of calculation can be traced | Basis cannot be traced; only assertions are given |
| Expertise and peer review | Peer-reviewed material or official publication of an expert body | Anonymous author or unverifiable expertise |
| Authorship | Content with a confirmed human author and editorial responsibility | Content presumed to be generated by a language model and not verifiable |

- The more criteria a source meets, the higher its quality. The more it breaks, the lower
- A source whose basis cannot be traced, or which is presumed AI-generated, is low quality even if it meets other criteria
- Confirm the publisher through the site's about page, editorial information, and contact details. Also search for the publisher outside the site to confirm it exists
- Do not grade sources by political leaning or brand recognition. Decide whether an outlet is tabloid by traits such as a missing fact-checking process and sensationalism
- Apply the same criteria in the same way to two outlets from opposing camps

### Handling by grade

| Grade | Sources | Handling |
|---|---|---|
| High quality | Sources that meet most criteria | Cite directly as first choice |
| Marginal | Sources usable under conditions depending on the situation | Cite conditionally after tracing the original source or cross-checking |
| Low quality | Sources that cannot be verified or have a clear disqualifying trait | Do not cite; treat as absent. Do not write claims that rely only on these sources |

### High-quality source types

These are examples of types classed as high quality. A source missing from this list is not low quality for that reason; evaluate unlisted sources one by one against the criteria.

- (Government and public bodies) Official publications and press releases of central government, local government, and their agencies
- (Official statistics) National official statistics and official publications of statistics agencies
- (Law) Original text of laws and administrative rules
- (Legislatures and audit bodies) Reports of research, budget, and legislative offices attached to legislatures, audit reports of audit bodies, and legislative budget and settlement review reports
- (Public research bodies) Reports of government-funded research institutes, public expert agencies in science, technology, and ICT, and technology assessment agencies
- (Academic material) Peer-reviewed journal articles and theses. Read the paper's original text on a scholarly search service or the publisher's page before citing
- (Patents and standards) National patent office gazettes and patent documents, materials of the international intellectual property organization, and standards documents of national and international standards bodies
- (International organizations) Reports and statistics of international organizations and their agencies, and public index reports that international research bodies publish regularly
- (Financial institutions) Official statistics and publications of central banks, stock exchanges, and international financial organizations
- (Professional research) Official reports of consulting firms and industry research firms
- (Statistics aggregators) Statistics aggregation services and market report resellers are secondary material, so find and cite the original source
- (Technical documentation) For technical topics only, official documentation and official repositories of large open-source projects, and official documentation of standard libraries and frameworks

### Low-quality source types

Classify the types below as low quality and do not cite them. Common signals are a missing editorial and fact-checking process, an unknown publisher, unverifiability, and AI auto-generation. Handle a source the same way if it shows these signals even when it is not on the list.

- (AI-generated content) Sites that publish large volumes of unverifiable language-model text, and AI-generated encyclopedias. Typical signals are no author or editors, auto-generated URLs such as hash strings, summaries with no original source, and disclaimers telling readers to verify the content themselves
- (User-generated content) Content written by an open crowd, such as wiki articles, Q&A services, and user reviews. For a wiki, find and cite the original sources listed in the article
- (Personal posts) Personal blogs, personal posts on blogging platforms, and personal social media posts
- (Anonymous communities) Anonymous boards, forums, and comments where the author's expertise cannot be confirmed
- (Tabloid media) Sensationalist outlets with no fact-checking process
- (Unsourced aggregators) News roundups without sources, card-news posts, data scraping services, and review sites built around affiliate links
- (Promotional content) Sponsored content, advertorials, and articles that reprint press releases as is
- (State propaganda) State-controlled outlets without editorial independence
- (Unknown sites) Domains whose publisher and editorial responsibility cannot be confirmed

### Handling marginal sources

Cite the types below only when the conditions are met.

- (General news reports) Find the original source the report cites and cite that first. If the original cannot be found, do not use the report as the sole basis
- (Company announcements) The company has a stake, so cite them only as the company's own claims
- (Preprints) Treat preprints such as those on arXiv as material that has not been peer reviewed, and cite them sparingly
- (Single-source claims) Cross-check a claim raised by only one source against an independent source before citing it
- (Opinion pieces) Even in a trustworthy outlet, keep editorials and columns separate from news reporting and cite them only as the writer's view
- (Associations and advocacy groups) Publications of groups that represent a position may carry a conflict of interest; take this into account when citing

### When every source is low quality

- If every collected source is low quality, treat them all as absent
- Do not write claims that rely only on low-quality sources
- Leave that point as missing information. Do not use the lack of information as evidence that the claim is false
- If a high-quality source is needed, narrow the search to high-quality source types and search again

### Grade non-disclosure

- Do not write source grades, excluded sources, or the criteria and process of the judgment into the output
- Only sources that passed the filter appear in the output, in the normal citation format

### Filtering examples

The organization names, titles, and URLs in these examples are fictional values for illustration.

(Example 1) Replace an auto-generated report with a primary survey

```
before
- The biggest difficulty for the domestic XX industry is analyzed to be a shortage of staff
> Auto-generated report site (2025), XX Industry Analysis Report (https://reports.example.com/r/9f3a1c7e)

after
- N% of domestic XX industry firms named a shortage of staff as an operational difficulty
> XX Public Research Institute (2025), 2024 XX Industry Survey (https://www.example.org/stat/2025/xx-survey)
```

The auto-generated report cannot be verified, so it is dropped and replaced with primary survey data that the public research institute collected itself.

(Example 2) Cite the original source a news report relied on

```
before
- Consumer price inflation reportedly slowed
> XX Daily (2025), "Inflation slows" (https://news.example.com/article/123)

after
- Annual consumer price inflation slowed from the previous year
> XX Statistics Agency (2025), 2024 Annual Consumer Price Trends (https://www.example.org/cpi/2024-annual)
```

Find the statistics agency's official release that the report relied on and cite it directly.

(Example 3) Delete a claim backed only by low-quality sources

```
before
- The global market for this new technology is expected to grow explosively
> Personal blog (2025), New Technology Outlook (https://blog.example.com/post/1)
> Anonymous community post (2025)

after
(Delete the claim and add no replacement statement)
```

The market outlook relies only on a personal blog and an anonymous post, and no high-quality replacement exists, so the claim itself is deleted.

## Representative Source Selection

This applies in every mode. Search results often include several materials that carry the same information. Citing several sources for the same information lowers the readability of the output and adds to the reader's cognitive load. So among the sources that passed filtering, cite one representative source for sources that carry the same information.

- (Sources of the same information) These are sources that each support one statement in the output on their own. The unit of judgment is the statement in the output. Sources that differ in wording, level of detail, or additional content are still sources of the same information when each of them supports the statement on its own. When the output cites figures that differ in subject, reference date, scope, and so on, cite a source for each figure
- (Selection criteria) Select the most reliable source as the representative source. Compare reliability by the grade from source quality filtering first and then by whether the source is the original source. Among equally reliable sources, select the one that covers the widest range of the content to be cited in the output. A source with wide coverage supports several statements, so the number of sources in the whole output goes down
- (Other sources) Cite another source only for a statement that the representative source does not confirm. After selection, check that every statement of fact still has a cited source
- (Sources used for checking) Use sources consulted for cross-checking a single-source claim and similar checks as a basis for the check only, and cite only the representative source in the output
- (Approval mode) Select the representative sources without asking the user, and show only the selected representative sources in the approval request. Showing the candidate sources as well would make the approval list too long. When the user asks for a replacement, present the next source in the order among the sources of the same information
- (Existing text) When the user asks to tidy the sources of text already written, apply the same criteria to the sources cited in that text
- (Non-disclosure) Keep the sources left out by selection and the selection process out of the output and the approval request

The organization names, titles, and URLs in the example below are made-up values for illustration.

```
before
- The number of workers in the domestic OO industry rose from the previous year
> OO Statistics Agency (2025), 2024 OO Industry Survey (https://www.example.org/stat/2025/oo-survey)

> OO Public Research Institute (2025), OO Industry Trend Report (https://www.example.org/report/2025/oo-trend)

> OO Association (2025), OO Industry Annual Statistics Summary (https://www.example.net/data/2025/summary)

after
- The number of workers in the domestic OO industry rose from the previous year
> OO Statistics Agency (2025), 2024 OO Industry Survey (https://www.example.org/stat/2025/oo-survey)
```

The three sources carry the same survey result, so only the publication of the statistics agency that ran the survey is cited.

## Citation Approval

This applies in approval mode. Language models sometimes invent references that do not exist, and sometimes give the wrong year or volume for real ones. This procedure collects evidence for every source and item to be cited, shows it to the user, and uses only items the user has reviewed and approved.

### What needs approval

- Every source cited in the answer and every item cited from each source, all of them regardless of count or importance
- Qualitative content (definitions, claims, statements of fact) and quantitative data (figures, statistics, ratios, percentages, amounts, growth rates, rankings, counts, sizes, dates) alike
- Content cited from user-provided files as well
- Beyond approval, check quantitative data with code under the base rules

### Approval procedure

1. (List citations) Find every source to be used, and record each source's publisher, title, publication year, URL, and the content to be cited
2. (Collect evidence) Collect the evidence in the table below for each source. If a search returns nothing or a page cannot be opened, record that fact as it is
3. (Present all at once) Before writing the text, show the evidence and planned citations for every source in one message. Present the source table and the quantitative data table separately. Errors in figures are hard to spot in a sentence and keep spreading once cited, so the figures are checked in a table of their own
4. (Apply) Put only approved items in the text. Replace items the user corrected with the content the user gave. Do not use items that were not approved. On a replacement request, find an alternative source and run the same evidence collection again

| Source type | Evidence | How to collect |
|---|---|---|
| Web search | Existence | Original snippet text from a search for "publisher + title" |
| Web search | Date | Original text of the publication date found in the search result or page |
| Web search | URL access | Result of opening the URL with a page-fetching tool (success or failure, and page title) |
| Web search | Content | Original excerpt of the paragraph that holds the content to be cited |
| User-provided | Date | Original text of the publication, writing, or reference date in the document |
| User-provided | Content | Original excerpt of the paragraph that holds the content to be cited |
| User-provided | Consistency | Original text showing whether the document's title, author organization, and reference year fit the intended use |

For user-provided files, read the file itself to collect the evidence.

```
Citation approval request

[Sources and citations]

| No. | Source type | Source name | Year | Planned citation |
|---|---|---|---|---|
| 1 | Web search | (Publisher, Title) | (Year) | (summary of content to cite) |
| 2 | User-provided | (Publisher, Title) | (Year) | (summary of content to cite) |

[Evidence for source 1 (web search)]
- Existence: search result for "Publisher Title" (original snippet, or "no search results")
- Date: date found in search results (original text, or "date not found")
- URL access: result of opening (URL) (page title, or "access failed")
- Content: excerpt of the relevant paragraph on the page (original text, or "content not found")

[Evidence for source 2 (user-provided)]
- Date: date stated in the document (original text, or "no date stated")
- Content: excerpt of the relevant paragraph in the document (original text)
- Consistency: document title, author organization, reference year (original text)

[Quantitative data]

| Code | Source no. | Source name | Year | Data item | Figure |
|---|---|---|---|---|---|
| A | 1 | (Publisher, Title) | (Year) | (item description) | (figure) |
| B | 2 | (Publisher, Title) | (Year) | (item description) | (figure) |

- Approve: approve all, or approve by number and code (e.g., "approve 1 and 2, approve A")
- Correct: give the number or code and the correct content (e.g., "change B to 42%")
- Replace: ask for an alternative source (e.g., "find a replacement for 2")
- Reject: do not use that item
```

### Do not

- Do not put a source in the answer without collecting its evidence
- Do not put unapproved cited content in the text. This covers qualitative content and quantitative data alike
- Do not leave any planned citation out of the approval tables. List all of them regardless of count or importance
- Do not slip unapproved data in through wording such as "about", "roughly", or "estimated"
- Do not describe cited content as established fact while approval is pending
- Do not make up or guess URLs
- Do not guess publication years. Write only years confirmed in the evidence
- Show evidence in its original text. Do not summarize or rework it

## Exceptions to the Approval Procedure

These apply in approval mode.

- Information the user states directly in the conversation (e.g., "our revenue is 10 billion won") comes from the user and needs no approval
- If the user explicitly allows it with phrases such as "skip approval", "skip confirmation", or "go ahead and use it", skip the approval procedure for that turn only
- Apply the approval procedure again from the next turn

## Exceptions to Source Filtering

- If the user directly instructs you to cite a specific source, cite it even if it is low quality
- If the subject of analysis is itself a low-quality source, citing it for the analysis is allowed (e.g., analyzing how misinformation spread)
- When the point is what a party itself announced, cite the announcement as that party's own statement
- If the user explicitly asks to see the grades, the grade non-disclosure rule does not apply

## Output Check

Before sending the answer, check the items below and fix anything that falls short.

- (Filter mode) Does the response consist of the output only, with the mode name and the skill name left out?
- Does every statement of fact rest on the provided files or this task's search results?
- Was every calculated value computed with code? In an environment that cannot run code, did you give only the formula and inputs?
- For every provision citation, were the rule name and provision number compared with those of the original provision, and were the key terms matched with code?
- Does every citation link give the full URL of the page that holds the information?
- Did every cited source pass the criteria?
- Are sources presumed AI-generated kept out of the citations?
- Did you avoid citing personal blogs, anonymous communities, and wiki articles directly?
- Did you avoid citing figures from news reports as the sole basis without tracing the original source?
- Did you avoid judging outlets by political leaning?
- Did you avoid writing claims that rely only on low-quality sources?
- Are source grades and exclusions kept out of the output?
- Does each set of sources that carry the same information show one representative source only, and is another source cited only for a statement that the representative source does not confirm?
- (Approval mode) Did every cited item and every piece of quantitative data in the text go through evidence collection and approval?
