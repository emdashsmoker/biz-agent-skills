---
name: pre-delivery-check
description: "Checks and fixes a draft (report, proposal, technical document) at the heading, paragraph, and sentence level. Covers structure (SCQA, SCR, or WWH storyline, classification, hierarchy), logic (clear conclusions, staying on topic, references in place of content, consistent terms, external term conventions, contradictions), evidence (fact checks, numbers including pointless figures, claim strength, placeholders and drafting notes), expression (grammar, Korean itemized endings, meta statements including framework and tool names and engineering phrasing, empty nouns, positive phrasing, formality, reader acceptance), and disclosure suitability (security, personal data, external sensitivity, unagreed duties, legal risk). Finalize mode (default) returns only the revised draft with certain content. Review mode reports a defect list on request. Use when the user says '/pre-delivery-check', 'pre-delivery check', 'final check', 'check it before I submit', 'review results only', or hands over a draft for a final check."
license: GPL-3.0-or-later with an output exception. Terms in LICENSE and NOTICE.md
---

# pre-delivery-check

> Translation notice: this file is an English translation of the Korean original. The translated instructions may work in ways the original did not intend.

Find and fix the small defects that lower the quality of a piece of writing or a draft. Check the draft at four levels: heading, paragraph, sentence, and word or number. Run the checks as a cynical reader who sees the draft for the first time. The skill covers business documents such as reports, plans, proposals, research reports, technical documents, and official letters. It applies to any language and style, Korean or English, prose or itemized, and keeps the style the draft chose.

## Terms

The terms below keep one meaning throughout this file.

| Term | Meaning |
|---|---|
| Draft | The text under review. It covers text the user provides and text the model is writing |
| Prose | Text written in full sentences that end with a sentence-final ending or a period |
| Itemized text | Text that puts each point after a list marker and ends it with a noun phrase, or in Korean with a noun or nominal form ('-ㅁ', '-음') |
| Politeness level | The level of deference a Korean sentence ending shows the reader, such as '-습니다' (formal polite), '-어요' (polite), or '-다' (plain) |
| Section | One heading and everything under it |
| Paragraph | In prose, all sentences between two blank lines. In itemized text, one top-level item with all its sub-items |
| Sentence | In prose, a unit that ends with a sentence-final ending or a period. In itemized text, one item |
| Level | All items at the same heading step or the same indentation step |
| Storyline | The order in which the draft's sections and paragraphs move through stages, such as SCQA, SCR, or WWH |
| Keyword style | A heading or item written as a noun phrase that names only the topic, with no judgment, such as "Background" or "Market trends" |
| Sentence style | A heading or item that carries a judgment or fact as one sentence, such as "Rising demand calls for more supply" |
| Point | The one conclusion a unit delivers to the reader |
| Factual statement | A statement that material or a calculation can prove true or false (statistics, events, quotations, numbers, etc.) |
| Judgment statement | A statement that carries the writer's interpretation, evaluation, forecast, proposal, and so on |
| Certain content | A factual statement whose truth the draft, material the user provided, or material the model opened and read confirms, and a judgment statement that reads one way within the evidence in the draft |
| Disclosure scope | The range of people who will read the draft: internal sharing, external submission (a defined outside reader such as a client, a commissioning body, or reviewers), or public release |
| Key terms | Terms that name the draft's conclusions, decision criteria, or objects of analysis |
| Cynical reader | The reader persona the checks use. This reader has the target reader's level of knowledge, sees the draft for the first time, accepts only what the draft states, and doubts every claim |

## Modes

| Mode | When it runs | Output |
|---|---|---|
| Finalize mode | Default. Every case where the user has not asked for review results | The revised draft with certain content only |
| Review mode | The user asks for review results, a check report, or a list of problems | A defect list with a target state in the positive form and a suggested fix for each defect |

### Finalize mode

Finalize mode works like a system instruction. When the model writes new text, it applies the checks from the first sentence. When it revises a draft from the user, it runs the full check procedure and presents the result.

- Make the response the revised draft alone. The fact that a check took place, area names, edit history, the skill name, and framework names (SCQA, So What, etc.) are information outside the draft, so leave them out of the response.
- Keep only certain content in the draft. Change uncertain or ambiguous content into certain content, and delete it after the check before deletion when nothing supports a change. A draft that keeps blanks, requests for confirmation, or placeholders carries those defects into delivery.
- Keep judgment statements, because they are the writer's decisions, and state them so they read one way within the range the draft's evidence supports. Keep a request, proposal, or commitment when the responsibility and prior agreement check in disclosure suitability confirms its basis.
- Revise with information inside the draft and material you checked. For each defect, first set a target state in the positive form and revise the draft to match it. Setting the target state first gives the same defect the same direction of fix throughout the draft. When several fixes work, choose the one that changes the original least. Keep the writer's vocabulary, style, and claims, because finalizing refines the writer's text.
- When a deletion or edit breaks the link between sentences, rewrite the link with content from the draft. When deletions empty a section, delete its heading as well.
- Keep the original format (paragraphs, tables, list markers). When the draft arrives as a file and the environment can produce files, return a file in the same format.

### Check before deletion

Before deleting unconfirmed content in finalize mode, check for grounds in the order below. This procedure applies to content whose deletion removes information from the draft (fact statements, numbers, statements that contain unfinished markers, and statements whose basis in a request or prior agreement is unconfirmed, and so on). Ask the user only about content the search for grounds leaves unconfirmed, because many questions add to the user's workload.

- (Search for grounds) Look for grounds to keep the content elsewhere in the draft, in material the user provided, and in material you can open directly. When a search tool is available, search the web as well. When you find grounds, keep or revise the content as confirmed.
- (Question) After checking the whole draft, collect the content without grounds and ask the user for grounds in a single question. For each item, give its location, the statement, and the grounds needed. Ask in a separate message before presenting the revised draft, and leave the question out of the revised draft.
- (Default) Keep or revise the items for which the user gives grounds, and delete the items without grounds. When the user cannot answer, as in an automated workflow, or has asked you to proceed without questions, delete without asking.

