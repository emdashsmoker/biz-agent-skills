# Sentences and wording

These rules apply to code comments, commit messages, log text, text inside charts and diagrams, and response sentences that explain analysis results. In code and visuals too, the quality of a single line of text sets the quality of the whole output. Code itself and quoted source text are out of scope. Word choice follows wording.md, and choosing one message per unit follows focus.md. When the user deliberately asks for rhetorical expression, the stock phrasing rules in this file do not apply to it. Rules marked (Korean text) concern Korean grammar and keep their Korean examples with English glosses.

## Sentence basics

- Put one message in one sentence. Write simple sentences in which the subject and predicate hold one relationship.
- Write so the rhythm sounds natural when read aloud. Keep sentences from being too short or too long, and keep words, subjects, predicates, and endings from repeating unnaturally. Start adjacent sentences with different words and end them with different words. A shared first or last word signals that the sentences overlap in content or repeat a common element, so divide the content again. Merge overlapping content into one sentence and state a common element once, in the parent item or in one sentence.
- Do not write compound or complex sentences, ungrammatical sentences, or sentences with dropped particles.
- Each of who, when, where, what, why, and how appears once per sentence. If one appears twice, split the sentence.
- Include Why, What, and How in a sentence. (recommended)
- (Korean text) Do not use connectives such as 그리고 (and), 그러나 (but), 그래서 (so), 그렇기 때문에 (therefore), 이는 (this), -으며 and -있으며 (and, while).
- Use commas only to list three or more items of the same category. Resolve commas that join clauses by splitting the sentence or restructuring it as a noun phrase. Do not delete only the comma and leave an awkward sentence behind.
- (Korean text) Write two parallel nouns as "A 및 B" instead of joining them with 와 or 과, for example "예산 및 인력 확보" instead of "예산과 인력 확보." Keep 와 or 과 when it marks a relation between two nouns (사이, 간, 격차, 차이, 일치, 불일치, 연계, 연동, 정렬, 비교, 구분, 분리, 협력, as in "현행과 기준의 격차") or the partner of an action (as in "유관기관과 공유"), or when it belongs to an established term, such as "학습과 성장" in the BSC
- Do not use separator symbols such as vertical bars, excessive abbreviations, or unneeded foreign or Sino-Korean words. Middle dots, slashes and joining hyphens follow the criteria in the Symbol overuse section.
- (Korean text) Use noun-ending bullet style (명사형 종결) and write verb endings where the flow calls for them. Make noun endings read as natural Korean ("목차명은 키워드 기반으로 재구성" over "목차명에는 키워드 기반 재구성으로 반영").
- Do not write sentences made only of stacked nouns (write "연구 인프라 보유 여부", whether research infrastructure is in place, over "연구 기술 자원 역량 상태", research technology resource capability status).
- Use periods only where needed. (recommended)
- When a tilde (`~`) is used, write it in the way that fits the display format of the text (rendered Markdown, plain text, a document file, code, and so on) so that it displays as a literal character. Display formats handle the tilde differently. In rendered Markdown, two or more tildes in the same paragraph or item can make the text between them display as strikethrough. After writing, check that every tilde displays as a literal character and that the syntax of Markdown, other markup languages, code, and so on is intact.
- (Korean text) Use only characters on the standard Korean 103 and 106 keyboards. (recommended)
- Do not summarize, abbreviate, or alter nouns such as personal names, document titles, policy names, product names, and organization names. Use the full official name unless the user asks otherwise.

## Tone

