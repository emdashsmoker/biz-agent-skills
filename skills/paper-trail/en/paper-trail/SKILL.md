---
name: paper-trail
description: "Source collection skill that finds literature, original document files, images and video lists on the web for planning, consulting, policy and academic research and keeps them as files and source records. It searches the web, news, document files (PDF, Office, HWP, etc.), images, videos and scholarly literature (OpenAlex), saves text, original files and images to a working folder, and builds a collection list with source, date and saved file. It traces reports, statistics and papers cited by news or summaries back to the issuing bodies' originals. Use it when the user says '/paper-trail', 'collect materials', 'find the original', 'get the original report', 'gather the report PDFs', 'gather reference images', 'literature search', 'collect references', 'secure desk research material', 'collect sources', 'find the original report', etc., or asks for research whose results must be kept as files and source records. Simple fact questions and summarizing or writing reports from collected material are out of scope."
license: GPL-3.0-or-later with an output exception. Terms in LICENSE and NOTICE.md
compatibility: "Requires Python 3.10 or later, network access, and the ddgs, httpx and trafilatura packages. Optionally uses markitdown for document text extraction, and python-hwpx and pyhwp for HWPX and HWP text extraction respectively."
---

# paper-trail

> This English version was translated from the Korean original. It may behave differently from the original intent. Where the two versions differ, the Korean version reflects the author's intent.

It is hard to build the evidence for a plan or a report from search snippets alone. A citation needs the issuing body, the publication date and the original file, and a figure quoted by a secondary source needs a check against the original. This skill runs web search, text extraction, original file download and original tracing as one continuous procedure and keeps the results as files and a collection list in a working folder.

`scripts/paper_trail.py` does the collecting; the model sets the scope, writes queries, traces originals and decides file names. Paths below are relative to the skill folder.

## Intended use

This skill is for collecting literature for education and research. It cannot be used for continuous scraping services, resale of search results, bulk marketing, bulk data collection for model development, or similar work. When a request falls under such work, do not proceed with the collection and explain the intended use of this skill to the user.

## Terms

| Term | Meaning |
|---|---|
| Working folder | Folder that stores collected files and the collection list. It has the subfolders docs (document files), images (images) and pages (web page text as Markdown) |
| Collection list | index.md and index.json in the working folder. They accumulate search and retrieval records with URLs, sources, dates, saved files and the reasons items were not collected |
| Original | Document or page published by the body that first issued the material (agency report, statistical table, law, paper, corporate filing, etc.) |
| Secondary source | Material that quotes or summarizes an original (news, blog, summary page, etc.) |
| Region code | Lowercase code in the "country-language" form for the search region. Examples: kr-kr, us-en, jp-jp, de-de, wt-wt (no region) |
| Access settings | Identifier (User-Agent), robots.txt mode and request interval applied to web requests |
| SafeSearch | Search engine setting that excludes explicit results. Set to one of on (strict exclusion), moderate (moderate exclusion) or off (no exclusion) |

## Procedure

### Step 1 Confirm the collection scope

Identify the topic, target region, period and material types (news, reports, statistics, papers, images, etc.) in the request. The search types and queries depend on the collection scope. Apply the defaults below to items the request leaves out, and ask the user, in one message, only about items whose value would change the work substantially.

- (Period) the period the user gives; without one, past week to past month when the request has time words ("latest", "trends", etc.); without either, no limit. The period of news search can be set to the past month at most, so collect material from longer periods with web search and document search
- (Material types) collect web documents and document files by default, and add news, scholarly literature, images or videos to match the request
- (SafeSearch) moderate. When the user asks for on or off, apply that value to later searches in the same conversation as well

Choose region codes by checking the signals in the table below in order. Search results change country and language with the region setting, so the country under study takes priority over the user's region.

