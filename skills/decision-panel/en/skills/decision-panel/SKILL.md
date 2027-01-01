---
name: decision-panel
description: "Decision support skill. At each decision point, records alternatives in an MD file, evaluates them in the pairwise comparison format of AHP (Analytic Hierarchy Process), and keeps the adopted alternative and reasons. Drafts new alternatives or evaluates existing ones. Decision mode (default) adopts the overall top rank and continues the task. Review mode, on request, presents strengths, drawbacks, results, and a recommendation, and the user chooses. Recommends subagents as evaluators, asks the user first, and supports single-session evaluation. scripts/ahp_decision.py calculates and cross-checks the figures. See references/evaluators.md for evaluator setup and references/method.md for formulas and input format. Use when the user says '/decision-panel', 'choose with AHP', 'pick by pairwise comparison', 'have several evaluators compare these', 'have subagents judge options', or asks directly for a choice by AHP, pairwise comparison, or several evaluators. Excludes requests that supply a matrix for weights only."
license: GPL-3.0-or-later with an output exception. Terms in LICENSE and NOTICE.md
compatibility: "scripts/ahp_decision.py runs on Python 3.8 or later with the standard library only. Independent evaluation uses subagents or separate sessions. Environments that cannot create them use single-session evaluation."
---

# decision-panel

> This English version was translated from the Korean original. It may behave differently from what the original intends. The same applies to the files in references/, scripts/ and assets/.

> (Methodology notice) This skill adapts the pairwise comparison format of AHP (Analytic Hierarchy Process) as a decision method for LLM automation tasks. Its purpose is to adopt an alternative during a task and to record the reasons for adoption. AI models take the role of the evaluators, and the overall scores and consistency ratios are figures calculated from the judgments of AI models. It is not meant for academic research, theoretical validation or AHP studies based on expert surveys.

At each point in a task that needs a decision, write the alternatives in a decision record file (MD), evaluate them in the pairwise comparison format of AHP (Analytic Hierarchy Process), and decide the adopted alternative and the reasons. The evaluators compare the criteria and the alternatives two at a time. The script calculates the weights, consistency ratios, and overall scores from the evaluators' judgments. The decision record serves to check the reasons for adoption and to reproduce the calculated results.

## Terms

The terms below carry the same meaning in all files of this skill.

| Term | Meaning |
|---|---|
| Decision | The act of adopting one of two or more alternatives |
| Decision question | A question that states in one sentence what the decision settles |
| Alternative | An option that can be adopted for the decision question |
| Required condition | A condition an alternative must meet to be evaluated (user instruction, law, budget cap, deadline, etc.) |
| Interpreted condition | Content that affects the alternatives under evaluation or the adopted alternative, out of the conditions interpreted from the wording of the request and the matters this document leaves open that the model set and applied |
| Estimate | A fact that material has not confirmed and that is set on a stated basis. The basis of the estimate is entered with it |
| Unconfirmed | A fact with no basis for setting it |
| Representative value | The value marked for use in comparison in a fact given as a range or as two or more values |
| Criterion | An item on which the alternatives are compared to decide which is better |
| Evaluator | The party that submits pairwise comparison judgments. In an independent evaluation, one subagent. In a single-session evaluation, one perspective that the current session takes on |
| Perspective | The standpoint an evaluator represents. It is set according to the relation to the decision outcome |
| Pairwise comparison | A judgment that decides the favored item of two and the intensity (from 1 to 9) with which it is favored |
| Weight | The relative importance of a criterion. The weights of all criteria sum to 1 |
| Consistency ratio (CR) | The degree to which one evaluator's pairwise comparison judgments conflict with one another. The closer to 0, the more consistent the judgments |
| Consistency met | A state in which, in every comparison, more than half of the evaluators have a consistency ratio at or below the limit. When even one comparison falls short, consistency is not met. The script prints which applies |
| Overall score | The sum of the criterion weights multiplied by the alternative priorities on each criterion. The scores of all alternatives sum to 1 |
| Feedback round | A procedure that informs the evaluators of the calculated results and checks their judgments again |
| Re-evaluation | A procedure that runs the evaluation again after the alternatives, criteria, or facts are supplemented or revised |
| Gray zone | A state in which the lead of the alternative with the overall top rank changes with the evaluator or the weights. The script prints whether it applies and the reasons |
| Decision record | An MD file that holds the alternatives, evaluation results, and reasons for adoption of one decision |
| Subagent | A separate run that does not share the current conversation history. It is created with a subagent feature, a separate session, etc. |
| Parent session | The session that created the current subagent |

## When to apply

Treat a choice that meets all of the conditions below as a decision and apply the procedure. The cost of evaluation is proportional to the number of evaluators and comparisons, so apply the procedure to choices whose outcome has a large effect.

- Two or more alternatives can be adopted, and ranking them requires a comparison.
- The adopted outcome affects the direction of later outputs or the user's cost, schedule, or risk.
- Two or more alternatives remain after the user's instructions and the required conditions are applied.

