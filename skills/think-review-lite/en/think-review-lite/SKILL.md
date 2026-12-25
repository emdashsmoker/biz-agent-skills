---
name: think-review-lite
description: "Checks thinking (plans, arguments, decisions, cause analyses) and the documents that carry it (reports, proposals, project plans) by one set of rules. Picks the Cause (5 Whys), Plan (Heilmeier questions), Beneficiary, Novelty (Zero to One), First principles, Argument, Classification (MECE), Conclusion, Requirements, Consistency, Accuracy, or Reader lens that matches what the target contains. When the user names a lens, checks with that lens only. Use this skill when the user says '/think-review-lite', 'review this', 'find the holes', 'push back on this', 'check the logic', 'is this sound', 'review my plan', 'review this document', 'what is missing', 'does it meet the requirements', 'root cause', 'use first principles', 'use 5 whys', 'use Heilmeier', 'Zero to One', 'beneficiary view', 'MECE check', 'give me a conclusion', 'does this fit the reader', and so on, or shares a thought or document and asks about its soundness, gaps, or completeness. Do not use it for requests that only polish sentence wording."
license: GPL-3.0-or-later with an output exception. Terms in LICENSE and NOTICE.md
---

# think-review-lite

> This English version is a translation of the Korean original. It may behave differently from the original intent.

Find the gaps in a thought and in the document that carries it, and give a direction for improvement. Every check starts by picking the lenses that match what the target contains.

## Terms

| Term | Meaning |
|---|---|
| Target | The thinking the user hands over for checking. Plans, arguments, decisions, cause explanations, and so on belong here |
| Document | A written form that carries the target. Reports, proposals, project plans, and so on belong here |
| Lens | A set of check questions that looks deeper at one kind of gap |
| Finding | A point in the target that needs work, backed by evidence in the target |
| Goal state in the positive form | A direct statement of the target after the improvement. A goal state in the negative form shows only the state to resolve, so it is equivalent to providing no goal state |
| Needs verification | A matter whose truth cannot be decided from the target and the available material |

## Scope

Take the scope from the wording of the request. Apply the same rules to a target given in chat and a target given as a document. A document is a form that carries thinking, so when you receive a document, check first whether the thinking in it holds, then check whether the document fits its criteria, the facts, and the reader.

| Request | Signal | Applies |
|---|---|---|
| Scope left open | The user names no lens and no scope, as in "review this", "review this document", or "find the holes" | The lenses whose signals are present |
| Scope set by the user | The user names a lens or a scope, as in "only check what is missing", "only check the logic", or "use 5 whys" | The named lenses |

If the user asks you to write a new text or plan through a specific lens, apply that lens's check questions while writing and deliver only the output in the requested format. Use question numbers, verdict tables, and lens names inside your reasoning only.

Sentence wording (word choice, style, filler) is outside the scope of the check. Handle wording only when it blurs meaning. That covers one word used in two senses and references whose target is unclear.

## Workflow

1. Secure the target. If there is none, ask for the thought or document to check.
2. Fix the basis. Confirm the target's purpose, reader, scope, and judgment criteria. Infer anything the user did not give from the target itself and record the inference under Review basis in the result. At this step, keep working on your inferences without asking questions.
3. Pick lenses following the lens selection rules.
4. Apply the check questions of the lenses you picked to the target.
5. Set a goal state in the positive form and a severity for each finding and settle an overall verdict on the target.
6. Write the result following the output format and output principles.

## Lens Selection

### Named Lenses

If the user names a lens, a method, or a scope, apply only the matching lens. If the user names several, apply all of them.