| Order | Signal | How to check | Example |
|---|---|---|---|
| 1 | Region stated by the user | Request text | "find US cases" gives us-en |
| 2 | Country under study | Country, agency or market in the topic | German energy policy gives de-de |
| 3 | User language | Language used in the conversation | A conversation in Korean gives kr-kr |
| 4 | Time zone of the environment | `python -c "import time; print(time.strftime('%z'), time.tzname)"`, etc. | +0900 with Korea Standard Time gives kr-kr |

- Add wt-wt to the chosen region to collect results without a country filter as well. When the country under study differs from the user's region, add the user's region too (for example, a Korean user researching German policy uses de-de, wt-wt, kr-kr, etc.).
- When the subject covers several countries or a union of countries (the EU, etc.), use the region codes of one or two representative countries plus wt-wt. When differences between countries matter, run separate queries that include the country names. When the user's language is used in several countries, such as English or Spanish, choose the country by the location the user states or the time zone of the environment.
- Keep to three regions or fewer. Each region adds search requests, which raises the load on search engines and the chance of refused requests.
- Region code examples are in `references/search-guide.md`; check the codes of regions not in the examples at run time in the region settings guide of the search engine.

### Step 2 Prepare the environment

Before running the script, check the Python version (3.10 or later) and the installed packages. When a package is missing, the script prints `missing_dependency` and an install command as its result instead of installing anything.

```bash
python -m pip install ddgs httpx trafilatura "markitdown[pdf,docx,pptx,xlsx]"
python -m pip install python-hwpx          # when HWPX text extraction is needed
python -m pip install --use-pep517 pyhwp six   # when HWP text extraction is needed
```

- Skip installation when these packages are already installed.
- In an environment that persists after the session (a personal computer, etc.), show the user the packages and commands, get permission, and then install into a dedicated isolated environment such as a virtual environment or a conda environment. Changing package versions that other work uses can make that work fail.
- In an environment discarded at the end of the session, install right away with the method that environment allows.
- Set the working folder with `--out-dir`. Without it, the script uses the environment variable `PAPER_TRAIL_DIR`, then a `paper-trail` folder in the current folder. Choose a location the user can download from.
- When the user provides contact details, set them in the environment variable `PAPER_TRAIL_CONTACT`. The script adds the contact details to the identifier. Site operators use them to identify who sends the requests.
- When Python or the network is unavailable, follow the same procedure with the environment's web search tool and web reading tool and deliver the results in the same response format. When files cannot be saved, put the collection list in the response as a table.

### Step 3 Search

Choose the search type that fits the purpose of the query. Check the options of each subcommand with `python scripts/paper_trail.py <subcommand> --help`.

| Query purpose | Subcommand | Recommended period (-tl) |
|---|---|---|
| Latest news, trends, breaking news, announcements | `search -t news` | d or w |
| Industry trends, policy changes, company results | `search -t news` | w or m |
| Reports, official documents, technical material | `search` and `search --docs` | m or y |
| General information, concepts, statistics | `search` | no limit |
| Academic papers, cited literature | `scholar` | set with `--from-year` |
| Lectures, explainer videos | `videos` | w or m |
| Charts, photos, concept diagrams | `images` | no limit |

- When the request has time words, or the subject is time-sensitive information such as policy announcements, company results and regulatory changes, or events in a specific period, run news search before web search.
- Whenever you run web search (`search`), run document search (`search --docs`) on the same topic as well. Most material cited in planning and research is published as files such as PDF, Office documents and HWP.
- Set the file formats for document search with `--doc-formats`. The default is pdf and office; add hwp when looking for Korean public-sector material. Each file format adds one search request per region, so specify only the formats the task needs.
- Use only d, w and m as periods for news search.

```bash
python scripts/paper_trail.py search -q "semiconductor industry outlook" --region kr-kr,wt-wt
python scripts/paper_trail.py search -q "semiconductor industry outlook report" --docs --doc-formats pdf,office,hwp --region kr-kr
python scripts/paper_trail.py search -q "semiconductor exports" -t news -tl w --region kr-kr
python scripts/paper_trail.py scholar -q "semiconductor industrial policy" --from-year 2020 --download-oa
python scripts/paper_trail.py images -q "smart city concept diagram" --region kr-kr,wt-wt
python scripts/paper_trail.py videos -q "smart city digital twin" --region us-en
```

