# Output Formats

These criteria set the structure of the briefing for each frequency, the way to produce files, and the dashboard. Braces in the formats mark content to write. When the user names another format, follow that format.

## Common structure

Every briefing runs in the order of overview, news by topic, and implications and outlook. A weekly briefing places the weekly features between the overview and the news by topic. With the facts placed first and the interpretation last, readers already know the news when they go on to read what it means.

- (Bullets) Write the content under every heading in bullets. Put the main content in main bullets that start with `-`, and the details in sub-bullets that are indented by four spaces and start with `+`. Use sub-bullets when there are two or more details of equal rank, and merge a single detail into the main bullet. Write one sentence per bullet.
- (Sequence) Write the sub-bullets of an item with facts only, in the sequence that fits the article under the "Writing criteria" section of SKILL.md. Describe why an item deserves attention and what it means for work in the implications and outlook.
- (Representative source) Cite it after the last bullet of the item in a blockquote that starts with `>`. When there are several sources to cite, separate the blockquotes with blank lines.
- (Overview) State the reference time and time zone, the covered period, the domains or subject that the briefing contains, and the home country in one line in the first main bullet. When one of the notes set out in the "Scope of the reply" section of SKILL.md applies, add one main bullet for each. For an invalid RSS feed the user named, give its name. For a requested file that cannot be created, give its format. For a named subject covered with news from before the covered period, give the subject and the publication date (for example, "{Subject}: news published on {publication date}, before the covered period"). The overview consists of the first main bullet and these note bullets.
- (News) Arrange items from the highest rank under the selection criteria in Step 4 of SKILL.md. For a block, topic, feature, or additional material type without an adopted item, omit the heading as well.
- (Implications and outlook) Write them as one story in the order set in the "Implications and outlook" section of SKILL.md. When the news confirms an issue that is still unsettled, add a main bullet with the issue after the change or problem.
- (Heading levels) Use level 2 headings for topics and level 3 headings for domestic and international.
- (Ending) In a briefing that is output in the chat or saved as a Markdown file, whether daily, weekly, or monthly, place the implications and outlook as the last section and end with its last bullet.

## Daily briefing

```
# Daily News Briefing, {Month DD, YYYY}

- As of {reference time and time zone}, {covered period}, {domains or subject}, home country {country}

## {Topic}

### Domestic

- {One sentence with the party, the date, and the action of the event}
    + {Fact for the first stage of the sequence}
    + {Fact for the next stage}

> [{Publisher}, {article or document title}]({full URL}) ({publication date})

### International

{Items in the same format as domestic}

## Implications and Outlook

- {One sentence with the situation that the connected news shows together}
- {One sentence with the change or problem that arose in that situation}
    + {Event that shows the change or problem}
    + {Another related event and the relation between the events}
- {One sentence with what that change or problem means for work}
    + {Who is affected and which decision it concerns}
    + {Who else is affected and which decision it concerns}
- {One sentence with the expected change}
    + {Conditions under which the outlook holds and the expected timing}
    + {Indicators or dates to watch}
```

When the briefing includes the market domain, divide the implications and outlook under level 3 headings for industries and companies, finance and real estate, and overall. When it includes several domains, place the headings of each domain first and the overall heading once at the end. For example, the level 3 headings of a briefing on the macro environment and the market run in the order of macro environment, industries and companies, finance and real estate, and overall. Write the bullets in the format above under each heading.

When the user asks for brief length, write each item as one main bullet with one sentence and a link, and write the implications and outlook as one main bullet for each stage, without sub-bullets.

## Weekly briefing

A weekly briefing places the news by topic after the weekly features. For each topic, summarize domestic news and international news within 150 words each, and link every event. Place related events as sub-bullets under a main bullet that sums up the change of the week. Write an event that is unrelated to the others as a single main bullet. With related events grouped, readers can follow the changes of the week in sequence. Calculate the week number by ISO 8601. ISO 8601 starts the week on Monday and defines week 1 as the week that contains the first Thursday of the year. When the covered period spans two weeks, state the week that contains the end date.