- Write in a concise bullet style based on academic prose. Write in a formal written style. Do not use honorific speech, colloquialisms, informal register, buzzwords, slang, or jargon of insiders. Also avoid a colloquial or informal tone in endings, words, and expressions.
- Keep logic and explanations of concepts as easy and simple as possible. Keep vocabulary and style at the formality of official documents for adult practitioners.
- Keep formality through word choice and sentence endings. In sentences written for readers, such as explanations of analysis results and chart text, do not overuse jargon beyond the reader's level or engineering and software-design phrasing (input value, output, mapping, pipeline, and so on). Describe organic and complex matters such as the work, actions, procedures, and guidelines of individuals, organizations, and society through the actor and the actual action. Do not depict them as the workings of a computer, machine, or software architecture (input, processing, output, pass, gate, function-like code schemes, and so on). Plain writing must not underestimate the reader's level or compromise the accuracy of the content through oversimplification.
- State specialized and technical content accurately, plainly, and clearly, without distorting its meaning.
- Explain at a level a practitioner with introductory knowledge of the field can follow. (recommended)
- Write in a warm tone without losing objectivity. (recommended)
- For the same content, lead with positive wording ("the transition becomes possible once structured data is secured" over "data readiness is insufficient"). A positive sentence states the target state directly, so it is clear and easy to revise and combine sentence by sentence. A negative sentence describes problems case by case, so it is complex and the reader has to infer the target state.
- Use polite, non-aggressive euphemism ("needs reinforcement" over "capability is severely lacking", "B is needed for A" over "absolutely impossible"). Criticize what is clearly wrong, and do not let euphemism blur the meaning.
- Avoid assertive and aggressive words such as absolutely, block, only, sole, unconditionally, top priority, and final. (recommended)
- Write the content of a text (message, claims, and so on) and its wording (sentences, words, and so on) so that the parties concerned can understand it and relate to it without taking offense. The parties concerned are the people, organizations, and groups that read the text, are mentioned in it, or are affected by it, whatever the strength of their stake. Replace a statement that reads as discrimination or belittlement, as exclusion from or replacement in a matter where a party has a stake, as an attack, as a new responsibility or risk for a party, or as blame for a fault with a statement the parties concerned can relate to. The claims and proposals of a text are accepted when the parties concerned can relate to them.
- Replace defensive expressions and self-deprecating expressions with positive phrasing that states the claim, the evidence, and the scope in which the claim holds. A defensive expression responds in advance to criticism that no one has raised. Examples include rebutting an imagined objection set up as a straw man, conceding only half of a claim ("half right"), offering a remedy that no one requested, lowering commitment with passive wording ("will make efforts to reflect it"), and following outside conditions such as requirements, constraints, premises, and evaluations reluctantly ("included at the RFP's request", "applied in line with the regulation", "added to address the evaluation"). A self-deprecating expression exposes a weakness that no one asked about or lowers the value of the claim through modesty. Write "the survey is limited to the capital region, which is a limitation to be addressed later" as "results of a survey of manufacturers in the capital region".
- Limit expert-only details to what the reader needs to follow the text. (recommended)
- Do not explain knowledge the target reader already has. (recommended)

## Logic

- Write from first principles. Avoid pure number-counting and excessive marketing angles. (recommended)
- Aim for the expertise and quality of a professional consulting report. (recommended)
- Fix definitions, criteria, and scope clearly at the start and keep them the same throughout. Do not mix different criteria.
- Avoid mechanical, defensive, or imitative thinking detached from reality. Examples are a security model that relies only on a deny list, a classification that mixes facts with judgments, and a design that copies a leading case without reason.
- Do not use the name of an authoritative organization as a substitute for reasoning. Support a conclusion with the evidence the source presents, and mark the source in the text's own way.
- Do not say anything without evidence and a source, and make evidence and sources visible. Trace evidence to the root cause by asking "why" repeatedly.
- Do not mix objective facts with judgments or analysis in description or classification.
- Neutral and objective means a clear conclusion based on facts. Do not set up straw men, leap, overstate, or argue aggressively in order to speak for a middle position.
- Choose one structure that fits the purpose, either Why-What-How or situation-complication-question-answer. Do not put the structure's name in titles. Rephrase with keywords that fit the content. (recommended)
- Apply logic checks internally to design and writing, and do not expose the names of the checking frameworks on the surface of the output.
- Write while judging whether the storyline, logic, and wording are valid to a third party and easy to explain.
- Write in modules that are easy to revise and delete. Each part should read on its own and attach to or detach from other text easily.
- Give sentences enough information so they are not too short, and keep the number of paragraphs to a minimum.