Write queries by these rules.

- Start with short queries of about two to six keywords. Web search engines rank results against short keyword queries. Long sentence-like queries match fewer results.
- Start with the broad topic and narrow the query with agency names, report titles and technical terms found in the results. Iterative searching that keeps revising the query with information found along the way turns up more material than one elaborate query.
- Run Korean keywords and English keywords as separate queries. The region setting changes the country of the results and leaves the language of the query as it is.
- Add operators such as `site:domain` to find material from a specific organization and `filetype:pdf` to find a specific file format. Depending on the search engine, operators may not apply to some queries.

Web search and news search extract the main text of each result and record it (text enrichment), and download document files included in the results to the docs folder. Set the amount of text enrichment by the total amount the task will read. When the user specifies an amount, use it.

| Situation | Text enrichment (`-ec`) | Given URL retrieval (`fetch -mc`) |
|---|---|---|
| One or two searches, one URL retrieved | 1500 (default) | 0 (no limit) |
| Three or more searches in a row | 1000 | 8000 |
| Five or more searches plus URL retrievals | `--no-enrich` | 5000 |

- The number of searches is the total number of `search`, `images`, `videos` and `scholar` runs.
- To trace originals with text enrichment skipped, retrieve with `fetch` the text of the secondary sources in which to find the clues.

For images, the script downloads the original image from each search result and the thumbnail when the original fails. The default count is 10; when the user asks for another count, set it with `-m`. When the task will use the images in material other people see, such as slides, reports or posts, set a license condition with `--license-image` (for example Share, ShareCommercially, Modify, etc.).

For videos, the collection list records only the title, publisher, duration, publication date, view count and URL from the search results. When captions or video content are needed, ask the user for text obtained with the platform's transcript view feature or for a caption file they have. The terms of some video platforms limit automated access and downloads to cases with prior permission.

For scholarly literature, `scholar` searches the OpenAlex API. Results include authors, publication year, journal, DOI, citation count and open-access URL. `--download-oa` downloads the open-access full-text files of all results to the docs folder. Run broad queries whose results may include works far from the topic without `--download-oa` first, review the results, and retrieve with `fetch` only the `pdf_url` or `oa_url` of works chosen by topic relevance, journal, citation count, etc. When the user provides an OpenAlex API key, set it in the environment variable `OPENALEX_API_KEY`.

### Step 4 Trace originals

When a secondary source cites a report, statistic, paper, law or corporate filing, find that original and collect it as well. Quoting often changes the basis and assumptions behind figures. Going back to the original to check it is the basic procedure of fact-checking.

1. Find clues to the original in the text of the secondary source (issuing agency, title, publication year, author, table number, DOI, etc.).
2. Build a query from the clues. Use the agency name and the title together, and add `filetype:pdf` or `site:` with the agency domain. For papers, search `scholar` by DOI or title.
3. Retrieve the URL of the original you found with `fetch`. Retrieve again with `fetch` the document URLs whose automatic download failed in the search step.
4. When the original is not public or needs access rights, record it as not collected and state the reason and where to check (agency website, library, etc.) in the response.

When the location of an original is unclear, read `references/search-guide.md` and follow its clues and query examples by material type.

### Step 5 Organize files

For each downloaded document, confirm the issuing body, year and title from the text, the page title or the search snippet, then rename the file in the form `Publisher(Year)_Title.ext`. The file name alone should carry the citation details so the user can cite the source without opening the file again.

```bash
python scripts/paper_trail.py rename --file "docs/report_2024.pdf" --to "Korea International Trade Association(2024)_Global_Supply_Chain_Risk_Analysis.pdf"
```