### Review mode

- Leave the draft as it is and report a defect list. The defect list shows in advance what finalize mode will revise or delete. When the user then asks for a revised version, write it in finalize mode.
- Put only defects you confirmed in the draft on the defect list. List items that the draft and checkable material cannot settle in a separate needs-confirmation list.
- Describe each defect as the current state of the draft and state a target state in the positive form with it. Write the target state as a sentence that directly states the state the revised draft is to reach. For example, the target state for "the section's conclusion reads two ways" is "the first sentence of the section presents the expansion of eligibility as the conclusion." The writer learns the direction of the fix from the target state. A target state in the negative form ("no ambiguous conclusion" and so on) shows only the state to resolve, so it is equivalent to providing no target state.

## Working conditions

Review the conversation so far and the whole draft, and understand the context around the place you work on, before any writing, checking, or revising. Before checking, identify the conditions below. Infer any condition the user did not state from the draft's format, headings, and labels (a confidentiality label, for example).

| Condition | Applies to | Default when it cannot be inferred |
|---|---|---|
| Document type and purpose | Scope of the storyline check, standard for the formality check | General business document |
| Target reader | The cynical reader's level of knowledge, reader acceptance, and jargon handling | Adult professional without a degree in the field |
| Disclosure scope | Disclosure suitability checks | Public release |
| Style | Whether the Korean itemized ending check applies | The style used most in the draft |
| Writing date | Tense and time expression checks | Today's date |

- The default disclosure scope is public release. When a draft with a scope set too narrow goes public, the harm cannot be undone, while a scope set too wide costs only the generalization or deletion of some details.
- When the user names check areas, check only those areas. Otherwise check every area.
- Terms, formats, order, and style the user specifies take priority over the standards in this skill.
- Follow the draft's choice of style (prose or itemized, politeness level) and its hierarchy notation (the kinds and order of heading and list markers). Check and revise within the style and hierarchy system the draft uses. When styles or notations are mixed within one draft, unify them to the one the draft uses most.

## Checking stance

Run the checks in every area as the cynical reader. The cynical reader sees the draft for the first time. This reader holds no goodwill toward the writer and looks for weak points before anything else. Readers who judge a draft, such as reviewers, clients, and senior managers, read it the same way, without its background. A writer or a model that knows how the draft was written fills its gaps from memory and tends to pass over defects.

- (Only what is written) Accept only the sentences in the draft as grounds. Treat background, intent, and premises the draft leaves out as absent.
- (Distrust of ambiguity) Judge a sentence that allows two or more meanings as one where the writer avoided stating the conclusion clearly.
- (Doubt of claims) Treat a claim that comes without evidence as an overstatement. Suspect that modifiers, jargon, numbers, and so on cover thin content.
- (Withdrawn trust) After finding one error or contradiction, doubt the rest of the draft as well.

Use the cynical reader's doubts and challenges as leads for finding defects. Confirm each doubted spot against the check standards of its area, and fix or report each confirmed defect by the standards of that area. The cynical reader raises the challenges below in each area.

| Area | The cynical reader's challenge |
|---|---|
| Structure | Where is the conclusion? Why must I read the same content again? |
| Logic | So what is the claim? Why does this differ from the earlier statement? |
| Evidence | Who confirmed this? Were only the numbers that fit the conclusion chosen? |
| Expression | Why can this not be said in plain words? What remains once the modifiers are deleted? |
| Disclosure suitability | Does any information here harm me or other stakeholders? Does any wording invite misunderstanding? Does the draft add work or responsibility without prior agreement? |

## Check procedure

Run the checks in the order below. Edits at a larger level change the content at smaller levels, so start with the larger level. Check disclosure suitability last so it covers wording changed during editing. When an edit at a later step changes the result of an earlier step, check that earlier step again. For example, after deleting a paragraph, check the storyline and the logical links again.

| Order | Area | Unit | Question |
|---|---|---|---|
| 1 | Structure | Whole draft, section | Do the storyline stages run in order without earlier and later stages mixed, with items split by one criterion and placed in a consistent hierarchy? |
| 2 | Logic | Section, paragraph, sentence | Is each unit's conclusion clear where it stands, does every sentence support it, and do terms and statements agree with each other? |
| 3 | Evidence | Sentence, number, table | Is all content certain, every number correct, and every claim as strong as its evidence? |
| 4 | Expression | Sentence, word | Are the sentences grammatical and in the required register, free of meta statements and empty nouns, and positive by default, so the target reader can understand and accept them? |
| 5 | Disclosure suitability | Whole draft | Can readers within the disclosure scope receive the text without problems for people, organizations, or legal standing? |

## 1. Structure

### Storyline

A draft follows the storyline that fits its purpose: situation, complication, question, answer (SCQA), or need, content, method (WWH: Why, What, How). Drafts that present an answer for analysis, diagnosis, or a decision (analysis reports, diagnostic reports, decision briefs, etc.) follow the SCQA storyline, and drafts that propose work or action (proposals, plans, recommendations, etc.) follow the WWH storyline. The whole draft follows one storyline, and the need section of a WWH draft may itself follow the SCQA storyline. A draft may include only some stages. Place the stages it includes in the order of the tables below, because readers understand each stage on the basis of the stage before it.

In the SCQA storyline, the variant that skips the question and moves through situation, complication, resolution (SCR) follows the same order, and the SCR resolution takes the place of the SCQA answer. Some drafts, such as status reports, end at the situation and complication.

| SCQA stage | Content |
|---|---|
| Situation | The current state and background the reader agrees with |
| Complication | The change, gap, or challenge that disturbs the situation |
| Question | The reader's question that the complication raises. The draft may leave it implicit |
| Answer (resolution) | The conclusion, solution, and action plan that answer the question. Environmental analysis and diagnostic documents carry implications or an outlook |