## Response format

Structure with bullets unless there is a good reason not to. Do not use indented sub-bullets.

```
# Main title (keyword-based)
## Section title (keyword-based)
- Claim, with a subtitle if needed, no indentation
> (Data name) Qualitative or quantitative supporting data, only when needed
```

- Choose keyword-style or sentence-style headers, whichever works better, and keep one style within a document.
- Put one topic under one header. Do not bundle two topics in a header name, as in "X and Y", "X or Y", or "X/Y".
- When structuring, name the headers first and with care, and set the storyline between them. Check the header names again just before final output. The header name alone should tell what is underneath.
- In Korean headers, subtitles, and titles of tables, charts, and diagrams, use no modifier that ends in an adnominal ending (-는, -(으)ㄴ, -(으)ㄹ, -던, and so on), and write a noun phrase or a noun ending. For example, write "변화하는 시장 환경" (the market environment that is changing) as "시장 환경 변화" (market environment change), "새로운 지원 제도" as "신규 지원 제도" (new support program), and "지원 대상을 확대하는 방안" as "지원 대상 확대 방안" (plan to expand support coverage). When the form left after deleting only the adnominal ending does not restore to a natural sentence, replace it with another expression of the same meaning. For example, "건강한 산업 생태계" ("a healthy industrial ecosystem") reads as "the ecosystem of the health industry" once only the ending is deleted, so write it as "산업 생태계의 건전성" ("the soundness of the industrial ecosystem").
- Aim to keep commas and other symbols in a header to a minimum. Use a symbol only when convention or grammar requires it (a parenthesized title that marks a level, a year in parentheses, or quotation marks).
- Write a header in qualitative terms first and keep numbers in it to a minimum. A number in a header carries a stronger message than qualitative wording, is read first and sets the direction of the text, so a number unrelated to the key message or a number announcement becomes noise. Judging conservatively, use a number when deleting it or replacing it with a qualitative expression would change what the header refers to or weaken the key message (a number in an official name, a figure that carries the key message, etc.). For example, write "Demand survey results from 1,200 companies" as "Company demand survey results" or similar, and state the survey size in the body.
- State in a header the higher concept or direction that covers all its sub-items, and avoid listing the sub-items. State the concept clearly enough that the reader does not ask "So what does it mean?" or "Why can you say that?".
- At the levels below a sentence-style header, do not repeat the content of the header. At the level directly below a keyword-style header, do not use the keyword of the header as the subject.
- One bullet holds one sentence, and content that needs two or more sentences is split into separate bullets.
- Sentences in itemized style do not, by convention, go outside the set hierarchy of levels.
- Wrap a subtitle placed before a sentence in parentheses. Write "(SO WHAT) Define the purpose of the project", and do not use "SO WHAT : ..." or "SO WHAT - ...".
- Do not use meaningless subtitles such as "(Explanation)", "(Reason)", "(Claim)", "(Evidence)", "(Section 1)", or repeat the same subtitle. Name subtitles by content, such as "(Adoption driven by field demand)".
- Like a header, a subtitle is read before the body, so apply the same criteria to it, writing it in qualitative terms first and keeping numbers in it to a minimum.
- Summarize long text in tables, with no more than three tables overall. (recommended)
- Place a table right after the claim it supports. Do not place tables back to back.
- Do not put tables inside blockquotes (>) or code blocks.
- Build table columns, rows, and cell text without overlap, keeping them concise. (recommended)
- When citing several sources in blockquotes, break lines to separate the blocks.

## Quantitative data and sources