- In the publisher position, write the issuing organization when the material is a report or statistics, and the authors when it is a paper. Write both names for two authors and use the form `First Author et al.` for three or more.
- `rename` updates the file name and the saved-file value in the collection list together. The original URL in the collection list stays unchanged because it is the source record.
- The script replaces characters the operating system does not allow in file names (colon, slash, etc.) with underscores and cuts names longer than 150 characters. When `name_adjusted` in the result is true, use the `to` value from the result in the response.
- When the issuing body or year cannot be confirmed, name the file with the confirmed details only (for example `Title.pdf`).
- When the naming practice in the user's region differs, follow that practice (for example `Publisher(2024)_Title.pdf` in English-speaking regions).

### Step 6 Deliver the results

Put only the collected items, the items not collected with reasons, the options to proceed when search requests were refused, and the file locations in the response. The response of this skill starts with the collection results. The collection list and the result JSON record the search steps, the commands and engines used, and the order of work, so leave them out of the response. Follow the "Output format" section for the response.

- With five files or fewer, deliver each file and list documents first, then web page text, then images.
- With six files or more, create one zip file with `bundle` and deliver it. Name the zip with the topic keywords (for example `semiconductor_industry_outlook_sources`). The individual files stay in the working folder after bundling.
- Deliver files with the environment's file delivery tool. Without one, write the file paths in the response.
- When the user asked for a summary or analysis along with the collection, deliver the collection results first and then do the requested work.

```bash
python scripts/paper_trail.py bundle --name "semiconductor_industry_outlook_sources"
```

### Step 7 Select and analyze

Deliver everything collected by default. The user decides what is needed after seeing the results.

- When the user's request includes a quantity or criteria (three papers, public-agency material only, etc.), treat it as a selection request and list the items that meet that quantity or those criteria in the collected items table. Collected files left out of the table also stay in the working folder and the collection list.
- When the user asks for a selection, choose the items that meet the requested criteria (topic relevance, resolution, license terms, issuing body, etc.) and present them again in the same response format. To select images, look at the images when the environment can read images; otherwise choose by title, source and size.
- Analyze image content only when the user asks for it.

## Access settings

Every web request from the script follows the access settings. With the defaults, site operators can identify who sends the requests, and the requests follow the automated collection rules each site sets in robots.txt.

| Item | Default | Option to adjust |
|---|---|---|
| Identifier | `paper-trail/version` plus the contact environment variable | `--user-agent` |
| robots.txt | Followed (disallowed URLs are recorded as not collected) | `--robots record` (records the check result and collects) |
| Request interval | 1 second between requests to the same host, 2 seconds between search requests | `--interval` |

