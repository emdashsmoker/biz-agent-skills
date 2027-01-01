#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Em Dash Smoker
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU General Public License for more details.
"""AHP decision calculation and cross-check script.

Reads the pairwise comparison judgments of each evaluator, calculates criterion weights,
consistency ratios, overall scores of the alternatives, and the robustness of the top rank,
and checks the calculated results again with different formulas.

Usage:
    python ahp_decision.py --input decision.json [--out result.json]
                           [--report result.md] [--cr-limit 0.1] [--decimals 3]
    python ahp_decision.py --selftest

Exit codes:
    0 calculation and cross-check completed
    2 input error (cause and remedy printed to stderr)
    3 cross-check mismatch (mismatched items printed to stdout in the cross-check table
      and to stderr)

Uses the standard library only. Runs on Python 3.8 or later.
"""

import argparse
import json
import math
import sys
from itertools import combinations

# Random index. Mean consistency index of random reciprocal matrices for n compared items.
RANDOM_INDEX = {1: 0.0, 2: 0.0, 3: 0.58, 4: 0.90, 5: 1.12,
                6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45, 10: 1.49}
MAX_ITEMS = max(RANDOM_INDEX)
MIN_ALTERNATIVES = 2
MIN_INTENSITY = 1
MAX_INTENSITY = 9
DEFAULT_CR_LIMIT = 0.1
DEFAULT_DECIMALS = 3
EQUAL_LABELS = (None, "", "equal")

POWER_TOLERANCE = 1e-13
POWER_MAX_ITERATIONS = 100000
RESIDUAL_TOLERANCE = 1e-8
SUM_TOLERANCE = 1e-9
TIE_TOLERANCE = 1e-9
SCAN_STEP = 0.001
SCAN_TOLERANCE = 2 * SCAN_STEP
INCONSISTENT_PAIRS_SHOWN = 3

EXIT_OK = 0
EXIT_INPUT_ERROR = 2
EXIT_CHECK_FAILED = 3


class InputError(Exception):
    """Raised when the format or a value of the input file fails the calculation conditions."""


# ---------------------------------------------------------------------------
# Input validation
# ---------------------------------------------------------------------------

def read_items(data, key, minimum):
    """Read the list of criteria or alternatives as [(id, name)]."""
    items = data.get(key)
    if not isinstance(items, list) or len(items) < minimum:
        raise InputError(f"'{key}' must be a list with a minimum length of {minimum}")
    if len(items) > MAX_ITEMS:
        raise InputError(
            f"'{key}' has {len(items)} items. The random index is defined for up to {MAX_ITEMS} "
            "items. Reduce the list to that number or fewer, or divide it into upper-level and "
            "lower-level items and calculate level by level")
    pairs = []
    for item in items:
        if not isinstance(item, dict) or "id" not in item:
            raise InputError(f"each item in '{key}' must be an object with id and name")
        pairs.append((str(item["id"]), str(item.get("name", item["id"]))))
    ids = [item_id for item_id, _ in pairs]
    if len(set(ids)) != len(ids):
        raise InputError(f"duplicate id in '{key}': {ids}")
    return pairs