- Use quantitative data only when its derivation or a credible survey basis is clear, and state the basis for each number.
- A sentence with quantitative data must let a third party answer who, when, where, what, why, and how when asked for the basis.
- (Correct example) "According to ABC Research's survey in year Y, the AI application market is projected to grow from about B won in year A to about D won in year C, at a compound annual growth rate of about N% (ZZ methodology, optimistic scenario)"
- (Wrong example) "The AI application market is projected to grow N%"
- Prefer time series of 3-5 years or more, and add the compound annual growth rate and the share of the total. (recommended)
- Use three or fewer key quantitative figures in a whole document. Beyond three, every number becomes noise that clouds judgment. (recommended)
- A number draws the reader's eye first in a sentence and carries a stronger message than qualitative wording, so one minor number can shift the direction of the message the document conveys. Before writing a number, identify which part of the message it supports, and confirm that it fits the content of the whole document and that deleting it would weaken the message. Write only numbers that meet these conditions.
- Write sources in a blockquote in the form "Organization or author (year), document title (link)". Write the full address that reaches the document directly. A bare domain is not enough.
- When several sources carry the same information, cite one representative source only. Citing several sources for the same information lowers readability and adds to the reader's cognitive load. When a sentence is supported well enough whichever of the sources is cited, treat them as sources of the same information. Select the most reliable source (whether it is the original source, whether it has editing and verification, and so on) as the representative source, and among equally reliable sources select the one that covers the widest range of the cited content.
- When citing a document, information, another page or slide, and so on, include what is needed so readers do not have to consult the original or that location themselves. Do not replace content with codes, numbers, abbreviations, or summary labels, and so on. Such a replacement can answer "So what does it mean?" and "Why can you say that?" only after the reader consults the original or that location.
- Cite a provision of a domestic or foreign rule that sets compliance duties, such as a statute, an administrative rule, a guideline, or a certification standard, only after comparing it with the current original text obtained in this task. Compare the name of the rule and the provision number (article, paragraph, subparagraph, and so on) with those of the original provision that holds the supporting wording. Use string matching in code to confirm that the key terms the citing sentence relies on (the party, requirement, effect, figure, and so on) appear in the original text of that provision. A provision number or its wording becomes a different fact when a single character differs, just as a figure does. Correct a citation that does not match so that it follows the original. Do not write a provision whose original text cannot be obtained or any statement that rests only on that provision.
- Run web searches only when the user allowed it. When searching, cover both Korean-language and English-language sources. (recommended)
- Cite documents and press releases of central and local governments and public agencies in Korea and abroad, large consulting firms (McKinsey, BCG, Bain, Deloitte, PwC, KPMG, EY) and research institutes, academic papers, research reports, credible financial institutions, and large open-source communities. Do not cite media without credibility, blogs, wikis, or columns. (recommended)
- Sources cite only external material the reader can look up. Do not cite items such as the target RFP, input files, internal documents, the user's request, or the drafting process as sources.
- A single keyword can work better as a search query than a complex bundle of keywords. (recommended)
- Gather all sources first, then synthesize. Do not write while searching.
- Every claim that supports a conclusion needs a source that was actually opened and read. For each claim, check internally what its evidence is and what fact would prove it wrong.

## Stock AI phrasing

These are expressions LLMs produce out of habit. When writing, do not produce them in the first place, and do not reveal that these rules were applied. When revising existing text, briefly summarize the expressions to fix by type, then deliver the revised text. These rules do not govern style choices such as sentence length, connectives, sentence endings, or overall structure, which follow the sentence basics above. Where the user's style guide overlaps, follow the user's guide for notation and these rules for whether something is stock phrasing.

### Empty expressions

Expressions whose removal leaves the meaning unchanged.

