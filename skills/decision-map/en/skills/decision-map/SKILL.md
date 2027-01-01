---
name: decision-map
description: "Compares alternatives at a decision or idea selection point and adopts one on evidence. Records the decision question, criteria, and order of importance before evaluating alternatives, then checks facts, marks standings, compares sequentially, and writes the reasons for adoption and drawback responses to an md file. Supports both deriving new alternatives and comparing existing options. Decision mode (default) carries on follow-up work with the adopted alternative. Review mode presents strengths and drawbacks, an overall assessment, and a recommended alternative, then confirms the user's choice. Always use this skill when the user says '/decision-map', 'give me some options', 'compare options', 'which option is better', 'pick one for me', 'help me decide', 'write up why we chose this', 'decision record', 'brainstorm and pick one', or 'review mode', or when a choice among alternatives during other work affects the result. Simple factual questions and carrying out an existing decision are out of scope."
license: GPL-3.0-or-later with an output exception. Terms in LICENSE and NOTICE.md
---

# decision-map

> This English version was translated from the Korean original. It may behave differently from what the original intends.

At a decision point, compare several alternatives and adopt one according to the criteria. Write the alternatives, criteria, facts, and reasons for adoption in the decision record. This procedure serves decisions during LLM automation and is not meant for academic research or theoretical validation.

Finalize the criteria and the order of importance in advance, check the facts, mark the standings, and derive the adopted alternative according to the adoption rule. When a third party applies the adoption rule to the decision record, the same adopted alternative is derived. If a disagreement arises, compare the facts, the standings, and the order of importance to identify the item where the difference occurs.

## Terms

| Category | Term | Meaning |
|---|---|---|
| Question | Decision question | The subject of the decision. State the target of application, the purpose, and the object of choice in one sentence |
| Question | Adjustable element | A component of the difference between alternatives. Examples are the performer, the method, the timing, and the scale |
| Criteria | Required condition | The minimum requirement for adopting an alternative. Apply it to all alternatives |
| Criteria | Comparison criterion | The criterion for judging the standing between alternatives. Apply it after excluding the alternatives with a required condition that is not met |
| Criteria | Evaluation item | The item to fact-check for each criterion |
| Criteria | Basis for the criterion | The background for setting the criterion. Examples are the user's request, the purpose, regulations, and stakeholder impact |
| Criteria | Comparison rule | The condition for judging an alternative as leading and the tie range, for each evaluation item. Write it in a form such as "The fewest steps is leading, a difference within 1 step is tied" |
| Criteria | Tie range | The allowed limit of the difference between alternatives. If the difference is within the limit, treat the actual outcomes as the same level |
| Criteria | Order of importance | The order in which the comparison criteria are applied. Finalize it in Step 2 and apply it to the sequential comparison in Step 5 |
| Alternatives | Alternative | An answer to the decision question. Includes both new alternatives and existing options |
| Evaluation | Fact | The result of checking an evaluation item. It can be judged true or false, and its level of evidence is marked with the confirmation status |
| Evaluation | Evidence | The material that proves a fact. Examples are material that was read, execution results, and the user's explanation. For external material, state the publisher and the title of the material |
| Evaluation | Confirmation status | The level of evidence for a fact. Mark it as confirmed, inferred, assumed, or unconfirmed |
| Evaluation | Compliance | The evaluation result for a required condition. Mark it as met, not met, or to be confirmed |
| Evaluation | Standing | The evaluation result for a comparison criterion. Mark it as leading, tied, or trailing |
| Evaluation | Difference in outcome | The actual effect of the factual difference between alternatives. Write one sentence for each comparison criterion |
| Conclusion | Adoption rule | The rule for deriving the adopted alternative. It consists of the sequential comparison, tie-breaking, and drawback review in Step 5 |
| Conclusion | Adopted alternative | The result of applying the adoption rule. In review mode, present it as the recommended alternative and finalize it with the user's choice |
| Conclusion | Runner-up | The adoption result when the adopted alternative is excluded. Derive it by re-marking the standings of the other alternatives |
| Conclusion | Drawback response | The expected impact, mitigation method, and reason for acceptance for each criterion on which the adopted alternative is trailing |
| Conclusion | Conclusion change condition | The condition that changes the adopted alternative, the adopted alternative after the change, and the confirmation method. In the change condition, state the change factor, the basis for the size of the change, and the change threshold (the figure or condition at which the adopted alternative starts to change) |
| Conclusion | Decision strength | The degree to which the adopted alternative is kept when conditions change. Mark it as clear, conditional, or close |
| Execution | Sub-agent | A separate run that is isolated from the current conversation history. It is created with a sub-agent feature, a separate session, or similar |
| Execution | Parent session | The session that created the current sub-agent |
| Execution | Reverse-order comparison | Deriving the standings again with the alternatives and the criteria placed in reverse order. Carry it out in Step 6 |
| Record | Comparison table | The summary table of evaluation results by criterion and by alternative. Include it in the decision record |
| Record | Evidence table | The detailed content, confirmation status, and evidence for each fact in the comparison table. Place it below the comparison table |
| Record | Completion state | The state that the decision record and the result notice have reached at the end of a step. Apply it as the higher-level standard over the detailed instructions of each step |
| Record | Decision record | The full content from the decision question to the change history. Save it as an md file |
| Record | Result notice | The notice of the decision result. Present it to the user, and in review mode write it in the review mode presentation format |

