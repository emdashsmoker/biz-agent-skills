---
name: biz-news-brief
description: "Turns the latest news and business trends into a work briefing. Covers domestic and international news for a day, week, month, or custom period, across the macro environment (politics and policy, macroeconomy, society, technology), the market (industries and companies, finance, real estate, IPOs and M&A), and cultural industries. Links each item to its original and adds implications and an outlook. Uses web search by default, plus MCP tools, RSS feeds, and submitted material. Outputs a chat reply, Markdown file, HTML dashboard, and so on. Use this skill when the user asks for '/biz-news-brief', 'news briefing', 'summarize the news today', 'trends this week', 'monthly trends', 'market briefing', 'industry news', 'organize RSS feeds', or 'news dashboard', or wants to follow recent news for work. Excludes environment analysis reports from systematic literature research and single fact checks. Read references/coverage.md (topics), references/sources.md (sources), and references/formats.md (formats)."
license: GPL-3.0-or-later with an output exception. Terms in LICENSE and NOTICE.md
compatibility: "Needs at least one of web search, news feeds, or a tool connected to news material. Uses code execution for calculations and file output."
---

# biz-news-brief

> This English version was translated from the Korean original. It may behave differently from what the original intends. The same applies to the files in references/.

Organize the latest news and business trends into a briefing that planners, consultants, researchers, and others can use in their work. A briefing consists of an overview, news by topic, and implications and outlook. Readers check the facts of the covered period in the news by topic and learn what those facts mean for work from the implications and outlook. They follow the links to the originals for the news they care about.

## Terms

| Term | Meaning |
|---|---|
| Reference time | The time at which collection starts. State it in the user's time zone |
| Covered period | The period the briefing covers |
| Home country | The country that separates domestic news from international news |
| Domain | The largest unit for dividing news: macro environment, market, and cultural industries |
| Topic | A unit within a domain, such as macroeconomy, stock market, or tourism |
| Block | All domestic news of one topic, or all international news of one topic |
| Item | The smallest unit of a briefing. It covers one event |
| Main bullet | A bullet marked `-` directly under a heading. It carries the main content |
| Sub-bullet | A bullet marked `+` and indented by four spaces under a main bullet. It carries the details |
| Press report | An article published by a news outlet |
| Official release | Material published directly by a party to the event or by the authority in charge, such as press releases, corporate disclosures, statistics, laws, and court decisions |
| Representative source | The source linked in an item |
| Fact | Content confirmed in the body text of the collected material |
| Implication | What one or more items mean for work |
| Outlook | A future change described on the basis of confirmed facts |

## Procedure

### Step 1. Set the scope

Check the request and the conversation for the conditions below. Apply the default to any condition that is not stated. State the resulting covered period and home country in the overview together with the reference time and the domains or subject that the briefing contains. Every condition has a default, so the same procedure also works where the user cannot answer, such as in scheduled runs.

| Condition | How to choose | Default |
|---|---|---|
| Frequency and covered period | Daily covers the 24 hours before the reference time, weekly the previous 7 days, and monthly the previous month. When the request names a calendar period, such as "last month" or "November", use that period | Daily |
| Domain and subject | When the request names an industry, company, technology, region, or similar subject, cover only the topics related to it | Macro environment and market for daily and monthly, all domains for weekly |
| Home country | The country the user names | Infer it by checking the user's location information, the regions or organizations mentioned in the conversation, and the conversation language, in that order |
| Length | Brief allows up to 1 item per block and 1 main bullet per item. Standard allows up to 3 items per block, with 1 main bullet and 2-4 sub-bullets per item | Standard |
| Output format | The format the user names, such as chat reply, Markdown file, or HTML dashboard | Chat reply |
| Output language | The language the user names | Conversation language |

After setting the scope, check references/coverage.md for the composition of each frequency and the boundaries between topics.

### Step 2. Check the source channels