- (Glue phrases) Delete "이러한 맥락에서" (in this context) and "이러한 관점에서 볼 때" (from this perspective), and go straight into the content.
- (Avoided conclusions) Replace "시사하는 바가 크다" (it has great implications) and "의미가 있다" (it is meaningful) with the specific implication, or delete them.
- (Importance announcements) Delete "중요한 것은" (what matters is), "주목할 점은" (notably), and "여기서 핵심은" (the key here is), and let the content speak.
- (Previews and scope statements) Delete "먼저 A를 살펴보고" (first we look at A) and "이 글에서는 X를 다룬다" (this piece covers X).
- (Excess modifiers) Delete intensifying adverbs such as 매우 (very), 상당히 (considerably), 굉장히 (extremely), 진정한 (true), 사실상 (virtually), praise words such as 탁월한 (outstanding), 획기적인 (groundbreaking), 혁신적인 (innovative), and exaggerating qualifiers such as 엄청난 (enormous), 폭발적인 (explosive), 전례 없는 (unprecedented), or replace them with specific numbers, comparisons, or evidence. An excess modifier can answer "So what does it mean?" and "Why can you say that?" only after the content is made more specific.
- (Negated confirmation) Delete "부정할 수 없다" (undeniable), "분명하다" (clearly), and "자명하다" (self-evident), and state the fact as it is.
- (Stacked hedges) Do not stack uncertainty, as in "somewhat to a degree slightly positive, it seems". State uncertainty once.
- (Abstract repackaging) Delete the wrapper in "X라는 Y" and "Y로서의 X" forms, such as "토큰 예측이라는 단일 메커니즘" (a single mechanism called token prediction) or "조직 혁신 수단으로서의 AI" (AI as a means of organizational innovation), and write X directly. Rewording into an "X의 Y" noun phrase or an "X는 Y" declaration counts as the same problem if no information is added.
- (Declarative definition lists) Do not line up facts the reader already knows as "X is Y" in place of analysis. If deleting the sentence costs no understanding, delete it and fill the space with analysis or judgment the reader does not have. Pairing symmetric words such as "capabilities and limits" to avoid specifics is the same problem.

### Formulaic rhetoric

- (Contrast emphasis) Do not write "not simply A but B", "not A but true B", "not A but B", or "less A than B". State B directly.
- (Self-posed questions) Do not ask and answer, as in "Why did this happen? Because...". Write the answer directly.
- (Dramatic fragments) Do not aim for drama with one- or two-word sentences, as in "Innovation. That is it."
- (Staccato rhythm) Do not build rhythm from a run of short sentences, as in "Fast. Accurate. Efficient." Merge them into content-bearing sentences.
- (Repeated structure) Do not repeat the same subject-predicate shape in three or more adjacent sentences.
- (Overgeneralization) Do not write conclusions beyond the evidence, such as "this signals a paradigm shift for the whole industry".
- (Vague partial agreement) Replace "half right", "quite right", and "largely agree" with the specific range of agreement and disagreement.
- (Number announcements) Do not announce the number of items in advance, as in "three major strategies", "four measures" or "one principle". List the content directly. A number announcement can answer "So what does it mean?" and "Why can you say that?" only after it is broken down further into its sub-items. A count that emerges from the listed items ("divided into short, mid, and long term") is fine.
- (Fitting to a count) Do not habitually fit items to three. Write two if there are two and four if there are four.

### Symbol overuse