## Modes

| Mode | Applicable condition | Wrap-up |
|---|---|---|
| Decision mode | Default | Finalize the adopted alternative and then carry on the follow-up work |
| Review mode | The user requests review mode, requests a comparison of alternatives, or states an intention to choose directly. Decisions in highly sensitive specialized areas such as medicine, law, and investment | Present the strengths and drawbacks of each alternative, the overall assessment, and the recommended alternative, and then confirm the user's choice |

- If the user requests a comparison of alternatives and also delegates the choice, apply decision mode.
- The two modes share the procedure and the decision record format. Keep using the existing decision record even if the mode changes.
- The scope of authority in decision mode is the choice of an alternative. In both modes, carry out high-risk follow-up work such as deletion, payment, contracts, external sending, and publication only after the user's approval.

## When to apply

Apply this procedure when the user asks for alternatives or for a choice. During other work, apply it when all of the conditions below are satisfied.

- Two or more alternatives are feasible.
- The direction of the follow-up work or the composition of the output changes depending on the alternative.
- The user's instructions, regulations, and existing decisions contain no answer.

For minor matters such as words and variable names, choose without a decision record.

## Procedure

Create the decision record in Step 1 and add the content of each step when the step ends. Save the criteria and the order of importance before Step 3 starts.

At each step, move to the next step when the decision record matches the completion state. If the detailed instructions have no applicable provision, select the handling method on the basis of the completion state.

### Step 1 Finalizing the decision question

(Completion state) The decision question contains the target of application, the purpose, and the object of choice. The terms, the scope, and the premises each have one interpretation. The method of the reverse-order comparison and the reason for it are stated in the decision record.

- (Sentence format) Write it as "For {target of application}, what should be selected as {object of choice} to {purpose}?".
- (Purpose) Identify the problem to solve and the beneficiaries from the request, the conversation history, and the provided material, and state them.
- (Definition) If a term has two or more interpretations, finalize one and state it.
- (Scope) State the target of application, the period of application, the finalized items, and the adjustable elements. Form the differences between alternatives within the adjustable elements.
- (Separation) State one object of choice in one decision question. Include the detailed composition of the implementation method in the adjustable elements. If there are two or more objects of choice and they can be changed independently, separate the decision records and process the preceding decision first.
- (Asking) If the evidence for the purpose or the scope is insufficient and the adopted alternative is expected to change depending on that content, combine the items to ask and ask the user once. If asking is impossible, finalize the content on the basis of its fit with the request and state it in the premises.

#### Finalizing the method of the reverse-order comparison

At the first decision of a task, finalize the method in the order below and apply it to the later decisions of the same task as well. When a sub-agent carries out the reverse-order comparison, the result can be checked independently of the existing standings.

1. (Checking for a creation tool) Check the current tool list for a tool that creates sub-agents or separate sessions. Whether creation is possible, and whether a sub-agent may create further sub-agents, varies with the environment settings, so decide from the tool list and the actual result of creation.
2. (Selecting the method) Apply the row of the table below that matches the current situation.

| Situation | A creation tool exists | No creation tool, or creation failed |
|---|---|---|
| A conversation in which the user can respond | Ask the user and finalize the method according to the answer | Carry it out in the current conversation |
| An automatic run in which the user cannot respond (scheduled run, non-interactive run, and so on) | Carry it out with a sub-agent | Carry it out in the current conversation |
| Running as a sub-agent that another session created | Carry it out with a further sub-agent | Carry it out by asking the parent session to create a sub-agent |

3. (Asking the user) In a conversation in which the user can respond, ask in the format below and start Step 2 after confirming the answer. If the user has already stated whether to use sub-agents, apply that statement. If there are items to ask about the purpose or the scope, combine them and ask once.

```
Please choose whether to use a sub-agent to check the standings again
- (Use) For each decision, 1 sub-agent checks the standings again, separately from the existing evaluation. Time and cost increase
- (Do not use) Check the standings again in the current conversation
```