Read references/sources.md and check which source channels the execution environment offers. Use the material the user names first (submitted material such as files, links, and pasted text, as well as RSS feeds, connected tools, and so on), then fill in the topics it does not cover with web search. When the user asks to use only specific material, complete the briefing within that material.

### Step 3. Collect

Collect in two parts: a broad search and a reading of the body text. Use as many tool calls as the execution environment allows, and allocate them in the order below.

1. Search at least once for each topic to gather candidate news.
2. Open the body text of candidates, starting with those that rank highest under the selection criteria in Step 4.
3. Use the remaining calls for additional searches in blocks with few candidates.

If the call limit is too small to collect news for every topic, collect news for the subjects the user named first. Build the briefing from the topics for which news was collected.

### Step 4. Select items

Adopt a candidate as an item when it meets all of the conditions below. Treat a candidate that falls short of any condition as news that does not exist, and leave it out of the briefing.

- (Period) The publication time falls within the covered period. Adopt an event that happened before the covered period when a new fact about it was confirmed within the period, and describe the new fact first.
- (Source) It has at least one source that the "Source quality" section of references/sources.md tells you to use first. Material the user names counts as a source that meets this condition. Describe it in the way the same section sets out.
- (Relevance to work) You can describe in one sentence its effect on at least one of policy, regulation, cost, demand, competition, technology, and funding.

Merge several reports of the same event into one item. When the items adopted in a block exceed the maximum set in Step 1, compare them by the selection criteria below in order. If an earlier criterion settles the ranking, follow it. If items tie, compare them by the next criterion. Include items in the briefing from the highest rank down to the maximum.

| Order | Criterion | Items that rank first |
|---|---|---|
| 1 | Reach | Several industries or countries, then one industry, then one company |
| 2 | Certainty | Facts settled by a vote, entry into force, signing, disclosure, and so on, then plans announced by a party to the event, then reports that quote anonymous sources |
| 3 | Attention | Items covered by more independent news outlets. Count one wire story carried unchanged by several outlets as one report |
| 4 | Recency | Items whose new facts were published later |

Omit from the briefing any block without an adopted item.

The briefing includes every subject the user named directly in the request. If no item can be adopted for the covered period, search again with different keywords, search languages, and source channels. If there is still no item, include the most recent news on that subject that meets the source condition, together with its publication date, and note in one line in the overview that the news predates the covered period. Topics the user did not name directly contain only news from the covered period.

### Step 5. Check the facts

Use the titles and snippets in search results to find candidates. Write a summary after reading the body text. The body text is the text of an article or document read by opening its page. When the search tool provides the body text of an article with its results, use the part it provides as body text too. Adopt a candidate when the body text you read confirms the party, the date, and the action of the event. If it does not, look for the body text of another press report or an official release on the same event. If no other body text is available either, drop the candidate. Write every sentence of an item from facts in the body text you read. Readers check the full original through the link of the representative source, so the representative source shows the basis of the item.

- (Parties and dates) Confirm the names of people and organizations, the date of the event, and the publication date in the body text.
- (Event stage) Identify which of the stages below applies and reflect it in the verbs of the summary. In effect means the decision has taken legal effect or the action is complete. Under way means the decision is being carried out. Under review means a party to the event has said that it has not decided yet. Unconfirmed means the event was reported without confirmation from a party to it.
- (Figures) Confirm the unit, the reference date, the comparison target, and whether the figure is planned or actual. Use code for any new calculation of growth rates or converted amounts. Without code execution, present the original figures needed for the calculation as they are.
- (Conflicts) When press reports disagree, follow the official release. If there is no official release, describe each version together with its source.

### Step 6. Write

Choose the format for the frequency in references/formats.md and apply the "Writing criteria" and "Implications and outlook" sections below. If the execution environment can rename the conversation, title it with the date of the reference time and the type of briefing (for example, "2026/01/05 (Mon) Daily News Briefing").

### Step 7. Check