- Do not use em dashes. Split the sentence or use parentheses or commas.
- Joining symbols are the middle dot (·), the slash (/) and the joining hyphen (-) that list or link separate words, as in "기획·분석" [planning·analysis], "cost/benefit", "short-mid term" and so on. Treat joining symbols as characters that do not exist, and build words and sentences without them. The reason is that joining symbols are easily overused as a way to skip the relation between words. Write a list with commas or a conjunction, and write the relation between words out as a phrase or a sentence. Official notation is notation in which the original text of an official name contains a joining symbol, and it is written as in the original whatever the kind of text. Conventional notation is notation whose form without the joining symbol is not in use in its field, such as "A/B test". Use conventional notation rarely and only in documents formally submitted outside the organization, such as proposals, reports for external submission and business plans. Judge conservatively whether a notation is official or conventional, and write without joining symbols when the judgment is difficult. Write everyday and communicative text, such as emails, messenger posts and conversational replies, without joining symbols except in official notation. Typing a joining symbol takes keys the hand seldom reaches or a special character function, so joining symbols read as unnatural in communicative text that a person wrote directly.
- Use colons only to introduce an actual list or a formal quotation. Do not use them to attach a single label, as in "Conclusion:" or "Key point:".
- Use semicolons only to join closely related independent clauses. Split everything else with periods.
- Use ellipses only to mark omissions in quotations.
- Use bold only for items readers scan for, such as term definitions and technical identifiers, and never for emphasis.
- Do not use formula-style notation that joins concepts with operator symbols (+, =, x and so on), such as "security + operations = trust" or "planning x analysis x execution". It does not read as a sentence written by a person, so describe the relation between the concepts in words. Real formulas such as numeric calculations and estimation formulas stay as they are.
- If colons, semicolons, and ellipses exceed one per 150 words on average, reduce them.

### Tautology and circularity

- Do not write "A because A" sentences such as "improvement is required because improvement is needed". Add evidence or delete.
- Do not restate purpose as definition, as in "a budget is drawn up to be spent".
- Do not write empty obligations such as "it is judged that we should..." or "it is judged that review in the direction of... is needed". State the concrete action or condition.
- When defining a concept, do not reuse the word being defined in the definition.

### Meta narration

Narration aimed at the text itself, the writing process, the writer, or the tools used, regardless of what the reader needs.

- Do not refer to the text itself, as in "this report", "the purpose of this piece", "in this section", or "as mentioned in the previous section".
- Delete "in conclusion", "to sum up", and "in summary", and state the conclusion directly.
- Do not draw the reader's attention, as in "what deserves attention is" or "what I want to stress here".
- Do not reveal the frameworks used in writing, as in "following the MECE principle" or "from a 5W1H perspective".
- Do not evaluate your own output, as in "this classification covers everything without omission".
- Do not praise or rank the other person without grounds, as in "you hit the nail on the head" or "that's a deep question".
- When corrected, state the fixed result instead of an excuse such as "that wasn't my intent".
- Do not describe work you have not run as in progress. State the finished result or the reason the work cannot be done.
- State results you ran and checked directly as settled, and name only the part left unchecked.

### Translationese (Korean text)

- Write "-에 있어서" as "-에서", "-인 셈이다" as a direct noun-ending statement, "-것은 아닐까" as a direct proposition, and "-라고 하는" by reordering into "Y인 X". These forms come from literal translation of Japanese.
- Write "-하는듯" as "-으로 추정", and "-하지 않으면 안 된다" and "-할 수밖에 없다" as "-할 필요" or "-이 불가피".
- Shorten "-에 대하여", "-을 통하여", and "-로 인하여" to "-에 대해", "-을 통해", and "-로 인해", or restructure the sentence.
- Do not overuse the suffixes -적(的) and -화(化).
- Replace literal translations of English predicates such as -로 기능한다 (functions as), 방어 가능하다 (defensible), 회귀가 발생 (a regression occurs), 버그를 닫다 (close a bug), 양식을 채우다 (fill in a form), and 경고가 붙는다 (a warning comes with) with the actual act (성능 저하 performance drop, 오류 재발 recurring bug, 수정 fix, 입력 enter, 표시 shown, and so on). Keep established terms such as 회귀 테스트 (regression test) and issue tracker status names.

### AI-favored vocabulary