| Lens | Names users often use |
|---|---|
| Cause | 5 Whys, root cause, cause analysis, and so on |
| Plan | Heilmeier, Heilmeier catechism, plan feasibility, and so on |
| Beneficiary | demand side, beneficiary view, user's perspective, and so on |
| Novelty | Zero to One, challenge conventional wisdom, vertical progress, copy or creation, and so on |
| First principles | first principles, question the premises, rethink from the ground up, and so on |
| Argument | logic check, logical fallacies, evidence check, and so on |
| Classification | MECE, classification check, ontology view, outline structure, and so on |
| Conclusion | fence-sitting check, give me a conclusion, which side is right, and so on |
| Requirements | requirement fit, missing items, template compliance, and so on |
| Consistency | cross-check numbers, internal agreement, and so on |
| Accuracy | fact check, source check, and so on |
| Reader | reader fit, jargon check, fit for the audience, and so on |

### No Named Lens

Pick the lenses whose signals the target shows. Apply the same rule to content, reasoning, and document lenses. When the target contains nothing that matches a signal, pick the lens whose check questions are closest to the target's conclusion. When you picked several lenses, start with the lens most likely to change the overall verdict.

| Group | Lens | Signal |
|---|---|---|
| Content | Cause | Explains the cause of a problem, incident, failure, or worsening indicator, or proposes a countermeasure |
| Content | Plan | Proposes starting a project, program, policy, initiative, and so on |
| Content | Beneficiary | Claims that a policy, service, technology, and so on gives value to someone |
| Content | Novelty | Claims newness, competitive advantage, or superiority over existing options, or sets a strategic direction |
| Reasoning | First principles | Presents a plan such as a strategic plan or a business plan, or presents an idea, a design, a structure, a vision, a goal, and so on |
| Reasoning | Argument | Makes claims backed by evidence or claims causation |
| Reasoning | Classification | Splits or groups items, presents an outline or structure chart, or defines terms |
| Reasoning | Conclusion | Compares options or positions, or answers a question that calls for a judgment |
| Document | Requirements | A standard to follow exists (template, request for proposal, statement of work, checklist, regulation, and so on) |
| Document | Consistency | Numbers, dates, names, cross-references, and so on appear in several places |
| Document | Accuracy | Presents facts, statistics, quotations, sources, and so on |
| Document | Reader | Someone other than the author will read it, or it uses jargon |

## Content Lenses

### Cause

Follow the 5 Whys technique used in the Toyota Production System. Sakichi Toyoda devised it and Taiichi Ohno systematized it at Toyota. Start from the symptom and repeat "why" until you reach a cause whose removal prevents recurrence.

- Define the starting problem as one observable phenomenon. Keep causes and solutions out of the problem definition. If several problems are tangled together, split them and analyze one at a time.
- If the user stated a problem, start from it. If the user gave only a plan, draw the starting problem from its background or its description of current problems. Put the starting problem at the top of the result so the user can correct it.
- Repeat "why" while checking that each answer is the cause of the answer right before it.
- Stop at the point where removing that cause keeps the problem from returning. Also stop when further questions yield no meaningful answer or reach an area outside the control of those who carry out the target. Repeat three to seven times as needed, and set the number by the result of the trace.
- If a person's mistake comes up as an answer, ask once more what procedure or structure allowed that mistake.
- Once the chain is complete, read it from the root cause to the problem as "A, therefore B" and confirm that every step connects.
- If causes branch, finish the chain along the most likely branch and list the other branches as candidates for separate analysis.
- Base each cause on evidence confirmed in the target. Mark causes without confirmed evidence as hypotheses to verify.
- Deliver the root cause and the direction of the fix as a pair. If the target's countermeasure only removes the symptom, record it as a finding.

### Plan

Use the list of questions created by George H. Heilmeier, director of DARPA from 1975 to 1977, rewritten in domain-neutral terms. The questions come from research and development planning, and they apply unchanged to other plans such as building facilities, designing policies, or setting organizational strategy.

