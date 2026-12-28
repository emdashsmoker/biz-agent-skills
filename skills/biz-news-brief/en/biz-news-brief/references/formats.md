# Output Formats

These criteria set the structure of the briefing for each frequency, the way to produce files, and the dashboard. Braces in the formats mark content to write. When the user names another format, follow that format.

## Common structure

Every briefing runs in the order of overview, highlights, news by topic, and implications and outlook. A weekly briefing places the weekly features between the highlights and the news by topic. With the conclusions placed first, readers who stop at the highlights still learn the main changes.

- (Overview) State the reference time and time zone, the covered period, the domains or subject, and the home country in one line. If an RSS feed the user named is invalid, give its name in a one-line note on the next line. If a named subject is covered with news from before the covered period, give the subject and the reason in a separate one-line note (for example, "Quantum computing: no news found for the covered period, latest earlier news included").
- (Highlights) List 3-5 important pieces of news, one sentence each. These sentences carry facts. Write interpretation in the implications and outlook.
- (News) Arrange items from the highest rank under the selection criteria in Step 4 of SKILL.md. For a block, topic, feature, or additional material type without an adopted item, omit the heading as well.
- (Heading levels) Use level 2 headings for topics and level 3 headings for domestic and international.

## Daily briefing

```
# Daily Business Briefing, {Month DD, YYYY}

As of {reference time and time zone}, {covered period}, {domains or subject}, home country {country}

## Highlights

- {One sentence with the most important news}
- {One sentence with the next most important news}

## {Topic}

### Domestic

**{One-sentence title that says who did what}**

{Summary in 2-4 sentences} [{Publisher}, {article or document title}]({full URL}) ({publication date})

### International

{Items in the same format as domestic}

## Implications and Outlook

{Paragraph that starts with the key message}

{Paragraph with the basis, conditions, timing, and indicators or dates to watch of the outlook}
```

When the briefing includes the market domain, divide the implications and outlook under level 3 headings for industries and companies, finance and real estate, and overall. When it includes several domains, place the headings of each domain first and the overall heading once at the end. For example, the level 3 headings of a briefing on the macro environment and the market run in the order of macro environment, industries and companies, finance and real estate, and overall.

When the user asks for brief length, merge the title and summary of each item into one sentence with a link, and write the implications and outlook in one paragraph.

## Weekly briefing

A weekly briefing places the news by topic after the weekly features. For each topic, combine domestic news and international news into one paragraph each, within 150 words, and link every event covered in the paragraph. Paragraphs that combine several events let readers follow the changes of the week in sequence. Calculate the week number by ISO 8601. ISO 8601 starts the week on Monday and defines week 1 as the week that contains the first Thursday of the year. When the covered period spans two weeks, state the week that contains the end date.

```
# Weekly Business Briefing, Week {N} of {YYYY}

As of {reference time and time zone}, from {start date} to {end date}, {domains or subject}, home country {country}

## Highlights

- {One sentence with the most important news}

## Weekly Features

### People to Watch

**{Name, position}**

{The statement or decision and why it matters} [{Publisher}, {article or document title}]({full URL}) ({publication date})

### {Other feature}

{Content that follows the selection criteria in references/coverage.md} [{Publisher}, {article or document title}]({full URL}) ({publication date})

## {Topic}

### Domestic

{Paragraph that combines the news of the week, with [{Publisher}]({full URL}) for each event}

### International

{Paragraph in the same format as domestic}

## Implications and Outlook

{Paragraph that starts with the key message}

{Paragraph with the basis, conditions, timing, and indicators or dates to watch of the outlook}
```

## Monthly briefing

A monthly briefing adds the additional material types to the format of the daily briefing. In each topic, add level 3 headings for social media, papers, patents, and financial institution material after domestic and international, and place only the material that references/coverage.md assigns to that topic. The maximum number of items under each added heading is the same as the maximum for a block. In the title, state the year and month that contain the end date of the covered period. When the covered period differs from a calendar month, state the start date and the end date in the overview.

## File output

When the user asks for a file, output the highlights in the chat and provide the full content as a file.

| Format | How to write it |
|---|---|
| Markdown | Save the format for the frequency as it is. Put the date of the reference time and the frequency in the file name |
| Table file (CSV, XLSX, and so on) | Write one row per item. The columns are publication date, domain, topic, domestic or international, title, summary, publisher, and link |
| Document and slides | Use the document tools of the execution environment. For slides, use one slide per topic by default and place the implications on separate slides |
| HTML dashboard | Apply the dashboard criteria below |

If the execution environment cannot create files, output the same content in the chat and tell the user so.

## Dashboard

A dashboard is an HTML file that provides visuals that help readers understand the implications, together with all the news, on one screen.

1. Settle in one sentence the message that the visual for each implication conveys.
2. Confirm the figures that support the message in press reports and official releases, and record their sources and reference dates.
3. Choose the form that fits the message. Use a line chart for change over time, a horizontal bar chart for size comparison between subjects, a timeline for a sequence of events, and a relationship diagram for relations between parties. For implications with too few figures, use a timeline or a relationship diagram.
4. Arrange the content in the order of overview, highlights, visuals, implications and outlook, and news by topic. For the news, provide a way to filter by domain and by domestic or international, and link every item to its original.
5. Open the finished screen and check for cut-off text, overlapping elements, accurate figures, and working links.

Visuals show the market and policy changes that support the implications. The number of collected articles and the number of topics are information about the collection process, so keep them out of the visuals. State the unit, the reference date, and the source on each chart. By default, write a single file that works without external libraries. If you use a library, check its license terms and include its notices.
