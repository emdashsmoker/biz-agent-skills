---
name: biz-news-brief
description: "Turns the latest news and business trends into a briefing. Covers domestic and international news for a day, week, month, or custom period, across the macro environment (politics and policy, macroeconomy, society, technology), the market (industries and companies, finance, real estate, IPOs and M&A), and cultural industries. Links each item to its original and adds implications and an outlook. Uses web search by default, plus MCP tools, RSS feeds, and submitted material. Outputs a chat reply, Markdown file, HTML dashboard, and so on. Use this skill when the user asks for '/biz-news-brief', 'news briefing', 'summarize the news today', 'trends this week', 'monthly trends', 'market briefing', 'industry news', 'organize RSS feeds', or 'news dashboard', or wants to follow recent news or business trends. Read references/coverage.md (topics), references/sources.md (sources), and references/formats.md (formats)."
license: GPL-3.0-or-later with an output exception. Terms in LICENSE and NOTICE.md
compatibility: "Needs at least one of web search, news feeds, or a tool connected to news material. Uses code execution for calculations and file output."
---

# biz-news-brief

> This English version was translated from the Korean original. It may behave differently from what the original intends. The same applies to the files in references/.

Organize the latest news and business trends into a briefing. A briefing consists of an overview, news by topic, and implications and outlook.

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
| Korean itemized style | The default style of bullets in Korean output (개조식 명사형). A sentence ends in a predicative noun (발표, 결정, 증가, and so on) or a nominal ending ('-ㅁ', '-음') |
| Press report | An article published by a news outlet |
| Official release | Material published directly by a party to the event or by the authority in charge, such as press releases, corporate disclosures, statistics, laws, and court decisions |
| Representative source | The source linked in an item |
| Fact | Content confirmed in the body text of the collected material |
| Implication | An interpretation of whom the change confirmed in the items affects and how |
| Outlook | A future change described on the basis of confirmed facts |

## Procedure

### Step 1. Set the scope

Check the request and the conversation for the conditions below. Apply the default to any condition that is not stated. State the resulting covered period and home country in the overview together with the reference time and the domains or subject that the briefing contains.

| Condition | How to choose | Default |
|---|---|---|
| Frequency and covered period | Daily covers the 24 hours before the reference time, weekly the previous 7 days, and monthly the previous month. When the request names a calendar period, such as "last month" or "November", use that period | Daily |
| Domain and subject | When the request names an industry, company, technology, region, or similar subject, cover only the topics related to it | Macro environment and market for daily and monthly, all domains for weekly |
| Home country | The country the user names | Infer it by checking the user's location information, the regions or organizations mentioned in the conversation, and the conversation language, in that order |
| Length | Brief allows up to 1 item per block and 1 main bullet per item. Standard allows up to 3 items per block, with 1 main bullet and 2-4 sub-bullets per item | Standard |
| Output format | The format the user names, such as chat reply, Markdown file, or HTML dashboard | Chat reply |
| Output language | The language the user names | Conversation language |
| Writing style | The style the user names | Full declarative sentences. For output in Korean, Korean itemized style |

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
- (Effect) You can describe in one sentence its effect on at least one of policy, regulation, cost, demand, competition, technology, and funding.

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

Use the titles and snippets in search results to find candidates. Write a summary after reading the body text. The body text is the text of an article or document read by opening its page. When the search tool provides the body text of an article with its results, use the part it provides as body text too. Adopt a candidate when the body text you read confirms the date, the party, and the action of the event. If it does not, look for the body text of another press report or an official release on the same event. If no other body text is available either, drop the candidate. Write every sentence of an item from facts in the body text you read.

- (Parties and dates) Confirm the names of people and organizations, the date of the event, and the publication date in the body text.
- (Event stage) Identify which of the stages below applies and reflect it in the verbs of the summary. In effect means the decision has taken legal effect or the action is complete. Under way means the decision is being carried out. Under review means a party to the event has said that it has not decided yet. Unconfirmed means the event was reported without confirmation from a party to it.
- (Figures) Confirm the unit, the reference date, the comparison target, and whether the figure is planned or actual. Use code for any new calculation of growth rates or converted amounts. Without code execution, present the original figures needed for the calculation as they are.
- (Conflicts) When press reports disagree, follow the official release. If there is no official release, describe each version together with its source.