def build_matrix(ids, judgments, where):
    """Build a reciprocal matrix from a list of pairwise comparison judgments.

    One judgment consists of {"a", "b", "favored", "intensity"}. Taking the favored item and
    the intensity as separate values prevents the direction errors that occur when reciprocals
    are entered by hand.
    """
    size = len(ids)
    index = {item_id: position for position, item_id in enumerate(ids)}
    matrix = [[1.0] * size for _ in range(size)]
    expected = {frozenset(pair) for pair in combinations(ids, 2)}
    seen = set()
    if not isinstance(judgments, list):
        raise InputError(f"{where}: the list of judgments is missing")
    for judgment in judgments:
        if not isinstance(judgment, dict):
            raise InputError(f"{where}: a judgment must be an object")
        first, second = str(judgment.get("a")), str(judgment.get("b"))
        if first not in index or second not in index or first == second:
            raise InputError(
                f"{where}: the compared items '{first}' and '{second}' do not match the list")
        pair = frozenset((first, second))
        if pair in seen:
            raise InputError(f"{where}: duplicate judgment for the pair ({first}, {second})")
        seen.add(pair)
        intensity = judgment.get("intensity")
        if isinstance(intensity, bool) or not isinstance(intensity, int) \
                or not MIN_INTENSITY <= intensity <= MAX_INTENSITY:
            raise InputError(
                f"{where}: intensity for the pair ({first}, {second}) must be "
                f"an integer from {MIN_INTENSITY} to {MAX_INTENSITY}")
        favored = judgment.get("favored")
        if intensity == MIN_INTENSITY and favored in EQUAL_LABELS:
            continue
        if favored not in (first, second):
            raise InputError(
                f"{where}: favored for the pair ({first}, {second}) must be one of the two items "
                f"('equal' is allowed only when intensity is {MIN_INTENSITY})")
        winner = index[str(favored)]
        loser = index[second if favored == first else first]
        matrix[winner][loser] = float(intensity)
        matrix[loser][winner] = 1.0 / intensity
    missing = expected - seen
    if missing:
        names = ", ".join("(" + ", ".join(sorted(pair)) + ")"
                          for pair in sorted(missing, key=sorted))
        raise InputError(f"{where}: judgments are missing for these pairs: {names}")
    return matrix


def read_fixed_weights(data, criteria_ids):
    """Read the criterion weights assigned by the user and scale them so that they sum to 1."""
    fixed = data.get("criteria_weights")
    if fixed is None:
        return None
    if not isinstance(fixed, dict) or set(map(str, fixed)) != set(criteria_ids):
        raise InputError("'criteria_weights' must assign one weight to every criterion id")
    values = []
    for criterion in criteria_ids:
        value = fixed[criterion]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
            raise InputError(
                f"the value of '{criterion}' in 'criteria_weights' must be a number above 0")
        values.append(float(value))
    total = sum(values)
    return [value / total for value in values]


# ---------------------------------------------------------------------------
# Matrix calculation
# ---------------------------------------------------------------------------

def principal_eigen(matrix):
    """Find the largest eigenvalue and the eigenvector that sums to 1 with the power method.

    All elements of a pairwise comparison matrix are positive, so the power method converges
    to the largest eigenvalue.
    """
    size = len(matrix)
    weights = [1.0 / size] * size
    eigenvalue = float(size)
    for _ in range(POWER_MAX_ITERATIONS):
        product = [sum(row[column] * weights[column] for column in range(size))
                   for row in matrix]
        eigenvalue = sum(product)
        updated = [value / eigenvalue for value in product]
        change = max(abs(new - old) for new, old in zip(updated, weights))
        weights = updated
        if change < POWER_TOLERANCE:
            break
    return weights, eigenvalue


def row_geometric_mean(matrix):
    """Find weights with the row geometric mean method.

    Used to check the eigenvector method results with a different formula.
    """
    means = [math.exp(sum(math.log(value) for value in row) / len(row)) for row in matrix]
    total = sum(means)
    return [value / total for value in means]


def consistency(eigenvalue, size):
    """Find the consistency index (CI) and the consistency ratio (CR).

    Both are always 0 for 2 or fewer items.
    """
    if size <= 2:
        return 0.0, 0.0
    index = max(0.0, (eigenvalue - size) / (size - 1))
    return index, index / RANDOM_INDEX[size]


def eigen_residual(matrix, weights, eigenvalue):
    """Find the largest difference between A·w and λ·w.

    Used to check whether the eigenvector calculation converged.
    """
    size = len(matrix)
    return max(abs(sum(matrix[row][column] * weights[column] for column in range(size))
                   - eigenvalue * weights[row]) for row in range(size))


def reciprocal_error(matrix):
    """Find the largest difference between a_ij × a_ji and 1."""
    size = len(matrix)
    return max((abs(matrix[row][column] * matrix[column][row] - 1.0)
                for row in range(size) for column in range(size)), default=0.0)


def analyze_matrix(matrix):
    """Find the weights, consistency, and cross-check figures of one matrix."""
    weights, eigenvalue = principal_eigen(matrix)
    index, ratio = consistency(eigenvalue, len(matrix))
    return {
        "weights": weights,
        "lambda_max": eigenvalue,
        "ci": index,
        "cr": ratio,
        "residual": eigen_residual(matrix, weights, eigenvalue),
        "reciprocal_error": reciprocal_error(matrix),
        "rgm_weights": row_geometric_mean(matrix),
    }


