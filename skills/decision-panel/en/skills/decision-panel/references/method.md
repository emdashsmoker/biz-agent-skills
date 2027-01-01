# Calculation and methodology

This document provides the input format, formulas, and output items of scripts/ahp_decision.py and the methodology of this skill. Read the input format when you write an input file, and read the formulas and output items when you interpret the output figures. Terms carry the same meaning as in the terms table of SKILL.md.

## Input format

The input file is one JSON object. A complete example is in assets/example-input.json.

| Item | Required | Content |
|---|---|---|
| `decision` | Optional | Decision question |
| `criteria` | Required | List of criteria. Enter `id` and `name` for each item, from 1 to 10 items |
| `alternatives` | Required | List of alternatives. Enter `id` and `name` for each item, from 2 to 10 items |
| `evaluators` | Required | List of evaluators. Enter 1 or more |
| `criteria_weights` | Optional | Criterion weights assigned by the user. Enter a number above 0 for the `id` of every criterion. The script scales them so that they sum to 1 |
| `cr_limit` | Optional | Consistency ratio limit. The default is 0.1, and `--cr-limit` in the command takes precedence over this item |

The items for one evaluator are as follows.

| Item | Required | Content |
|---|---|---|
| `id` | Required | Evaluator symbol |
| `perspective` | Optional | Perspective name |
| `criteria_judgments` | Conditional | List of pairwise comparison judgments between criteria. Enter it when there are 2 or more criteria and `criteria_weights` is absent |
| `alternative_judgments` | Required | Object that holds a list of pairwise comparison judgments between alternatives for each criterion `id` |

The items for one judgment are as follows.

| Item | Content |
|---|---|
| `a`, `b` | `id` of the two compared items |
| `favored` | `id` of the favored item. `equal` when the two items are equal |
| `intensity` | Degree to which the item is favored. An integer from 1 to 9 |
| `reason` | Reason for the judgment. Used for the record and the feedback round and excluded from the calculation |

- Enter every pair of the n compared items (n(n-1)/2 pairs) once.
- The script reports a missing pair, a duplicate pair, an intensity outside the range, and an `id` absent from the list as input errors.
- When you enter `criteria_weights`, omit `criteria_judgments`.

## Comparison scale

| Intensity | Expression | Meaning |
|---|---|---|
| 1 | Equal | The two items contribute to a similar degree |
| 3 | Slightly favored | Experience and judgment slightly prefer one item |
| 5 | Favored | Experience and judgment strongly prefer one item |
| 7 | Highly favored | One item is very strongly preferred |
| 9 | Extremely favored | One item is extremely preferred |
| 2, 4, 6, 8 | Intermediate | Midpoint between two adjacent intensities |

## Formulas

The script calculates in the order below.

1. (Pairwise comparison matrix) The judgments of one comparison form a matrix A with n rows and n columns. When item i is favored over item j with intensity k, a_ij is k and a_ji is 1/k. Diagonal elements are 1.
2. (Weights) The eigenvector for the largest eigenvalue λmax of matrix A is scaled to sum to 1 and used as the weights w. The power method finds the eigenvector.
3. (Consistency index) CI = (λmax - n) / (n - 1)
4. (Consistency ratio) CR = CI / RI. RI is the random index below, and CR is 0 when n is 2 or less.
5. (Aggregation of judgments) The matrices of the evaluators whose consistency ratio is at or below the limit are aggregated with the element-wise geometric mean, and the weights and the consistency ratio are found again from the aggregated matrix. When no evaluator is at or below the limit, the matrices of all evaluators are aggregated and Notices shows this.
6. (Consistency met) For each comparison, the script counts the evaluators whose consistency ratio is at or below the limit. Consistency is met when they are more than half of the evaluators in every comparison, and it is not met when even one comparison falls short. The criteria comparison is excluded from this check when the user assigned the weights or when there is one criterion.
7. (Overall score) The overall score of an alternative is the sum, over all criteria, of the criterion weight multiplied by the priority of the alternative on that criterion.
8. (Results by evaluator) The same calculation runs for each evaluator with that evaluator's judgments alone and gives the top rank by evaluator.

| n | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| RI | 0 | 0 | 0.58 | 0.90 | 1.12 | 1.24 | 1.32 | 1.41 | 1.45 | 1.49 |

## Robustness

Robustness shows whether the lead of the alternative with the overall top rank changes with the evaluator or the weights.

- (Evaluator agreement) The script prints the number of evaluators whose top rank is the same as the overall top rank.
- (Interval that keeps the top rank) For each criterion, the script prints the weight interval in which the overall top rank holds when the weight of that criterion changes from 0 to 1 and the weights of the other criteria are scaled in their original proportions. It also prints the alternatives that take the top rank outside the interval.
- (Evaluator weight range) The script prints the lowest and highest weight among the evaluators for each criterion.

The script marks a gray zone when one or more of the conditions below apply.