4. (Instructions that require prior approval) If the user's instructions or the environment require prior approval to run sub-agents, create them after approval. In an automatic run, apply the approval stated in the request or in the user's instructions, and carry out the comparison in the current conversation if no approval is stated. When running as a sub-agent, ask the parent session to confirm the approval and create the sub-agent in one request.
5. (Stating the reason) State the finalized method and the reason in the re-examination section of the decision record.

### Step 2 Finalizing the criteria

(Completion state) The criteria, the order of importance, and the tie ranges are saved before the alternatives are evaluated. The basis for each criterion, the reason for the order, and the reason for setting each tie range are independent of the expected results of the alternatives, and the same content is derived when a third party applies them.

Finalize the criteria and the order of importance before evaluating the alternatives. Finalizing the criteria in advance applies the same conditions to all alternatives. Derive the criteria from the items below, regardless of whether the user has presented options.

#### Required conditions

Review the items below to set the required conditions, and state the basis for each criterion. Write the evaluation item in a form such as "whether operation is possible within a budget of KRW 2 million".

- The minimum level for achieving the purpose
- Laws, contracts, and internal regulations
- Constraints specified by the user
- Feasibility in terms of personnel, budget, period, and technology
- Manageability of risks after adoption

#### Comparison criteria

Set at least 3 and at most 5 comparison criteria, and write them according to the requirements below.

- (Basis for the criterion) State the background for setting the criterion, such as the user's request, the purpose, regulations, and stakeholder impact.
- (Evaluation item) Write it so that the facts can be checked. If the criterion is "ease of application", write the evaluation item in a form such as "number of steps to complete the application".
- (Comparison rule) State the condition for judging an alternative as leading and the tie range for each evaluation item. If the evaluation item is "number of steps to complete the application", write "The fewest steps is leading, a difference within 1 step is tied".
- (Tie range) Set it on the basis of the margin of error of the provided material, the unit of measurement, and whether the level of achieving the purpose changes, and state the reason for setting it. If a fact is expected to be a range with a lower limit and an upper limit, also specify the representative value for comparison, such as the midpoint or the minimum. If the evaluation item is qualitative, state the tie condition in a sentence.
- (Independence) Evaluate a separate fact for each criterion. If the evaluation items of two criteria correspond to the same fact, merge them into one criterion to prevent double counting.

#### Order of importance

Finalize the order of importance of the comparison criteria by applying the rules below in turn, and state the reason for the order in one sentence for each criterion.

1. If the user has specified an order, apply that order.
2. If no order is specified, classify the criteria by type into expected effect, risk, and input resources, and place them in that order. Comparing the expected effect first makes it possible to compare input resources at the same level of effect.
3. If two or more criteria are of the same type, place them in descending order of influence on achieving the purpose.

If a criterion, the order of importance, or a tie range is changed after the evaluation starts, state the change and the reason in the change history and re-evaluate all alternatives.

### Step 3 Composing the alternatives

(Completion state) All existing options are in the alternatives table. All alternatives are described at a similar length and at the same level of detail, so that differences in content are the evidence for judging the standings.

| Composition method | Applicable condition | Handling |
|---|---|---|
| New derivation | No existing options | Derive at least 3 and at most 4 alternatives. Keeping the current state and a combined alternative also count toward the number |
| Existing options | The user presents options | Evaluate all existing options and adopt from among them |
| Parallel | The user requests additional alternatives, or every existing option has a required condition that is not met | Evaluate the existing options and the new alternatives together, and mark the new alternatives as "additional alternative" |

#### New alternatives

- List the available choices for each adjustable element, and compose each alternative as a separate combination.
- Compose at least one of the alternatives with an approach separate from the other alternatives to widen the range of comparison.
- If keeping the current state is possible, include it in the alternatives to compare the gains and costs of change.
- If combining two methods can offset a drawback, write a combined alternative and check the cost and implementation method of the combined alternative separately.

#### Existing options

- State the name and content in the original wording. If the content is unclear, check it against the material or ask the user.
- If the options differ in their level of detail, supplement them to the same level and mark the supplemented content.
- If a new alternative or a combined alternative is more suitable than the existing options, state its name and the reason below the alternatives table as an additional proposal and inform the user in Step 7.

#### Common requirements

- Compose the alternatives so that they can replace one another. One alternative completes the answer to the decision question.
- Alternatives differ from one another in the content of at least one adjustable element. If the content of the adjustable elements is all the same, merge them into one alternative.
- Describe the implementation method on the premise that the plan is carried out normally, and state the enabling premises together with it. State past performance as a fact in Step 4.

### Step 4 Checking the facts

(Completion state) Every fact in the comparison table can be traced in the evidence table. Every fact is marked with a confirmation status (confirmed, inferred, assumed, unconfirmed).