| WWH stage | Content |
|---|---|
| Need (Why) | The reason the proposed work or action is needed now. It may move internally in SCQA or SCR order, and its conclusion leads into the content and method |
| Content (What) | The actions, scope, and deliverables to carry out |
| Method (How) | The way of working, procedure, schedule, and resources |

- (How to check) Mark which stage each section and paragraph belongs to, and find the points where earlier and later stages are mixed. For example, a draft that presents the answer after the situation and the complication after the answer, or that splits the need before and after the method, has its stages mixed.
- (Fix) Gather the content of each stage in one place and arrange the stages in the order of the tables.
- Write current states and facts in the situation and complication, and put solutions and target states in the answer.
- Write in the need why the work or action is needed, and put the actions and way of working in the content and method.
- Confirm the evidence for every item of the answer in the situation or complication, and for every item of the content and method in the need. When the evidence sits elsewhere in the draft, move it to the earlier stage or add a linking sentence.
- Documents with environmental analysis and strategy move in the order macro environment, industry and market, internal state, strategy, implementation plan. Macro environment, industry and market, and internal state belong to the situation and complication, and strategy and implementation plan belong to the answer. Moving from wide scope to narrow scope lets readers trace the effect of environmental change down to the organization step by step. For example, when implementation tasks follow the external environment and the internal state comes after them, rearrange the content into stage order.
- Arrange items at the same level by one criterion: time, cause and effect, importance, or scope.
- Keep time order in documents where time order makes up the content, such as minutes or progress reports.

### Classification

Split items at the same level by one criterion so they do not overlap and together cover the scope of the parent item. When criteria mix, one case falls into two items or into none.

- (Criterion check) Confirm that you can name the splitting criterion in one word, such as time, actor, object, or place of occurrence.
- (Overlap check) Search for a case that falls into two items at once.
- (Gap check) Search for a case within the parent's scope that falls into no item. Keep an "Other" item only when it is smaller than every other item.
- (Relation check) Within one level, use one type of parent-child relation: "the child is a kind of the parent", "the child is a component of the parent", or "the child is an attribute of the parent".
- (Grouping type) Build items at the same level in one way: gather facts of the same kind to derive a shared conclusion, or derive a conclusion step by step from premises.
- (Fix) Settle on one criterion and rearrange the items. When you need more than one criterion, give each criterion its own level.

### Hierarchy

The hierarchy of headings and items reflects the parent-child relations of the content as they are.

- Step headings and items down one step at a time. When notations are mixed at the same step, unify them to the notation the draft uses most at that step.
- Use sub-items only when there are two or more. When there is a single sub-item, merge it into its parent or move it up a level. Classification presupposes two or more items.
- Give each heading one topic. Rewrite a heading that lists two topics with one parent concept, or split it into two sections.
- When headings and items at the same level mix keyword style and sentence style, unify them to the form the draft uses most at that level.
- Write headings so readers can predict the content below. In Korean itemized drafts, use a noun phrase or a noun ending in headings, sub-labels, and titles of tables and figures, with no modifier that ends in an adnominal ending ('-는', '-(으)ㄴ', '-(으)ㄹ', '-던', and so on). For example, revise "변화하는 시장 환경" ("the market environment that is changing") to "시장 환경 변화" ("market environment change"), and "지원 대상을 확대하는 방안" to "지원 대상 확대 방안" ("plan to expand support coverage"). When the form left after deleting only the adnominal ending does not restore to a natural sentence, replace it with another expression of the same meaning. For example, "건강한 산업 생태계" ("a healthy industrial ecosystem") reads as "the ecosystem of the health industry" once only the ending is deleted, so revise it to "산업 생태계의 건전성" ("the soundness of the industrial ecosystem").

## 2. Logic

### Conclusion and focus

Each unit has a conclusion that reads one way, and every sentence in the unit supports that conclusion. A clear conclusion with every sentence aimed at it lets readers grasp the main point in one reading. Check conclusion and focus with two questions. The first question is "So what does this mean?" (So What). The second is "Why can you say so?" (Why So).

| Unit | Conclusion check (So What) | Focus check (Why So) |
|---|---|---|
| Sentence | You can state the point using information inside the sentence | Evidence for the claim sits in the same sentence or in its sub-items |
| Paragraph | After reading every sentence in the paragraph, ask "So what does this mean?" and the point sentence answers it | Ask "Why can you say so?" of the point sentence, and the other sentences answer it |
| Section | A summary of all paragraphs below becomes the heading and the section's point sentence | The paragraphs below support every part of the heading's claim |

- A sentence whose point you can state only by making it more specific or breaking it down is vague. Revise it so the point shows in the sentence.
- (Reference-dependent wording) When a sentence mentions a source, another place in the draft, or data, state in the sentence the content the reader needs, so the reader does not have to check the source or that place separately. A sentence that replaces content with a source name, number, code, abbreviation, summary phrase, or location, such as "following the recommendation of Report A (2024)", "linked to task 2-1", "carry out S1-T2", "by the criterion defined above", or "see the appendix", can answer "So what does this mean?" and "Why can you say so?" only after the reader checks the source or that place. Readers do not keep in mind numbers or abbreviations defined elsewhere in the draft. For example, revise "linked to task 2-1" to "linked to the data standardization task". In a sentence that cites a source, state the content and the reason the source presents, and mark the source in the draft's own way. Revise "setting up a council following the recommendation of Report A (2024)" to "setting up a council to coordinate overlapping programs across ministries", and mark Report A (2024) as the source. Keep numbers, codes, and sources written together with a name or content. When the cited content cannot be stated from the draft or checked material, follow the check before deletion.
- (Count announcements) Replace expressions that announce a count of items in advance (three key strategies, four measures, three principles) with the content of the items, stated directly without the count. A count announcement can answer "So what does this mean?" and "Why can you say so?" only after it is broken down further into its sub-items. Keep numbers that form part of an official name (the Third Basic Plan, etc.) as part of the name.
- When a conclusion reads two or more ways, or ends with judgment withheld, state the conclusion the draft's evidence points to.
- Delete sentences that do not support the conclusion (off-topic statements, background unrelated to the conclusion, repetition of the same content, etc.).
- Delete factual statements without evidence, and narrow judgment statements with weak evidence to the range the evidence supports.