def geometric_mean_matrix(matrices):
    """Aggregate the matrices of several evaluators with the element-wise geometric mean.

    The aggregated matrix keeps the reciprocal relation.
    """
    size = len(matrices[0])
    count = len(matrices)
    return [[math.exp(sum(math.log(matrix[row][column]) for matrix in matrices) / count)
             for column in range(size)] for row in range(size)]


def inconsistent_pairs(matrix, weights, ids):
    """Find the pairs in descending order of difference from the other judgments.

    Used to present the pairs to re-examine in a feedback round.
    """
    found = []
    for row, column in combinations(range(len(ids)), 2):
        implied = weights[row] / weights[column]
        deviation = abs(math.log(matrix[row][column] / implied))
        found.append({"a": ids[row], "b": ids[column],
                      "judgment": matrix[row][column], "implied": implied,
                      "deviation": deviation})
    found.sort(key=lambda pair: pair["deviation"], reverse=True)
    return found[:INCONSISTENT_PAIRS_SHOWN]


def describe_ratio(first, second, ratio):
    """Write a ratio as the favored item and a multiple.

    The format can be copied into a feedback request as it is.
    """
    if ratio >= 1.0:
        return f"{first} favored by {ratio:.3g}"
    return f"{second} favored by {1.0 / ratio:.3g}"


def unmet_comparisons(comparisons, evaluator_count):
    """Find the comparisons in which half or fewer of the evaluators are within the limit.

    Used to identify, before adoption, results calculated from the judgments of a minority of
    evaluators or from conflicting judgments.
    """
    return [{"comparison": label, "consistent_evaluators": consistent}
            for label, consistent in comparisons if consistent * 2 <= evaluator_count]


# ---------------------------------------------------------------------------
# Synthesis and robustness
# ---------------------------------------------------------------------------

def synthesize(criteria_weights, local_priorities):
    """Find the overall score of each alternative.

    The formula is Σ(criterion weight × priority of the alternative on that criterion).
    """
    count = len(local_priorities[0])
    return [sum(weight * priorities[position]
                for weight, priorities in zip(criteria_weights, local_priorities))
            for position in range(count)]


def top_positions(scores):
    """Find the positions of the alternatives tied with the highest score."""
    best = max(scores)
    return [position for position, score in enumerate(scores)
            if best - score <= TIE_TOLERANCE]


def ranking(scores):
    """Find the positions in descending order of score. Ties keep the input order."""
    return sorted(range(len(scores)), key=lambda position: -scores[position])


def shifted_scores(weights, local_priorities, criterion, value):
    """Find the overall scores with one weight set to value and the rest scaled in proportion."""
    rest = 1.0 - weights[criterion]
    adjusted = [value if position == criterion else weight * (1.0 - value) / rest
                for position, weight in enumerate(weights)]
    return synthesize(adjusted, local_priorities)


def keep_interval(weights, local_priorities, criterion, top):
    """Find analytically the criterion weight interval that keeps the top rank.

    The overall score is a linear expression of the weight, so an equation gives the point where
    the score of the top-ranked alternative equals the score of another alternative. The function
    also returns the positions of the alternatives that take the top rank at both ends of the
    interval. When an end of the interval is 0 or 1, the top rank holds in that direction and the
    function returns None for that end.
    """
    weight = weights[criterion]
    scores = synthesize(weights, local_priorities)
    local = local_priorities[criterion]
    rest = [(score - weight * local[position]) / (1.0 - weight)
            for position, score in enumerate(scores)]
    low, high = 0.0, 1.0
    low_next, high_next = None, None
    for other in range(len(scores)):
        if other == top:
            continue
        base = rest[top] - rest[other]
        slope = (local[top] - local[other]) - base
        if abs(slope) < TIE_TOLERANCE:
            continue
        root = -base / slope
        if 0.0 <= root < weight and root > low:
            low, low_next = root, other
        elif weight < root <= 1.0 and root < high:
            high, high_next = root, other
    return low, high, low_next, high_next


