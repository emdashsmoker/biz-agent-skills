# Search and original tracing guide

Read this when the location of an original is unclear, or when you need region codes or ways to narrow a query.

## Region code examples

Region codes use the "country-language" form. Check the codes of regions not in the table at run time in the region settings guide of the search engine.

| Region | Code |
|---|---|
| No region (no country filter) | wt-wt |
| Korea | kr-kr |
| United States | us-en |
| United Kingdom | uk-en |
| Japan | jp-jp |
| China | cn-zh |
| Germany | de-de |
| France | fr-fr |

- In some regions the language part differs from the ISO language code (for example kr for Korea and jp for Japan).
- When a country has several languages, choose by the language of the material under study (for example ca-en for English material from Canada and ca-fr for French material).

## Search operators

| Operator | Use | Example |
|---|---|---|
| `site:` | Search only material from one domain | `semiconductor strategy site:go.kr` |
| `filetype:` | Search only one file format | `carbon neutrality roadmap filetype:pdf` |
| Double quotes | Search an exact phrase | `"supply chain stabilization master plan"` |
| `-` | Leave out a word or a domain | `EV subsidy -site:blog.example.com` |

- Operator support differs by search engine. Some queries may ignore operators. When a query with operators returns nothing, search again removing one operator at a time.
- `filetype:` is most reliable for PDF and Office formats. HWP files turn up more often when the word "hwp" is added to the query (`--doc-formats hwp`).

## Tracing originals

Decide the type of original from the wording of the secondary source, then build a query from the clues for that type.

| Wording in the secondary source | Type of original | Clues to find | Query example |
|---|---|---|---|
| "according to the Ministry of ..." | Government press release, policy document | Ministry, policy name, announcement date | `ministry policy name press release`, `policy name site:ministry domain` |
| "according to ... statistics" | Official statistical table | Statistic name, producing agency, reference year | `statistic name reference year site:statistics agency domain` |
| "a report by the ... Institute" | Research report | Agency, report title, publication year | `agency report title filetype:pdf` |
| "a study found", journal name | Academic paper | Authors, journal, year, DOI | `scholar -q "paper title"` |
| "amendment to the ... Act", "enforcement decree" | Text of the law | Law name, article, effective date | `law name site:legislation information system domain` |
| Company results, investment plans | Corporate filing, IR material | Company, filing name, filing date | `company filing name`, `company IR filetype:pdf` |
| Chart, infographic | Figure or table in the original report | Figure title, source line | `source agency figure title` |

- For government, statistical, legal and corporate filing material, look first in official channels such as national statistics portals, legislation information systems and electronic disclosure systems. Find the domains of these channels by search at run time.
- When the same original is posted in several places, choose in this order: the issuing body's website, an official repository (academic repository, government publications repository, etc.), then other places. The issuing body's copy reflects revisions and corrections first.
- Stop tracing when you find the original, when you confirm that the issuing body does not publish it, or when two searches with changed clues still do not find it. When you stop without finding it, record it as not collected together with the clues you confirmed.
- When a figure in the secondary source differs from the original, put both values and their sources in the response and use the value in the original.