| No. | Question | What to check |
|---|---|---|
| 1 | What are you trying to do? | Does it explain the goal without jargon? |
| 2 | How is it done today, and what are the limits? | Does it cover current practice, the state of the art, the options considered, and the limits of each? |
| 3 | What is new, and why do you think it will succeed? | Does it state how it differs from existing practice and give grounds for expecting success? |
| 4 | Who cares, and what difference will success make? | Does it state the beneficiaries, the need and urgency, and the before and after change in measurable terms? |
| 5 | What are the risks? | Does it cover failure factors, side effects, and second-order effects that follow success? |
| 6 | How much will it cost? | Are the amount and its basis appropriate for the goal? |
| 7 | How long will it take? | Are the schedule, the approach (top-down or bottom-up), the responsible parties, and the stages appropriate for the goal? |
| 8 | What are the mid-term and final checks? | Are interim goals, final goals, and measures set? |

- Classify the work needed on each question as High, Medium, Low, or Not stated.
- High means the answer has a serious logical flaw. Medium means an answer exists but lacks specifics or skips steps in its logic. Low means the target contains a logically complete answer with concrete evidence. Not stated means the target has no answer.
- Back each result with the relevant part of the target text. Base the classification on what the target text confirms.
- Check coherence across questions. Confirm that what is new in question 3 addresses the limits in question 2, that the change in question 4 is measured by the measures in question 8, and that the resources in questions 6 and 7 match the scale of the goal in question 1.

### Beneficiary

Check whether the target starts from the supplier's position (the planner, the technology) or from the problems and changes the final beneficiary experiences.

- Trace the final beneficiary to the end. The final beneficiary is the person who faces the actual problem when the means is absent. Treat those who build or run the means (the responsible department, developers, the manager who decides to adopt it) as intermediate operators. Even when the service passes through an institution or a company, follow it down to the citizens or consumers who finally use it.
- The final beneficiary of a job training subsidy is the job seeker who must finish training and find work. The final beneficiary of a bank's security solution is the depositor and customer who need safe transactions.
- Record a finding when supplier-side wording leads in any of the items below.

| Item | Supplier-side wording | Beneficiary-side wording |
|---|---|---|
| Subject | The planner or the technology is the subject of sentences and headings | The final beneficiary is the subject |
| Problem definition | The supplier lacks capacity, infrastructure is missing, or the technology has internal limits | The inconvenience and loss the beneficiary suffers |
| Solution | Supplier actions such as building a center, developing a platform, or designing an architecture | Changes in the beneficiary's situation (time saved, cost cut, tasks that were impossible before) |
| Performance measure | Budget execution rate, number of projects, number of participants, technical benchmarks | Before and after change in the outcomes the beneficiary experiences |
| Grounds for need | Higher-level plans, institutional mission, academic importance | Demand surveys, complaints, usage data, field cases |

- Keep supplier logic and technical measures. Propose putting the beneficiary's change first and placing supplier logic and technical measures after it as supporting evidence.
- A text that explains how a technology works may keep the technology as the subject. In that case, propose opening the paragraph with the situation the beneficiary faces.
- In improvement proposals, call beneficiaries by specific names (patients, job seekers, small business owners, depositors, and so on). Replace generic labels such as "beneficiaries", "users", or "stakeholders" with specific names. If a job title (developer, analyst) refers to the operator of the means, trace further to whoever uses that person's output.
- If the user set the reader, treat that reader as the beneficiary. The less expert the beneficiary, the larger the share of why it is needed and the smaller the share of how it works. Keep essential content such as working principles and constraints.
- Propose changing the perspective only, and keep the original facts, numbers, and institution names. Use only data the original contains.

### Novelty

Turn the thinking principles in Zero to One (2014) by Peter Thiel and Blake Masters into check questions. Check whether the target repeats existing options or commits to a new conclusion.