Go through every question in the "Pre-output check" section and fix whatever falls short. Leave out of the briefing any item that cannot be fixed, and then output the briefing.

## Writing criteria

### Items

- An item consists of a main bullet, sub-bullets, and a representative source. Write the main bullet as one sentence that gives the party, the date, and the action of the event.
- In the sub-bullets, describe facts confirmed in the article in the sequence set out in the table below. Omit any stage the article does not confirm, and do not repeat what the main bullet says. Write one sentence per bullet.
- Keep the main bullet and sub-bullets of an item together within about 150 words. In a weekly briefing, apply the same limit to all items of a block together. For output in Korean, apply 500 characters in place of 150 words and 200 characters in place of 60 words.
- Write confirmed facts in the items and the briefing's own interpretation in the implications and outlook. Attribute any assessment or forecast contained in a press report or an official release to whoever made it.
- Cite the representative source after the last bullet of the item in the form `> [Publisher, article or document title](full URL) (publication date)`. At brief length and in the news by topic of a weekly briefing, cite it at the end of the bullet that describes the event in the form `[Publisher](full URL)`.

Choose the sequence by what the article conveys. If an article fits two or more rows, choose by the action described in the main bullet. Use the names of the structures and their stages only as a guide for writing, and write the content of each stage directly in the briefing.

| What the article conveys | Sequence | Structure |
|---|---|---|
| A decision or plan (policy, investment, contract, launch, and so on) | Background, content of the decision, method and schedule of implementation | WWH (Why, What, How) |
| A change or problem (movement in earnings or prices, incident, dispute, and so on) | Situation in which the change or problem arose, content of the change or problem, response of the parties or its result | SCR (Situation, Complication, Resolution) |
| An answer to an issue or question (survey, research, court decision, and so on) | Situation in which the problem was raised, problem raised, issue or question addressed, confirmed answer | SCQA (Situation, Complication, Question, Answer) |

### Sentences

- Explain technical terms and abbreviations once, at first use, so that first-time readers can follow.
- Write actual dates in place of "yesterday" or "recently". Readers who open the briefing later then understand the same point in time.
- Use figures where they are needed to show the size of an event or a change, and state the unit and the point of comparison with them.
- Describe confirmed actions and results in place of evaluative or emotional wording. In political matters, describe the positions of all parties by the same standard.

### Scope of the reply

- Fill the briefing and the chat reply with content that readers can use in their work. The overview consists of the scope of the briefing and the notes set out below. The rest of the content consists of confirmed facts, implications, and outlook.
- The overview carries notes on invalid RSS feeds the user named, named subjects covered with news from before the covered period, and requested files that cannot be created. Write one line for each. The user needs to know what happened to the feeds, subjects, and files they named in order to decide on the next request.
- Omit information about the collection process from the briefing, including the overview, and from the chat reply, and answer in the chat when the user asks about it. This information includes the tools used, how much of the body text was read, which topics news was collected for, content whose source was not found, candidates that were not adopted, and so on. The briefing shows what it covers through its headings and items and shows its basis through the links of the representative sources, so readers can use it in their work without a note on the collection process.
- When you output the briefing in the chat, end the reply with the last bullet of the implications and outlook. When you provide the briefing as a file, the reply consists of the implications and outlook and the file.

## Implications and outlook

The implications and outlook connect the news by topic into one story and describe what it means for work. Tell one story under each level 3 heading, in the order below. In a briefing without those headings, the whole section tells one story.

| Order | Stage | What to describe |
|---|---|---|
| 1 | Situation | The situation that the connected items show together |
| 2 | Change or problem | The change or problem that arose in that situation, and its cause or effect |
| 3 | Issue | The issue raised by the change or problem. Describe it, as a statement, only when the news confirms an issue that is still unsettled |
| 4 | Implication | An interpretation of whose decision the change or problem concerns and which decision it is (cost, demand, regulatory response, investment, schedule, and so on) |
| 5 | Outlook | The expected change, the conditions under which it holds, the expected timing, and the indicators or dates to watch |

