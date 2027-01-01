# Evaluator setup and evaluation requests

This document provides the evaluator setup, handover material, requests, creation request to the parent session, and response handling used in the Step 4 evaluation and the Step 6 feedback round. Terms carry the same meaning as in the terms table of SKILL.md.

## Setup principles

Set up the evaluators according to the principles below. The reasons for applying each principle are in the methodology section of references/method.md.

| Principle | How to apply | Reason |
|---|---|---|
| Separation of drafting and evaluation | Set up the session that drafted the alternatives and the evaluators as different runs | A language model tends to rate its own text higher than other text |
| Distinct perspectives | Assign a different perspective to each evaluator | Evaluators given the same role repeat the same judgments, so the effect of having several evaluators decreases |
| Perspectives written around a standpoint | Write the perspective in terms of the effects and burdens that arise from the decision outcome | No evidence has been confirmed that assigning a job title or career history raises the accuracy of judgment |
| Uniform handover material | Give every evaluator the same decision question, criteria, and alternative descriptions | Prevents differences in judgment that arise from differences in the handover material |
| Varied order of presentation | Arrange the criteria and alternatives in a different order for each evaluator | The position in which an item is presented affects the comparison judgments of a language model |

## Deriving perspectives

Set the perspectives according to the relation to the decision outcome. For each relation in the table below, find the specific party that has that relation in the decision at hand and set it as the perspective.

| Relation to the decision outcome | Standpoint represented | Examples of the specific party |
|---|---|---|
| Use | Users who use the adopted outcome or receive its effects | Readers of a report, service users, people in charge of follow-up work, etc. |
| Execution | People in charge of carrying out and maintaining the adopted alternative | Document authors, developers, operators, etc. |
| Burden | People who bear the cost, risk, and later responsibility | Budget owners, risk managers, approvers, etc. |
| Review | Reviewers with no stake who check the premises and facts in the alternative descriptions | External reviewers, etc. |

- With 3 evaluators, assign one evaluator each to the use, execution, and burden relations.
- When a relation does not exist in the decision at hand, assign the review relation to the evaluator of that relation.
- Separate the evaluators by relation even in a decision where one person holds several relations (personal work, etc.). The same person gives weight to different matters when using the outcome and when executing the alternative.
- When you add evaluators to a decision with a wide scope of impact, assign the review relation or divide one relation into parties with different interests (the use relation into internal users and external customers, etc.).
- With 2 evaluators, assign the use relation and the burden relation.

Write each perspective description according to the rules below.

- Describe in two or three sentences the effects the standpoint gains from the adopted outcome, the costs and risks it bears, and what it wants to confirm. Describe the effects as benefits that the adopted outcome brings to the standpoint (less work, access to information, etc.).
- Identify the standpoint by its relation to the decision outcome and the name of the specific party.
- Describe the standpoint alone in the perspective description. The evaluator decides any preference among the alternatives.
- Base the content of the perspective description on the purpose, required conditions, and scope of impact confirmed in Step 1.

## Handover material

The material given to an evaluator consists of the decision question, perspective, criteria, alternative descriptions, comparison method, and response format.

- Hand over the alternative descriptions exactly as saved in the decision record.
- Hand over the purpose, required conditions, and interpreted conditions in the exact sentences of the decision record as well.
- Hand over the name and definition of each criterion. Enter weights assigned by the user in the input file only. An evaluator who has not received the weights judges the alternatives separately on each criterion.
- Label the alternatives with a symbol (A1, A2, etc.) and a name, and use the same description items for every alternative.
- Exclude the conversation history, the preferences of the session that drafted the alternatives, and the responses of other evaluators from the handover material, because they can steer an evaluator's judgment toward a particular alternative.
- Rotate the order of the criteria and alternatives by one position for each evaluator. If evaluator 1 received A1, A2, A3, present A2, A3, A1 to evaluator 2. The list of pairs to compare follows the same order.
- When the environment can set the model of a subagent and the user allows it, assign the evaluators a model different from the one that drafted the alternatives. The better a model is at recognizing its own text, the more strongly it prefers that text.
- An evaluator judges on the basis of the material received. When a fact needed for a judgment is missing from the material, the evaluator submits the matter as a comment.

## Evaluation request

Fill the braces in the form below with the content of the decision at hand, and write one request for each evaluator. List every pair once in the list of pairs to compare.