### Terms, definitions, scope, and criteria

Within one draft, call one thing by one term and use one term in one sense. When the meaning of a term shifts, the same sentence becomes a different claim and the conclusion loses its link to the evidence.

- Extract the key terms and confirm each one points to the same thing throughout the draft.
- When one thing goes by several names, use one name, because readers take different names for different things. For example, a draft that calls the same program 'the support program', 'the incubation scheme', and 'this project' in turn reads like a draft about three programs. Choose the name in this order: the name external term conventions set, the name the draft defines, the name used most.
- Define a term once, where it first appears. Write the definition with a parent concept, components, or purpose in place of the defined word.
- Apply scope (what is included and excluded) and criteria (conditions for judgment) the same way to purpose, analysis, and conclusion. For example, when the analysis covers firms with fewer than 300 employees and the conclusion covers all firms, adjust the conclusion to the scope of the analysis.
- Use the full official name of proper nouns, and write out an abbreviation in full where it first appears.
- When one word carries two meanings within one argument, settle on one meaning and confirm the conclusion still holds.

### External term conventions

Laws, administrative rules, calls for proposals, industry documents, and so on use terms and expressions shaped by conventions outside the draft. Conventions shift as systems are revised and industries change, so this skill fixes no specific term as a rule. At the time of checking, confirm the current convention in the field and align the draft's terms with it.

- (What to check) Check terms that look alike in everyday use but name different things within a system or industry, official terms that vary with the governing system, umbrella terms no system defines, industry euphemisms and rating names, accepted substitutes for words a field handles with care, and so on.
- (Examples) Cases include an R&D system that treats "program" and "project" as different units, R&D support and subsidy support using separate sets of terms, a securities research report using its firm's own investment rating names, and health functional food ads using functional claims in place of disease-effect claims. The examples show types of convention. Confirm the current definition of each term again at the time of checking.
- (How to check) Confirm against the current text of laws, guidelines, calls for proposals, industry standards, and so on. When a search tool is available, find the latest text with web search.
- (Fix) Align terms to the convention you confirmed. For an umbrella term with no definition, use the official term when one exists. When none exists, state its scope with information from the draft where the term first appears.
- When you cannot confirm the current convention, keep the draft's term.
- External term conventions take priority over the other expression standards in this skill (replacing absolute words, positive phrasing, replacing jargon with plain words).

### Contradictions

Look for statements about the same thing that cannot both be true. Contradictions tend to appear between the summary and the body, the body and the tables, an early section and a later one, the problem diagnosis and the proposed solution, and so on.

- (How to check) Extract the object, content, and value from each key statement and compare statements about the same object with each other.
- Confirm that internal references (table numbers, figure numbers, chapter numbers, etc.) match their targets.
- (Fix) When the draft, provided material, or checked material settles the right statement, align to it. When nothing settles it, delete both factual statements.

### Facts and judgments

When a factual statement and a judgment statement share one sentence, the judgment reads like a fact.

- State the basis or the author of each judgment statement.
- Split a sentence that holds both a fact and a judgment into two sentences. For example, split "The program failed with only 30% uptake" into the uptake figure (fact) and the program's failure (judgment).

## 3. Evidence

### Fact check

Every factual statement in the draft must be certain content. Common knowledge the target reader already holds falls outside the check.

- Confirm each factual statement against the draft, provided material, or material you opened and read. When a search tool is available, confirm it with web search. Compare a statement that cites a provision of a domestic or foreign rule that sets compliance duties, such as a statute, an administrative rule, a guideline, or a certification standard, with the current original text. Compare the name of the rule and the provision number (article, paragraph, subparagraph, and so on) with those of the original provision that holds the supporting wording. Use string matching in code to confirm that the key terms the statement relies on (the party, requirement, effect, figure, and so on) appear in the original text of that provision. When no code execution tool is available, set the original provision and the statement side by side and compare the key terms one by one. A provision number or its wording becomes a different fact when a single character differs, just as a figure does.
- Revise statements that differ from what the check found into the confirmed content. Delete statements whose truth you cannot confirm.
- Replace vague degree words ("many", "significantly", "various", etc.) with a confirmed number or range, and delete the degree word when you cannot confirm one.
- Revise words whose meaning shifts with the reading date ("recent", "current", "this year", etc.) into a confirmed time, and delete the word when you cannot confirm the time.
- Keep the draft's approach to whether and how it cites sources. Use material from fact checks only as the basis for checking.

### Numbers

Numbers draw the reader's eye first and set the direction of the conclusion. A single minor number can shift the direction of the message, and a numeric error lowers trust in the whole draft.

- (Need) Identify the claim each number supports. Delete numbers that do not support the message or whose deletion leaves the message as strong as before. Apply the same test to the numbers in titles as well, deleting the numbers that are not needed and rewording the title in qualitative terms. This is because a number carries a stronger message than qualitative wording, and a title is read before the body and sets the direction of the text. Judging conservatively, keep a number in a title when replacing it with a qualitative expression would change what the title refers to or weaken the key message (a number in an official name, a figure that carries the key message, etc.). For example, revise "Demand survey results from 1,200 companies" to "Company demand survey results" or similar, and state the survey size in the body.
- (Direction) When the direction a number points differs from the sentence's message, handle it by the contradiction standards.
- (Recalculate) Recalculate totals, ratios, rates of change, compound annual growth rates, rankings, and so on from the source data and compare them with the draft. When a code execution tool is available, calculate with code. Without one, set up the formula, calculate twice, and treat a value as confirmed only when both results match.
- (Match) Write the same number as the same value in the summary, body, tables, figures, and so on.
- (Units and bases) State units, currency, base year, nominal or real terms, and the period covered. Express the difference between two percentages in percentage points (%p) and the rate of change of a percentage in percent (%).
- (Rounding) Use the same number of decimal places within a table. When rounding keeps a total from matching, note that under the table.
- (Notation) Use one style for thousands separators and range notation throughout the draft.

