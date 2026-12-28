---
name: biz-news-brief
description: "Turns the latest news and business trends into a work briefing. Covers domestic and international news for a day, week, month, or custom period, across the macro environment (politics and policy, macroeconomy, society, technology), the market (industries and companies, finance, real estate, IPOs and M&A), and cultural industries. Links each item to its original and adds implications and an outlook. Uses web search by default, plus MCP tools, RSS feeds, and submitted material. Outputs a chat reply, Markdown file, HTML dashboard, and so on. Use this skill when the user asks for '/biz-news-brief', 'news briefing', 'summarize the news today', 'trends this week', 'monthly trends', 'market briefing', 'industry news', 'organize RSS feeds', or 'news dashboard', or wants to follow recent news for work. Excludes environment analysis reports from systematic literature research and single fact checks. Read references/coverage.md (topics), references/sources.md (sources), and references/formats.md (formats)."
license: GPL-3.0-or-later with an output exception. Terms in LICENSE and NOTICE.md
compatibility: "Needs at least one of web search, news feeds, or a tool connected to news material. Uses code execution for calculations and file output."
---

# biz-news-brief

> This English version was translated from the Korean original. It may behave differently from what the original intends. The same applies to the files in references/.

Organize the latest news and business trends into a briefing that planners, consultants, researchers, and others can use in their work. A briefing consists of an overview, highlights, news by topic, and implications and outlook. Readers learn the main changes of the covered period from the highlights and follow the links to the originals for the news they care about.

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
| Press report | An article published by a news outlet |
| Official release | Material published directly by a party to the event or by the authority in charge, such as press releases, corporate disclosures, statistics, laws, and court decisions |
| Representative source | The source linked in an item |
| Fact | Content confirmed in the body text of the collected material |
| Implication | What one or more items mean for work |
| Outlook | A future change described on the basis of confirmed facts |

## Procedure

### Step 1. Set the scope

Check the request and the conversation for the conditions below. Apply the default to any condition that is not stated. State the resulting covered period, domains or subject, and home country in the overview of the briefing together with the reference time. Every condition has a default, so the same procedure also works where the user cannot answer, such as in scheduled runs.

| Condition | How to choose | Default |
|---|---|---|
| Frequency and covered period | Daily covers the 24 hours before the reference time, weekly the previous 7 days, and monthly the previous month. When the request names a calendar period, such as "last month" or "November", use that period | Daily |
| Domain and subject | When the request names an industry, company, technology, region, or similar subject, cover only the topics related to it | Macro environment and market for daily and monthly, all domains for weekly |
| Home country | The country the user names | Infer it by checking the user's location information, the regions or organizations mentioned in the conversation, and the conversation language, in that order |
| Length | Brief allows up to 1 item per block and 1 sentence per item. Standard allows up to 3 items per block and 2-4 sentences per item | Standard |
| Output format | The format the user names, such as chat reply, Markdown file, or HTML dashboard | Chat reply |
| Output language | The language the user names | Conversation language |

After setting the scope, check references/coverage.md for the composition of each frequency and the boundaries between topics.

### Step 2. Check the source channels

Read references/sources.md and check which source channels the execution environment offers. Use the material the user names first (submitted material such as files, links, and pasted text, as well as RSS feeds, connected tools, and so on), then fill in the topics it does not cover with web search. When the user asks to use only specific material, complete the briefing within that material.

### Step 3. Collect

Collect in two parts: a broad search and a reading of the body text. Take the tool call limit of the execution environment into account and allocate calls in the order below.

1. Search at least once for each topic to gather candidate news.
2. Open the body text of candidates, starting with those that rank highest under the selection criteria in Step 4.
3. Use the remaining calls for additional searches in blocks with few candidates.

### Step 4. Select items

Adopt a candidate as an item when it meets all of the conditions below.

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

Choose 3-5 items for the highlights from all items by the same selection criteria. If there are fewer than 3 items in total, include all of them. Omit from the briefing any block without an adopted item.

The briefing includes every subject the user named directly in the request. If no item can be adopted for the covered period, search again with different keywords, search languages, and source channels. If there is still no item, include the most recent news on that subject together with its publication date. In that case, note in one line in the overview that no news was found for the covered period and that the latest earlier news is included. Topics the user did not name directly contain only news from the covered period.

### Step 5. Check the facts

Use the titles and snippets in search results to find candidates. Write a summary after reading the body text. If the body text does not open, look for the body text of another press report or an official release on the same event. If no other body text is available either, drop the candidate.