```
[Role]
As an evaluator who represents the standpoint of {perspective name} in the decision below, compare the criteria and the alternatives two at a time.
Base your judgments on the standpoint in [Perspective description] and the facts stated in this request. The evaluator who received this request writes every judgment directly.

[Decision question]
{the question in one sentence}
- (Purpose) {state to reach through the decision}
- (Required conditions)
    + {one condition that an alternative must meet}
- (Interpreted conditions)
    + {one condition interpreted from the wording of the request, or one item the model set and applied}
- (Scope of impact) {people, outputs, and follow-up work affected by the adopted outcome}

[Perspective description]
{effects this standpoint gains from the adopted outcome, costs and risks it bears, and what it wants to confirm}

[Criteria]
{symbol} {name}. {definition}

[Alternatives]
- (Shared basis) {measurement conditions or sources that apply to several facts, with their display names ("measured" for the measurement environment and measurement data, etc.)}

{symbol} {name}
- (Content) {what to do and how}
- (Facts by criterion)
    + {criterion symbol} {value of the measured quantity} ({basis mark: one of source, display name in the shared basis, estimate, or unconfirmed. Mark the representative value when there are two or more values})
- (Strengths)
    + {one advantage confirmed in the facts by criterion, or one other feature}
- (Drawbacks)
    + {one disadvantage confirmed in the facts by criterion, or one other feature}
- (Premises and risks)
    + {one premise the alternative needs in order to hold, or one expected risk}

[Comparison method]
1. First work out the matters that this standpoint gives weight to. Use them in your judgments, and enter only the judgments in the response.
2. In criteria comparisons, decide which criterion is more important, from this standpoint, for achieving the purpose of the decision.
3. In alternative comparisons, decide which alternative is better on the one criterion in question. Keep the standing on other criteria separate from the judgment on that criterion. When the compliance of an alternative with a required condition or an interpreted condition is in doubt, still judge that alternative on that criterion in every pair, and enter the doubt in comments.
4. For each pair, decide the favored item (favored) and the intensity (intensity), and write the reason (reason) in one sentence. In the reason, state facts found in the criterion definitions, alternative descriptions, and perspective description of this request. When a fact needed for a judgment is missing from this request, judge with the facts in this request and enter the needed fact in comments.
5. Express the intensity as an integer from 1 to 9.
   1 equal, 3 slightly favored, 5 favored, 7 highly favored, 9 extremely favored. 2, 4, 6, and 8 are the midpoint between two adjacent intensities
   For facts given as figures, set the intensity by the size of the effect that the difference between the figures has on this standpoint. Within one criterion, set the intensity of the pair with the largest difference between the figures first, and set the intensity of each remaining pair at or below the intensity of the pairs with a larger difference. Pairs with similar differences may receive the same intensity.
6. When the two items are equal, enter 1 in intensity and "equal" in favored. Judge two items as equal even when their figures differ if the effect on this standpoint is the same.
7. When you compare three or more items, check the relations among your judgments. If X is favored over Y and Y is favored over Z, X is favored over Z, and the intensity between X and Z is at or above the larger of the two preceding intensities. If X and Y are equal, X and Y have the same result in their comparisons with Z, both in which side is favored and in intensity.
8. Base your judgments on facts whose values are stated in this request. Use a value marked as an estimate in the same way as a confirmed value. For a fact with two or more values, judge with the representative value. Judge a pair as equal in either of these cases: the value for the criterion is unconfirmed and no fact is available to decide which item is favored, or the favored item changes depending on an unconfirmed fact. Enter in comments any judgment that could change depending on an unconfirmed fact or on a value other than the representative value.

[Pairs to compare]
- Criteria comparison: ({symbol}, {symbol}), ({symbol}, {symbol})
- Alternative comparison for criterion {symbol}: ({symbol}, {symbol}), ({symbol}, {symbol})

[Response format]
Respond with one JSON object in the format below. Enter the symbols in a and b in the order given in [Pairs to compare]. In alternative_judgments, enter every criterion in [Pairs to compare] in the order given.
{
  "criteria_judgments": [
    {"a": "C1", "b": "C2", "favored": "C1", "intensity": 3, "reason": "reason in one sentence"}
  ],
  "alternative_judgments": {
    "C1": [
      {"a": "A1", "b": "A2", "favored": "A2", "intensity": 5, "reason": "reason in one sentence"}
    ]
  },
  "comments": ["one comment written as one sentence"]
}
In comments, enter alternatives whose compliance with a required condition or an interpreted condition is in doubt, criteria that count the same strength twice, facts needed for a judgment but missing from the material, and judgments that could change depending on an unconfirmed fact or on a value other than the representative value. When there is nothing to enter, enter an empty array [].
```

- In a decision where the user assigned the criterion weights, omit the content on criteria comparisons from [Role], [Comparison method], [Pairs to compare], and [Response format] in the request and write it for alternative comparisons.
- Omit the criteria comparison in a decision with one criterion as well.

## Creation request to the parent session

When you are running as a subagent and it is difficult to create evaluators directly, ask the parent session to create them. The session that drafted the alternatives and the evaluators stay separate, so the condition for an independent evaluation holds.