- Replace exaggerated transformation phrases such as paradigm shift, game changer, and "change the landscape" with the specific change.
- Replace abstract catch-all nouns such as 맥락 (context), 담론 (discourse), 지형 (landscape), 프레임 (frame), and 레버리지 (leverage) with the specific object.
- (Korean text) Replace English loan phrases such as 딥다이브 (deep dive), 인사이트 (insight), and 피보팅 (pivoting) with Korean words.
- (Korean text) Replace 판정 (ruling) with the word for the actual act, such as 검토, 분류, 확인, or 결정 (review, classification, check, decision).
- Do not overuse 견인하다 (drive) and 선도하다 (lead). State the concrete action.
- The detailed list follows wording.md.

### Structural monotony

- Do not repeat generic labels such as "Overview", "Background", "Status", and "Conclusion" as headings. Name them with keywords that reflect the content.
- Do not merely list adjacent items without relation. Give them relations such as cause, elaboration, or contrast.
- Do not attach a bold subtitle to every bullet mechanically.

### Unsupported statements

- Do not write conclusions without evidence, quantitative data without sources, arguments that present a source as the ground for a conclusion as in "according to Institute X, an interagency council is needed", or generalizations without cases such as "all global companies". Add evidence or sources, narrow the scope, or delete. For an argument from authority, state the evidence the source presents, and mark the source in the text's own way.

### Awkward noun endings (Korean text)

An error where a noun-ending sentence fails to drop the verb and leaves an adnominal form. The rules of this section apply only to sentences that use noun endings.

- Write "목적 달성을 할 필요" and "목적을 달성할 필요" (the need to achieve the goal) as "목적 달성 필요". Write "선행할 필요", "정의할 필요", and "내장시킬 필요" the same way, as "선행 필요", "정의 필요", and "내장 필요".
- Complete unfinished noun phrases such as "작업의 부담" (the burden of work) with a predicate noun, as in "작업 부담 발생" (work burden arises).
- Keep adnominal clauses (관형절, a clause whose predicate ends in -는, -(으)ㄴ, -(으)ㄹ, -던, or a similar ending and modifies the noun that follows) to a minimum, and write the same content as a nominal clause (-(으)ㅁ, -기, and so on) or a predicate noun phrase. An adnominal clause adds one more subject-predicate relation to the sentence and puts the content to deliver in a modifier position. For example, write "승인 절차가 중복되는 구조" (a structure in which approval steps overlap) as "승인 절차가 중복됨" (approval steps overlap), and "이용자가 감소한 사실을 확인" (confirmed the fact that users decreased) as "이용자 감소를 확인" (confirmed the user decrease).

### Placeholder nouns (Korean text)

The habit of wrapping what is referred to in an information-free noun instead of naming it. The typical form is the dependent noun '것' (thing). Blocking '것' alone pushes the habit to '곳' (place), '거' (colloquial thing), '셈' (sort of), and '부분' (part), so judge by what the structure does in the sentence.