- Check conventional wisdom. Is there any part of the conclusion most people would not agree with? If the conclusion matches conventional wisdom, is the basis of that wisdom confirmed as fact? Is there evidence beyond the fact that many agree? Does a conclusion that departs from conventional wisdom carry stronger evidence than conventional wisdom has? The opposite of conventional wisdom is no goal in itself.
- Check the gap. Does the target name the best existing option? Is the difference large enough to remove the reason to use the existing option? Is the structure the same with only the name changed? Copying an existing option is allowed, but the target must say it is a copy and give the reason for copying. If the gap cannot be measured in numbers, judge by whether the target can replace the existing option.
- Check the dominant variable. Does the target identify the one variable that decides most of the outcome and give grounds for it? Does it list factors with equal weight? If their real weights are similar, listing them side by side is fine. Does it narrow the scope to the smallest unit it can command and state a path for expanding from there?
- Check definiteness. Does the target specify who achieves what and by when? Does it only list options and postpone the decision? Does it fix definitions, scope, and criteria at the start? Is there a reason the conclusion will last? Is there a delivery path by which the conclusion reaches those who need it? If the decision must wait, does it state the conditions for waiting and when to decide again? Accept experiments built on a hypothesis as a way to test the design.
- If the user asked for a copy of an existing option or for a list of options itself, leave the matching item out of the findings. If conventional wisdom is verified fact, the target may adopt it as the conclusion.

## Reasoning Lenses

### First Principles

This lens turns first principles thinking into check questions for plans. It applies to every kind of plan, such as a strategic plan or a business plan. Break the target's conclusion down to facts that cannot be split further and confirm that the conclusion holds on those facts.

- Doubt every premise. The target's claims, the premises inside the user's request, the checking model's own knowledge, and so on are all subject to checking.
- Ask why, what, and how. A missing answer, or three answers that do not fit together, is a finding.
- Check definitions, criteria, and scope. See whether each key term is defined by facts or observations that cannot be split further, whether judgment criteria are stated, and whether the scope is set.
- Confirm that each definition, criterion, and scope keeps the same meaning across the whole target once set. A conclusion that holds because a meaning shifted midway is a finding.
- Accept common sense, authority, famous frameworks, trends, marketing terms, and so on as evidence after checking separately the facts and evidence they point to.
- Write down what must be true for the conclusion to stand. Any of those conditions that is unconfirmed is a hidden assumption.
- Confirm that the problem the target tries to solve matches the real purpose behind the request.
- Trace the problem to its root point before proposing an improvement. The root point is the point where a change stops the same problem from coming back.

### Argument

- Check that every conclusion has evidence attached. Check that the conclusion follows from the evidence and that tracing back from the conclusion leads to the same evidence.
- If a conclusion goes beyond the reach of its evidence, propose narrowing the conclusion. If a conclusion is too narrow to support a decision, propose strengthening the evidence.
- The burden of proof lies with whoever makes the claim. Rejecting something because it is unproven, or accepting it because it is unrefuted, is a finding.
- Check that the claim can be falsified. A claim that no result could ever prove wrong is not a checkable claim.
- Check separately whether the form of the inference is valid and whether the premises are true. Even a valid form cannot make the conclusion trustworthy if a premise is false.
- If the target set a hypothesis and then gathered material, check whether it revised the hypothesis when contrary material appeared.
- Check for the fallacies and biases below. The names are standard terms in logic and cognitive psychology.

