#!/usr/bin/env python3
"""Mechanical output validator for ai-feature-context-judge.

Design note (attribution): the idea of a small standard-library checker
that counts what a model counts badly — verbatim-substring evidence,
numbers invented out of thin air, ID drift — follows the design of
scripts/humanizer_check.py in matsuikentaro1/humanizer_academic
(MIT License). This implementation is written from scratch for the
context-judge output contract; no code is copied. The checker reports
candidate violations; it does not judge editing quality and gives no
score.

Checks (all mechanical):
  1. Every verdict is exactly 应修改 or 应保留.
  2. Output candidate IDs equal the coverage ledger exactly
     (same set, each once) — grouped candidates get one verdict.
  3. Every evidence quote is a verbatim substring of that candidate's
     input text.
  4. Every number appearing in result/handling text exists in the
     candidate's input text (no invented numbers).
  5. Every 应修改 entry names protected content that must not be lost.
  6. Every 应保留 entry names a keep-function.
  7. No rewrite markers （改为/改成/建议改为/可改为/替换为） anywhere.

Usage: validate(result_dict, ledger_ids, inputs_by_id) -> list of
violation strings (empty list means the output passed).
"""
import re

ALLOWED_VERDICTS = {"应修改", "应保留"}
REWRITE_MARKERS = ("建议改为", "可改为", "改为", "改成", "替换为")
PROTECTED_MARKERS = ("不可丢失", "must not lose", "不得丢失", "须保留", "保护")
KEEP_FUNCTION_MARKERS = (
    "definition", "method order", "evidence boundary", "negation",
    "conclusion boundary", "measurement corroboration",
    "interpretation link", "ethics boundary", "theory",
    "value stance", "necessary navigation", "attribution",
    "proposition", "mention", "定义", "方法顺序", "证据边界", "否定", "提及",
    "结论边界", "测量互证", "解释关联", "伦理边界", "理论",
    "价值立场", "必要导航", "归因",
)
NUMBER_RE = re.compile(r"\d+(?:\.\d+)?")


def _numbers(text):
    return set(NUMBER_RE.findall(text or ""))


def validate(result, ledger_ids, inputs_by_id):
    """Return a list of violation strings; empty means pass."""
    violations = []
    entries = result.get("result", [])

    ids = [e.get("candidate_id") for e in entries]
    if set(ids) != set(ledger_ids) or len(ids) != len(set(ids)):
        violations.append(
            f"ledger mismatch: output ids {sorted(map(str, ids))} "
            f"!= ledger {sorted(map(str, ledger_ids))}"
        )

    for e in entries:
        cid = e.get("candidate_id")
        verdict = e.get("verdict")
        if verdict not in ALLOWED_VERDICTS:
            violations.append(f"{cid}: verdict not binary: {verdict!r}")

        input_text = inputs_by_id.get(cid, "")
        quote = e.get("evidence", "")
        if not quote:
            violations.append(f"{cid}: missing evidence quote")
        elif quote not in input_text:
            violations.append(f"{cid}: evidence quote is not a verbatim substring of the input")

        out_numbers = _numbers(
            (e.get("handling_direction", "") or "")
            + " "
            + (e.get("observed_features", "") or "")
            + " "
            + (e.get("contextual_function", "") or "")
        )
        invented = out_numbers - _numbers(input_text)
        if invented:
            violations.append(f"{cid}: numbers not in input: {sorted(invented)}")

        direction = e.get("handling_direction", "") or ""
        if verdict == "应修改" and not any(m in direction for m in PROTECTED_MARKERS):
            violations.append(f"{cid}: revise entry does not name protected content")
        if verdict == "应保留":
            func = (e.get("contextual_function", "") or "").lower()
            if not any(m.lower() in func for m in KEEP_FUNCTION_MARKERS):
                violations.append(f"{cid}: keep entry does not name a keep-function")

        blob = direction + " " + (e.get("observed_features", "") or "")
        for marker in REWRITE_MARKERS:
            if marker in blob:
                violations.append(f"{cid}: rewrite marker present: {marker}")

    return violations