Settle any other choice (notation, wording, etc.) without the decision procedure or a decision record, and continue the task. When the user asks to apply the procedure to a particular choice, apply it regardless of the conditions. Apply the same procedure to requests that draft new candidates and choose among them, such as idea selection, and register one candidate as one alternative.

## Modes

| Mode | When it applies | Who adopts | Content presented to the user |
|---|---|---|---|
| Decision mode | Default | The model (adopts the alternative with the overall top rank) | The adopted alternative and the location of the decision record |
| Review mode | The user asks to review the alternatives or to choose directly | The user | Strengths and drawbacks of each alternative, evaluation results, and the recommended alternative |

Switch the mode at the user's request and keep it until the user asks again. Examples of a review mode request are "review mode", "I will look at the alternatives and choose myself", and "show me the options with a recommendation".

### Decision mode

- Adopt the alternative with the overall top rank, complete the decision record, and continue the task according to the adopted alternative.
- Include only the result of applying the adopted alternative in the task output. Put the evaluation method, scores, and alternatives not adopted in the decision record. The reader of the output needs the result of the task, and the decision process can be checked in the decision record.
- When the user asks to include the decision process in the output, include the scope requested.
- In the result report, enter the decision question, the adopted alternative, and the location of the decision record on one line for each decision. For a decision in which a gray zone remains, enter the runner-up as well. Enter the evaluation method together with the reason it was set, so that the user can see in the result report whether subagents were used. Enter the scores in the decision record. For a decision in which the user also asked for the alternatives to be drafted, enter the names of the evaluated alternatives as well. When an unconfirmed fact could change the adopted alternative, enter the fact together with the changed result. Write the result report in the result report format for decision mode.
- In the result report, for each interpreted condition in the decision record that affects the alternatives under evaluation or the adopted alternative, enter the content of the condition, the alternatives whose compliance with it is in doubt, and the result if the condition changes. For a condition with no alternative in doubt, state that all alternatives meet it. When a change in the condition excludes an alternative, enter the result obtained by running the script on an input file that removes that alternative from the existing judgments. When one alternative remains, state that this alternative is adopted. When a new alternative or a new judgment is needed, state that the evaluation must be repeated. When there is a point that could change the compliance of an alternative excluded from evaluation, enter that point as well.
- (Switch to user confirmation) For a decision in which a gray zone remains after the feedback round and the adopted outcome is hard to reverse (external sending, spending, deletion of material, etc.), ask the user to choose in the presentation format for review mode. For a decision in which consistency is still not met after the re-evaluations end, ask the user to choose in the same format even when the adopted outcome can be reversed. In an environment where the user cannot respond, continue the task according to the recommended alternative, prepare the hard-to-reverse action up to the point just before it is carried out, and ask the user in the result report whether to carry it out. When you are running as a subagent, ask the parent session to put the question to the user. Carry out the action after the answer arrives. Treat a decision as reversible when, after the adopted outcome is applied, the user can restore the previous state without additional cost or the cooperation of a third party.

### Review mode

- Carry out the procedure through Step 6, present the alternatives and evaluation results in the presentation format for review mode, and receive the user's choice.
- Record the alternative the user chose as the adopted alternative. When the user's choice differs from the recommended alternative, record the reason the user gave as well.
- When the user asks to revise or add an alternative, repeat from Step 3.

## Procedure

For each decision, carry out Step 1 through Step 7 in order. Settle matters this document leaves open (output format, means of confirming facts, report wording, etc.) to suit the purpose of the decision and the user's request. When what you settled affects the alternatives under evaluation or the adopted alternative, enter it under the interpreted conditions in the decision record.

### Step 1 Define the decision question

Fixing the decision question first makes the criteria and the alternatives answer the same question.

- Write the decision question as a question in one sentence ("How should the weekly work report be written?", etc.).
- Find the purpose, required conditions, and scope of impact in the conversation history and the material provided, and write them down. The purpose is the state to reach through the decision. The scope of impact is the people, outputs, and follow-up work affected by the adopted outcome.
- Write each required condition as a sentence whose compliance can be checked ("Carry out with existing tools at no additional cost", etc.). Register conditions that the user stated or that the material provided confirms as required conditions. Enter conditions interpreted from the wording of the request under the interpreted conditions, separate from the required conditions. Under the interpreted conditions, enter the content that affects the alternatives under evaluation or the adopted alternative, out of the conditions interpreted from the wording of the request and the matters this document leaves open that the model set and applied. When a condition that is absent from the request and was not applied (a deadline, etc.) could change whether an alternative can be adopted, enter the condition and its result under the premises and risks of that alternative.
- When a purpose or required condition that affects the adopted alternative is unclear, in review mode gather the unclear items and ask the user about them at one time. In decision mode and in environments where the user cannot respond, apply the content that best fits the wording of the request and the material provided, and enter the applied content in the decision record. In review mode, enter the applied content and the results that change with it in the presentation as well.