The sequence without the issue is the SCR (Situation, Complication, Resolution) structure, and the sequence with the issue is the SCQA (Situation, Complication, Question, Answer) structure. Orders 4 and 5 together form the last stage of both structures.

- (Central change) Choose the change at the center of the story from the items that rank high under the selection criteria, and connect the items that share its cause or affect the same target. Describe the situation, the change or problem, and the issue from facts confirmed in the connected items. If press reports confirm a causal relation, describe it as cause and effect. If they confirm only that the events happened in the same period, describe only the coincidence in time. If there are no items to connect, tell the story of the central item alone.
- (Main bullets) Write one main bullet for each stage, and let it pick up from the stage before it. The main bullets, read in order on their own, must make sense as one story from the situation to the outlook.
- (Sub-bullets) Describe what readers need to understand the main bullet, such as the relation between events, who is affected, and the conditions and timing of the outlook. Refer to the supporting events by name, and describe their details in the news by topic. Readers can then find the news by that name and check the basis.
- (Figures) Describe sizes and changes in words. Figures such as amounts, rates, and index levels are in the news by topic, so use only a figure whose removal would change the meaning of the story.
- (Wording) Use the names of the structures and their stages only as a guide for writing, and write the content of each stage directly in the briefing.

Readers can compare the conditions, timing, and indicators or dates of the outlook with later news and check for themselves whether it came true.

For a briefing that covers the market domain, write the implications and outlook in the order of industries and companies, finance and real estate, and overall. Industries and companies includes the IT industry and companies as well as IPOs and M&A. Finance and real estate includes the stock market, the crypto asset market, the real estate market, and the bond and derivatives market. For a briefing that covers several domains, write the implications and outlook of each domain first, and write the overall implications and outlook for all domains once at the end. Center the overall story on the relations between domains, so that it conveys a meaning of its own beside those of each domain.

## Usage notes

- (Investment information) Market news and institutions' investment opinions are provided as summaries of public material. Investment decisions belong to the user.
- (External distribution) When the user plans to post the briefing publicly or distribute it outside, check the "Terms of use" section of references/sources.md and tell the user, ahead of the briefing, which obligations apply.

## Pre-output check

- Did the collection use as many tool calls as the execution environment allows?
- Does the briefing include every subject the user named directly?
- Does the publication time of the items fall within the covered period, with earlier news included only for named subjects that have no item in the period, together with its publication date?
- Does the overview note in one line each named subject covered with earlier news, together with its publication date?
- Is every fact confirmed in material that meets the source condition, with all other content left out?
- Is every sentence of each item a fact in the body text that was read, and does the link of its representative source lead to that article or document?
- Do the names of people and organizations, dates, and figures match the source?
- Do the verbs in each summary show the actual event stage among in effect, under way, under review, and unconfirmed?
- Does each event appear as a single item under a single topic?
- Do the items contain facts, and do the implications and outlook contain interpretation?
- Do the sub-bullets of each item follow the sequence that fits the article, with content only and no names of structures or stages?
- Do the main bullets of the implications and outlook, read in order on their own, make sense as one story from the situation to the outlook?
- Do the implications and outlook contain content only, with no names of structures or stages, and only the figures that the meaning of the story needs?
- Does every outlook have conditions, timing, and indicators or dates to watch?
- Does the overview consist of a first bullet that states the reference time, the covered period, the domains or subject the briefing contains, and the home country, plus the bullets for the notes set out for it?
- Is the content under every heading written in bullets, with the details indented as sub-bullets?
- Do the briefing, including the overview, and the chat reply consist of content that readers can use in their work, with information about the collection process, including how much of the body text was read and which topics news was collected for, omitted?
- Does a briefing in the chat, whether daily, weekly, or monthly, place the implications and outlook as its last section and end with the last bullet of that section?
- Do the summaries consist of newly written sentences?