def keep_interval_by_scan(weights, local_priorities, criterion, top):
    """Find the same interval with a grid search.

    Used to check the analytic solution with a different method.
    """
    steps = int(round(1.0 / SCAN_STEP))
    start = int(round(weights[criterion] / SCAN_STEP))

    def keeps(step):
        scores = shifted_scores(weights, local_priorities, criterion, step * SCAN_STEP)
        return top in top_positions(scores)

    low = start
    while low > 0 and keeps(low - 1):
        low -= 1
    high = start
    while high < steps and keeps(high + 1):
        high += 1
    return low * SCAN_STEP, high * SCAN_STEP


def evaluate(data, cr_limit):
    """Calculate the whole input and build the result dictionary."""
    criteria = read_items(data, "criteria", 1)
    alternatives = read_items(data, "alternatives", MIN_ALTERNATIVES)
    criteria_ids = [item_id for item_id, _ in criteria]
    alternative_ids = [item_id for item_id, _ in alternatives]
    fixed_weights = read_fixed_weights(data, criteria_ids)
    evaluators = data.get("evaluators")
    if not isinstance(evaluators, list) or not evaluators:
        raise InputError("'evaluators' must be a list with at least one evaluator")
    evaluator_ids = [str(evaluator.get("id")) for evaluator in evaluators]
    if len(set(evaluator_ids)) != len(evaluator_ids):
        raise InputError(f"duplicate evaluator id: {evaluator_ids}")

    notices = []
    comparisons = []
    checks = []
    individual = []
    criteria_matrices = {}
    alternative_matrices = {criterion: {} for criterion in criteria_ids}

    for evaluator in evaluators:
        name = str(evaluator.get("id"))
        entry = {"id": name, "perspective": str(evaluator.get("perspective", ""))}
        if fixed_weights is not None:
            if evaluator.get("criteria_judgments"):
                raise InputError(
                    f"evaluator {name}: 'criteria_judgments' must be omitted when "
                    "'criteria_weights' is specified")
            entry["criteria"] = {"weights": fixed_weights, "cr": 0.0, "ci": 0.0,
                                 "lambda_max": float(len(criteria_ids)), "fixed": True}
        elif len(criteria_ids) == 1:
            entry["criteria"] = {"weights": [1.0], "cr": 0.0, "ci": 0.0,
                                 "lambda_max": 1.0, "fixed": False}
        else:
            matrix = build_matrix(criteria_ids, evaluator.get("criteria_judgments"),
                                  f"evaluator {name}, criteria comparison")
            criteria_matrices[name] = matrix
            entry["criteria"] = dict(analyze_matrix(matrix), fixed=False)
        entry["alternatives"] = {}
        judgments = evaluator.get("alternative_judgments")
        if not isinstance(judgments, dict):
            raise InputError(f"evaluator {name}: 'alternative_judgments' is missing")
        for criterion in criteria_ids:
            matrix = build_matrix(alternative_ids, judgments.get(criterion),
                                  f"evaluator {name}, alternative comparison "
                                  f"for criterion {criterion}")
            alternative_matrices[criterion][name] = matrix
            entry["alternatives"][criterion] = analyze_matrix(matrix)
        entry["scores"] = synthesize(
            entry["criteria"]["weights"],
            [entry["alternatives"][criterion]["weights"] for criterion in criteria_ids])
        entry["top"] = top_positions(entry["scores"])
        individual.append(entry)

    def aggregate(matrices, analyses, ids, label):
        """Aggregate only the matrices of evaluators within the consistency ratio limit.

        When no evaluator is within the limit, aggregate all matrices.
        """
        included = [name for name in evaluator_ids if analyses[name]["cr"] <= cr_limit]
        comparisons.append((label, len(included)))
        for name in evaluator_ids:
            if analyses[name]["cr"] > cr_limit:
                pairs = inconsistent_pairs(matrices[name], analyses[name]["weights"], ids)
                detail = "; ".join(
                    f"({pair['a']}, {pair['b']}) existing judgment "
                    f"{describe_ratio(pair['a'], pair['b'], pair['judgment'])}, "
                    f"relation implied by the other judgments "
                    f"{describe_ratio(pair['a'], pair['b'], pair['implied'])}" for pair in pairs)
                notices.append(
                    f"{label}: consistency ratio of evaluator {name} "
                    f"({analyses[name]['cr']:.3f}) exceeds the limit ({cr_limit}). "
                    f"Pairs to re-examine: {detail}")
        if not included:
            included = list(evaluator_ids)
            notices.append(
                f"{label}: no evaluator is within the limit, so the judgments of all "
                "evaluators are aggregated")
        group_matrix = geometric_mean_matrix([matrices[name] for name in included])
        return dict(analyze_matrix(group_matrix), included=included)

    if fixed_weights is not None or len(criteria_ids) == 1:
        group_criteria = dict(individual[0]["criteria"], included=list(evaluator_ids))
    else:
        group_criteria = aggregate(
            criteria_matrices,
            {entry["id"]: entry["criteria"] for entry in individual},
            criteria_ids, "Criteria comparison")
    group_alternatives = {}
    for criterion in criteria_ids:
        group_alternatives[criterion] = aggregate(
            alternative_matrices[criterion],
            {entry["id"]: entry["alternatives"][criterion] for entry in individual},
            alternative_ids, f"Alternative comparison for criterion {criterion}")

    unmet = unmet_comparisons(comparisons, len(individual))

    weights = group_criteria["weights"]
    local = [group_alternatives[criterion]["weights"] for criterion in criteria_ids]
    scores = synthesize(weights, local)
    order = ranking(scores)
    tops = top_positions(scores)
    top = order[0]
    gap = scores[order[0]] - scores[order[1]]

    # Robustness: whether the top ranks of the evaluators agree, and the interval that keeps
    # the top rank as a criterion weight changes
    reasons = []
    if len(tops) > 1:
        reasons.append("tie for the overall top rank")
    agreeing = [entry["id"] for entry in individual if entry["top"] == [top]]
    if len(agreeing) < len(individual):
        differing = [entry["id"] for entry in individual if entry["top"] != [top]]
        reasons.append("top ranks differ among evaluators (" + ", ".join(differing) + ")")
    stability = []
    scan_gap = 0.0
    if len(criteria_ids) > 1 and len(tops) == 1:
        for position, criterion in enumerate(criteria_ids):
            low, high, low_next, high_next = keep_interval(weights, local, position, top)
            scan_low, scan_high = keep_interval_by_scan(weights, local, position, top)
            scan_gap = max(scan_gap, abs(low - scan_low), abs(high - scan_high))
            evaluator_weights = [entry["criteria"]["weights"][position]
                                 for entry in individual]
            changes = (min(evaluator_weights) < low - TIE_TOLERANCE
                       or max(evaluator_weights) > high + TIE_TOLERANCE)
            stability.append({
                "criterion": criterion, "weight": weights[position],
                "keep_low": low, "keep_high": high,
                "top_below_low": None if low_next is None else alternative_ids[low_next],
                "top_above_high": None if high_next is None else alternative_ids[high_next],
                "evaluator_min": min(evaluator_weights),
                "evaluator_max": max(evaluator_weights),
                "changes_within_evaluator_range": changes})
            if changes:
                reasons.append(
                    f"top rank changes within the evaluator weight range of criterion {criterion}")

    # Cross-check: recompute the same results with different formulas, or check relations that
    # must hold
    analyses = [group_criteria] + list(group_alternatives.values())
    for entry in individual:
        analyses.append(entry["criteria"])
        analyses.extend(entry["alternatives"].values())
    worst_sum = max(abs(sum(analysis["weights"]) - 1.0) for analysis in analyses)
    worst_residual = max(analysis.get("residual", 0.0) for analysis in analyses)
    worst_reciprocal = max(analysis.get("reciprocal_error", 0.0) for analysis in analyses)
    checks.append({"item": "Weights sum to 1", "value": worst_sum,
                   "passed": worst_sum <= SUM_TOLERANCE})
    checks.append({"item": "Largest difference between A·w and λ·w", "value": worst_residual,
                   "passed": worst_residual <= RESIDUAL_TOLERANCE})
    checks.append({"item": "Reciprocal relation a_ij × a_ji = 1", "value": worst_reciprocal,
                   "passed": worst_reciprocal <= RESIDUAL_TOLERANCE})
    checks.append({"item": "Overall scores sum to 1", "value": abs(sum(scores) - 1.0),
                   "passed": abs(sum(scores) - 1.0) <= SUM_TOLERANCE})
    checks.append({"item": "Interval that keeps the top rank (difference between the analytic "
                           "solution and the grid search)", "value": scan_gap,
                   "passed": scan_gap <= SCAN_TOLERANCE})
    rgm_weights = group_criteria.get("rgm_weights", weights)
    rgm_scores = synthesize(
        rgm_weights, [group_alternatives[criterion]["rgm_weights"]
                      for criterion in criteria_ids])
    rgm_match = top_positions(rgm_scores) == tops
    rgm_difference = max(abs(first - second) for first, second in zip(scores, rgm_scores))
    checks.append({"item": "Difference from the row geometric mean method (largest difference "
                           "from the recomputed overall scores)",
                   "value": rgm_difference, "passed": True})
    if not rgm_match:
        reasons.append("top rank changes with the weight calculation method "
                       "(eigenvector method, row geometric mean method)")

    return {
        "decision": str(data.get("decision", "")),
        "cr_limit": cr_limit,
        "criteria": [{"id": item_id, "name": name} for item_id, name in criteria],
        "alternatives": [{"id": item_id, "name": name} for item_id, name in alternatives],
        "evaluators": individual,
        "group": {"criteria": group_criteria, "alternatives": group_alternatives,
                  "scores": scores, "ranking": order, "top": tops, "gap": gap},
        "robustness": {"agreeing_evaluators": agreeing,
                       "evaluator_count": len(individual),
                       "weight_stability": stability,
                       "gray_zone": bool(reasons), "reasons": reasons},
        "consistency": {"met": not unmet, "evaluator_count": len(individual),
                        "unmet_comparisons": unmet},
        "checks": checks,
        "checks_passed": all(check["passed"] for check in checks),
        "notices": notices,
    }


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------