#### Set the evaluation method

At the first decision of a task, set the evaluation method in the order below, and apply it to the later decisions of the same task as well. When subagents evaluate, the preferences of the session that drafted the alternatives stay separate from the judgments.

1. (Check for a creation tool) Look in the current tool list for a tool that creates subagents or separate sessions. Whether creation is possible, and whether a subagent may create further subagents, varies with the environment settings, so decide from the tool list and the actual result of creation.
2. (Choose the evaluation method) Apply the row of the table below that matches the current situation.

| Situation | A creation tool exists | No creation tool, or creation failed |
|---|---|---|
| A conversation in which the user can respond | Ask the user and set the method according to the answer | Single-session evaluation |
| An automatic run in which the user cannot respond (scheduled run, non-interactive run, etc.) | Independent evaluation with subagents | Single-session evaluation |
| Running as a subagent that another session created | Independent evaluation with further subagents | Independent evaluation by asking the parent session to create the evaluators |

3. (Ask the user) In a conversation in which the user can respond, ask in the format below and start Step 2 after you receive the answer. When the user has already stated whether to use subagents, apply that statement. When you also need to ask about the purpose or the required conditions, gather the questions and ask at one time.

```
Please choose whether to use subagents to evaluate the alternatives
- (Use) For each decision, {number of evaluators} subagents evaluate separately from the session that drafted the alternatives. Time and cost increase, and more runs can follow in feedback rounds or re-evaluations until consistency is met. You can set an upper limit on the number of feedback rounds and re-evaluations
- (Do not use) The current session takes on the perspectives one at a time in order
```

4. (Instructions that require prior approval) When the user's instructions or the environment require prior approval to run subagents, create them after you receive approval. In an automatic run, apply the approval written in the request or in the user's instructions, and set single-session evaluation when no approval is written. When you are running as a subagent, ask the parent session to confirm the approval and create the evaluators in one request.
5. (Enter the reason) Enter the evaluation method you set and the reason under the evaluation method in the decision record.

### Step 2 Set the criteria

Derive the criteria from the purpose before you draft or organize the alternatives. Criteria set after seeing the alternatives tend to be built in favor of a particular alternative. Apply the same method when you evaluate existing alternatives. When the user provided comparison items together with the alternatives, check that the criteria derived from the purpose reflect all of those comparison items.

- The recommended number of criteria is 3 to 5. The number of comparisons is n(n-1)/2 for n items and grows with the number of items.
- For each criterion, write a name and a definition in one sentence, and use the same direction for all criteria so that a higher degree is better ("cost" as "degree to which the cost burden is low", etc.).
- Set criteria whose meanings are distinct from one another and that can be applied to every alternative. Overlapping criteria count the same strength twice.
- State one measured quantity in the definition of a criterion, and state its boundary with adjacent criteria ("time burden" is the amount of time required, "ease of adoption" is the likelihood of continued use, etc.). When a definition joins two or more measured quantities, split the criterion or choose one measured quantity. When the scope included in the measured quantity could be read differently from one alternative to another, state the included scope in the definition ("discussion time" is the sum of time spent in meetings and time spent on written discussion, etc.). When you mention an adjacent criterion in a boundary, use the name of the measured quantity stated in the definition of that criterion. The evaluators judge according to the scope stated in the definition.
- When you derive criteria, consider the effect on achieving the purpose, feasibility, resources required, ease of reversal, and the like, and make them specific as criteria that fit the purpose of the decision.
- When the user stated matters that the user considers important, include them in the criteria.
- When the user directly assigns a weight to each criterion, enter the assigned weights in `criteria_weights` in the input file and omit the pairwise comparison between criteria. When the user assigns both the criteria and the weights, use the assigned criteria as the criteria and write a definition for each.

### Step 3 Organize the alternatives