1. Write one evaluation request for each evaluator, save each as a request file, and save the decision record.
2. Write the request below, save it, and deliver it to the parent session as the final response of the current run. The parent session creates the evaluators after it receives the final response, so keep the decision in a waiting state until the evaluation responses arrive.
3. When the parent session reports that the evaluation responses are saved, read the response files and continue from response handling.
4. When the parent session reports that it cannot create the evaluators, switch the evaluation method to single-session evaluation, enter the reason for the switch in the decision record, and continue Step 4.

```
[Evaluator creation request]
This run asks the parent session to create {number} subagents to evaluate the alternatives for "{decision question}".
The current state is waiting for evaluation, and the decision and the remaining work continue after the evaluation responses arrive.

[Evaluators to create]
- {evaluator symbol}
    + (Evaluation request) {full path of the request file}
    + (Where to save the response) {full path of the response file}

[How to handle this request]
1. When the user's instructions require prior approval to run subagents, tell the user the number and the purpose of the subagents and receive approval.
2. Create one new subagent for each evaluator. Hand over the whole content of the evaluation request as it is, or hand over the path of the evaluation request file and have the evaluator read that file only. Hand over the evaluation request and the location for saving the response.
3. Save the original response of each evaluator as it is in the location for saving the response.
4. Call the subagent that sent this request again and report that the evaluation responses are saved. When it cannot be called again, the parent session reads {full path of SKILL.md} and {full path of the decision record} and continues from response handling.
5. When the evaluators cannot be created or approval is not given, call the subagent that sent this request again, report the reason, and ask it to continue with single-session evaluation. When the parent session has a parent session of its own, pass this request on to that session first.

[Remaining work]
- {work to carry out after the evaluation responses arrive}
```

- In an environment that cannot share files, write the whole content of the evaluation request in place of the file path and receive the original responses in the reply.
- Ask the parent session in the same way in a re-evaluation.
- In a feedback round, ask the parent session to call the existing evaluators again, and enter the paths of the feedback request and the feedback response files under [Evaluators to create]. Enter the paths of the initial evaluation request, the existing response, and the responses from earlier feedback rounds of each evaluator as well, so that they can be handed over to a new subagent when an existing evaluator cannot be called again.

## Response handling

- Save the evaluator's original response as a response file first. Add the evaluator symbol (`id`) and the perspective (`perspective`) to the evaluator's response and copy it into the `evaluators` list of the input file. `comments` is not used in the calculation, so the input file may include it.
- Keep the direction, intensity, and reason of each judgment the same as in the original response.
- When the script reports a missing pair, an intensity outside the range, or a symbol absent from the list as an input error, first compare the input with the original response and correct any error made while copying the response. When the error is in the original response, give that evaluator the error message and request that judgment again.
- Handle the comments submitted by the evaluators as shown below, and enter them under Evaluator comments in the decision record.

| Type of comment | Handling |
|---|---|
| Alternative whose compliance with a required condition or an interpreted condition is in doubt | For a required condition that the user stated or that material confirmed, check the facts, exclude any alternative that does not meet the condition, and repeat from Step 4. For an interpreted condition, keep the alternative in the evaluation and enter the doubt in the result report or in the "Points to confirm before choosing" section of the review mode presentation |
| Overlapping criteria | Check whether the two criteria count the same strength twice (the measured quantity is the same, the value of one criterion is determined by the value of the other, etc.). If they overlap, merge the criteria and repeat from Step 4 |
| Fact missing from the material | Confirm the fact and enter it in the additions after evaluation of the alternative concerned. Keep the description saved before the evaluation and the existing judgments. Enter a fact that cannot be confirmed as unconfirmed in the additions after evaluation. When a feedback condition applies and a feedback round runs, hand over the added facts that could change a judgment in [Added facts] of the feedback request. Enter an unconfirmed fact that could change the adopted alternative in the result report or in the "Points to confirm before choosing" section of the review mode presentation |
| Judgment that could change depending on an unconfirmed fact or on a value other than the representative value | When the fact can be confirmed, handle it in the same way as a fact missing from the material. When the adopted alternative could change, enter it in the result report or in the "Points to confirm before choosing" section of the review mode presentation |
| Proposal of a new alternative | In review mode, inform the user of the proposal. In decision mode, enter it in the decision record |

- Handle evaluator comments before the feedback round. When the handling changes the set of alternatives or criteria, preserve the attached files of the previous evaluation and repeat from Step 4.

## Feedback requests

In a feedback round, the evaluator must be able to see the original material and that evaluator's existing response. When the same subagent can be called again, send only the request below. When it cannot be called again, send a new subagent the initial evaluation request, the existing response and the responses from earlier feedback rounds of that evaluator, and the request below together.

Send the request below to an evaluator whose consistency ratio exceeds the limit.