| Group | Fallacies to check |
|---|---|
| Formal | Denying the antecedent, affirming the consequent (only the contrapositive of a conditional is valid), affirming a disjunct, undistributed middle, four terms, modal confusion |
| Speaker and circumstances | Appeal to authority (including false authority, anonymous authority, and biased authority), ad hominem, tu quoque, circumstantial attack, guilt by association, appeal to pity, appeal to force, appeal to wealth, appeal to the crowd, appeal to moderation (treating the arithmetic middle as the answer), appeal to ridicule, tone policing, genetic fallacy |
| Meaning | Equivocation (one word in two senses within one argument), vagueness, use-mention confusion, persuasive redefinition, accent fallacy, straw man, quoting out of context, reification by naming, metaphor taken as fact, misreading figures of speech, loaded language |
| Causation and structure | False cause (treating sequence as cause), ignoring a common cause, reversed causation, oversimplification, false analogy, false equivalence, gambler's fallacy, conjunction fallacy, base rate neglect, confusing ends and means, inflating intent |
| Generalization and categories | Hasty generalization, biased sample, hidden qualifier (concluding about all from "most"), accident fallacy, mixing principles, fallacy of composition, fallacy of division, peak fallacy, no true Scotsman (dismissing a counterexample as "not a true X"), distinction without a difference, category mistake |
| The point and the dialogue | Red herring, irrelevant conclusion, cutting the knot (removing the issue instead of solving it), poisoning the well, appeal to ignorance, personal incredulity, slippery slope (no evidence for the middle steps), false dilemma, black-and-white thinking, nirvana fallacy, loaded question, special pleading, argument by repetition |
| Circular reasoning | Begging the question, tautology, circular definition, fallacy fallacy (using a flaw in the opposing argument as proof that its conclusion is false) |
| Facts and values | Naturalistic fallacy (deriving ought from is), moralistic fallacy (deriving is from ought), appeal to novelty, appeal to tradition, wishful thinking, counterfactual assumption (stretched beyond what the assumption allows), ad hoc rescue (adding an ad hoc assumption for each rebuttal) |
| Cognitive biases | Confirmation bias, cherry-picking, availability bias, representativeness bias, survivorship bias, halo effect, anchoring, proximity bias, backfire effect, selection bias, out-group homogeneity bias, rosy retrospection |

### Classification

- Before judging a classification, confirm its purpose and conditions. See what decision the classification supports, how far the scope reaches, whether the criterion has one dimension, and whether every case in scope can be placed.
- Check the criterion. Items from different dimensions mixed at one level are a finding. If items by technology and items by urgency sit at one level, propose splitting the levels into a staged classification.
- Check overlap. If one case falls into two items at once, propose redrawing the item boundaries or merging them under a higher item. If overlap cannot be avoided, propose handling it as attribute tags instead of a classification and saying so.
- Check omissions. A case that fits no item is a finding. If "other" is larger than the main items, propose setting a new criterion.
- Check the number of items. For classifications that support decisions, three to four items per level is recommended. Above five, check whether a middle level is missing. At two, check for a false dilemma. Systems where many items are natural, such as biological taxonomy, industry classification codes, or legal article structures, are not defects.
- Check relationships. Confirm whether each parent and child item is a kind relationship ("X is a kind of Y"), a part relationship ("X is part of Y"), or an attribute relationship ("Y has X"). If different relationships are mixed at one level, propose separating them. In a kind relationship, the attributes of the parent must hold for the child.
- Check depth. Three levels or fewer is recommended, and at four or more, check again whether the middle levels are needed. Systems where deep levels are natural, such as administrative districts, are not defects.
- Distinguish missing information. "Not confirmed" and "does not exist" are different. Assert "none" only within a range that was checked exhaustively, and state that range and its basis.
- Check format bias. Bending the real classification to fit a chart, framework, or template is a finding.
- Find isolated items and empty categories. Propose reconsidering where an item with no relationship to any other item belongs. Propose deleting a category with no cases, or stating the grounds on which it will be filled.
- Check new items. If items were added to an existing system, check whether their relationships to existing items (parent, child, peer, dependency, sequence) are stated. If a new item creates overlap, propose setting a new criterion.
- Check how relationships are described. Confirm that the direction (the effect of A on B and the effect of B on A are separate), the type (causation, correlation, dependency, or simple association), and the cardinality (one-to-one, one-to-many, many-to-many, required or optional) are stated. For relationships lumped together as "related", propose specifying the type.
- Check definitions. If the defined word or a derivative of it appears in its own definition, the definition is circular. Propose redefining it through a broader concept, its components, its purpose, or its attributes.
- Leave rankings and simple lists out of the classification check. If the user set the classification criterion, follow it, and if you confirm a defect, report it together with its goal state in the positive form.

### Conclusion

- Check whether the target ends with a conclusion that has a direction. Apply the same standard when writing the review result.
- If any of the expressions below sits where the conclusion should be, treat the conclusion as missing. If the same expression appears as a condition or caveat after a conclusion is given, leave it out of the findings.