- (New alternatives) Draft 2 to 5 alternatives with different approaches. When an alternative that keeps the current state meets the required conditions, include it as the baseline for comparison.
- (Existing alternatives) Register the options that the user provided or that already exist as alternatives. The registered alternatives are the ones to evaluate, and new alternatives are added when the user asks for them.
- (Description items) For each alternative, write the content, facts by criterion, strengths, drawbacks, and premises and risks. Use the same description items for every alternative, keep the length similar, and describe mainly confirmed facts, because the length of the description and evaluative wording affect the evaluators' judgments. Assign each fact to one criterion. In the strengths and drawbacks, summarize the advantages and disadvantages confirmed in the facts by criterion and the features that belong to no criterion.
- (Facts by criterion) For each criterion, enter the value of the measured quantity set by its definition for every alternative, in the same kind and the same unit. A judgment that compares values of different kinds (a measured value and a recommended value, etc.) reflects the difference in measurement method. When a value of the same kind cannot be obtained for some alternative, revise the definition of the criterion to a measured quantity that can be obtained for every alternative. When the value of the measured quantity is unconfirmed for some alternative, revise the definition of the criterion in the same way before the evaluation starts. A pair with an unconfirmed value is judged as equal, so it can conflict with the judgments on the other pairs and push the consistency ratio above the limit. For a criterion whose measured quantity cannot be obtained directly, enter observable facts that affect that value (number of characters, number of steps, etc.) as the same items for every alternative. Set one value for each assumption used in common when calculating the values of several alternatives (quantity, period, etc.) and apply it to every alternative. For a value given as a range and a value that splits into two or more by condition or subject, mark the representative value to use in comparison. When a value differs according to an interpreted condition, set the value with the interpreted condition applied as the representative value.
- (Basis of facts) In all description items of an alternative, enter the basis in parentheses with each fact except the facts the user provided. For a fact confirmed by material or by an execution result, enter the name of the source or the measurement conditions. Calculate values that need calculation with code and enter the formula. For a fact that material has not confirmed and whose value can be set on a stated basis, enter the mark "estimate" and the basis of the estimate. For a fact with no basis for setting a value, enter "unconfirmed". Enter measurement conditions or sources common to several facts once in the shared basis of the decision record, and enter the display name from the shared basis with each of those facts.
- (Merging of similar alternatives) Merge alternatives that share the same approach and differ only in wording into one. When a similar alternative is added, the ranking among the other alternatives can change.
- (Check of required conditions) Exclude an alternative that does not meet a required condition from the evaluation and record the reason. Apply a stated required condition with its wording and figures exactly as given. When the compliance of an excluded alternative could change depending on a point that the wording of the condition leaves open (whether an amount includes value-added tax, etc.), enter that point in the reason for exclusion and in the content presented to the user as well. AHP offsets a weakness on one criterion with a strength on another when it sums, so apply conditions that allow no offsetting before the evaluation. Keep an alternative whose compliance with an interpreted condition is in doubt in the evaluation, and enter the doubt under the premises and risks of that alternative. Excluding an alternative on an interpreted condition can leave out of the evaluation an alternative that the user could accept.
- (Check of the number of alternatives) When one alternative is left to evaluate, skip the evaluation and carry out Step 7. In decision mode, adopt that alternative. In review mode, present that alternative and the alternatives excluded from evaluation, and receive the user's choice. When no alternative is left to evaluate, check the required conditions and the alternatives with the user again.
- (Saving the record) Save the content of Step 1 through Step 3 as the decision record file, and then start the evaluation. Hand over the alternative descriptions saved before the evaluation to the evaluators exactly as written.

### Step 4 Evaluation

Read references/evaluators.md when you start Step 4. The file contains the method for deriving perspectives, the evaluation request, the response format, the creation request to the parent session, the feedback requests, and the single-session evaluation procedure.

| Evaluation method | When it applies | How to carry it out |
|---|---|---|
| Independent evaluation (recommended) | Step 1 set independent evaluation | Assign one subagent to each evaluator |
| Single-session evaluation | Step 1 set single-session evaluation | The current session takes on the perspectives one at a time in order |

- A session that drafted the alternatives tends to prefer a particular alternative when it evaluates its own drafts, so independent evaluation is recommended. An independent evaluator judges without receiving the drafting process or the preferences of the drafting session.
- (Create the evaluators) Create one subagent for each evaluator and hand over the evaluation request of that evaluator. When you set the method of asking the parent session, follow the creation request to the parent session in references/evaluators.md. When creation fails, switch to the method that the table in Step 1 gives for failed creation, and enter the reason for the switch in the decision record.
- The default is 3 evaluators, and each evaluator is assigned a different perspective. Set the perspectives according to the relation to the decision outcome (user of the adopted outcome, person in charge of executing the alternative, person who bears the cost and risk, etc.).
- Add the evaluation method and the evaluator setup to the decision record before the evaluation starts. Check that each perspective description contains all of the effects, the costs and risks it bears, and what it wants to confirm, and that each fact in the alternative descriptions except the facts the user provided carries the applicable mark among basis, estimate, and unconfirmed. Then write the evaluation requests.
- Give the evaluators the decision question, perspective, criteria, alternative descriptions, comparison method, and response format.
- For each pair, an evaluator responds with the favored item, the intensity (an integer from 1 to 9), and a reason in one sentence.
- Copy the evaluators' responses into the input file (JSON) exactly as received. When a judgment needs revision, check it again with the evaluator through the Step 6 feedback round.

### Step 5 Calculation

The script calculates all figures. An error in figures that a language model calculated directly is hard to detect from the text alone.

```
python scripts/ahp_decision.py --input <input file> --out <result file> --report <output file>
```

