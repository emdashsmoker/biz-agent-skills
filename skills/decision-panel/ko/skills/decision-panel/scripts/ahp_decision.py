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
"""AHP 의사결정 계산 및 검산 스크립트.

평가자별 쌍대비교 판단을 입력받아 기준 가중치, 일관성 비율, 대안별 종합 점수,
1순위의 견고성을 계산하고 계산 결과를 다른 산식으로 다시 확인한다.

사용법:
    python ahp_decision.py --input decision.json [--out result.json]
                           [--report result.md] [--cr-limit 0.1] [--decimals 3]
    python ahp_decision.py --selftest

종료 코드:
    0 계산과 검산 완료
    2 입력 오류 (원인과 조치를 stderr에 출력)
    3 검산 불일치 (불일치 항목을 stdout의 검산 표와 stderr에 출력)

표준 라이브러리만 사용한다. Python 3.8 이상에서 실행한다.
"""

import argparse
import json
import math
import sys
from itertools import combinations

# 난수지수. 비교 항목 수 n에 대응하는 무작위 역수행렬의 평균 일관성 지수.
RANDOM_INDEX = {1: 0.0, 2: 0.0, 3: 0.58, 4: 0.90, 5: 1.12,
                6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45, 10: 1.49}
MAX_ITEMS = max(RANDOM_INDEX)
MIN_ALTERNATIVES = 2
MIN_INTENSITY = 1
MAX_INTENSITY = 9
DEFAULT_CR_LIMIT = 0.1
DEFAULT_DECIMALS = 3
EQUAL_LABELS = (None, "", "equal", "동등")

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
    """입력 파일의 형식이나 값이 계산 조건을 충족하지 못할 때 발생한다."""


# ---------------------------------------------------------------------------
# 입력 검사
# ---------------------------------------------------------------------------

def read_items(data, key, minimum):
    """기준이나 대안 목록을 [(id, name)] 형태로 읽는다."""
    items = data.get(key)
    if not isinstance(items, list) or len(items) < minimum:
        raise InputError(f"'{key}' 항목은 {minimum}개 이상의 목록이어야 함")
    if len(items) > MAX_ITEMS:
        raise InputError(
            f"'{key}' 항목이 {len(items)}개임. 난수지수가 정의된 {MAX_ITEMS}개 이하로 "
            "조정하거나 상위 항목과 하위 항목으로 구분하여 단계별로 계산해야 함")
    pairs = []
    for item in items:
        if not isinstance(item, dict) or "id" not in item:
            raise InputError(f"'{key}'의 각 항목은 id와 name을 가진 객체여야 함")
        pairs.append((str(item["id"]), str(item.get("name", item["id"]))))
    ids = [item_id for item_id, _ in pairs]
    if len(set(ids)) != len(ids):
        raise InputError(f"'{key}'의 id가 중복됨: {ids}")
    return pairs


def build_matrix(ids, judgments, where):
    """쌍대비교 판단 목록으로 역수행렬을 구성한다.

    판단 하나는 {"a", "b", "favored", "intensity"}로 구성한다. 우세한 항목과 정도를
    구분하여 입력받으면 역수를 직접 기재할 때 발생하는 방향 착오를 예방할 수 있다.
    """
    size = len(ids)
    index = {item_id: position for position, item_id in enumerate(ids)}
    matrix = [[1.0] * size for _ in range(size)]
    expected = {frozenset(pair) for pair in combinations(ids, 2)}
    seen = set()
    if not isinstance(judgments, list):
        raise InputError(f"{where}: 판단 목록이 없음")
    for judgment in judgments:
        if not isinstance(judgment, dict):
            raise InputError(f"{where}: 판단은 객체여야 함")
        first, second = str(judgment.get("a")), str(judgment.get("b"))
        if first not in index or second not in index or first == second:
            raise InputError(f"{where}: 비교 대상 '{first}', '{second}'가 목록과 다름")
        pair = frozenset((first, second))
        if pair in seen:
            raise InputError(f"{where}: ({first}, {second}) 쌍의 판단이 중복됨")
        seen.add(pair)
        intensity = judgment.get("intensity")
        if isinstance(intensity, bool) or not isinstance(intensity, int) \
                or not MIN_INTENSITY <= intensity <= MAX_INTENSITY:
            raise InputError(
                f"{where}: ({first}, {second}) 쌍의 intensity는 "
                f"{MIN_INTENSITY}부터 {MAX_INTENSITY}까지의 정수여야 함")
        favored = judgment.get("favored")
        if intensity == MIN_INTENSITY and favored in EQUAL_LABELS:
            continue
        if favored not in (first, second):
            raise InputError(
                f"{where}: ({first}, {second}) 쌍의 favored는 두 대상 가운데 하나여야 함 "
                f"(정도가 {MIN_INTENSITY}일 때만 'equal' 허용)")
        winner = index[str(favored)]
        loser = index[second if favored == first else first]
        matrix[winner][loser] = float(intensity)
        matrix[loser][winner] = 1.0 / intensity
    missing = expected - seen
    if missing:
        names = ", ".join("(" + ", ".join(sorted(pair)) + ")"
                          for pair in sorted(missing, key=sorted))
        raise InputError(f"{where}: 판단이 누락된 쌍이 있음: {names}")
    return matrix