Write the comparison table with the criteria in rows and the alternatives in columns. State one key fact in each cell of the comparison table. State the detailed facts, the calculation process, the confirmation status, and the evidence in the evidence table.

1. (Required conditions) Mark the compliance of each alternative as met, not met, or to be confirmed. If the fact is unconfirmed, mark it as to be confirmed. For any other confirmation status, mark it as met or not met.
   - If even one required condition is not met, classify the alternative as a not-met alternative, state the reason, and mark its cells for the comparison criteria as "excluded".
   - If no required condition is marked as not met and at least one is marked as to be confirmed, classify the alternative as a to-be-confirmed alternative and state the items to be confirmed. Apply the fact check for the comparison criteria to to-be-confirmed alternatives as well.
   - If all alternatives are not-met alternatives, compose additional alternatives with the parallel method and carry out Step 4 again once. If all additional alternatives are also not-met alternatives, inform the user of the conditions that are not met and ask whether to relax the conditions.
2. (Comparison criteria) Exclude the not-met alternatives, and apply the same evaluation items and the same research method to all of the alternatives left. State the facts in Step 4 and mark the standings in Step 5.
3. (Figures) Cite figures from measurement results, material that was read, and the user's explanation, and state the evidence. If a planned figure has no supporting material, set it directly and mark it as assumed. Perform calculations with code. If code execution is impossible, state the formula, calculate twice, and compare the results.
4. (Unconfirmed facts) Check them first with the tools of the execution environment. If a fact cannot be checked with the tools and is expected to affect the adopted alternative, ask the user. The time to ask is before Step 5 starts in decision mode, and when the result notice is presented in review mode. If there is no answer, keep the fact as unconfirmed and continue the procedure.

| Confirmation status | Applicable condition |
|---|---|
| Confirmed | Provable with material read directly, an execution result, the user's explanation, or the result of a calculation from such material |
| Inferred | A confirmed fact or common knowledge can be presented as evidence, and the reason for the derivation can be explained in one sentence. Estimated, projected, and target figures in material also belong here |
| Assumed | A planned figure is set directly because there is no supporting material, and the reason for setting it can be explained in one sentence |
| Unconfirmed | No evidence can be presented |

Apply the assumed status to planned figures of the implementation method, such as the scale of support, the unit price, and the schedule. Mark the performance of an alternative and external circumstances as unconfirmed if there is no evidence.

### Step 5 Deriving the adopted alternative

(Completion state) When a third party applies the adoption rule to the comparison table, the same adopted alternative and the same runner-up are derived. For both the adopted alternative and the runner-up, the decision record states either the evidence that the required conditions are met or the items to be confirmed.

1. (Marking the standings) For each comparison criterion, state the difference in outcome in one sentence and mark the standings. Include the to-be-confirmed alternatives in the marking and exclude the not-met alternatives.
   - If all differences between alternatives are within the tie range, mark all alternatives as tied. Apply the same rule regardless of the importance of the criterion.
   - If even one difference between alternatives exceeds the tie range, mark the top alternative as leading according to the comparison rule. Mark each of the other alternatives as leading if its difference from the top alternative is within the tie range, and as trailing if that difference exceeds the tie range.
   - If the facts of some alternatives are unconfirmed, mark those alternatives as trailing. If all differences between the other alternatives are within the tie range, mark the other alternatives as leading.
   - If the facts of all alternatives are unconfirmed, mark all alternatives as tied.
2. (Sequential comparison) Apply the comparison criteria one at a time in the order of importance, and when only one remaining alternative is left, select it as the provisional choice. State the remaining alternatives in the reasons for adoption for each criterion.
   - Include an alternative in the comparison if it meets all required conditions. If no alternative meets all required conditions, form the comparison from the to-be-confirmed alternatives.
   - If any of the remaining alternatives is leading, keep only the leading alternatives as the remaining alternatives and apply the next criterion.
   - If all remaining alternatives are tied, apply the next criterion to all of the remaining alternatives.
   - If all remaining alternatives are trailing, re-mark the standings between the remaining alternatives, apply that criterion again, and state the re-marked result in the reasons for adoption.
3. (Tie-breaking) If two or more remaining alternatives are left after all criteria are applied, compare the items below in turn to select the provisional choice, and state the reason for the tie in the reasons for adoption.
   - Compare the risk of changing to another alternative after adoption, and select the alternative with the lowest level.
   - If the change risk is the same, compare the degree of change from the current state, and select the alternative with the lowest level.
   - If the degree of change is also the same, ask the user in decision mode. In review mode, or if asking is impossible, apply the order of entry in the alternatives table and select the first of the remaining alternatives.