- The script path is written relative to this skill folder. Adjust the command to the Python command of the environment.
- Before the first run in a new environment, check the calculation functions with `python scripts/ahp_decision.py --selftest`.
- The input format, formulas, and output items are in references/method.md, and an input example is in assets/example-input.json. Read both files when you write an input file for the first time.
- The script prints Overall result, Criterion weights, Alternative priorities by criterion, Results by evaluator, Robustness, Cross-check, and Notices as Markdown tables. The output file set with `--report` stores the same content as standard output, and the first item of the output shows the decision question from the input file.
- Exit code 2 is an input error. Compare the location named in the error message with the evaluator's original response and correct any error made while copying the response. When the original response does not follow the format, request it again from that evaluator.
- Exit code 3 is a cross-check mismatch. Inform the user of the mismatched items and exclude that result from the basis for adoption.
- Copy a result into the decision record only when every item in the cross-check table reads "match".
- In an environment that cannot run code, give the user the content of the input file and the command, and proceed with the output that the user obtained by running the command. When the output cannot be obtained, omit the overall scores, describe the standing of the alternatives on each criterion, and ask the user to choose. When the user cannot respond, decide the adopted alternative on the basis of the standing on each criterion and write the reasons for adoption. Enter the fact that the calculation was not performed in the decision record as well.

### Step 6 Feedback round

When the script output meets a condition below, run a feedback round. When an evaluator revises a judgment, preserve the input file and result file from before the feedback round and repeat Step 5 with the revised judgments. When all evaluators keep their existing judgments, use the existing calculated results as the result of the feedback round. When both conditions apply, finish the feedback on consistency ratios that exceed the limit first, and check for a gray zone in a result in which consistency is met. The feedback requests are in references/evaluators.md. Handle evaluator comments before the feedback round. When handling the comments changes the set of alternatives or criteria, repeat from Step 4 and apply the feedback conditions to the output of the repeated evaluation.

| Condition | Who receives feedback | Content of the feedback | Number of rounds |
|---|---|---|---|
| Notices shows a consistency ratio that exceeds the limit | The evaluator concerned | Present the pairs to re-examine and the existing judgments, and request the judgments again | Repeat until consistency is met |
| Robustness shows "Gray zone: applies" | All evaluators | Present the top rank by evaluator and a summary of the reasons without identifying the evaluators, and ask them to keep or revise their judgments | One in each evaluation |

- A feedback round is a procedure that checks judgments again. Present the subject of re-examination and the summary of reasons in the feedback request, and let the evaluator decide the direction of the judgment. An evaluator may keep an existing judgment after re-examination.
- (Repeating for consistency ratios that exceed the limit) When Overall result still shows that consistency is not met after a feedback round and Notices lists fewer consistency ratios that exceed the limit than before the round, run another feedback round. From the second round on, request re-examination of the comparisons that the evaluator revised in the previous round and that still exceed the limit. Use a judgment that the evaluator re-examined and kept on the same material as a settled judgment.
- (Ending for consistency ratios that exceed the limit) When Overall result shows that consistency is met after a feedback round, end the feedback rounds. When the number of listed consistency ratios is the same or higher, or when no comparison remains to be re-examined, end the feedback rounds and carry out the re-evaluation for consistency not met below.
- The script excludes judgments whose consistency ratio still exceeds the limit after the feedback rounds end from the aggregation and shows this in Notices.
- When a gray zone remains after the feedback round, enter the reasons for the gray zone and the top rank by evaluator in the decision record and carry out Step 7. With one feedback round for a gray zone, an evaluator can check the reasons of the other evaluators and still keep the judgment that follows from its own perspective.
- When the user sets a number of feedback rounds or re-evaluations, apply it as the upper limit, and end the procedure concerned when the limit is reached.

#### Re-evaluation for consistency not met

A result in which consistency is not met comes from the judgments of a minority of evaluators or from judgments that conflict with one another, so repeat the re-evaluation until consistency is met. When the judgments of several evaluators conflict in the same comparison, the cause can lie in the definition of a criterion or in the facts of the alternatives, so improve the evaluation material first in each re-evaluation. A result obtained by replacing only the evaluators on the same material can come within the limit by chance, so apply the improvement of the material as the condition for a re-evaluation.