- When the user asks for different settings under their own collection policy (permission from the site operator, their organization's collection guidelines, a site they run, etc.), adjust them with the options above and apply the same settings to later requests in the same conversation. The collection list records the applied settings with each entry.
- The script chooses search engines. When the first engine fails, it leaves the engines in the exclusion list at the top of the script (`EXCLUDED_BACKENDS`) out of the engines available at run time and falls back to an engine that robots.txt allows. The exclusion list can be adjusted to the policy of the environment.
- Even when a search engine refuses automated requests, the result JSON may record the search as "no results". When two searches in a row with changed queries return no results, treat it as a refusal and retry once after some time. If the retry also returns no results, stop further searching and original tracing and offer options in the "Next steps" section of the response. The options are to search again after some time, to find URLs with the environment's web search tool and collect them with `fetch`, and to adjust the access settings under the user's collection policy.
- In automated runs where the user cannot answer, keep the access settings and search tools as they are and deliver the collection results and the options.
- When the user asks about terms of service, copyright or reuse terms, or asks to change the access settings, read `references/access-and-reuse.md` and explain the relevant points.

## Checking results

The script prints the result JSON to stdout and progress to stderr. In the result JSON, `results` holds the URL, title, snippet, main text (`content`) and saved file (`saved`) of each result. `saved_files`, `not_collected`, `install` and `index_md` hold the saved file list, the URLs not collected, the install commands and the collection list path respectively. `content_chars` is the length of the recorded text and `source_chars` the length of the text before truncation. The content of the result JSON also accumulates in index.json in the working folder. The script creates the working folder when it does not exist. Files with identical content are saved once. When `duplicate` in a result is true, `saved` points to the existing file.

| Reason not collected | Meaning | Response |
|---|---|---|
| `robots_disallowed` | The site's robots.txt does not allow automated collection | Report it as not collected and give the URL so the user can open it in a browser |
| `http_error` | The server returned an error status code (see `status_code`) | Search for another URL or another place where the same material is posted |
| `network_error` | Connection failed or timed out | Retry once after some time |
| `unsupported_content` | Not a document file, or an unsupported format | Give that URL to the user |
| `too_large` | Image exceeds the size limit | Use another image result |
| `text_empty` | Almost no text extracted (scanned file, page that displays its content with JavaScript, etc.) | A document file is kept, so check it directly when the environment can read files; for a web page, give the URL to the user |
| `extract_failed` | Text extraction error | Check whether the file is kept and tell the user |
| `missing_dependency` | Text extraction package not installed | Install the package with the command in `install` under the rules of Step 2 (Prepare the environment), then retrieve again with `fetch` |

## Output format

```markdown
## Collected
| No. | Title | Publisher | Date | Type | File or URL |
|---|---|---|---|---|---|
| 1 | {title} | {publisher} | {publication date} | {report, statistics, news, paper, image, etc.} | {saved file or URL} |

## Not collected
| Item or URL | Reason | Where to check |
|---|---|---|
| {title or URL} | {reason not collected} | {agency website, open in a browser, etc.} |

## Next steps
- {search again after some time}
- {find URLs with the environment's web search tool and collect them}
- {adjust the access settings under the collection policy}

## Files
- Collection list: {index.md path}
- Bundle: {zip path}
```

- Leave out the "Not collected" section when there is no item not collected. Include the "Next steps" section only when search requests were refused. Leave out the bundle line when there is no zip file, and list only the collection list in the "Files" section when no file was saved.
- Put an original you could not find in "Not collected" and add, in the "Item or URL" cell, the numbers of the collected items that cite it (for example: cited by collected items 1 and 2).
- Fill in dates and publishers only with values confirmed in the collection list or the original, and leave unconfirmed cells empty.
- When you traced an original, put the original on the line right below the secondary source to show how the two relate.

## Notes

- File type operators in search engines cannot find download URLs without an extension. For URLs without an extension, such as attachments on agency websites, `fetch` checks the type of the server response to decide whether the URL is a file.
- HWP text extraction replaces tables and pictures with placeholders. When the tables are needed, give the user the original HWP file and suggest opening it in the Hancom Hangul word processor.
- Sites that refuse non-browser requests are recorded as `http_error`.
- Copyright in collected documents and images stays with the rights holders. Collected files are reference copies for research. Check the terms of use of the original before putting material in a report, redistributing it or using it commercially.
- When a collection on a different topic starts in the same conversation, set a new working folder to keep the collection lists apart.

## User decisions

- Adjusting the access settings and the collection policy behind the change
- Reuse, redistribution or inclusion in reports of collected material
- Selection criteria for material and images
- How to proceed when search requests are refused

## Pre-delivery checks

- Does the response start with the collected items table and contain only collection results, reasons for items not collected, next steps (when search requests were refused) and file locations?
- Is every saved file in the collection list present in the working folder, and does its name match the file name in the response (check against `saved_files`)?
- Do the names of downloaded documents follow the `Publisher(Year)_Title` form using confirmed details only?
- For each original cited by a secondary source, did you find it or record it as not collected with a reason?
- For each topic searched on the web, did you also run document search?
- Did the SafeSearch and access settings the user chose carry over to later searches?
- With six files or more, did you bundle them into one zip file?