4. (Drawback review) Check the drawbacks of the provisional choice and the gains and losses of the runner-up to finalize the adopted alternative.
   - For each criterion on which the provisional choice is trailing, state the expected impact, the mitigation method, and the reason for acceptance in the drawback response. State the burdens common to all alternatives together with them.
   - The runner-up is the adoption result when the provisional choice is excluded. Re-mark the standings of the other alternatives and apply the sequential comparison and tie-breaking again. If all of the other alternatives are not-met alternatives, state the runner-up as "none". State the expected gain and the expected loss of changing to the runner-up in one sentence each.
   - If only the runner-up satisfies some content of the purpose or the user's request, quote that content in the reasons for adoption and finalize the runner-up as the adopted alternative. Make this change once.
   - If there is no such content, finalize the provisional choice as the adopted alternative. If the gain of the runner-up outweighs its loss in terms of achieving the purpose, mark the decision strength as close and inform the user of the gains and losses of the runner-up in Step 7.

### Step 6 Re-examination

(Completion state) If a condition change changes the adopted alternative, the conclusion change condition contains the change factor, the change threshold, the adopted alternative after the change, and the confirmation method. The same result is derived when a third party recalculates. The decision strength matches the applicable condition in the decision strength table.

1. (Reverse-order comparison) Write a new comparison table with the alternative columns and the criterion rows in reverse order, and derive the standings again from the same facts. Keep the order of importance as finalized in Step 2.
   - Carry it out with the method finalized in Step 1. If creation fails, switch to the method that the table in Step 1 gives for failed creation. State the method actually used and the reason in the decision record.
   - Give the sub-agent a request that contains the decision question, the criteria, the comparison rules, and the facts in reverse order, and receive the standings by criterion and by alternative with the evidence. When the request consists of these items only, the standings can be derived again independently of the existing standings. The sub-agent that received the request derives the standings directly.
   - To ask the parent session to create the sub-agent, save the request and the decision record as files and deliver the creation request as the final response of the current run, in the format of the creation request to the parent session. After the response arrives, continue from the comparison with the existing comparison table.
   - If the standings do not match the existing comparison table, check the evidence for the facts again and unify the standings into one. If the evidence cannot settle them, mark all alternatives as tied for that criterion. If the standings are corrected, apply the adoption rule again and state how this was handled in the re-examination.
2. (Condition change) Change the items below one at a time to the disadvantage of the adopted alternative, re-mark the compliance and the standings, and apply the adoption rule again. Reflect each change in all related alternatives. Apply a change in a common condition, such as the budget, the recruitment scale, or the schedule, to all alternatives.
   - Order of importance: Swap the order of the first comparison criterion and the second comparison criterion.
   - Tie range: Apply a reduction to half and an increase to double, each as a separate change made to all comparison criteria at once. If the tie range is 0 or a qualitative condition, keep the tie range of that criterion.
   - Facts: If the confirmation status is inferred, assumed, or unconfirmed, change that fact. Change the items to be confirmed and the premises of Step 1. If an enabling premise of the adopted alternative is not yet secured, change that premise. Change facts with the same evidence together. For an unconfirmed fact, mark the standings of that criterion to the disadvantage of the adopted alternative. For the size of the change, apply the numerical range of evidence such as the provided material and past performance. If there is no such range, change figures by 20% and apply the opposite content to other facts.
3. (Stating the results) If the adopted alternative changes, derive the change threshold and state it in the conclusion change condition. If the adopted alternative is kept, state only the names of those items in the re-examination, combined into one sentence.
4. (Marking the strength) Check the applicable conditions in the table below from the top, mark the first strength that applies, and state the reason.

| Decision strength | Applicable condition |
|---|---|
| Close | At least one of the following applies: adoption by tie-breaking, the gain of the runner-up outweighs its loss, the adopted alternative changed after the reverse-order comparison, the adopted alternative changes when the tie range is changed |
| Conditional | The adopted alternative changes when the order of importance or a fact is changed |
| Clear | The adopted alternative is kept after all condition changes |

### Step 7 Wrap-up

(Completion state) The result notice contains the adopted alternative, the reasons for adoption, the conclusion change conditions, and the items to be confirmed, so that the user can make follow-up judgments.

#### Common items

- Include the adopted alternative, the main reasons for adoption, the drawback response, the conclusion change conditions, the main assumptions, the items to be confirmed, the method of the reverse-order comparison and the reason for it, and the location of the decision record in the result notice. In the method of the reverse-order comparison, state whether a sub-agent was used. If there is an additional proposal, a reason for a tie, or a reason for a close decision, include it as well. If there are no conclusion change conditions or no items to be confirmed, state "none" and the reason.
- If the adopted alternative is changed, rewrite all of the reasons for adoption on the basis of the final adopted alternative.
- If a conclusion change condition actually occurs, reflect that fact in the comparison table and the evidence table, carry out the procedure again from Step 5, and inform the user of the result. If the adopted alternative changes, state it in the change history, and in review mode confirm the user's choice again.