### Step 6. Write

Choose the format for the frequency in references/formats.md and apply the "Writing criteria" and "Implications and outlook" sections below. After writing each item, apply the "Summary check" section right away, and then write the next item. If the execution environment can rename the conversation, title it with the date of the reference time and the type of briefing (for example, "2026/01/05 (Mon) Daily News Briefing").

### Step 7. Check

Go through every question in the "Pre-output check" section and fix whatever falls short. Leave out of the briefing any item that cannot be fixed, and then output the briefing.

## Writing criteria

### Items

- An item consists of a main bullet, sub-bullets, and a representative source. Write the main bullet as one sentence that follows the 5W1H (date, party, action, and so on). Describe the action together with its object and result (what was changed, the size, the finding, and so on). For example, write "On January 5, Company A lowered its free delivery minimum from $50 to $30."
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

- Keep every bullet in the writing style set in Step 1 and use formal written vocabulary.
- Show the event stage in the verb. Predicative nouns in Korean carry no tense, so for output in Korean mark the under way, under review, and planned stages at the end of the sentence with '진행 중', '검토 중', '예정', and so on.
- Explain technical terms and abbreviations once, at first use, so that first-time readers can follow.
- Write actual dates in place of "yesterday", "recently", and similar expressions.
- Use figures where they are needed to show the size of an event or a change, and state the unit and the point of comparison with them.
- Describe confirmed actions and results in place of evaluative or emotional wording. In political matters, describe the positions of all parties by the same standard.

### Scope of the reply

- The briefing and the chat reply consist of the overview, confirmed facts, implications, and outlook. The overview states the scope of the briefing and the notes set out below.
- The overview carries notes on invalid RSS feeds the user named, named subjects covered with news from before the covered period, and requested files that cannot be created. Write one line for each.
- Give information about the collection process, such as the tools used, how much of the body text was read, which topics news was collected for, content whose source was not found, and candidates that were not adopted, only in the chat and only when the user asks.
- When you output the briefing in the chat, end the reply with the last bullet of the implications and outlook.

## Summary check

Apply the item check and then the sentence check to each item. Apply the sentence check to the bullets of the implications and outlook and to the titles of the visuals in a dashboard as well.

- When a sentence differs from the writing standard, revise it with facts in the body text and check it again.
- When the body text has no basis for a revision, delete the sentence. When the sentence to delete is the main bullet, drop the item.
- Leave the names of the checks and the record of revisions out of the briefing.

### Item check

For an item without sub-bullets, check the fact and the delivery.

| Check | How to check | Writing standard |
|---|---|---|
| Fact | Read the whole item and ask, "So what does this mean?" | The main bullet gives the result of the event (what was changed, the size, the finding, and so on) as a fact |
| Basis | Ask the main bullet, "Why can you say so?" | The sub-bullets give the background, the cause, the details, and so on as facts in the body text |
| Delivery | Assume you explain the whole content of the item aloud within 30 seconds | The listener understands who acted, what they did, the result, and the reason without the original or further questions |

### Sentence check

In the grammar check, apply the grammar of the output language. The parties and figures in the sample revisions are fictional. In actual sentences, use facts in the body text.