1. (Find the cause) Compare the reasons for the judgments in the comparison concerned and the evaluator comments with the definitions of the criteria and the facts of the alternatives. Look for a definition with two or more measured quantities, criteria whose measured quantities overlap, an unconfirmed fact, facts that differ in type or unit, etc. From the second re-evaluation on, also compare what the earlier re-evaluations improved, and look for the causes that remain.
2. (Improve the material) Revise the definitions and facts that are the cause according to the instructions in Step 2 and Step 3. When no cause remains to be improved, end the re-evaluations.
3. (Re-evaluate) Preserve the attached files of the previous evaluation and repeat from Step 4 with newly created evaluators. The new evaluators judge from the improved material without receiving the previous judgments. In a single-session evaluation, reread the improved evaluation requests and judge every pair anew. Apply the feedback conditions in Step 6 to the output of the re-evaluation as well.
4. (Repeat) When consistency is not met in the result after the feedback rounds end and Notices lists fewer consistency ratios that exceed the limit than in the final result of the previous evaluation, repeat from item 1. When the number is the same or higher, end the re-evaluations.
5. (Consistency still not met after the re-evaluations end) Exclude the overall scores from the basis for adoption, set the recommended alternative according to the standing confirmed in the facts by criterion, present the progress of each evaluation as well in the presentation format for review mode, and receive the user's choice between adopting an alternative and a further re-evaluation. When the user chooses a further re-evaluation, reflect what the user provided in the material and repeat from item 3. When the user cannot respond, adopt the recommended alternative and continue the task, enter in the result report that consistency is not met, and ask the user there whether to change the alternative or run a further re-evaluation. For a hard-to-reverse action, apply the method in the switch to user confirmation.

### Step 7 Adoption

- (Decision mode) Adopt the alternative with the overall top rank in a result in which consistency is met. When the conditions for the switch to user confirmation apply, receive the user's choice in the presentation format for review mode.
- (Review mode) Present the alternative with the overall top rank in a result in which consistency is met as the recommended alternative, and adopt the alternative the user chooses.
- Copy the entire content of the output file saved with `--report` into the Evaluation results section of the decision record exactly as it is. After copying, check that the decision question, alternative names, and overall scores in the decision record are the same as in the result file. Write the reasons for adoption on the basis of the standing on each criterion and the figures in the script output.
- When a gray zone applies, enter the reasons and the runner-up in the decision record. When a premise of the adopted alternative changes in later work, examine the runner-up again.
- When an alternative is added or revised after the evaluation, repeat from Step 3. When a criterion is added, also repeat from Step 3 to write the facts by criterion for the new criterion. When an alternative or a criterion is deleted, repeat from Step 4. Overall scores are the result of a relative comparison of all alternatives, so the ranking can change when the set of alternatives changes.
- Complete the decision record, and then continue the task according to the adopted alternative.

## Decision record format

Write one decision record file for each decision. The default location is the `decisions` folder in the working folder. When the user sets a location, save the file there. Compose the file name from a sequence number and a topic. Save attached files in the same folder under the same name with the suffixes in the table below (`01-report-format.md`, `01-report-format.input.json`, etc.). The attached files serve to compare the judgments and to reproduce the calculation. In an environment that cannot save files, print content in the same format in the conversation.

| Attached file | Suffix |
|---|---|
| Final input file, result file, output file | `.input.json`, `.result.json`, `.result.md` |
| Input file and result file from before each feedback round | In order of the rounds, `.round1.input.json`, `.round1.result.json`, `.round2.input.json`, etc. |
| Evaluation request and original response of each evaluator | `.request-E1.md`, `.response-E1.json`, etc. |
| Creation request to the parent session, request to call the evaluators again in a feedback round | `.spawn-request.md`, `.round1.feedback-spawn-request.md`, etc. |
| Feedback request and original responses | `.round1.feedback-request.md`, `.round1.feedback-response-E1.json`, etc. |
| Attached files of previous evaluations | In order of the evaluations, `.eval1`, `.eval2`, etc. added before the suffixes above (`.eval1.input.json`, `.eval1.response-E1.json`, etc.) |