def read_fixed_weights(data, criteria_ids):
    """사용자가 지정한 기준 가중치를 읽어 합이 1이 되도록 조정한다."""
    fixed = data.get("criteria_weights")
    if fixed is None:
        return None
    if not isinstance(fixed, dict) or set(map(str, fixed)) != set(criteria_ids):
        raise InputError("'criteria_weights'는 모든 기준 id에 가중치를 하나씩 지정해야 함")
    values = []
    for criterion in criteria_ids:
        value = fixed[criterion]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
            raise InputError(f"'criteria_weights'의 '{criterion}' 값은 0보다 큰 수여야 함")
        values.append(float(value))
    total = sum(values)
    return [value / total for value in values]


# ---------------------------------------------------------------------------
# 행렬 계산
# ---------------------------------------------------------------------------

def principal_eigen(matrix):
    """거듭제곱법으로 최대 고유값과 합이 1인 고유벡터를 구한다.

    쌍대비교 행렬은 모든 원소가 양수이므로 거듭제곱법이 최대 고유값으로 수렴한다.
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
    """행 기하평균법으로 가중치를 구한다. 고유벡터법 결과를 다른 산식으로 확인할 때 사용한다."""
    means = [math.exp(sum(math.log(value) for value in row) / len(row)) for row in matrix]
    total = sum(means)
    return [value / total for value in means]


def consistency(eigenvalue, size):
    """일관성 지수(CI)와 일관성 비율(CR)을 구한다. 항목이 2개 이하이면 항상 0이다."""
    if size <= 2:
        return 0.0, 0.0
    index = max(0.0, (eigenvalue - size) / (size - 1))
    return index, index / RANDOM_INDEX[size]


def eigen_residual(matrix, weights, eigenvalue):
    """A·w와 λ·w의 최대 차이를 구한다. 고유벡터 계산의 수렴 여부를 확인할 때 사용한다."""
    size = len(matrix)
    return max(abs(sum(matrix[row][column] * weights[column] for column in range(size))
                   - eigenvalue * weights[row]) for row in range(size))


def reciprocal_error(matrix):
    """a_ij × a_ji와 1의 최대 차이를 구한다."""
    size = len(matrix)
    return max((abs(matrix[row][column] * matrix[column][row] - 1.0)
                for row in range(size) for column in range(size)), default=0.0)


def analyze_matrix(matrix):
    """행렬 하나의 가중치, 일관성, 검산용 수치를 구한다."""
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
    """여러 평가자의 행렬을 원소별 기하평균으로 종합한다. 종합한 행렬도 역수 관계를 유지한다."""
    size = len(matrices[0])
    count = len(matrices)
    return [[math.exp(sum(math.log(matrix[row][column]) for matrix in matrices) / count)
             for column in range(size)] for row in range(size)]


def inconsistent_pairs(matrix, weights, ids):
    """다른 판단들과 차이가 큰 순서로 쌍을 구한다. 환류의 재검토 대상 쌍을 제시할 때 사용한다."""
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
    """비율을 우세한 항목과 배수로 표기한다. 환류 요청문에 그대로 옮기기 위한 형식이다."""
    if ratio >= 1.0:
        return f"{first} 우세 {ratio:.3g}"
    return f"{second} 우세 {1.0 / ratio:.3g}"


def unmet_comparisons(comparisons, evaluator_count):
    """일관성 허용치를 충족한 평가자가 과반에 미달한 비교를 구한다.

    소수 평가자의 판단이나 어긋난 판단으로 계산한 결과를 채택 전에 구분할 때 사용한다.
    """
    return [{"comparison": label, "consistent_evaluators": consistent}
            for label, consistent in comparisons if consistent * 2 <= evaluator_count]


# ---------------------------------------------------------------------------
# 종합과 견고성
# ---------------------------------------------------------------------------

def synthesize(criteria_weights, local_priorities):
    """대안별 종합 점수를 구한다. 산식은 Σ(기준 가중치 × 해당 기준의 대안 우선순위)이다."""
    count = len(local_priorities[0])
    return [sum(weight * priorities[position]
                for weight, priorities in zip(criteria_weights, local_priorities))
            for position in range(count)]


def top_positions(scores):
    """최고 점수와 동점인 대안의 위치 목록을 구한다."""
    best = max(scores)
    return [position for position, score in enumerate(scores)
            if best - score <= TIE_TOLERANCE]


def ranking(scores):
    """점수의 내림차순으로 위치 목록을 구한다. 동점은 입력 순서를 유지한다."""
    return sorted(range(len(scores)), key=lambda position: -scores[position])


def shifted_scores(weights, local_priorities, criterion, value):
    """한 기준의 가중치를 value로 변경하고 나머지를 원래 비율대로 조정하여 종합 점수를 구한다."""
    rest = 1.0 - weights[criterion]
    adjusted = [value if position == criterion else weight * (1.0 - value) / rest
                for position, weight in enumerate(weights)]
    return synthesize(adjusted, local_priorities)


def keep_interval(weights, local_priorities, criterion, top):
    """1순위가 유지되는 기준 가중치 구간을 해석적으로 구한다.

    종합 점수가 가중치의 1차식이므로 1순위와 다른 대안의 점수가 같아지는 지점을
    방정식으로 구한다. 구간의 양 끝에서 1순위가 되는 대안의 위치도 함께 반환한다.
    구간 끝이 0이나 1이면 해당 방향으로는 1순위가 유지되므로 None을 반환한다.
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
    """같은 구간을 격자 탐색으로 구한다. 해석해를 다른 방법으로 확인할 때 사용한다."""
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
    """입력 전체를 계산하여 결과 사전을 구성한다."""
    criteria = read_items(data, "criteria", 1)
    alternatives = read_items(data, "alternatives", MIN_ALTERNATIVES)
    criteria_ids = [item_id for item_id, _ in criteria]
    alternative_ids = [item_id for item_id, _ in alternatives]
    fixed_weights = read_fixed_weights(data, criteria_ids)
    evaluators = data.get("evaluators")
    if not isinstance(evaluators, list) or not evaluators:
        raise InputError("'evaluators' 항목은 1명 이상의 목록이어야 함")
    evaluator_ids = [str(evaluator.get("id")) for evaluator in evaluators]
    if len(set(evaluator_ids)) != len(evaluator_ids):
        raise InputError(f"평가자 id가 중복됨: {evaluator_ids}")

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
                    f"평가자 {name}: 'criteria_weights'를 지정하면 'criteria_judgments'는 "
                    "생략해야 함")
            entry["criteria"] = {"weights": fixed_weights, "cr": 0.0, "ci": 0.0,
                                 "lambda_max": float(len(criteria_ids)), "fixed": True}
        elif len(criteria_ids) == 1:
            entry["criteria"] = {"weights": [1.0], "cr": 0.0, "ci": 0.0,
                                 "lambda_max": 1.0, "fixed": False}
        else:
            matrix = build_matrix(criteria_ids, evaluator.get("criteria_judgments"),
                                  f"평가자 {name}의 기준 비교")
            criteria_matrices[name] = matrix
            entry["criteria"] = dict(analyze_matrix(matrix), fixed=False)
        entry["alternatives"] = {}
        judgments = evaluator.get("alternative_judgments")
        if not isinstance(judgments, dict):
            raise InputError(f"평가자 {name}: 'alternative_judgments'가 없음")
        for criterion in criteria_ids:
            matrix = build_matrix(alternative_ids, judgments.get(criterion),
                                  f"평가자 {name}의 기준 {criterion} 대안 비교")
            alternative_matrices[criterion][name] = matrix
            entry["alternatives"][criterion] = analyze_matrix(matrix)
        entry["scores"] = synthesize(
            entry["criteria"]["weights"],
            [entry["alternatives"][criterion]["weights"] for criterion in criteria_ids])
        entry["top"] = top_positions(entry["scores"])
        individual.append(entry)

    def aggregate(matrices, analyses, ids, label):
        """일관성 허용치를 충족한 평가자의 행렬만 종합한다. 충족한 평가자가 없으면 모든 행렬을 종합한다."""
        included = [name for name in evaluator_ids if analyses[name]["cr"] <= cr_limit]
        comparisons.append((label, len(included)))
        for name in evaluator_ids:
            if analyses[name]["cr"] > cr_limit:
                pairs = inconsistent_pairs(matrices[name], analyses[name]["weights"], ids)
                detail = "; ".join(
                    f"({pair['a']}, {pair['b']}) 기존 판단 "
                    f"{describe_ratio(pair['a'], pair['b'], pair['judgment'])}, "
                    f"다른 판단들이 나타내는 관계 "
                    f"{describe_ratio(pair['a'], pair['b'], pair['implied'])}" for pair in pairs)
                notices.append(
                    f"{label}: 평가자 {name}의 일관성 비율({analyses[name]['cr']:.3f})이 "
                    f"허용치({cr_limit})를 초과. 재검토 대상 쌍: {detail}")
        if not included:
            included = list(evaluator_ids)
            notices.append(f"{label}: 허용치를 충족한 평가자가 없어 모든 평가자의 판단을 집계")
        group_matrix = geometric_mean_matrix([matrices[name] for name in included])
        return dict(analyze_matrix(group_matrix), included=included)

    if fixed_weights is not None or len(criteria_ids) == 1:
        group_criteria = dict(individual[0]["criteria"], included=list(evaluator_ids))
    else:
        group_criteria = aggregate(
            criteria_matrices,
            {entry["id"]: entry["criteria"] for entry in individual},
            criteria_ids, "기준 비교")
    group_alternatives = {}
    for criterion in criteria_ids:
        group_alternatives[criterion] = aggregate(
            alternative_matrices[criterion],
            {entry["id"]: entry["alternatives"][criterion] for entry in individual},
            alternative_ids, f"기준 {criterion} 대안 비교")

    unmet = unmet_comparisons(comparisons, len(individual))

    weights = group_criteria["weights"]
    local = [group_alternatives[criterion]["weights"] for criterion in criteria_ids]
    scores = synthesize(weights, local)
    order = ranking(scores)
    tops = top_positions(scores)
    top = order[0]
    gap = scores[order[0]] - scores[order[1]]

    # 견고성: 평가자별 1순위 일치 여부, 기준 가중치 변화에 따른 1순위 유지 구간
    reasons = []
    if len(tops) > 1:
        reasons.append("종합 점수 1순위가 동점")
    agreeing = [entry["id"] for entry in individual if entry["top"] == [top]]
    if len(agreeing) < len(individual):
        differing = [entry["id"] for entry in individual if entry["top"] != [top]]
        reasons.append("평가자별 1순위 불일치 (" + ", ".join(differing) + ")")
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
                reasons.append(f"기준 {criterion}의 평가자 가중치 범위 안에서 1순위 변경")

    # 검산: 같은 결과를 다른 산식으로 다시 구하거나 성립해야 하는 관계를 확인
    analyses = [group_criteria] + list(group_alternatives.values())
    for entry in individual:
        analyses.append(entry["criteria"])
        analyses.extend(entry["alternatives"].values())
    worst_sum = max(abs(sum(analysis["weights"]) - 1.0) for analysis in analyses)
    worst_residual = max(analysis.get("residual", 0.0) for analysis in analyses)
    worst_reciprocal = max(analysis.get("reciprocal_error", 0.0) for analysis in analyses)
    checks.append({"item": "가중치 합이 1", "value": worst_sum,
                   "passed": worst_sum <= SUM_TOLERANCE})
    checks.append({"item": "A·w와 λ·w의 최대 차이", "value": worst_residual,
                   "passed": worst_residual <= RESIDUAL_TOLERANCE})
    checks.append({"item": "역수 관계 a_ij × a_ji = 1", "value": worst_reciprocal,
                   "passed": worst_reciprocal <= RESIDUAL_TOLERANCE})
    checks.append({"item": "종합 점수 합이 1", "value": abs(sum(scores) - 1.0),
                   "passed": abs(sum(scores) - 1.0) <= SUM_TOLERANCE})
    checks.append({"item": "1순위 유지 구간의 해석해와 격자 탐색 차이", "value": scan_gap,
                   "passed": scan_gap <= SCAN_TOLERANCE})
    rgm_weights = group_criteria.get("rgm_weights", weights)
    rgm_scores = synthesize(
        rgm_weights, [group_alternatives[criterion]["rgm_weights"]
                      for criterion in criteria_ids])
    rgm_match = top_positions(rgm_scores) == tops
    rgm_difference = max(abs(first - second) for first, second in zip(scores, rgm_scores))
    checks.append({"item": "행 기하평균법으로 다시 구한 종합 점수와의 최대 차이",
                   "value": rgm_difference, "passed": True})
    if not rgm_match:
        reasons.append("가중치 산출 방법(고유벡터법, 행 기하평균법)에 따라 1순위 변경")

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
# 출력
# ---------------------------------------------------------------------------