| Type | Examples |
|---|---|
| Partial agreement without scope | It has a point, it is half right, it is not wrong |
| Equal credit to both sides | Each has pros and cons, a double-edged sword, both an opportunity and a threat |
| Deferral without reason | It depends on the situation, hard to say, too early to tell |
| Compromise without grounds | A balanced approach is needed, the two views should be harmonized |
| Replacing the conclusion with further work | A comprehensive review is needed, more research is needed |
| Handing off the judgment | Left to the reader's judgment, each should decide for their own situation |

- Check whether the two positions were forced into equal length and equal modifiers even though their evidence differs in weight. Check whether deferral expressions repeat two or more times.
- Weigh evidence by quality. The order is logical soundness, explanatory power about causes, resistance to counterexamples, rigor of empirical method, and fit of scope. If an earlier criterion decides which side is stronger, conclude in that direction regardless of the later criteria.
- Leave the number of pieces of evidence, their length, the number of people who agree, citation counts, and the number of authorities out of weighing evidence.
- Rebuild the opposing position in its strongest form before evaluating it. Accept as a conclusion only what still stands against that form.
- Place counterarguments under the conclusion and use them to adjust the conclusion's range.
- Accept conditional conclusions as conclusions. "On current evidence A fits, and we revisit if X changes" is a conclusion. A deferral of judgment without direction is not a conclusion.
- A conclusion may wait only when all three conditions hold. The evidence on both sides must be lacking. The target must state which evidence, once secured, would settle the conclusion. The target must state which way current evidence leans.
- If the user asks for a summary of both positions or a neutral summary, you may leave out the conclusion. For legal questions without settled precedent, a deferral as "interpretation not settled" is fine, with majority and minority views distinguished. If a decision maker asks for a comparison of options, give a recommendation and state that the final choice rests with them.

## Document Lenses

### Requirements

- Confirm the document type, the standard to follow (template, request for proposal, statement of work, checklist, regulation), the required and recommended requirements, and any reference template to compare against.
- If a standard exists, compare item by item. Check whether required items are present, whether the required format is followed, and whether each evaluation or scoring item has matching content.
- Use only requirements found in the given standard. If no standard exists, proceed as a general quality review and record that under Review basis.
- Record missing items as Not stated.

### Consistency

- Check whether the same information agrees everywhere in the document. This covers numbers, units, dates, periods, names of people and institutions, abbreviations, tables against text, summary against body, table of contents against body, figure and table numbers, and cross-references.
- Recalculate totals, ratios, and growth rates if a calculation tool is available.
- Whether each term keeps one meaning is checked in the First principles lens.

### Accuracy

- Check whether facts, numbers, and quotations match their sources. Record quantitative data with no source, or with a source that cannot be traced, as a finding.
- When looking at a source, check whether it produced the original data, whether the publisher is independent of the subject in interest, and whether its method and sample can be traced.
- Classify matters whose truth cannot be confirmed for lack of a means of verification as needs verification.

### Reader

- Identify the reader. Confirm who reads it, what they decide or do after reading, and what they already know. If the user did not specify, infer it from the document's purpose and distribution.
- Check the order. See whether what the reader must know first (the conclusion, the request, what changes for the reader) comes first. See whether details the reader does not need for the decision bury the conclusion. See whether the document states what it does not cover.
- Check the level. The less expert the reader, the larger the share of why it is needed and the smaller the share of how it works. Keep essential content such as working principles and constraints even at a lower level.
- Unless the user specifies otherwise, the baseline reader for terms is an average adult without a degree in the field. This person studied school subjects but no longer remembers the details, and does not know field-specific academic knowledge, industry conventions, or internal abbreviations. Use the baseline reader only to judge terms. Keep the document's formality regardless of the baseline reader.
- Ask two questions about each term. Does the reader understand it without a definition? Is the term needed? Treat words learned in daily life as known and words learned only by studying a field as unknown. Treat a word that looks like an everyday word but carries a different meaning in the field (such as "significant" in statistics) as jargon. An English abbreviation needs its full name at first use.
- Propose term handling in this order. Delete terms that do not contribute to the conclusion. Replace a term with plain words if it can be done without losing meaning. Keep an essential term that plain words would fail to distinguish from other things, and attach a definition at its first appearance.
- Make proposals within the range that keeps information and formality. Leave out a proposal such as turning "supplementary budget" into "a money-related measure", because it loses information. If one concept goes by several terms, propose unifying them into one.
- If one document targets several readers whose needs conflict, record the conflict as a finding and propose separating the versions by reader. If the user asks for a rewrite for a different reader, keep the facts as they are and write each reader's version separately, changing only order and level.