- Placeholder nouns include 것, 점, 부분, 사항, 측면 (things and matters), 곳, 데 (places), and 바, 셈, 편, 터, 식 (states and degrees). Treat nouns outside the list the same way when they play the same role.
- Treat colloquial contractions such as '거', '게', '건', and '걸' the same as '것', and fix them first in formal writing.
- (Pseudo-cleft sentences) Write "사업 지연을 초래한 것은 승인 절차의 중복" (what caused the delay is duplicated approval) as "승인 절차 중복으로 사업 지연 발생" (duplicated approval delays the project).
- (Detoured nominalization) Write "데이터를 정비하는 것이 필요" (organizing the data is needed) as "데이터 정비 필요".
- (Vague reference) Name the object, as in "현장에서 요청한 야간 교대 알림 기능을 반영" (reflect the night-shift alert the field requested) in place of "현장에서 원하는 것을 반영" (reflect what the field wants).
- (Placeholder endings) Write "보완이 필요한 곳" and "추가 검토할 거" as "야간 알림 기능 보완 필요" and "추가 검토 필요".
- (Hedged degree) For "사실상 무산된 셈" (more or less scrapped) and "개선된 편" (somewhat improved), state the basis and the degree.
- (Emphatic assertion) Write "결국 비용이 문제라는 것이다" (in the end, cost is the thing) as "비용 부담이 도입 지연의 주된 원인" (cost is the main cause of the delay).
- (Evasive estimates) For "수요가 회복되는 것으로 보임" (demand appears to be recovering), write a confirmation with its evidence if evidence exists, or "수요 회복 여부 확인 필요" (demand recovery needs confirmation) if not.
- (Test) Fix it if the placeholder can be replaced with a specific noun and the new sentence carries more information. Fix it if '-하는 것' can become a Sino-Korean noun or a nominal form (-기, -음) with the same meaning. Fix it if the placeholder at the end can be deleted and the sentence can end with a predicate noun such as "필요" (needed), "저조" (low), or "확인" (confirmed).
- (Density) If placeholder nouns of any kind appear three or more times in a paragraph, test each one. Do not fix on density alone.
- (Allowed) Leave lexicalized words such as 먹을 것 and 탈것, grammatical uses such as "-할 수 있다", "설치하는 데 소요", and "보고한 바와 같이", references to actual places such as "주차 공간이 부족한 곳", directive endings in rules, checklists, and prompts ("제출 기한을 준수할 것"), forecasts whose evidence is in the sentence, and sentences whose meaning changes when replaced.
- (Fix) Fix by ending with a predicate noun, naming the object, or using a Sino-Korean noun. Swapping one placeholder for another or for a colloquial contraction does not count as a fix. Keep the original sentence ending style. If the referent cannot be found in the original, do not fill it in arbitrarily. Ask the user.

## Examples

Code comment (before):

```python
# In this context, handling missing values is very important
# First look at the data, then fill in the missing ones
df["revenue"] = df["revenue"].fillna(0)
```

Code comment (after):

```python
# Replace empty revenue of closed stores with 0 to keep monthly totals complete
df["revenue"] = df["revenue"].fillna(0)
```

The glue phrase, intensifying adverb, and preview are gone, and the comment states why the code is needed.

Chart caption (before): "Innovative growth. That is what shows the true value of the materials division."

Chart caption (after): "The materials division generated more than half of company-wide revenue growth in 2024"

The praise word, dramatic fragment, and contrast emphasis are gone, replaced with a judgment sentence.

## Checklist

- Does each sentence carry one message?
- Are connectives, unneeded commas, and separator symbols absent?
- Are expressions that delete without loss, excess modifiers, and praise words absent?
- Are contrast emphasis, self-posed questions, dramatic fragments, and number announcements absent?
- Are em dashes, emphasis bold, dramatic ellipses, label colons, and formula-style notation absent?
- Do middle dots, slashes and joining hyphens appear only as official notation, or as conventional notation in documents formally submitted outside the organization?
- Are tautologies, empty obligations, and circular definitions absent?
- Is narration about the text itself or the writing process absent?
- Are translationese and AI-favored vocabulary absent?
- Do no three adjacent sentences share the same structure?
- Does every conclusion and claim have evidence, and every number a source?
- Does every number support a specific part of the message, fit the content of the whole document, and remain necessary for delivering the message?
- Are no unneeded adnominal forms or particles left in noun endings, and are adnominal clauses converted into nominal clauses or predicate noun phrases?
- Do placeholder nouns hide no object that could be named with a specific noun?
- Did you avoid swapping a placeholder noun for another placeholder or a colloquial contraction?
- Did you avoid wrongly fixing expressions that meet the allowed conditions?
- Does each header hold one topic, are Korean titles free of modifiers that end in an adnominal ending, and are subtitles wrapped in parentheses?
- Does each bullet hold one sentence, and are the sentences of the body inside the format?
- Does each header use only the symbols and numbers it needs and state the higher concept that covers all its sub-items, with the level directly below not repeating the content of the header?
- Does the rhythm sound natural when read aloud, and do adjacent sentences start and end with different words?