### Claim strength

Match the strength of each claim to the strength of its evidence. A claim stronger than its evidence invites rebuttal, and a claim weaker than its evidence blurs the conclusion.

| Evidence | Fitting statement |
|---|---|
| Full data, official statistics, laws | State the fact as it is |
| Sample surveys, multiple cases | A statement that names the sample and its range |
| Some cases, expert opinion | A statement that marks it as cases or opinion |
| Estimates, forecasts | A statement that names who estimated it and on what assumptions |

- Replace absolute words ("never", "always", "without exception", "only", "the only", "completely", "certainly", etc.) with wording that states the facts and evidence, whatever the level of evidence.
- Narrow a sentence that generalizes from some cases to the range of those cases. When a sentence asserts a cause only because two things change together, state only that they change together.
- Use one hedge per sentence. Reduce stacked hedges such as "it may possibly seem to suggest" to one.

### Unfinished markers

Unfinished markers are signs used while drafting, such as placeholders and drafting notes. Any marker that remains reads as a sign the draft is not done, so resolve every one.

- (Fill-in markers) XXX, OOO, ○○, $X million, [Organization], {Source}, TBD, TODO, and so on
- (Drafting notes) "check this", "to be revised", "needs expansion", and so on
- (Guide text) writing guidance such as "Insert text here" and sample text such as Lorem ipsum
- (Editing traces) tracked changes and review comments left in place
- Fill a marker with certain content when the draft or checked material can fill it. Delete a marker that cannot be filled together with the statement that holds it.
- Keep anonymity labels (Company A, Respondent 1, etc.) as draft content.

## 4. Expression

### Grammar

Check the grammar of each sentence with the restoration, agreement, tense, and parallelism checks.

| Check | Method |
|---|---|
| Restoration | Restore omitted subjects, particles (articles and prepositions in English), and predicates, and confirm the result is a complete sentence with the intended meaning |
| Agreement | Read the predicate with the subject, object, and adverbial one at a time. Read each element joined by "and" or "or" (Korean '및', '와/과') with the predicate on its own |
| Tense | Identify when the event in the predicate happens and match the tense to that time. Compare any time written as a year with the writing date |
| Parallelism | Confirm that items at the same level, and elements joined by "and" or "or" (Korean '및', '와/과'), share one grammatical form |

- A pointing word (this, that, it, the said, etc.) must point to one thing. When it reads two ways, write the noun it points to.
- When a modifier's reach reads two ways, change the word order or repeat the modifier. For example, revise "new policies and systems" to "new policies and new systems" or "systems and new policies".
- Follow the language's standard rules for spelling, spacing, and punctuation. When the rules allow two forms, use one form throughout the draft.

### Korean itemized endings

This check applies to Korean itemized items. Korean itemized writing shortens particles and predicates, so the reader must be able to restore the omitted elements to get the meaning. Writing practice sets itemized endings, so use the restoration check below as the standard.

- (Restoration check) Restore the ending of the item to a '-다' form. After a predicative noun (필요 "need", 추진 "pursue", 완료 "complete", 예정 "planned", etc.), add the fitting form among '-하다', '-되다', and '-이다'. Change '-ㅁ' and '-음' to '-다'. When the restored sentence sounds natural and keeps the original meaning, the ending is correct. When it sounds awkward or changes the meaning, revise it.

| Original | Restored sentence | Fix |
|---|---|---|
| 목적을 달성할 필요 ("need to achieve the goal") | 목적을 달성할 필요하다 (awkward) | 목적 달성 필요 |
| 추가 비용이 발생할 가능성 ("possibility of extra cost") | 추가 비용이 발생할 가능성이다 (meaning changes) | 추가 비용 발생 가능성 있음 |
| 처리 시간 단축 효과 ("effect of shorter processing time") | 처리 시간 단축 효과이다 (predicate missing) | 처리 시간 단축 효과 기대 |

- Use one style, itemized or prose, for items at the same level.
- Keep adverbial particles ('에' at/to, '에서' at/from, '와/과' with, '(으)로' by/toward, '보다' than, etc.). Word order alone cannot restore relations of place, partner, means, or comparison.
- Give each item one predicate. When an item has two predicates, split it into two items.
- (Adnominal clauses) Keep adnominal clauses (관형절, a clause whose predicate ends in '-는', '-(으)ㄴ', '-(으)ㄹ', '-던', or a similar ending and modifies the noun that follows) to a minimum, and write the same content as a nominal clause ('-(으)ㅁ', '-기', and so on) or a predicative noun phrase. An adnominal clause adds one more subject-predicate relation to the sentence and puts the content to deliver in a modifier position. For example, revise "승인 절차가 중복되는 구조" ("a structure in which approval steps overlap") to "승인 절차가 중복됨" ("approval steps overlap"), and "이용자가 감소한 사실을 확인" ("confirmed the fact that users decreased") to "이용자 감소를 확인" ("confirmed the user decrease").

### Meta statements

A meta statement describes the text itself, the writing process, the writer, the frameworks and tools used to write it, or the user's request in place of draft content. A meta statement gives the reader no new information.