def render(result, decimals):
    """Write the results as Markdown tables.

    Used to copy the figures into the decision record as they are.

    Headings are printed at level ### so that the output can be copied as it is under
    '## Evaluation results' in the decision record.
    """
    def number(value):
        return f"{value:.{decimals}f}"

    criteria = result["criteria"]
    alternatives = result["alternatives"]
    group = result["group"]
    robustness = result["robustness"]
    label = {item["id"]: f"{item['id']} {item['name']}" for item in criteria + alternatives}
    lines = []

    lines += ["### Overall result", ""]
    if result["decision"]:
        # Show the decision question first so that output copied into the record from another
        # decision can be detected.
        lines += [f"- Decision question: {result['decision']}", ""]
    lines += ["| Rank | Alternative | Overall score |", "|---|---|---|"]
    for place, position in enumerate(group["ranking"], start=1):
        lines.append(f"| {place} | {label[alternatives[position]['id']]} | "
                     f"{number(group['scores'][position])} |")
    lines += ["", f"- Overall score difference between the top rank and the second rank: "
                  f"{number(group['gap'])}"]
    consistency_result = result["consistency"]
    if consistency_result["met"]:
        lines += ["- Consistency: met", ""]
    else:
        detail = "; ".join(
            f"{item['comparison']}, {item['consistent_evaluators']} of "
            f"{consistency_result['evaluator_count']} evaluators within the limit"
            for item in consistency_result["unmet_comparisons"])
        lines += [f"- Consistency: not met, re-evaluation needed ({detail})", ""]

    header = "| Criterion | Overall weight | " + " | ".join(
        entry["id"] for entry in result["evaluators"]) + " |"
    lines += ["### Criterion weights", "", header,
              "|---" * (2 + len(result["evaluators"])) + "|"]
    for position, criterion in enumerate(criteria):
        cells = " | ".join(number(entry["criteria"]["weights"][position])
                           for entry in result["evaluators"])
        lines.append(f"| {label[criterion['id']]} | "
                     f"{number(group['criteria']['weights'][position])} | {cells} |")
    lines.append("")

    header = "| Alternative | " + " | ".join(criterion["id"] for criterion in criteria) + " |"
    lines += ["### Alternative priorities by criterion", "", header,
              "|---" * (1 + len(criteria)) + "|"]
    for position, alternative in enumerate(alternatives):
        cells = " | ".join(number(group["alternatives"][criterion["id"]]["weights"][position])
                           for criterion in criteria)
        lines.append(f"| {label[alternative['id']]} | {cells} |")
    lines.append("")

    lines += ["### Results by evaluator", "",
              "| Evaluator | Perspective | Top rank | Criteria comparison CR | "
              "Highest alternative comparison CR |",
              "|---|---|---|---|---|"]
    for entry in result["evaluators"]:
        tops = ", ".join(alternatives[position]["id"] for position in entry["top"])
        worst = max(analysis["cr"] for analysis in entry["alternatives"].values())
        lines.append(f"| {entry['id']} | {entry['perspective']} | {tops} | "
                     f"{number(entry['criteria']['cr'])} | {number(worst)} |")
    worst_group = max([group["criteria"]["cr"]] + [
        analysis["cr"] for analysis in group["alternatives"].values()])
    lines += ["", f"- Highest CR of the aggregated matrices: {number(worst_group)} "
                  f"(limit {result['cr_limit']})", ""]

    lines += ["### Robustness", "",
              f"- Evaluators whose top rank is the same as the overall top rank: "
              f"{len(robustness['agreeing_evaluators'])} of "
              f"{robustness['evaluator_count']}"]
    if robustness["weight_stability"]:
        lines += ["", "| Criterion | Overall weight | Interval that keeps the top rank | "
                      "Top rank outside the interval | Evaluator weight range | "
                      "Top rank within the evaluator weight range |",
                  "|---|---|---|---|---|---|"]
        for row in robustness["weight_stability"]:
            changed = "changes" if row["changes_within_evaluator_range"] else "holds"
            outside = []
            if row["top_below_low"] is not None:
                outside.append(f"{row['top_below_low']} below {number(row['keep_low'])}")
            if row["top_above_high"] is not None:
                outside.append(f"{row['top_above_high']} above {number(row['keep_high'])}")
            lines.append(
                f"| {label[row['criterion']]} | {number(row['weight'])} | "
                f"{number(row['keep_low'])} to {number(row['keep_high'])} | "
                f"{', '.join(outside) if outside else 'none'} | "
                f"{number(row['evaluator_min'])} to {number(row['evaluator_max'])} | "
                f"{changed} |")
    if robustness["gray_zone"]:
        lines += ["", "- Gray zone: applies (" + "; ".join(robustness["reasons"]) + ")"]
    else:
        lines += ["", "- Gray zone: does not apply"]
    lines.append("")

    lines += ["### Cross-check", "", "| Item | Value | Result |", "|---|---|---|"]
    for check in result["checks"]:
        status = "match" if check["passed"] else "mismatch"
        lines.append(f"| {check['item']} | {check['value']:.2e} | {status} |")
    lines.append("")

    if result["notices"]:
        lines += ["### Notices", ""] + [f"- {notice}" for notice in result["notices"]] + [""]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Self-test