| Condition | Meaning |
|---|---|
| Tie for the overall top rank | The top rank does not settle on one alternative |
| Top ranks differ among evaluators | One or more evaluators rank a different alternative first |
| Top rank changes within the evaluator weight range | Applying one evaluator's criterion weight changes the overall top rank |
| Top rank changes with the weight calculation method | The eigenvector method and the row geometric mean method give different top ranks |

The gray zone conditions show cases where the top rank changes within the range of the evaluators' judgments. The size of an overall score varies with the number of alternatives, so the gray zone conditions are built on whether the top rank changes.

## Cross-check

The script checks the calculated results again with the methods below and prints them as the cross-check table.

| Cross-check item | Method |
|---|---|
| Weights sum to 1 | Difference between 1 and the sum of every weight vector |
| Largest difference between A·w and λ·w | Degree to which the eigenvector and the largest eigenvalue satisfy the eigenvalue equation |
| Reciprocal relation | Difference between a_ij × a_ji and 1 in every matrix |
| Overall scores sum to 1 | Difference between 1 and the sum of the overall scores of the alternatives |
| Interval that keeps the top rank | Difference between the interval found with equations and the interval found with a search that changes the weight in steps of 0.001 |
| Difference from the row geometric mean method | Largest difference from the overall scores recomputed with the row geometric mean method |

- `python scripts/ahp_decision.py --selftest` checks the calculation functions with inputs whose answers are known in advance (a fully consistent matrix, a matrix with 3 rows and 3 columns that has a formula for the largest eigenvalue, etc.). Run it after you modify the script or before the first run in a new environment.
- The difference from the row geometric mean method is a reference figure. When the two methods give different top ranks, the script marks a gray zone.

## Output items

| Output section | Content |
|---|---|
| Overall result | Rank and overall score of each alternative, the overall score difference between the top rank and the second rank, and whether consistency is met with the comparisons concerned when it is not |
| Criterion weights | Overall weight of each criterion and the weights by evaluator |
| Alternative priorities by criterion | Priorities of the alternatives on each criterion, found from the aggregated matrices |
| Results by evaluator | Perspective, top rank, and consistency ratios of each evaluator |
| Robustness | Evaluator agreement, interval that keeps the top rank, and whether a gray zone applies with the reasons |
| Cross-check | Figure and match status of each cross-check item |
| Notices | Evaluators whose consistency ratio exceeds the limit, pairs to re-examine, and changes to which judgments are aggregated |

- The result file set with `--out` stores all figures before they are formatted for the tables.
- The output file set with `--report` stores the same content as standard output. The first item of Overall result shows the decision question from the input file.
- `--decimals` sets the number of decimal places shown in the tables. The default is 3.
- The exit codes are 0 (calculation and cross-check completed), 2 (input error), and 3 (cross-check mismatch). When consistency is not met, the calculation is still complete, so Overall result shows it together with exit code 0.
- Pairs to re-examine are up to 3 pairs among the judgments of one evaluator, in descending order of difference from the ratio implied by the other judgments. Present them to that evaluator in the feedback round.

## Methodology

| Method applied | Reason |
|---|---|
| Pairwise comparison of criteria and alternatives, 9-point scale, eigenvector weights | AHP divides the elements of an evaluation into a hierarchy and uses pairwise comparison to measure relative importance and preference among alternatives on a ratio scale |
| Consistency ratio limit of 0.1 | This limit is in common use in AHP and can be changed with `cr_limit` in the input file or `--cr-limit` |
| Consistency met by more than half of the evaluators in each comparison, re-evaluation of a result in which it is not met | This prevents the judgments of a minority of evaluators, or judgments that conflict with one another, from deciding the adopted alternative. The threshold of more than half is set by this skill |
| Feedback rounds and re-evaluations repeated until consistency is met, with improved material in each re-evaluation | The consistency ratio shows how well the judgments of one evaluator agree with one another. Replacing only the evaluators on the same material can bring a result within the limit by chance, so the evaluation runs again on improved material. The conditions for ending the repetition are set by this skill |
| Aggregation with the element-wise geometric mean | A matrix aggregated with the geometric mean keeps the reciprocal relation of a pairwise comparison matrix |
| Choice of aggregating judgments | The evaluators make one decision together, so their judgments are aggregated first and the weights are calculated afterward |
| Merging of similar alternatives, re-evaluation after a change in the alternatives | Overall scores are the result of a relative comparison of all alternatives, so adding an alternative identical to an existing one can change the ranking among the other alternatives |
| Separation of the drafting session and the evaluators | The session that drafted the alternatives knows the drafting intent and can judge in favor of the alternatives it drafted |
| Varied order of presentation | The position in which an item is presented can affect the pairwise comparison judgments of a language model, and the effect grows as the difference between the compared items becomes smaller |
| Perspectives written around a standpoint | The effects on the standpoint, the costs and risks it bears, and what it wants to confirm give the evaluator a basis for judgment |
| Distinct perspective for each evaluator | When all evaluators judge from the same perspective, the effect of having several evaluators decreases |
| Feedback round for a gray zone | One feedback round checks again the results in which the evaluators' top ranks are split. When the difference of opinion remains, the difference is recorded |