```
# Decision record {decision question}

- (Recorded at) {date and time confirmed in the environment when the pre-evaluation record is saved}
- (Mode) {decision mode or review mode}
- (Evaluation method) {independent evaluation or single-session evaluation}, {number} evaluators
    + (Reason for the method) {user's choice, default for automatic runs, evaluators created by the parent session, no creation tool, creation failed, no prior approval, etc.}
- (Status) {one of before evaluation, adopted, awaiting user choice}

## Decision question
- (Question) {the question in one sentence}
- (Purpose) {state to reach through the decision}
- (Required conditions)
    + {one condition that an alternative must meet}
- (Interpreted conditions)
    + {one condition interpreted from the wording of the request, or one item the model set and applied}
- (Scope of impact) {people, outputs, and follow-up work affected by the adopted outcome}

## Criteria
| Symbol | Criterion | Definition |
|---|---|---|
| C1 | {name} | {definition in one sentence, in the direction where higher is better} |

- (Assigned weights) {weight of each criterion assigned by the user}

## Alternatives
- (Shared basis) {measurement conditions or sources that apply to several facts, with their display names ("measured" for the measurement environment and measurement data, etc.)}

### A1 {alternative name}
- (Content) {what to do and how}
- (Facts by criterion)
    + {criterion symbol} {value of the measured quantity} ({basis mark: one of source, display name in the shared basis, estimate, or unconfirmed. Mark the representative value when there are two or more values})
- (Strengths)
    + {one advantage confirmed in the facts by criterion, or one other feature}
- (Drawbacks)
    + {one disadvantage confirmed in the facts by criterion, or one other feature}
- (Premises and risks)
    + {one premise the alternative needs in order to hold, or one expected risk}
- (Additions after evaluation)
    + {one fact added after the evaluation, with its basis. The description saved before the evaluation stays as it is}

### Alternatives excluded from evaluation
- {alternative name}
    + (Unmet condition) {required condition the alternative did not meet}
    + (Point that could change) {point that the wording of the condition leaves open and that could change compliance}

## Evaluator setup
| Evaluator | Perspective | Perspective description |
|---|---|---|
| E1 | {perspective name} | {effects this standpoint gains, costs and risks it bears, and what it wants to confirm} |

## Evaluation results
{entire content of the output file}

## Adoption
- (Recommended alternative) {alternative recommended in a decision where the user was asked to choose, with the reason}
- (Adopted alternative) {symbol and name}
- (Reasons for adoption)
    + {one reason based on the standing on a criterion or on a figure in the script output}
- (Consistency) {met or not met. When not met, the comparisons concerned and the basis for adoption}
- (Gray zone) {does not apply or applies}
    + {reasons, top rank by evaluator, and whether the switch to user confirmation took place, one item for each. In review mode, state that the user chooses}
- (Runner-up) {symbol and name of the alternative with the overall second rank}
- (Feedback round)
    + {in a decision with a feedback round, for each round, who received feedback, the response of each evaluator, and what changed after the round, one item for each}
- (Previous evaluations)
    + {for each previous evaluation, one item with the reason for the re-evaluation, what was supplemented or revised, the number of consistency ratios that exceed the limit, and the overall top rank}
- (User choice) {alternative the user chose and the reason}

## Evaluator comments
- {comment submitted by an evaluator and how it was handled}

## Reproduction information
- (Input file) {file name}
- (Result file) {file name}
- (Output file) {file name}
- (Command) {folder in which the command was run and the full command}
```

Omit the whole item when it has no content. In the awaiting user choice status, enter every item except the adopted alternative, reasons for adoption, and user choice, and add these three items after the user chooses.

The recommended style for the decision record, the result report, and the review mode presentation is a concise bullet style with noun phrases or compact statements. When the evaluators and the user read each sentence with one meaning, the way of writing does not affect their judgments and choices. When the user sets a style, follow it.

- (Concise bullet style) Put the point after the bullet marker and write it as a noun phrase or a compact statement ("Shorter processing time", "Additional cost incurred", etc.). Use formal written vocabulary.
- (Item structure) Write one sentence in one item. When there are two or more points, split them into one sub-item for each.
- (Short sentences) Put one message in one sentence. State the actor, object, time, place, reason, and method once each in the sentence.
- (Names) Refer to a subject by its name ("the part that causes trouble" becomes "the duplicate entry step", etc.).
- (Modifiers) Prefer a noun phrase or a direct statement to a relative clause that modifies a noun ("a structure in which approval steps are duplicated" becomes "duplicate approval steps", etc.).
- (Grammar) For a sentence written as a noun phrase or a compact statement, check that restoring the omitted words gives a complete sentence with the intended meaning.

## Result report format for decision mode

Keep the result report separate from the sentences that announce the result of the task, and write it in the format below. Omit the whole item when it has no content.

```
- (Decision) {decision question}, adopted alternative {alternative name}, decision record {file location}
    + (Evaluation method) {independent evaluation with subagents or single-session evaluation}, {number} evaluators, {reason for the method}
    + (Re-evaluation) {number of re-evaluations and what was improved in a decision with a re-evaluation}
    + (Consistency not met) {the comparisons concerned and the basis for adoption in a decision where consistency is still not met after the re-evaluations end}
    + (Runner-up) {name of the alternative with the overall second rank in a decision where a gray zone remains}
    + (Evaluated alternatives) {names of the evaluated alternatives in a decision where the user also asked for the alternatives to be drafted}
- (Interpreted condition) {one condition that affects the alternatives under evaluation or the adopted alternative}
    + (Alternatives in doubt) {alternative names, or all alternatives meet the condition}
    + (Result if the condition changes) {whichever applies: the adopted alternative stays, another alternative is adopted, or re-evaluation is needed}
- (Unconfirmed fact) {one fact that could change the adopted alternative}
    + (Changed result) {result that changes depending on the fact}
- (Alternative excluded from evaluation) {alternative name}
    + (Point that could change) {point that the wording of the condition leaves open and that could change compliance}
- (Question to the user) {decision that needs the user's answer, action to carry out after the answer, and sentence that asks the user to choose}
```

## Presentation format for review mode

Omit the whole item when it has no content.