#### Decision mode

1. Save the decision record.
2. Present the result notice to the user. Write the adopted alternative and the main reasons for adoption within three sentences, and write the other items as a list.
3. Carry out the follow-up work according to the implementation method of the adopted alternative. If the decision strength is conditional or close, start with the work to confirm the conclusion change conditions and with low-risk work.

#### Review mode

1. Save the decision record and present the result notice according to the review mode presentation format.
2. Confirm the user's choice.
3. State the chosen alternative and the reason for the choice in the decision record, and update the status and the adopted alternative. State the reason for the choice in the user's own words.
4. Carry out the follow-up work according to the implementation method of the chosen alternative.

## Decision record format

Name the file `decision-{YYYY-MM-DD}-{topic}.md` and use the date of writing for the date. Save it in the location specified by the user if there is one, and otherwise in the current working folder. If the file cannot be saved, present the same content in the conversation.

```
# {Topic}

- (Status) {one of in progress, awaiting user choice, adopted, changed}
- (Adopted alternative) {Name of the alternative. Before the user's choice, "undecided, the recommended alternative is {name of the alternative}"}
- (Decision strength) {one of clear, conditional, close, and the reason in one sentence}

## Decision question
{Decision question in one sentence}
- (Purpose) {Problem to solve and beneficiaries}
- (Definition)
  - {Term and meaning}
- (Scope of application) {Target of application and period of application}
- (Finalized items) {Content finalized in advance}
- (Adjustable elements) {Components of the difference between alternatives}
- (Premises)
  - {Items that could not be asked and the finalized content}

## Criteria
| Category | Criterion | Evaluation item | Comparison rule | Basis for the criterion | Reason for the order |
|---|---|---|---|---|---|
| Required | {Name of the criterion} | {Item for checking compliance} | Not applicable | {Basis for the criterion} | Not applicable |
| Comparison 1 | {Name of the criterion} | {Item to fact-check} | {Condition for judging as leading}, {tie range and reason for setting it} | {Basis for the criterion} | {Reason in one sentence} |

## Alternatives
| Alternative | Implementation method | Enabling premises | Category |
|---|---|---|---|
| {Name of the alternative} | {What is carried out} | {Conditions for the implementation method to hold} | {one of new alternative, existing option, additional alternative} |

- (Additional proposal) {Name and reason}

## Comparison
| Criterion | {Name of the alternative} | {Name of the alternative} | Difference in outcome |
|---|---|---|---|
| {Required condition} | {one of met, not met, to be confirmed}. {Key fact} | | Not applicable |
| {Comparison criterion} | {one of leading, tied, trailing, excluded}. {Key fact} | | {Effect in one sentence} |

### Evidence
| Criterion | Alternative | Detailed facts and calculation process | Confirmation status | Evidence |
|---|---|---|---|---|
| {Name of the criterion} | {Name of the alternative} | {Detailed facts}. {Calculation process} | {one of confirmed, inferred, assumed, unconfirmed} | {Evidence} |

## Reasons for adoption
| Criterion applied | Remaining alternatives | Reason |
|---|---|---|
| {Comparison criterion} | {Name of the alternative} | {Standings and result of re-marking the standings} |

- (Excluded) {Excluded alternative and the condition that is not met}
- (Tie-breaking) {Item compared and reason for the tie}
- (Adoption) {Last criterion applied and difference in outcome. If the runner-up is finalized as the adopted alternative, a quotation of the content it satisfies}

## Drawback response
| Drawback | Expected impact | Mitigation method | Reason for acceptance |
|---|---|---|---|
| {Criterion marked trailing or burden common to all alternatives} | {Expected impact} | {Mitigation method} | {Reason for acceptance} |

## Runner-up
- (Alternative) {Name of the alternative and the criteria on which it is trailing}
- (Gain from the change) {Expected gain in one sentence}
- (Loss from the change) {Expected loss in one sentence}

## Conclusion change conditions
| Change condition | Adopted alternative after the change | Confirmation method |
|---|---|---|
| {Change factor, basis for the size of the change, change threshold} | {Name of the alternative} | {Confirmation method} |

## Re-examination
- (Reverse-order comparison) {Carried out with a sub-agent or carried out in the current conversation, whether the results match, how a mismatch was handled}
- (Reason for the method) {User's choice, default for automatic runs, sub-agent created by the parent session, no creation tool, creation failed, no prior approval, and so on}
- (Condition change) {Names of the items that keep the adopted alternative. State the items that change the adopted alternative in the conclusion change conditions table}
- (Expert confirmation) {Item to confirm and who confirms it}

## User's choice
- (Chosen alternative) {Name of the alternative}
- (Reason for the choice) {The user's own words}

## Change history
| Date | Change | Reason |
|---|---|---|
| {Date} | {Change} | {Reason} |
```