```
[Re-examination request]
The judgments you submitted in {criteria comparison, or alternative comparison for criterion (symbol)} are inconsistent with one another.
Re-examine the judgments on the pairs below. If an existing judgment remains valid after re-examination, keep it.
Base each revised judgment on the facts stated in the initial request and in this request, and state the reason for the revision in reason.

[Pairs to re-examine]
- ({symbol}, {symbol}): existing judgment {favored item and intensity}. Relation implied by the other judgments {favored item and ratio}

[Added facts]
- {alternative symbol}: {fact confirmed and added after the evaluation, with its basis}

[Response format]
If you revise no judgment, respond with {"result": "keep"}.
If you revise a judgment, respond in the format below. When you revise a judgment in the criteria comparison, enter every pair of the criteria comparison in criteria_judgments. When you revise the alternative comparison for a criterion, enter every pair of that criterion in alternative_judgments. Omit any comparison you do not revise.
{
  "result": "revise",
  "criteria_judgments": [
    {"a": "C1", "b": "C2", "favored": "C1", "intensity": 3, "reason": "reason in one sentence"}
  ],
  "alternative_judgments": {
    "C1": [
      {"a": "A1", "b": "A2", "favored": "A2", "intensity": 5, "reason": "reason in one sentence"}
    ]
  }
}
```

When a gray zone applies, send the request below to all evaluators. Compose the summary of reasons from the alternative symbol and the sentences of the reasons, so that the evaluators examine the content of the reasons.

```
[Re-examination request]
The evaluators rank different alternatives first, or the top rank changes with the criterion weights.
Apply the [Perspective description] of the initial request as it is, and compare the summary of reasons below with the reasons in your existing response.
If a fact or reason that is not reflected in the favored item and intensity of an existing judgment changes the judgment of this standpoint, set the favored item or intensity of that judgment again. Keep all other judgments.

[Summary of reasons by top-ranked alternative]
- Reasons for ranking {alternative symbol} first: {summary of the reasons submitted by those evaluators}

[Added facts]
- {alternative symbol}: {fact confirmed and added after the evaluation, with its basis}

[Response format]
If you revise no judgment, respond with {"result": "keep"}.
If you revise a judgment, respond in the format below. When you revise a judgment in the criteria comparison, enter every pair of the criteria comparison in criteria_judgments. When you revise the alternative comparison for a criterion, enter every pair of that criterion in alternative_judgments. Omit any comparison you do not revise.
{
  "result": "revise",
  "criteria_judgments": [
    {"a": "C1", "b": "C2", "favored": "C1", "intensity": 3, "reason": "reason in one sentence"}
  ],
  "alternative_judgments": {
    "C1": [
      {"a": "A1", "b": "A2", "favored": "A2", "intensity": 5, "reason": "reason in one sentence"}
    ]
  }
}
```

- For each top-ranked alternative, extract the summary of reasons from the `reason` values of the evaluators who ranked it first, using the reasons of the criteria comparisons and alternative comparisons that caused the difference in top rank among the evaluators. Limit the summary to 3 reasons for each alternative, and merge reasons with the same content into one.
- Write the extracted reasons with alternative symbols, criterion names, and facts from the request. Replace perspective names and expressions that reveal a standpoint with statements of fact. The evaluators then check their judgments again on the content of the reasons, regardless of their source.
- Enter [Added facts] in the two requests when the facts added after the evaluation include a fact that could change a judgment. When there is no such fact, omit the whole section.
- Judgments that an evaluator submits again replace all existing judgments of that comparison.

## Single-session evaluation

For a decision in which Step 1 of SKILL.md set single-session evaluation, the current session performs the role of the evaluators. The session that drafted the alternatives also performs the evaluation, so follow the order below to keep the judgments of each perspective separate.

1. Set the perspectives and perspective descriptions in the same way as for an independent evaluation, and enter them in the decision record.
2. Write an evaluation request for each perspective. Apply the rotation of the order of presentation in the same way.
3. Reread the whole request of one perspective from beginning to end, and judge every pair on the basis of the content stated in that request alone.
4. Save the response of that perspective as a response file, and only then start reading the request of the next perspective. Save a separate response file for each perspective, and include the response of one perspective only in each save operation. Reading the request, judging, and saving as one unit for each perspective separates the judgments of the previous perspective from those of the next.
5. After you save the responses of all perspectives, run the script. See the weights and overall scores for the first time in the script output. After you see the calculated results, revise judgments only when a feedback condition applies and only through the procedure of the feedback request.
6. In the feedback round as well, for each perspective reread the whole initial request, the existing response and the responses from earlier feedback rounds, and the feedback request before you write the response, save it separately, and then move to the next perspective. Save the response in the response format of the feedback request.
7. Enter single-session evaluation and the reason for the method under the evaluation method in the decision record.

In a single-session evaluation, apply the conditions for the switch to user confirmation, the re-evaluation for consistency not met, and the handling of a gray zone in the same way as in an independent evaluation.