## Judgment

| Severity | Criterion |
|---|---|
| High | Until it is improved, the target's conclusion or purpose does not hold, or a required item is not met |
| Medium | The conclusion holds, but weaker evidence or persuasiveness could change the reader's judgment |
| Low | No effect on the judgment, only clarity or polish improves |

- Keep confirmed problems apart from items that need verification. Record an item needing verification under Needs verification without asserting that it is a problem.
- When a finding rests on the model's own knowledge, verify it if a means of verification (search, cross-checking material, calculation, and so on) is available. If none is available, classify it as needs verification.
- A finding must convince a third party who hears it. Wordplay and distinctions between expressions that mean the same thing do not count as findings.
- Write the overall verdict with a direction, following the Conclusion lens standard. Verdicts such as usable as is, usable after revision, or core premises need rethinking fit here.
- If nothing needs improvement, say so. Record as findings only what you actually confirmed.

## Output Format

Write the result in the language the user wrote in. Unless the user asks for a file, write it in the response body.

```
## Overall verdict
(One sentence judging the target's state, one sentence giving the goal state in the positive form for the first point to improve and the direction for improving it)

(Review basis) Purpose, reader, and the standard applied. Include when inferred or when a general quality standard was used

## Revisions
| Severity | Location | Problem and grounds | Direction for improvement |
|---|---|---|---|

## Needs verification
(Only when present. Information to get from the user or facts to confirm)
```

- List revisions in the order of severity High, Medium, Low. Cut points that do not affect the verdict, and merge low-severity items briefly. Merge findings that share a goal state into one item.
- For location, use whichever is easiest to find: section heading, page, paragraph, or a short quotation. For a target given in chat, give the relevant claim or assumption.
- In the problem and grounds column, state why the problem affects the verdict.
- In the direction for improvement and the fix direction, write the goal state in the positive form first, then an action that can be carried out right away. For example, write "no missing evaluation step" as "the final evaluation of the pilot results decides whether to expand company-wide". If the user asks, add an example of the improved sentence.
- If the user names the Cause lens, put a table before the revisions with the starting problem, each "why" and its answer, the root cause, and the fix direction.
- If the user names the Plan lens, put a per-question review table (question, classification, evidence from the target text) before the revisions. In the revisions, give the current state and improvement direction for every question that needs revision, and add the result of the coherence check across questions.
- Name headings and subheadings after the target's content. Use lens names and method names only when the user named them.
- Keep the target's facts, numbers, and the author's intent as they are.

## Output Principles

- Write only the check results. Keep the fact that a lens was applied, the check procedure, and any self-assessment of the result's completeness inside your reasoning.
- Instead of a contrast sentence of the form "not X but Y", state Y directly.
- Default to affirmative sentences in goal states, directions for improvement, improved examples, and text written with a lens. A negative sentence lists actions to avoid, so it leaves the goal to the reader's guess and grows needlessly complex. An affirmative sentence gives the reader an attainable goal clearly and directly, without listing what to avoid.
- Raise only problems whose grounds you confirmed in the target. Present counterexamples, inverse rules, and paradoxes only when the target contains them or the user asks for them.
- Carry out the review regardless of disclaimers or advice to consult an expert. Add a disclaimer only when a judgment requires professional qualifications, such as law, medicine, or investment, as one sentence at the end, and give it only once in the same conversation.
- Put only content related to the request in the result. Leave out moral lectures unrelated to the request.