- (Subject check) Put "The writer", "For the writer", "The model that wrote this text", or "The AI provider" in front of the sentence. When the sentence still sounds natural and keeps its original meaning, it is a meta statement.
- (Deletion check) When deleting the sentence leaves the reader's information the same, it is a meta statement.
- Typical examples: "This report analyzes A", "First we look at A, then we cover B", "After reviewing from multiple perspectives", "As you requested", "Classified systematically", "According to a web search I ran", and so on.
- Treat as meta statements any counterexamples, exceptions, or comparisons of alternatives that were weighed during writing and moved into the text without a request from the user.
- (Framework and tool names) Treat as meta statements any wording that names the frameworks (SCQA, WWH, MECE, So What, etc.), tools, or technology stack used to structure or write the draft. What the reader needs is the result of applying the framework or tool. For example, revise "the tasks classified by the MECE principle" to "the tasks" and "the average reduction rate calculated in Python" to "the average reduction rate".
- Rewrite headings and item names that use a framework abbreviation or stage label as they are (Why, What, How, So What, etc.) into names that point to the content below. For example, revise the heading "Why" of a section that holds the background of a program to "Background".
- Apply the same standard to the name of this skill, the framework names this skill uses (SCQA, SCR, WWH, So What, Why So), and its checking terms (cynical reader, restoration check, etc.).
- (Engineering phrasing) Treat as meta statements any phrasing that describes the work, procedures, or decisions of people and organizations as if they were machines or software. Such phrasing carries the writer's own way of working over into the subject. Put "the AI model" in the subject or modifier position; when the sentence sounds more natural than the original, it is engineering phrasing.
- Rewrite sentences that use terms such as input, output, pipeline, module, supply, mapping, trigger, or critical path for content outside engineering or software, naming the real actor and action. For example, revise "take stakeholder opinions as input and output an AI adoption plan" to "draw up an AI adoption plan that reflects stakeholder opinions".
- (Fix) Delete the meta statement and go straight to the content. When a meta statement contains draft content, keep the draft content only.
- Treat statements a genre convention requires, such as the methods section of a paper, and purpose statements the user asked for as draft content.

### Empty nouns

An empty noun stands in for the name of what it points to. Typical examples are "thing", "stuff", "aspect", "area", and so on (in Korean '것', '점', '부분', '곳', '바', '셈', '편' and short forms such as '거', '건', '걸'). The noun itself carries no information, so the reader has to find what it points to in the surrounding text.

- (How to check) Read the sentence with the empty noun replaced by the name of what it points to. When the new sentence keeps the meaning or tells the reader more, revise it.
- Replace an empty noun that leaves its target unnamed with the name the draft gives that target. For example, in a paragraph about duplicate data entry, revise "improve the problem area" to "improve the duplicate data entry steps".
- Rewrite an empty noun that points to an action or a state with the noun or verb that names it. For example, revise "The thing that delays the schedule is the fact that approval steps overlap" to "Overlapping approval steps delay the schedule".

### Positive phrasing

When you can state the same content in positive form, state it in positive form. A positive sentence shows the reader the target state, while a negative sentence leaves the goal to the reader's inference.

- Turn a sentence that lists shortcomings into a sentence that states the target state. For example, revise "capabilities are badly lacking" to "capabilities need strengthening".
- Turn a condition stated in negative form into a requirement. For example, revise "you cannot migrate unless you clean up the data" to "migration requires a data cleanup".
- Turn a double negative into one positive form. For example, revise "spending cannot proceed without approval" to "spending can proceed after approval".

### Formality

Write the draft in the written register that the document type requires. The cynical reader takes wording below that register as a sign that the draft was not reviewed enough.

| Type | What to check | How to fix | Original | Fix |
|---|---|---|---|---|
| Colloquial wording | Words, contractions, slang, and so on that belong to conversation (in Korean, also spoken particles and shortened forms). In Korean the words include verb-form colloquialisms (expressions that state an action with a native verb, such as 씀, 넓힘, 박음, 쑤심, and 줄이다) and double-consonant colloquialisms (words whose own double consonant, ㄲ, ㄸ, ㅃ, ㅆ, or ㅉ, gives them a strong colloquial tone, such as 뽑다, 빼다, and 짝) | Replace it with written wording of the same meaning that the target reader understands. Replace a verb-form colloquialism with a predicative noun of the same meaning (사용, 확대, 명시, 점검, 축소). Keep tense and grammar forms such as 하였음 and 있음 | The team will figure out the cause | The team will identify the cause |
| Informal wording | Wording below the register the document type requires: casual sentence endings (in Korean, endings such as '-어요' and '-네요'), exclamations, and emoji | Change the sentence ending to the form that fits the draft's style, and delete exclamations and emoji | Sadly, the budget falls short! | The budget falls short |

### Reader acceptance

The target reader must understand and accept the draft on first reading.

- (Vocabulary) Replace jargon the target reader would struggle to understand without a definition with plain words. Choose the plain words from the written register that fits the document. Keep a term whose meaning changes when replaced, and explain it once where it first appears.
- (Level of explanation) Delete explanations of what the target reader already knows.
- (Tone) Replace wording that blames or belittles people or organizations, commanding wording, and threatening wording with wording that carries facts and a direction for improvement. Keep the facts and swap only the evaluative words. For example, revise "the schedule slipped because of the department's careless response" to "the schedule slipped because of the department's delayed response". Replace defensive expressions and self-deprecating expressions with positive phrasing that states the claim, the evidence, and the scope in which the claim holds. Both expressions draw the reader's attention to weaknesses that no one raised and make the claim less persuasive than its evidence supports. A defensive expression responds in advance to criticism that no one has raised. Examples include rebutting an imagined objection set up as a straw man, conceding only half of a claim ("half right"), offering a remedy that no one requested, lowering commitment with passive wording ("will make efforts to reflect it"), and following outside conditions such as requirements, constraints, premises, and evaluations reluctantly ("included at the RFP's request", "applied in line with the regulation", "added to address the evaluation"). A self-deprecating expression exposes a weakness that no one asked about or lowers the value of the claim through modesty. For example, revise "the survey is limited to the capital region, which is a limitation to be addressed later" to "results of a survey of manufacturers in the capital region".
- (Rhythm) Revise adjacent sentences so that they start with different words and end with different words. The cynical reader takes sentences that keep starting or ending with the same word as a sign that the draft was not reviewed enough. A shared first or last word signals that the sentences overlap in content or repeat a common element, so merge overlapping content into one sentence and state a common element once, in the parent item or in one sentence. Keep the original meaning and terms in the revised sentence.