def render(result, decimals):
    """결과를 마크다운 표로 작성한다. 의사결정 기록에 수치를 그대로 옮길 때 사용한다.

    제목 단계는 의사결정 기록의 '## 평가 결과' 아래에 그대로 옮길 수 있도록 ###로 출력한다.
    """
    def number(value):
        return f"{value:.{decimals}f}"

    criteria = result["criteria"]
    alternatives = result["alternatives"]
    group = result["group"]
    robustness = result["robustness"]
    label = {item["id"]: f"{item['id']} {item['name']}" for item in criteria + alternatives}
    lines = []

    lines += ["### 종합 결과", ""]
    if result["decision"]:
        # 다른 의사결정의 출력이 기록에 옮겨졌을 때 대조할 수 있도록 의사결정 사항을 먼저 표시한다.
        lines += [f"- 의사결정 사항: {result['decision']}", ""]
    lines += ["| 순위 | 대안 | 종합 점수 |", "|---|---|---|"]
    for place, position in enumerate(group["ranking"], start=1):
        lines.append(f"| {place} | {label[alternatives[position]['id']]} | "
                     f"{number(group['scores'][position])} |")
    lines += ["", f"- 1순위와 2순위의 종합 점수 차이: {number(group['gap'])}"]
    consistency_result = result["consistency"]
    if consistency_result["met"]:
        lines += ["- 일관성: 충족", ""]
    else:
        detail = "; ".join(
            f"{item['comparison']} 평가자 {consistency_result['evaluator_count']}명 중 "
            f"{item['consistent_evaluators']}명 충족"
            for item in consistency_result["unmet_comparisons"])
        lines += [f"- 일관성: 미충족, 재평가 필요 ({detail})", ""]

    header = "| 기준 | 종합 가중치 | " + " | ".join(
        entry["id"] for entry in result["evaluators"]) + " |"
    lines += ["### 기준 가중치", "", header,
              "|---" * (2 + len(result["evaluators"])) + "|"]
    for position, criterion in enumerate(criteria):
        cells = " | ".join(number(entry["criteria"]["weights"][position])
                           for entry in result["evaluators"])
        lines.append(f"| {label[criterion['id']]} | "
                     f"{number(group['criteria']['weights'][position])} | {cells} |")
    lines.append("")

    header = "| 대안 | " + " | ".join(criterion["id"] for criterion in criteria) + " |"
    lines += ["### 기준별 대안 우선순위", "", header, "|---" * (1 + len(criteria)) + "|"]
    for position, alternative in enumerate(alternatives):
        cells = " | ".join(number(group["alternatives"][criterion["id"]]["weights"][position])
                           for criterion in criteria)
        lines.append(f"| {label[alternative['id']]} | {cells} |")
    lines.append("")

    lines += ["### 평가자별 결과", "",
              "| 평가자 | 평가 관점 | 1순위 | 기준 비교 CR | 대안 비교 CR 최댓값 |",
              "|---|---|---|---|---|"]
    for entry in result["evaluators"]:
        tops = ", ".join(alternatives[position]["id"] for position in entry["top"])
        worst = max(analysis["cr"] for analysis in entry["alternatives"].values())
        lines.append(f"| {entry['id']} | {entry['perspective']} | {tops} | "
                     f"{number(entry['criteria']['cr'])} | {number(worst)} |")
    worst_group = max([group["criteria"]["cr"]] + [
        analysis["cr"] for analysis in group["alternatives"].values()])
    lines += ["", f"- 종합 행렬의 CR 최댓값: {number(worst_group)} "
                  f"(허용치 {result['cr_limit']})", ""]

    lines += ["### 견고성", "",
              f"- 종합 1순위와 같은 대안을 1순위로 평가한 평가자: "
              f"평가자 {robustness['evaluator_count']}명 중 "
              f"{len(robustness['agreeing_evaluators'])}명"]
    if robustness["weight_stability"]:
        lines += ["", "| 기준 | 종합 가중치 | 1순위 유지 구간 | 구간 밖 1순위 | "
                      "평가자 가중치 범위 | 범위 안 1순위 변경 |",
                  "|---|---|---|---|---|---|"]
        for row in robustness["weight_stability"]:
            changed = "변경" if row["changes_within_evaluator_range"] else "유지"
            outside = []
            if row["top_below_low"] is not None:
                outside.append(f"{number(row['keep_low'])} 미만 {row['top_below_low']}")
            if row["top_above_high"] is not None:
                outside.append(f"{number(row['keep_high'])} 초과 {row['top_above_high']}")
            lines.append(
                f"| {label[row['criterion']]} | {number(row['weight'])} | "
                f"{number(row['keep_low'])} 이상 {number(row['keep_high'])} 이하 | "
                f"{', '.join(outside) if outside else '없음'} | "
                f"{number(row['evaluator_min'])} 이상 {number(row['evaluator_max'])} 이하 | "
                f"{changed} |")
    if robustness["gray_zone"]:
        lines += ["", "- 회색구간: 해당 (" + "; ".join(robustness["reasons"]) + ")"]
    else:
        lines += ["", "- 회색구간: 해당 없음"]
    lines.append("")

    lines += ["### 검산", "", "| 항목 | 값 | 결과 |", "|---|---|---|"]
    for check in result["checks"]:
        status = "일치" if check["passed"] else "불일치"
        lines.append(f"| {check['item']} | {check['value']:.2e} | {status} |")
    lines.append("")

    if result["notices"]:
        lines += ["### 확인 사항", ""] + [f"- {notice}" for notice in result["notices"]] + [""]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# 자체 시험