# ---------------------------------------------------------------------------

def selftest():
    """Check the calculation functions with inputs whose answers are known in advance."""
    failures = []

    # 1. A fully consistent matrix returns the original weights and has a CR of 0.
    known = [0.4, 0.3, 0.2, 0.1]
    consistent = [[first / second for second in known] for first in known]
    analysis = analyze_matrix(consistent)
    if max(abs(got - want) for got, want in zip(analysis["weights"], known)) > 1e-9:
        failures.append("weight recovery from a consistent matrix")
    if analysis["cr"] > 1e-9:
        failures.append("CR of a consistent matrix")

    # 2. The largest eigenvalue of a 3×3 reciprocal matrix is 1 + x + 1/x
    #    (x = cube root of a12·a23/a13).
    a12, a13, a23 = 3.0, 5.0, 4.0
    matrix = [[1.0, a12, a13], [1 / a12, 1.0, a23], [1 / a13, 1 / a23, 1.0]]
    ratio = (a12 * a23 / a13) ** (1.0 / 3.0)
    closed_form = 1.0 + ratio + 1.0 / ratio
    analysis = analyze_matrix(matrix)
    if abs(analysis["lambda_max"] - closed_form) > 1e-9:
        failures.append("largest eigenvalue of a 3×3 matrix")
    if max(abs(first - second) for first, second in
           zip(analysis["weights"], analysis["rgm_weights"])) > 1e-9:
        failures.append("agreement of the eigenvector and the row geometric mean on a 3×3 matrix")

    # 3. The geometric mean of two judgments with the same intensity and opposite directions
    #    is equal.
    forward = build_matrix(["X", "Y"], [{"a": "X", "b": "Y", "favored": "X",
                                         "intensity": 5}], "self-test")
    backward = build_matrix(["X", "Y"], [{"a": "X", "b": "Y", "favored": "Y",
                                          "intensity": 5}], "self-test")
    merged = geometric_mean_matrix([forward, backward])
    if abs(merged[0][1] - 1.0) > 1e-12:
        failures.append("geometric mean of opposite judgments")

    # 4. A missing pair and an intensity outside the range are treated as input errors.
    for bad in ([], [{"a": "X", "b": "Y", "favored": "X", "intensity": 10}]):
        try:
            build_matrix(["X", "Y"], bad, "self-test")
            failures.append("input error detection")
        except InputError:
            pass

    # 5. Consistency is met with more than half of the evaluators within the limit and not met
    #    with half or fewer.
    found = unmet_comparisons([("three", 3), ("two", 2), ("one", 1), ("zero", 0)], 3)
    if [item["comparison"] for item in found] != ["one", "zero"] \
            or not unmet_comparisons([("two", 2)], 4):
        failures.append("whether consistency is met")

    if failures:
        print("self-test mismatch: " + ", ".join(failures), file=sys.stderr)
        return EXIT_CHECK_FAILED
    print("self-test passed (5 items)")
    return EXIT_OK


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="AHP decision calculation and cross-check. "
                    "See references/method.md for the input format")
    parser.add_argument("--input", help="JSON file with the evaluator judgments")
    parser.add_argument("--out", help="JSON file to save all calculated results")
    parser.add_argument("--report",
                        help="Markdown file to save the same content as standard output")
    parser.add_argument("--cr-limit", type=float, default=None,
                        help=f"consistency ratio limit (default {DEFAULT_CR_LIMIT})")
    parser.add_argument("--decimals", type=int, default=DEFAULT_DECIMALS,
                        help=f"decimal places shown in the tables (default {DEFAULT_DECIMALS})")
    parser.add_argument("--selftest", action="store_true",
                        help="self-test of the calculation functions")
    arguments = parser.parse_args()

    if arguments.selftest:
        return selftest()
    if not arguments.input:
        parser.print_usage(sys.stderr)
        print("input error: --input or --selftest is required", file=sys.stderr)
        return EXIT_INPUT_ERROR
    try:
        with open(arguments.input, encoding="utf-8") as handle:
            data = json.load(handle)
        if not isinstance(data, dict):
            raise InputError("the top level of the input file must be an object")
        limit = arguments.cr_limit
        if limit is None:
            limit = data.get("cr_limit", DEFAULT_CR_LIMIT)
        if isinstance(limit, bool) or not isinstance(limit, (int, float)) or limit <= 0:
            raise InputError("the consistency ratio limit must be a number above 0")
        result = evaluate(data, float(limit))
    except (OSError, json.JSONDecodeError) as error:
        print(f"input error: the file cannot be read ({error})", file=sys.stderr)
        return EXIT_INPUT_ERROR
    except InputError as error:
        print(f"input error: {error}", file=sys.stderr)
        return EXIT_INPUT_ERROR

    report = render(result, arguments.decimals)
    print(report)
    if arguments.report:
        with open(arguments.report, "w", encoding="utf-8") as handle:
            handle.write(report + "\n")
        print(f"output saved: {arguments.report}", file=sys.stderr)
    if arguments.out:
        with open(arguments.out, "w", encoding="utf-8") as handle:
            json.dump(result, handle, ensure_ascii=False, indent=2)
        print(f"result saved: {arguments.out}", file=sys.stderr)
    if not result["checks_passed"]:
        failed = [check["item"] for check in result["checks"] if not check["passed"]]
        print("cross-check mismatch: " + ", ".join(failed), file=sys.stderr)
        return EXIT_CHECK_FAILED
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