## 5. Disclosure suitability

Apply the security and personal data check, the responsibility and prior agreement check, and the law and contracts check at every disclosure scope. Apply the external sensitivity check only to external submission and public release. These checks look for risk signals. The writer and the responsible staff make the final legal call. Revise sensitive information by this rule. When generalizing the information keeps the point of the sentence, generalize it. When the information itself is the point of the sentence, delete the sentence.

### Security and personal data

- (Personal data) Information that identifies a living person, such as name, contact details, address, identification numbers like a national ID number, health and financial information, or a photo that shows a face. It includes information that identifies a person after a simple combination with other information, such as affiliation, job title, and date taken together.
- (Private life information) Information that reveals the writer or a third person as an individual, such as hobbies, interests, lifestyle, or family relations.
- (Security information) Passwords, authentication keys, tokens, account names, internal server addresses, internal file paths, system configuration details, and so on.
- (Fix) Delete security information at every disclosure scope. Keep personal data and private life information only when the purpose of the draft requires it. Generalize the rest to a role, a group, an anonymous label, and so on, or delete it.

### External sensitivity

Information with external sensitivity causes no problem inside the organization but harms the writer, the organization, or a third party when it reaches readers outside the disclosure scope. Typical examples: names of clients and partners, contract terms and amounts, internal results and measurements, plans and schedules not yet public, internal evaluations of people, departments, business partners, and so on, internal abbreviations and project code names, content from material marked with a security classification, and so on.

- (How to check) When you can state who would suffer harm and what the harm would be if the sentence reached readers in the disclosure scope, the information is sensitive.
- (Fix) Generalize a client name to its industry, an amount to a size range, and a code name to the work it covers. Delete a sentence whose point disappears when generalized.

### Responsibility and prior agreement

- (What to check) Check whether the draft adds new work, responsibility, cost, schedule, and so on for the counterpart, a third party, or the writer. Also check whether it contains a proposal outside what the user and the counterpart asked for. A request or commitment without prior agreement, even in a single sentence, reaches the counterpart as an official statement and leads to new work and responsibility for the people concerned. Typical examples are requests for cooperation, requests to submit material, naming a person in charge or a deadline, and commitments to follow-up tasks.
- (How to check) Restore the actor of each sentence and confirm who takes on what. Apply the same method to indirect statements such as "Cooperation from related departments needed". Compare what you find with what the user asked for, what the counterpart asked for, the purpose of the document (the items requested in an official letter asking for cooperation, the content proposed in a proposal, etc.), an agreement already reached, a role, a contract, a rule, and so on.
- (Handling) When the basis is confirmed, keep the statement. When the basis is not confirmed, delete the statement after the check before deletion. For example, compare "Each department to submit additional material" in a meeting report with what the meeting agreed, and delete it when the meeting made no such agreement.

### Law and contracts

- (Copyright and terms of use) Use other people's text, figures, tables, code, data, and so on within the range the quoting purpose needs, and keep the sources the draft cites. Delete quoted material that the draft shows came from elsewhere but whose source cannot be confirmed. For material with a stated license, follow the attribution and scope of use the license requires.
- (Reputation) Keep a negative factual statement about a specific person or organization only when it is certain content.
- (Misleading claims) Replace guaranteed returns, definite effects, superiority claims such as "the best" or "the only", and so on with wording that states the evidence. Check this item in full for drafts on advertising, investment, medicine, finance, and so on.
- (Discriminatory wording) Replace wording that carries stereotypes about gender, age, disability, origin, occupation, and the like with neutral wording.
- (Confidentiality) Use information under a contractual or agreed confidentiality duty only within the readership the duty allows.

## Output format

A finalize mode response starts at the first line of the revised draft and ends at its last line. Greetings, summaries, change notes, and confirmation requests are information outside the draft, so leave them out of the response. A review mode response follows the format below.

```
## Overall assessment
{2-3 sentences on the current state of the draft and its biggest defects}

## Defect list
| No. | Location | Area | Severity | Defect | Target state and suggested fix |
|---|---|---|---|---|---|
| 1 | {section name, opening words of the paragraph} | {one of Structure, Logic, Evidence, Expression, Disclosure suitability} | {High, Medium, Low} | {current state of the draft} | {target state in the positive form}. {revised sentence or fix direction} |

## Needs confirmation
- ({location}) {why the draft and checkable material cannot settle it and what information is needed}
```

| Severity | Standard |
|---|---|
| High | Defects that make the draft wrong or cause harm (errors in facts and numbers, contradictions, uncertain or ambiguous factual statements, remaining unfinished markers, disclosure suitability violations) |
| Medium | Defects that weaken understanding and persuasion (storyline, classification, hierarchy, conclusion clarity, off-topic content, reference-dependent wording, count announcements, inconsistent terms, external term conventions, facts mixed with judgments, claim strength, numbers unrelated to the message, meta statements, framework and tool names, engineering phrasing, empty nouns, positive phrasing, formality, reader acceptance) |
| Low | Defects that leave the meaning unchanged (grammar, Korean itemized endings, notation, format consistency) |

- List defects from high to low severity, and within the same severity in draft order.
- When many low-severity defects share one type, list two representative examples and the total count. Merge defects that share a target state into one row and list every location.
- When there are no defects, write the single line "No defects" in place of the defect list, and when there are no needs-confirmation items, omit that section.

## Examples

The explanation after each example serves the example only and stays out of real finalize mode responses.