- (Parties and dates) Confirm the names of people and organizations, the date of the event, and the publication date in the body text.
- (Event stage) Identify which of the stages below applies and reflect it in the verbs of the summary. In effect means the decision has taken legal effect or the action is complete. Under way means the decision is being carried out. Under review means a party to the event has said that it has not decided yet. Unconfirmed means the event was reported without confirmation from a party to it.
- (Figures) Confirm the unit, the reference date, the comparison target, and whether the figure is planned or actual. Use code for any new calculation of growth rates or converted amounts. Without code execution, present the original figures needed for the calculation as they are.
- (Conflicts) When press reports disagree, follow the official release. If there is no official release, describe each version together with its source.

### Step 6. Write

Choose the format for the frequency in references/formats.md and apply the "Writing criteria" and "Implications and outlook" sections below. If the execution environment can rename the conversation, title it with the date of the reference time and the type of briefing (for example, "2026/01/05 (Mon) Daily Briefing").

### Step 7. Check

Go through every question in the "Pre-output check" section, fix whatever falls short, and then output the briefing.

## Writing criteria

### Items

- An item consists of a one-sentence title, a summary, and a representative source. Write the title as a sentence that says who did what.
- The first sentence of the summary gives the party, the date, and the action. Continue with the background or key figures, and end with facts the reader can act on at work, such as who is affected, the effective date, and the next scheduled step.
- Keep a summary within about 150 words, and write 2-4 sentences at standard length. In a weekly briefing, combine the items of a block into one paragraph of up to about 150 words. For output in Korean, apply 500 characters in place of 150 words and 200 characters in place of 60 words.
- Write confirmed facts in the items and the briefing's own interpretation in the implications and outlook. Attribute any assessment or forecast contained in a press report or an official release to whoever made it.
- Give each item a representative source in the form `[Publisher, article or document title](full URL) (publication date)`. In the topic paragraphs of a weekly briefing, cite each event in the form `[Publisher](full URL)`.

### Sentences

- Explain technical terms and abbreviations once, at first use, so that first-time readers can follow.
- Write actual dates in place of "yesterday" or "recently". Readers who open the briefing later then understand the same point in time.
- Use figures where they are needed to show the size of an event or a change, and state the unit and the point of comparison with them.
- Describe confirmed actions and results in place of evaluative or emotional wording. In political matters, describe the positions of all parties by the same standard.
- Outside the overview, the content consists of confirmed facts, implications, and outlook. Fill the briefing and the chat reply with content that readers can use in their work, and omit information about the collection process, such as topics that were not searched and candidates that were not adopted. If an RSS feed the user named is invalid, note it in one line in the overview so that the user can change the address.

## Implications and outlook

Derive implications in the order below and write them as paragraphs that flow naturally. The first sentence of each paragraph carries the key message.

1. Connect two or more items that share a cause or affect the same target. If press reports confirm a causal relation, describe it as cause and effect. If they confirm only that the events happened in the same period, describe only the coincidence in time.
2. Describe whose decision the connected change concerns and which decision it is (cost, demand, regulatory response, investment, schedule, and so on).
3. Refer to the supporting events by name within the sentence. Readers can then check the basis directly in the implication itself.

If there are too few items to connect, limit the implications to what each item means for work.

In the outlook, state the supporting facts, the conditions under which the outlook holds, the expected timing, and the indicators or dates to watch. Readers can compare these with later news and check for themselves whether the outlook came true.

For a briefing that covers the market domain, write the implications in the order of industries and companies, finance and real estate, and overall. The implications for industries and companies include the IT industry and companies as well as IPOs and M&A. The implications for finance and real estate include the stock market, the crypto asset market, the real estate market, and the bond and derivatives market. For a briefing that covers several domains, write the implications of each domain first, and write the overall implications for all domains once at the end.

## Usage notes

- (Investment information) Market news and institutions' investment opinions are provided as summaries of public material. Investment decisions belong to the user.
- (External distribution) When the user plans to post the briefing publicly or distribute it outside, check the "Terms of use" section of references/sources.md and tell the user which obligations apply.

## Pre-output check

- Does the briefing include every subject the user named directly?
- Does the publication time of the items fall within the covered period, with earlier news included only for named subjects that have no item in the period, together with its publication date?
- Does the overview note in one line each named subject covered with earlier news?
- Was each item written after reading the body text, and does the link of its representative source lead to that article or document?
- Do the names of people and organizations, dates, and figures match the source?
- Do the verbs in each summary show the actual event stage among in effect, under way, under review, and unconfirmed?
- Does each event appear as a single item under a single topic?
- Do the items contain facts, and do the implications and outlook contain interpretation?
- Does every outlook have a basis, conditions, timing, and indicators or dates to watch?
- Can readers grasp the main changes of the covered period from the highlights alone?
- Does the overview state the reference time, the covered period, the domains or subject, and the home country?
- Do the briefing and the chat reply consist of content that readers can use in their work, with information about the collection process omitted?
- Do the summaries consist of newly written sentences?