# ---------------------------------------------------------------------------

def selftest():
    """답을 미리 알 수 있는 입력으로 계산 함수를 확인한다."""
    failures = []

    # 1. 완전히 일관된 행렬은 원래 가중치를 그대로 반환하고 CR이 0이다.
    known = [0.4, 0.3, 0.2, 0.1]
    consistent = [[first / second for second in known] for first in known]
    analysis = analyze_matrix(consistent)
    if max(abs(got - want) for got, want in zip(analysis["weights"], known)) > 1e-9:
        failures.append("일관 행렬의 가중치 복원")
    if analysis["cr"] > 1e-9:
        failures.append("일관 행렬의 CR")

    # 2. 3×3 역수행렬의 최대 고유값은 1 + x + 1/x (x = (a12·a23/a13)의 세제곱근)이다.
    a12, a13, a23 = 3.0, 5.0, 4.0
    matrix = [[1.0, a12, a13], [1 / a12, 1.0, a23], [1 / a13, 1 / a23, 1.0]]
    ratio = (a12 * a23 / a13) ** (1.0 / 3.0)
    closed_form = 1.0 + ratio + 1.0 / ratio
    analysis = analyze_matrix(matrix)
    if abs(analysis["lambda_max"] - closed_form) > 1e-9:
        failures.append("3×3 행렬의 최대 고유값")
    if max(abs(first - second) for first, second in
           zip(analysis["weights"], analysis["rgm_weights"])) > 1e-9:
        failures.append("3×3 행렬의 고유벡터와 행 기하평균 일치")

    # 3. 정도가 같고 방향이 반대인 두 판단의 기하평균은 동등이다.
    forward = build_matrix(["X", "Y"], [{"a": "X", "b": "Y", "favored": "X",
                                         "intensity": 5}], "자체 시험")
    backward = build_matrix(["X", "Y"], [{"a": "X", "b": "Y", "favored": "Y",
                                          "intensity": 5}], "자체 시험")
    merged = geometric_mean_matrix([forward, backward])
    if abs(merged[0][1] - 1.0) > 1e-12:
        failures.append("반대 판단의 기하평균")

    # 4. 누락된 쌍과 범위 밖의 정도는 입력 오류로 처리한다.
    for bad in ([], [{"a": "X", "b": "Y", "favored": "X", "intensity": 10}]):
        try:
            build_matrix(["X", "Y"], bad, "자체 시험")
            failures.append("입력 오류 검출")
        except InputError:
            pass

    # 5. 허용치를 충족한 평가자가 과반이면 충족, 절반 이하이면 미충족이다.
    found = unmet_comparisons([("3명", 3), ("2명", 2), ("1명", 1), ("0명", 0)], 3)
    if [item["comparison"] for item in found] != ["1명", "0명"] \
            or not unmet_comparisons([("2명", 2)], 4):
        failures.append("일관성 충족 여부")

    if failures:
        print("자체 시험 불일치: " + ", ".join(failures), file=sys.stderr)
        return EXIT_CHECK_FAILED
    print("자체 시험 통과 (5개 항목)")
    return EXIT_OK