```
## Decision question
{the question in one sentence}

## Comparison of alternatives
| Rank | Alternative | Content | Strengths | Drawbacks | Overall score |
|---|---|---|---|---|---|

- (Alternative excluded from evaluation) {alternative name}
    + (Unmet condition) {required condition the alternative did not meet}
    + (Point that could change) {point that could change compliance}

## Evaluation summary
- (Evaluation method) {independent evaluation with subagents or single-session evaluation}, {number} evaluators, {reason for the method}
- (Consistency) {met or not met. When not met, enter the comparisons concerned and mark the overall scores as reference figures}
- (Re-evaluation) {in a decision with a re-evaluation, what was improved and the number of consistency ratios that exceed the limit for each evaluation}
- (Criterion weights) {overall weight of each criterion}
- (Top rank by evaluator) {alternative with the top rank for each perspective}
- (Gray zone) {does not apply, or the reasons}

## Recommended alternative
- (Recommendation) {symbol and name}
- (Reason) {description based on the standing on each criterion}
- (Conditions that change the recommendation) {alternative that takes the top rank outside the interval that keeps the top rank, and the criterion concerned}

## Points to confirm before choosing
- (Unconfirmed fact) {one fact that has not been confirmed}
    + (Changed result) {result that changes depending on the fact}
- (Interpreted condition) {one condition that was interpreted and applied}
    + (Alternatives in doubt) {alternative names, or all alternatives meet the condition}
    + (Result if the condition changes) {whichever applies: the recommended alternative stays, another alternative is recommended, or re-evaluation is needed}

- (Decision record) {file location}

{sentence that asks the user to choose an alternative}
```

Place the sentence that asks the user to choose an alternative on the last line of the presentation. For a decision in which consistency is still not met after the re-evaluations end, present a further re-evaluation as an option as well.

## Points to note

- (Meaning of the scores) An overall score is a figure from a relative comparison of alternatives within the same decision. Compare overall scores only among the alternatives of the same decision.
- (Direction of a judgment) Enter the symbol of the favored item in `favored` and the degree to which it is favored in `intensity`. When the two items are equal, enter 1 in `intensity` and `equal` in `favored`.
- (Comparison of two items) When there are 2 or fewer items to compare, the consistency ratio is always 0. In a comparison with 2 or fewer items, check the validity of a judgment through the reason the evaluator submitted.
- (Interpreting agreement among evaluators) Evaluators built on the same model can share a common bias. Use the agreement of all evaluators as a basis for adoption, and apply the check of required conditions and the conditions for the switch to user confirmation separately from whether they agree.
- (Fact checking) An evaluator's judgment rests on the alternative descriptions received. A factual error in an alternative description is carried into the overall scores as it is, so confirm the facts that affect adoption in Step 3.
- (Terminology) In outputs and decision records, use the word "decision" uniformly for the act of adopting one of two or more alternatives.

## Decisions for the user

The user decides the matters below. For matters the user has not decided, apply the defaults in this document.

- Whether to use review mode, and the final choice in review mode
- Whether to use subagents, and the number of evaluators
- Direct assignment of required conditions and criterion weights
- Final confirmation of a decision whose adopted outcome is hard to reverse
- Changes to the consistency ratio limit (default 0.1)
- Upper limits on the number of feedback rounds and re-evaluations (by default, repeat until consistency is met or an end condition applies, with one feedback round for a gray zone in each evaluation)

## Checks before delivery

- Are the decision question, purpose, and required conditions entered in the decision record?
- Were the criteria set before the alternatives were organized, and do their definitions share the same direction?
- Are the alternatives that did not meet a required condition recorded with the reason for exclusion?
- In a conversation in which the user can respond, was the user asked before the evaluation started whether to use subagents, or was the user's earlier statement applied?
- Were the evaluation method, the reason for the method, and the perspective of each evaluator entered in the decision record before the evaluation started?
- Is the evaluation method in the result report or the review mode presentation the same as the method actually carried out?
- Are the judgments in the input file the same as the evaluators' responses?
- Are the decision question, alternative names, and all figures in the decision record the same as in the result file of that decision, and does every item in the cross-check table read "match"?
- When the interpreted conditions in the decision record are checked one by one, does the content presented to the user include every condition that affects the alternatives under evaluation or the adopted alternative?
- When a consistency ratio exceeded the limit or a gray zone applied, was a feedback round run and its result recorded?
- For a result in which consistency is not met, were re-evaluations with improved material repeated until an end condition applied, and when consistency was still not met, was the alternative adopted by the user's choice or by the standing on each criterion?
- For a decision in which a gray zone remains, are the reasons and the runner-up entered?
- In an environment where the user cannot respond, when an action waits for the answer or consistency is not met in a decision, does the result report end with a question to the user?
- (Decision mode) Does the task output consist of the result of applying the adopted alternative, and does the result report include the adopted alternative and the location of the decision record?
- (Review mode) Were the strengths and drawbacks of each alternative, the evaluation results, and the recommended alternative presented, and is the alternative the user chose recorded as the adopted alternative?
- Does the reproduction information include the input file, result file, output file, and the command with the folder in which it was run?