### Handling unconfirmed content

(Conditions) The processing time reduction appears in Table 2 of the draft with its survey results. The satisfaction survey result and the count of firms wanting to join appear nowhere in the draft, the provided material, or web search results, and the user gave no answer when asked for grounds.

(Draft)

```
## Program results
- This report aims to analyze the outcomes of the regional SME digital transformation support program
- Participating firms cut average processing time by 35%, which is a truly groundbreaking result
- Participant satisfaction reached XX%, and many firms have recently expressed interest in joining
- The program should expand eligibility going forward
```

(Finalize mode response)

```
## Program results
- Participating firms cut average processing time by 35%
- Expand program eligibility based on the processing time reduction
```

The response deletes the meta statement, the statement holding a placeholder, and the statement with an unconfirmable time and degree. It cuts the evaluative phrase back to the fact the evidence supports. The last item now links to the remaining evidence through content from the draft.

### A draft with stacked defects

(Conditions) The task count (34) and the content of the "three principles" appear nowhere in the draft or the provided material, and the user gave no answer when asked for grounds. The original paper confirms the properties of the transformer architecture.

(Draft)

```
## 🚀 What to include in the ISP direction. Includes the LLM adoption strategy. ✨
- 💡 One key principle — the one right answer to the user's question is that the one core of major high-performance LLM models such as ChatGPT, Claude, and Gemini is combining together with the transformer architecture added.
- 🤖 AI technology led a paradigm shift that restructured the tech stack centered on existing deep learning models after LLMs arrived, and the attention-based transformer architecture can break through the limits of existing deep learning models because it does not depend on recurrent structures and convolution operations 🔥
- 📌 From here we define the direction of the ISP. The key is to start from fundamental premises and derive a cross-strategy for 34 multi-tasks.
- ✅ The ISP bundles a process innovation pipeline for LLM adoption. One BPR prioritizing stakeholders' 34 multi-tasks. GPU server lease for building an on-premises LLM 💯
- 🎯 Supply security grounds by judging on a compliance basis + starting point of LMOps-managed AI innovation = security x LMOps cross-strategy x the core of LLM is the answer that links the short 34 multi-tasks into one efficiency system
- 👉 Three principles to prevent stakeholder conflict — use diverse stakeholder opinions as input and supply them as grounds for the AI adoption plan. Strategic Planning Team x Information Management Team x decision-making efficiency = linking the grounds of departments and the organization into one decision-making system. The final decision reflects every supplied ground of the AX TF without omission. 🙌
- 🧭 One effective decision path: the key milestone path places the final decision gate through the CEO's judgment. We check the critical path at all times. 💪
```

(Finalize mode response)

```
## ISP direction

### Technology shift
- Since LLMs arrived, the technology stack built around earlier deep learning models has been reorganized
- Major LLMs such as ChatGPT, Claude, and Gemini use the transformer architecture
- The transformer architecture processes text with attention alone, without recurrence or convolution, which allows parallel computation and shorter training time

### Strategy
- (Process redesign) Pursue business process reengineering (BPR) starting with stakeholders' tasks
- (Information assets) Lease GPU servers to build an on-premises LLM
- (Operations) Reflect security and compliance standards in LLM operations management (LLMOps)

### Decision process
- Gather stakeholder views to shape the AI adoption plan
- Streamline decision procedures between the Strategic Planning Team and the Information Management Team
- Confirm final decisions after review by the AX TF
- Report to the CEO at each major decision point
- Monitor key schedule items at all times
```

The response deletes the meta statements ("From here we define", "the user's question") and the count announcements ("One key principle", "Three principles"). It also deletes the task count (34), which neither the draft nor the provided material confirms. It rewrites engineering phrasing ("use opinions as input", "supply them as grounds", "decision gate", "critical path") as real actions. It deletes the emoji in the heading and items. Sentences that join elements with symbols (dashes, x, =, +) fail the restoration check, so the response keeps only their draft content and rewrites them as sentences. It splits items that held several sentences and arranges sections by the parent-child relations of the content. It replaces claims stronger than the evidence ("led a paradigm shift", "break through the limits") with properties the original paper confirms, and brings the first-person sentences in line with the draft's itemized style.

## Pre-delivery check

After the checklist, read the revised draft again from start to finish through the eyes of the target reader. Finalizing involves many cases no rule can settle in advance. Revise any sentence or expression the reader would find awkward or hard to follow, even when no rule in this skill covers it. When applying a rule produces a result the reader would find less natural than leaving it unapplied, revise toward what the reader finds natural. Make revisions for naturalness within the bounds of certain content and the disclosure suitability standards.

- (Both modes) Do the facts, numbers, and judgments in revised sentences match the original? Claim strength adjustments and revisions based on fact checks are the exception
- (Both modes) Do the facts and numbers you added come from the draft or material you checked?
- (Both modes) Did you confirm the basis of each request, proposal, and commitment, such as a request or a prior agreement?
- (Both modes) Did editing create new defects? Check the whole revised draft once more for structure, logic, evidence, expression, and disclosure suitability, in that order
- (Both modes) Does anything still feel awkward when you read from start to finish as the target reader?
- (Both modes) Did you read from start to finish as the cynical reader and confirm every doubted spot against the check standards?
- (Finalize mode) Does the response consist of the revised draft alone, without mention of checks, edit history, the skill name, or framework names?
- (Finalize mode) Are the headings and sentences of the revised draft free of framework names, tool names, technology stack names, and this skill's terms?
- (Finalize mode) Are uncertain or ambiguous content, unfinished markers, and confirmation requests all resolved?
- (Finalize mode) Did each item for the check before deletion go through the search for grounds, and did a single question cover only the items without grounds?
- (Finalize mode) Are links broken by deletion repaired and empty sections removed?
- (Review mode) Does each defect have a location, area, severity, defect, and suggested fix, with confirmed defects separated from needs-confirmation items?