# ---------------------------------------------------------------------------
# 실행
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="AHP 의사결정 계산 및 검산. 입력 형식은 references/method.md 참조")
    parser.add_argument("--input", help="평가자 판단을 담은 JSON 파일")
    parser.add_argument("--out", help="계산 결과 전체를 저장할 JSON 파일")
    parser.add_argument("--report", help="표준 출력과 같은 내용을 저장할 마크다운 파일")
    parser.add_argument("--cr-limit", type=float, default=None,
                        help=f"일관성 비율 허용치 (기본값 {DEFAULT_CR_LIMIT})")
    parser.add_argument("--decimals", type=int, default=DEFAULT_DECIMALS,
                        help=f"표에 표시할 소수 자릿수 (기본값 {DEFAULT_DECIMALS})")
    parser.add_argument("--selftest", action="store_true", help="계산 함수 자체 시험")
    arguments = parser.parse_args()

    if arguments.selftest:
        return selftest()
    if not arguments.input:
        parser.print_usage(sys.stderr)
        print("입력 오류: --input 또는 --selftest 필요", file=sys.stderr)
        return EXIT_INPUT_ERROR
    try:
        with open(arguments.input, encoding="utf-8") as handle:
            data = json.load(handle)
        if not isinstance(data, dict):
            raise InputError("입력 파일의 최상위는 객체여야 함")
        limit = arguments.cr_limit
        if limit is None:
            limit = data.get("cr_limit", DEFAULT_CR_LIMIT)
        if isinstance(limit, bool) or not isinstance(limit, (int, float)) or limit <= 0:
            raise InputError("일관성 비율 허용치는 0보다 큰 수여야 함")
        result = evaluate(data, float(limit))
    except (OSError, json.JSONDecodeError) as error:
        print(f"입력 오류: 파일을 읽을 수 없음 ({error})", file=sys.stderr)
        return EXIT_INPUT_ERROR
    except InputError as error:
        print(f"입력 오류: {error}", file=sys.stderr)
        return EXIT_INPUT_ERROR

    report = render(result, arguments.decimals)
    print(report)
    if arguments.report:
        with open(arguments.report, "w", encoding="utf-8") as handle:
            handle.write(report + "\n")
        print(f"출력 저장: {arguments.report}", file=sys.stderr)
    if arguments.out:
        with open(arguments.out, "w", encoding="utf-8") as handle:
            json.dump(result, handle, ensure_ascii=False, indent=2)
        print(f"결과 저장: {arguments.out}", file=sys.stderr)
    if not result["checks_passed"]:
        failed = [check["item"] for check in result["checks"] if not check["passed"]]
        print("검산 불일치: " + ", ".join(failed), file=sys.stderr)
        return EXIT_CHECK_FAILED
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