```
# Weekly News Briefing, Week {N} of {YYYY}

- As of {reference time and time zone}, from {start date} to {end date}, {domains or subject}, home country {country}

## Weekly Features

### People to Watch

- {One sentence with the name, the position, and the statement or decision}
    + {Background of the statement or decision}
    + {Details of the statement or decision}
    + {Effects confirmed in press reports or official releases}

> [{Publisher}, {article or document title}]({full URL}) ({publication date})

### {Other feature}

- {Main content that follows the selection criteria in references/coverage.md}
    + {Fact for the first stage of the sequence}
    + {Fact for the next stage}

> [{Publisher}, {article or document title}]({full URL}) ({publication date})

## {Topic}

### Domestic

- {One sentence that sums up the change of the week shown by related events}
    + {One sentence that describes an event} [{Publisher}]({full URL})
    + {One sentence that describes another related event} [{Publisher}]({full URL})
- {One sentence that describes an event unrelated to the others} [{Publisher}]({full URL})

### International

{Bullets in the same format as domestic}

## Implications and Outlook

- {One sentence with the situation that the connected news shows together}
- {One sentence with the change or problem that arose in that situation}
    + {Event that shows the change or problem}
    + {Another related event and the relation between the events}
- {One sentence with what that change or problem means for work}
    + {Who is affected and which decision it concerns}
    + {Who else is affected and which decision it concerns}
- {One sentence with the expected change}
    + {Conditions under which the outlook holds and the expected timing}
    + {Indicators or dates to watch}
```

## Monthly briefing

A monthly briefing adds the additional material types to the format of the daily briefing. In each topic, add level 3 headings for social media, papers, patents, and financial institution material after domestic and international, and place only the material that references/coverage.md assigns to that topic. The maximum number of items under each added heading is the same as the maximum for a block. After the news and additional material of every topic, place the implications and outlook as the last section and end the briefing there. The implications and outlook connect the news and additional material of the month, so they come after the content they rest on. In the title, state the year and month that contain the end date of the covered period. When the covered period differs from a calendar month, state the start date and the end date in the overview.

```
# Monthly News Briefing, {Month YYYY}

- As of {reference time and time zone}, {covered period}, {domains or subject}, home country {country}

## {Topic}

### Domestic

{Items in the same format as the daily briefing}

### International

{Items in the same format as the daily briefing}

### {Additional material type}

{Items in the same format as the daily briefing}

## Implications and Outlook

- {One sentence with the situation that the connected news shows together}
- {One sentence with the change or problem that arose in that situation}
    + {Event that shows the change or problem}
    + {Another related event and the relation between the events}
- {One sentence with what that change or problem means for work}
    + {Who is affected and which decision it concerns}
    + {Who else is affected and which decision it concerns}
- {One sentence with the expected change}
    + {Conditions under which the outlook holds and the expected timing}
    + {Indicators or dates to watch}
```

## File output

When the user asks for a file, output the implications and outlook in the chat and provide the full content as a file.

| Format | How to write it |
|---|---|
| Markdown | Save the format for the frequency as it is. Put the date of the reference time and the frequency in the file name |
| Table file (CSV, XLSX, and so on) | Write one row per item. The columns are publication date, domain, topic, domestic or international, title, summary, publisher, and link. Put the sentence of the main bullet in the title and the sentences of the sub-bullets in the summary |
| Document and slides | Use the document tools of the execution environment. For slides, use one slide per topic by default and place the implications on separate slides |
| HTML dashboard | Apply the dashboard criteria below |

If the execution environment cannot create files, output the same content in the chat and note this in one line in the overview.

## Dashboard

A dashboard is an HTML file that provides visuals that help readers understand the implications, together with all the news, on one screen.

1. Settle in one sentence the message that the visual for each implication conveys.
2. Confirm the figures that support the message in press reports and official releases, and record their sources and reference dates.
3. Choose the form that fits the message. Use a line chart for change over time, a horizontal bar chart for size comparison between subjects, a timeline for a sequence of events, and a relationship diagram for relations between parties. For implications with too few figures, use a timeline or a relationship diagram.
4. Arrange the content in the order of overview, visuals, implications and outlook, and news by topic. For the news, provide a way to filter by domain and by domestic or international, and link every item to its original.
5. Open the finished screen and check for cut-off text, overlapping elements, accurate figures, and working links.

Visuals show the market and policy changes that support the implications. The number of collected articles and the number of topics are information about the collection process, so keep them out of the visuals. State the unit, the reference date, and the source on each chart. By default, write a single file that works without external libraries. If you use a library, check its license terms and include its notices.