| Check | How to check | Writing standard | Sample revision |
|---|---|---|---|
| Fact and basis | Ask of each sentence, "So what does this mean?" and "Why can you say so?" | The sentence answers the first question, and the same sentence or another sentence in the item answers the second | "Customer service was strengthened" becomes "Company B extended its customer support from 8 to 24 hours a day" |
| References in place of content | Look for count announcements ("three key strategies"), numbers and codes ("task 2-1"), short names, document titles, and function-style notation ("growth = investment x talent") | The content stands in the sentence itself, and readers understand it without looking up the original. When there is too much content, select by reach | "Company C announced three key strategies" becomes "Company C announced plans to launch new products, open stores abroad, and expand online sales" |
| Meta statements | Read the sentence with "the article", "the writer", or "the model that wrote this" as its subject | The subject of the sentence is a party to the event, a system or rule, an indicator, and so on. When the sentence still reads naturally with its original meaning, rewrite it with a party to the event as the subject | "The news of a small appliance launch is introduced" becomes "Company C launched small appliances for single-person households" |
| Contrast wording | Look for forms such as "not X but Y", "beyond X to Y", and "more than just X" | The sentence states Y directly | "The company is moving to subscriptions, not just sales" becomes "Company B switched its product sales to subscriptions" |
| Engineering phrasing | Read the sentence with "the AI model writing the text" or "the AI system writing the text" as its subject | The sentence describes the actual actions of people and organizations. When it still reads naturally, rewrite it as the actual action | "Customer feedback was taken as input and an improvement plan was output" becomes "Company A prepared an improvement plan based on customer feedback" |
| Register | Look for colloquial wording ("fixed up", "a bunch of"), informal wording ("gonna"), and empty nouns ("thing", "aspect", "part"; in Korean '것', '점', '부분', '곳') | The sentence uses formal written vocabulary and the name of what it refers to | "The part that customers struggle with was fixed up" becomes "Company A simplified its sign-up procedure" |
| Modifying clauses | Look for nouns modified by a relative clause ("who", "which", "that") or, in Korean, by an adnominal ending ('-는', '-(으)ㄴ', '-(으)ㄹ', '-던', and so on) | The content stands in a noun phrase or in the main clause, with prepositions or particles that show how the parts relate. Keep the clause when the conversion changes the meaning | "A plan that adds staff to stores whose visitors increased was announced" becomes "Company B announced a plan to add staff at stores with more visitors" |
| Grammar | Read the predicate with the subject, the object, and the adverbials in turn. For Korean itemized style, restore the ending to '-다' first | The parts of the sentence agree with one another, the tense matches the time of the event, and parallel parts share one grammatical form. A restored Korean sentence keeps the original meaning | "The agency will complete the survey last month" becomes "The agency completed the survey last month". In Korean, "주문 증가로 배송이 지연될 가능성" becomes "주문 증가로 배송 지연 가능성 있음" |

### What to keep

- (Official names) Write the numbers and symbols in official names as they are, and describe the content with them.
- (Speakers and outlets) Keep in the sentence whoever made an assessment or forecast, and the outlet that reported news not yet confirmed by a party to the event.
- (Technical terms) In technology news, keep the actual behavior of products and technical terms such as input, output, and parameter.
- (Quotations) Keep the original wording of direct quotations.

## Implications and outlook

Connect the news by topic and write in the SCR (situation, complication, resolution) or SCQA (situation, complication, question, answer) structure. The resolution or answer carries the implications and outlook.

- Write one line in a main bullet for each stage, and give the supporting news in sub-bullets.
- Write the main bullets so that they read as one story on their own.
- Use figures only where the story needs them.
- Describe cause and effect only where press reports confirm the causal relation.
- Write content only, with no names of structures or stages in the briefing.

For a briefing that covers several domains, write this section domain by domain. Divide the market domain into industries and companies (including the IT industry and companies, IPOs and M&A) and finance and real estate (including the stock market, the crypto asset market, the real estate market, and the bond and derivatives market). When the section is divided, write an overall part once at the end on how a change in one domain affects the others.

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
- Is every bullet in the writing style set in Step 1?
- Does the main bullet of each item give the result of the event, and do the sub-bullets give its background and details?
- Does every sentence of the items and of the implications and outlook follow the writing standards of the sentence check?
- Does each event appear as a single item under a single topic?
- Do the items contain facts, and do the implications and outlook contain interpretation?
- Do the sub-bullets of each item follow the sequence that fits the article, with content only and no names of structures or stages?
- Do the main bullets of the implications and outlook read as one story, with the basis in sub-bullets?
- Are the implications and outlook free of the names of structures and stages, with figures only where the story needs them?
- Does the overview consist of a first bullet that states the reference time, the covered period, the domains or subject the briefing contains, and the home country, plus the bullets for the notes set out for it?
- Is the content under every heading written in bullets, with the details indented as sub-bullets?
- Is every heading in a dashboard either a heading in the format for the frequency or the message of a visual?
- Do the briefing, including the overview, and the chat reply omit information about the collection process?
- Does a briefing in the chat, whether daily, weekly, or monthly, place the implications and outlook as its last section and end with the last bullet of that section?
- Do the summaries consist of newly written sentences?