- If one item has two or more pieces of content, add sub-items or table rows.
- If there is no applicable content, delete the item. In review mode before the user's choice, write "awaiting choice" in the user's choice item.
- If several alternatives have the same confirmation status and evidence in the evidence table, merge them into one row.
- Describe the reasons for adoption according to the facts and the criteria.
- State the content of the decision and its evidence in the decision record.

The table below is a writing example for a fictional case.

| Category | Item | Writing example |
|---|---|---|
| Question | Decision question | For in-house training applications, what should be selected as the intake method to shorten the time spent organizing the applicant list? |
| Criteria | Comparison criterion | Workload of organizing the list |
| Criteria | Evaluation item | Number of manual steps by the person in charge until the list is complete |
| Criteria | Comparison rule | The fewest steps is leading, a difference within 1 step is tied. With a difference of 1 step, the list is finalized on the same date |
| Evaluation | Survey form cell in the comparison table | Leading. 1 manual step |
| Evaluation | Survey form row in the evidence table | The detailed fact is list completion in 1 step, downloading the list. The confirmation status is confirmed. The evidence is the form test result |
| Evaluation | Difference in outcome | With the survey form, list finalized on the closing day. With email, list finalized on the next day |
| Conclusion | Drawback response | Form creation time required. Creation time reducible by copying an existing form. Accepted because creation is completed in one initial round |
| Conclusion | Conclusion change condition | Change to email intake if external instructors without an in-house account are added to the eligible applicants. Confirm with the list of eligible applicants |

## Review mode presentation format

Quote the leading facts from the comparison table as strengths and the trailing facts from the comparison table as drawbacks, in the original wording. Keep the number of strengths and drawbacks of each alternative equal to the number of leading and trailing marks in the comparison table.

```
## Comparison of alternatives
| Alternative | Strengths | Drawbacks | Overall assessment |
|---|---|---|---|
| {Name of the alternative} | {Leading facts} | {Trailing facts} | {Compliance with the required conditions and result of the sequential comparison} |

- (Order of importance) {Order of importance of the comparison criteria and reason for the order}

## Recommended alternative
- (Recommendation) {Name of the alternative and reason for the recommendation}
- (Drawback response)
  - {Drawback, expected impact, mitigation method}
- (Decision strength) {one of clear, conditional, close, and the reason}
- (Conclusion change conditions)
  - {Change condition and recommended alternative after the change}
- (Main assumptions)
  - {Content of the assumption and reason for setting it}
- (Additional information) {Additional proposal and reason for the tie}
- (Reverse-order comparison) {Carried out with a sub-agent or carried out in the current conversation, reason for the method, whether the results match}
- (Decision record) {Location of the decision record}

## Items to check before choosing
- {Assumptions in the conclusion change conditions, unconfirmed facts, items to be confirmed, expert confirmation items, confirmation method for each item}

## Request for a choice
Choose one of {names of the alternatives}, or request a change to the criteria, the order of importance, or the alternatives
```

## Creation request to the parent session

State all necessary content in the format below, so that the parent session can handle the request without having read this procedure. If files cannot be shared, state the whole content of the request in place of the file path.

```
[Sub-agent creation request]
This run asks the parent session to create 1 sub-agent to check the standings for "{decision question}" again.
The current state is waiting for the reverse-order comparison, and the decision and the remaining work continue after the response arrives.

- (Request) {full path of the request file}
- (Location for saving the response) {full path of the response file}

[How to handle this request]
1. If the user's instructions require prior approval to run sub-agents, tell the user the number and the purpose of the sub-agents and receive approval.
2. Create a new sub-agent and give it the whole content of the request or the file path. Give it the request and the location for saving the response.
3. Save the original response as it is in the location for saving the response.
4. Call the sub-agent that sent this request again and report that the response is saved. If it cannot be called again, the parent session reads {full path of SKILL.md} and {full path of the decision record} and continues from the comparison in the reverse-order comparison of Step 6.
5. If the sub-agent cannot be created or approval is not given, call the sub-agent that sent this request again, report the reason, and ask it to carry out the reverse-order comparison in its own conversation. If the parent session has a parent session of its own, pass this request on to that session first.

[Remaining work]
- {work to carry out after the response arrives}
```

## Explanation for third parties

If the user requests the reasons for the selection or explanatory material, write an explanation based on the decision record. Develop the explanation in this order: purpose, alternatives reviewed, criteria, reason for the order, reasons for adoption, reasons for not adopting the other alternatives, drawback response, conclusion change conditions. In review mode, finalize the explanation after the user's choice. Before the choice, write it on the basis of the recommended alternative and mark it as a draft.

- (Describing the standings) For each criterion, describe the standings, the difference in outcome, and the reason in sentences, and present figures such as cost, period, and number of steps together with their evidence.
- (Consistency with the record) Describe the criteria, facts, and comparison results in the decision record. When the explanation and the record match, a third party can compare and verify them.
- (Way of writing) Describe what was actually checked and compared. If asked about the participants in the evaluation and the tools used, answer truthfully.
- (Specified evaluation method) If a law, a contract, or an internal regulation specifies scoring on multiple criteria or expert evaluation, apply that method. The evaluator designated by the regulation gives the scores, and code performs the calculation. Provide the decision record as review material for the evaluator.

Write further explanations based on the corresponding item in the decision record.

| Topic of explanation | Corresponding item in the decision record |
|---|---|
| Reason for the composition of the alternatives | Adjustable elements, required conditions |
| Reason for setting the criteria | Basis for each criterion |
| Reason for the order of importance | Reason for the order for each criterion |
| Plan for responding to drawbacks | Expected impact, mitigation method, and reason for acceptance in the drawback response |
| Possibility of a change in the conclusion | Result of the reverse-order comparison, conclusion change conditions |

## Sentence writing criteria

The criteria below are recommended for the decision record, the result notice, the explanation, and follow-up documents. If the user specifies a writing style, apply the specified style first.

- (Short sentences) Compose one sentence with one subject, one predicate, and one message. Place each of who, when, where, what, why, and how at most once in one sentence. If there are two or more messages, split the sentence.
- (Subheadings) Write a subheading as the topic of the content below it, and use it once in one section. If the same subheading has two or more pieces of content, merge them into sub-items or a table.
- (Style) Write in concise bullet style with noun phrases or compact statements, and use a formal, written register. End a statement in a compact form such as "approval required", "review complete", or "reduction possible".
- (Names) Refer to a subject by its name. Replace placeholder nouns such as "thing", "part", and "aspect" with the name of the subject.
- (Modifiers) Prefer a noun phrase or a direct statement to a relative clause that modifies a noun. Describe a condition with a noun phrase, as in "in the absence of a signed agreement".
- (Grammar) Make the predicate agree with the subject, the object, and the adverbials. Omit articles, linking verbs, and predicates when restoring the omitted words gives a complete sentence with the intended meaning.
- (Notation) Write a series of words with commas or "and".

| Category | Before | After |
|---|---|---|
| Short sentences | Making the form takes time, but copying an existing form can cut that time, so this is accepted | Form creation time required. Creation time reducible by copying an existing form. Drawback accepted |
| Style | We've finished taking applications and we're sorting out the list now | Application intake complete. List organization in progress |
| Subheadings | "(Drawback response)" item repeated three times | Three rows in one "Drawback response" table |
| Names | Stops the thing where applications get left out | Prevention of missed applications |
| Modifiers | Errors that occur in the list that the person in charge types in directly | Manual entry errors in the list |

## Points to note

- (User's preferences) Reflect the user's preferences in the criteria or the order of importance, and write the facts in the comparison table according to the evidence.
- (Adding an alternative) If an alternative is added after the evaluation, carry out the procedure again from Step 4 with the same criteria.
- (Existing decisions) If there is a related decision record, reflect its finalized items and adopted alternative in the finalized items of this decision. If the content of the two decisions does not match, inform the user of the difference.
- (Sensitivity of specialized areas) Carry out decisions in highly sensitive specialized areas such as medicine, law, and investment in review mode, and state the expert confirmation items in the decision record. Determine the sensitivity by whether regulations or compliance requirements related to advice and judgment in the area apply.

## Checks before delivery

Read the decision record and the result notice, check the completion states from Step 1 to Step 7, and carry out again any step whose completion state is not satisfied. Check the items below as well.

- Does every comparison criterion have a comparison rule, a tie range, a reason for the order, and a difference in outcome?
- Does every criterion on which the adopted alternative is trailing have a reason for acceptance?
- In a conversation in which the user can respond, was the user asked before the evaluation started whether to use sub-agents, or was the user's earlier statement applied?
- Does the method of the reverse-order comparison stated in the decision record and the result notice match the method actually used?
- Do the contents of the decision record and the result notice match?
- Is every subheading used once in one section?
- Is every sentence written in concise bullet style with noun phrases or compact statements, and does it conform to the sentence writing criteria?
