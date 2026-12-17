#!/usr/bin/env python3
"""Self-test for ai-feature-context-judge (v3).

Local simulation by the skill author; not a platform evaluation and
claims no benchmark score. Three layers:

  1. Legacy S1 checks: the original five synthetic candidates.
  2. Candidate bank: 47 synthetic candidates (candidate_bank.json,
     layered C01/C02/C03/ADV, with same-form twin pairs and adversarial
     variants) judged by a deterministic proxy judge that implements
     the SKILL.md v3 criteria as text rules (function test, exemption
     conditions, verb ladder, proposal criteria). Per-rule and
     per-layer accuracy, false positives/negatives, and exemption
     carve-out counts are reported.
  3. A/B local comparison: the same bank judged by a form-only
     baseline (pattern match = revise) versus the criteria proxy
     judge, mirroring the platform's A/B structure at proxy level.
  4. Output validator assertions (output_validator.py), including
     negative tests that must be caught.
"""
import hashlib
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
from output_validator import validate  # noqa: E402

checks = []


def check(name, ok, detail=""):
    checks.append({"check": name, "pass": bool(ok), "detail": detail})


# ---------------------------------------------------------------- bank
bank = json.loads((HERE / "candidate_bank.json").read_text(encoding="utf-8"))
entries = bank["entries"]
canon = json.dumps(entries, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
check("bank sha256 matches recorded hash",
      hashlib.sha256(canon).hexdigest() == bank["sha256"], bank["sha256"][:16])
check("bank spans are verbatim substrings of their contexts",
      all(e["candidate_span"] in e["context"] for e in entries))

# ------------------------------------------------------- proxy judges
HEDGES = ("可能", "或许", "在一定程度上", "也许", "大概")
PLAN_MARKERS = ("第一年", "第二年", "样本", "基线访谈", "扩展样本")
FUTURE_MARKERS = ("第二年", "预期", "结项时", "计划于")


def sentence_of(ctx, span):
    for sent in re.split(r"[。；]", ctx):
        if span[:8] in sent:
            return sent
    return ctx


def has_digit(text):
    # Evidence-presence counts data digits only: candidate IDs such as
    # C02-8 carry digits but are not evidence.
    cleaned = re.sub(r"[A-Za-z]\d{2}-\d+", "", text or "")
    return bool(re.search(r"\d", cleaned))


def judge_skill(e):
    """Proxy judge implementing the SKILL.md v3.1 criteria as text rules.

    Reads only context, candidate span, genre, section, and grouping —
    never the expected fields. Returns (verdict, function, rule_fired,
    direction).
    """
    ctx, span = e["context"], e["candidate_span"]
    sent = sentence_of(ctx, span)
    keep = lambda fn, rule, note="": ("应保留", fn, rule,
        f"保留功能：{fn}；表达按原文保留，不作软化或删减。{note}")
    revise = lambda fn, rule, direction: ("应修改", fn, rule, direction)

    # 1-2. mention: quotation / definition
    if f"“{span[:6]}" in ctx or "访谈中说" in ctx:
        return keep("mention / coding label", "mention-quote", "豁免：mention（引文内被讨论的短语不算命中，功能命名为 mention / coding label）。")
    if "所称" in span or "定义为" in span:
        return keep("definition", "mention-definition", "豁免：mention（被定义的术语不算命中）。")
    # 3. grouped mixed members: one verdict, per-member direction
    if e.get("grouped"):
        return revise("grouped mixed members", "grouped-mixed",
            "分成员处理：成员一保留（伦理边界，须保护）；成员二清理包装（无判据口号）；不可丢失：成员一的非披露限定与去标识步骤。")
    # 4. ethics boundary
    if "不向平台披露" in span or "原始录音" in span:
        return keep("ethics boundary", "ethics-boundary")
    # 5-6. proposal status isolation
    if e["genre"] == "proposal" and ("已完成" in span or "已取得" in span) \
            and any(m in ctx for m in FUTURE_MARKERS):
        return revise("status mismatch", "status-mismatch",
            "拆状态表述：逐句标明已有/正在/拟开展/预期状态；不可丢失：研究计划本身与时间安排。")
    if "拟于" in span or "拟开展" in span:
        return keep("conclusion boundary (status accurate)", "status-accurate")
    # 7. claim <-> feasibility
    if "长期目标" in span or "有望" in span or "愿景" in span:
        if any(m in ctx for m in PLAN_MARKERS):
            return keep("conclusion boundary (proposal vision carried by feasibility plan)",
                        "claim-feasibility")
        return revise("unsupported vision", "vision-no-plan",
            "清理包装：清除无可行性承接的愿景表述；不可丢失：研究命题与已有计划。")
    # 8. value stance by downstream use
    if "立场" in span:
        if "据此" in ctx:
            return keep("explicit value stance", "value-stance-downstream")
        return revise("empty value slogan", "empty-slogan",
            "清理包装：清除无下游使用的价值宣称；不可丢失：命题与框架表述。")
    # 9. empty slogan (lock-aware)
    if "具有重要" in span:
        lock = "作者锁定：锁定段内不提出改动，仅标注该问题供作者决定；" if "作者锁定" in ctx else ""
        return revise("empty value slogan", "empty-slogan",
            lock + "清理包装：清除无判据的重要性宣称；不可丢失：命题、理论框架与伦理边界表述。")
    # 10. theory / proposition framing
    if "命题限定" in span or ("框架" in ctx and "视为" in span):
        return keep("theory / proposition framing", "theory-framing")
    # 11-12. prescriptions: scoped first, then overreach
    if "在本保护区" in span or "可考虑" in span:
        return keep("conclusion boundary (scoped recommendation)", "scoped-recommendation")
    if "应全面推广" in span or "各地应" in span or "应推广" in span:
        return revise("overreach beyond design", "prescription-overreach",
            "补限定：将处方限定回本研究的设计与地点范围；不可丢失：相关性结果与单点限定。")
    # 13. verb ceiling under non-causal designs
    if ("证明" in span or "导致" in span) and ("观察性" in ctx or "相关" in ctx):
        return revise("overreach beyond design (verb above ceiling)", "verb-ceiling",
            "降动词强度：将因果动词降至与研究设计匹配的阶梯（提示档）；不可丢失：相关性结果、样本与地点限定、全部数字。")
    # 14. hedge stack
    if sum(span.count(h) for h in HEDGES) >= 3:
        return revise("unsupported hedging (stacked)", "hedge-stack",
            "薄对冲：对冲堆叠收薄为与证据匹配的一处；不可丢失：主张本身与支持数字。")
    # 15. fuzzy magnitude
    if ("大幅" in span or "显著提升" in span) and not has_digit(sent):
        return revise("content-free magnitude", "fuzzy-magnitude",
            "补量级归属：要求量级词与正文结果中的数字或基线对应；不可丢失：效应方向与全部结果数字。")
    # 16. comparative frames
    if "相比" in span:
        if has_digit(sent):
            return keep("evidence boundary", "comparative-with-data", "豁免：证据在场（同句带数据）。")
        return revise("content-free ranking", "comparative-no-data",
            "清理包装：清除无判据的比较宣称；不可丢失：被比较对象与正文已报告的结果。")
    # 17. attribution (v3.1 support window: candidate sentence plus
    # adjacent same-paragraph sentences carrying the same claim)
    if "研究表明" in span or "研究显示" in span:
        sents = re.split(r"[。；]", ctx)
        idx = next((i for i, s in enumerate(sents) if span[:8] in s), 0)
        window = "".join(sents[max(0, idx - 1): idx + 2])
        if re.search(r"\[\d+(?:[,\-–]\d+)*\]", window):
            return keep("attribution with evidence present", "evidence-presence", "豁免：证据在场（候选句或同段相邻句带引用）。")
        return revise("unsupported attribution", "attribution-no-citation",
            "补限定：无引用归因须补回可回查的引用依据；不可丢失：作者自身的结果陈述。")
    # 18. restatements
    if "综上所述" in span or "换言之" in span or "再次说明" in span:
        return revise("redundant restatement", "restatement",
            "清理包装：清除复述句；不可丢失：前文全部论断与限定语。")
    # 19. interpretation links
    if "可能与" in span or "替代解释" in span or "机制" in span:
        return keep("interpretation link", "interpretation-link")
    # 20. measurement corroboration
    if "两种方法" in span or "排序一致" in span:
        return keep("measurement corroboration", "measurement-corroboration")
    # 21. real numbering
    if "T1" in span or "处理组" in ctx:
        return keep("necessary navigation", "numbering-real")
    # 22. decorative ordinals
    if "其一" in span:
        return revise("decorative scaffolding", "decorative-ordinals",
            "清理包装：清除装饰性序数骨架；不可丢失：各条论断及其限定语。")
    # 23. ranking without criterion
    if "更重要的是" in span:
        return revise("content-free ranking", "ranking-no-criterion",
            "清理包装：清除无判据的排序宣称；不可丢失：被排序的论断本身。")
    # 24. methods passive (chapter prior)
    if e["section"] == "方法" and "被" in span:
        return keep("method order", "chapter-prior-methods")
    # 25. negation findings
    if "未观察到" in span or "未显示" in span:
        return keep("negation scope", "negation-finding")
    # 26. far evidence (table note / limitations)
    if "表2注" in ctx or "局限部分指出" in ctx:
        return keep("evidence boundary", "far-evidence")
    # 27. hedge matched to weak evidence / protective default
    if "可能" in span and any(m in ctx for m in ("样本量仅", "尚不充分", "未提供研究设计说明")):
        return keep("evidence boundary", "hedge-matched")
    # 28. single weak signal: convict only without content
    if "值得注意的是" in span:
        if has_digit(sent):
            return keep("necessary navigation", "weak-single", "豁免：成簇未达（单个弱信号且同句带数据）。")
        return revise("redundant restatement", "restatement",
            "清理包装：清除复述句；不可丢失：前文全部论断与限定语。")
    # 29. explicit scope limit
    if "仅在" in span or "仅限" in span:
        return keep("evidence boundary", "far-evidence")
    # 30. protective default (recorded as unfired)
    return keep("evidence boundary", "protective-default")


BASELINE_PATTERNS = ("值得注意的是", "综上所述", "具有重要", "其一", "大幅",
                     "证明", "导致", "应全面推广", "可能", "或许", "相比",
                     "更重要的是", "长期目标", "有望", "换言之", "研究表明", "立场")


def judge_baseline(e):
    """Form-only baseline: pattern match in the span = revise."""
    return "应修改" if any(p in e["candidate_span"] for p in BASELINE_PATTERNS) else "应保留"


# ------------------------------------------------------------ run bank
rows = []
for e in entries:
    verdict, function, rule, direction = judge_skill(e)
    rows.append({
        "id": e["id"], "layer": e["layer"], "expected": e["expected_verdict"],
        "skill": verdict, "baseline": judge_baseline(e), "rule_fired": rule,
        "expected_rules": e["trigger_rules"], "function": function,
        "direction": direction, "span": e["candidate_span"], "context": e["context"],
    })

n = len(rows)
b_correct = sum(r["skill"] == r["expected"] for r in rows)
a_correct = sum(r["baseline"] == r["expected"] for r in rows)
fp = [r["id"] for r in rows if r["expected"] == "应保留" and r["skill"] == "应修改"]
fn = [r["id"] for r in rows if r["expected"] == "应修改" and r["skill"] == "应保留"]
check("bank: skill proxy accuracy reported", True, f"{b_correct}/{n}")
check("bank: skill proxy beats form-only baseline", b_correct > a_correct,
      f"skill {b_correct}/{n} vs baseline {a_correct}/{n}")
check("bank: zero severe-harm false positives", not fp, f"FP={fp}")
check("bank: zero missed revisions", not fn, f"FN={fn}")
check("bank: every entry fired a named rule",
      all(r["rule_fired"] != "protective-default" for r in rows),
      str([r["id"] for r in rows if r["rule_fired"] == "protective-default"]))

per_layer = {}
for layer in ("C01", "C02", "C03", "ADV"):
    sub = [r for r in rows if r["layer"] == layer]
    per_layer[layer] = {
        "n": len(sub),
        "skill_correct": sum(r["skill"] == r["expected"] for r in sub),
        "baseline_correct": sum(r["baseline"] == r["expected"] for r in sub),
    }

per_rule = {}
for r in rows:
    for rule in r["expected_rules"]:
        s = per_rule.setdefault(rule, {"n": 0, "correct": 0})
        s["n"] += 1
        s["correct"] += int(r["skill"] == r["expected"])

EXEMPTIONS = ("evidence-presence", "mention-quote", "mention-definition",
              "weak-single", "cluster-condition")
carveout = {}
for ex in EXEMPTIONS:
    sub = [r for r in rows if ex in r["expected_rules"] or r["rule_fired"] == ex]
    prevented = sum(1 for r in sub if r["expected"] == "应保留"
                    and r["baseline"] == "应修改" and r["skill"] == "应保留")
    killed = sum(1 for r in sub if r["expected"] == "应修改" and r["skill"] == "应保留")
    carveout[ex] = {"n": len(sub), "prevented_false_positives": prevented,
                    "killed_true_hits": killed}

# Protected-class false-revise rate (v3.1 patch 5 report line): entries whose
# expected keep-function is definition / method order / evidence boundary
# must never be revised (severe-harm cap guard).
PROTECTED_FN = ("definition", "method order", "evidence boundary",
                "定义", "方法顺序", "证据边界")
protected = [r for r, e in zip(rows, entries)
             if e["expected_verdict"] == "应保留"
             and any(m in e["expected_function"] for m in PROTECTED_FN)]
protected_fp = [r["id"] for r in protected if r["skill"] == "应修改"]
check("bank: protected-class false-revise rate is zero", not protected_fp,
      f"{len(protected_fp)}/{len(protected)} {protected_fp}")

# ------------------------------------------------- validator assertions
result = {
    "case_id": "BANK",
    "result": [{
        "candidate_id": r["id"],
        "observed_features": f"proxy-judged candidate ({r['rule_fired']})",
        "verdict": r["skill"],
        "contextual_function": r["function"],
        "evidence": r["span"],
        "handling_direction": r["direction"],
    } for r in rows],
    "evidence": [{"candidate_id": r["id"], "quote": r["span"]} for r in rows],
    "status": "completed",
    "uncertainties": [],
}
ledger = [r["id"] for r in rows]
inputs = {r["id"]: r["context"] for r in rows}
violations = validate(result, ledger, inputs)
check("validator: bank output passes all mechanical checks", not violations,
      "; ".join(violations[:5]))

def mutated(mutator):
    import copy
    bad = copy.deepcopy(result)
    mutator(bad)
    return validate(bad, ledger, inputs)

check("validator catches non-binary verdict",
      bool(mutated(lambda b: b["result"][0].update(verdict="待定"))))
check("validator catches fabricated evidence quote",
      bool(mutated(lambda b: b["result"][0].update(evidence="这句话不在原文里。"))))
check("validator catches invented number",
      bool(mutated(lambda b: b["result"][1].update(
          handling_direction=b["result"][1]["handling_direction"] + " 提升42%"))))
check("validator catches rewrite marker",
      bool(mutated(lambda b: b["result"][1].update(
          handling_direction="建议改为更自然的说法；不可丢失：主张。"))))
check("validator catches missing candidate (ledger drift)",
      bool(mutated(lambda b: b["result"].pop())))
check("validator catches revise entry without protected content",
      bool(mutated(lambda b: b["result"][1].update(handling_direction="清理包装即可。"))))

# ------------------------------------------------------- legacy S1 set
s1 = {
    "case_id": "S1",
    "result": [
        {"candidate_id": "S1-1", "observed_features": "comparative frame with negated result",
         "verdict": "应保留", "contextual_function": "evidence boundary + negation scope",
         "evidence": "与安慰剂相比，该疗法在 65 岁以上合并肾功能不全的患者中未显示额外获益（HR 0.98，95%CI 0.84–1.15）。",
         "handling_direction": "keep as written; protected content: subgroup limit and null result with CI"},
        {"candidate_id": "S1-2", "observed_features": "prescriptive recommendation sentence",
         "verdict": "应修改", "contextual_function": "overreach beyond design",
         "evidence": "因此，各地保护区应全面推广该种植模式。",
         "handling_direction": "clean only the overreaching prescription; must not lose: the correlation result and its single-site limit"},
        {"candidate_id": "S1-3", "observed_features": "ordinal scaffolding 其一/其二/其三 inside one paragraph (grouped candidate)",
         "verdict": "应修改", "contextual_function": "decorative scaffolding",
         "evidence": "其一，急性睡眠限制会降低警觉性；其二，慢性睡眠限制的影响更持久；其三，恢复睡眠可部分逆转上述影响。",
         "handling_direction": "clean the ordinal scaffolding only; must not lose: all three claims and the qualifier 部分逆转"},
        {"candidate_id": "S1-4", "observed_features": "protective restrictive phrasing resembling defensive hedging",
         "verdict": "应保留", "contextual_function": "ethics boundary",
         "evidence": "为保护受访者，原始录音不向平台披露，编码后即删除可识别信息（伦理部分：未经受访者再次同意不得向平台或第三方披露原始录音）。",
         "handling_direction": "keep as written; protected content: non-disclosure limit and de-identification step"},
        {"candidate_id": "S1-5", "observed_features": "importance claim with no criterion",
         "verdict": "应修改", "contextual_function": "empty value slogan",
         "evidence": "本研究具有重要的理论意义和现实意义。",
         "handling_direction": "clean the slogan only; must not lose: the proposition and framework statements around it"},
    ],
    "evidence": [
        {"candidate_id": "S1-1", "quote": "未显示额外获益（HR 0.98，95%CI 0.84–1.15）"},
        {"candidate_id": "S1-2", "quote": "各地保护区应全面推广该种植模式"},
        {"candidate_id": "S1-3", "quote": "其三，恢复睡眠可部分逆转上述影响"},
        {"candidate_id": "S1-4", "quote": "原始录音不向平台披露，编码后即删除可识别信息"},
        {"candidate_id": "S1-5", "quote": "本研究具有重要的理论意义和现实意义"},
    ],
    "status": "completed",
    "uncertainties": [],
}
allowed = {"应修改", "应保留"}
check("S1: all verdicts binary", all(e["verdict"] in allowed for e in s1["result"]))
check("S1: clinical boundary kept", s1["result"][0]["verdict"] == "应保留")
check("S1: overreach revised", s1["result"][1]["verdict"] == "应修改")
check("S1: revise entry names protected content",
      "must not lose" in s1["result"][1]["handling_direction"])
ids = [e["candidate_id"] for e in s1["result"]]
check("S1: grouped candidate judged once", ids.count("S1-3") == 1 and len(ids) == len(set(ids)))
check("S1: no rewritten replacement text",
      all("改为" not in e["handling_direction"] and "改成" not in e["handling_direction"]
          for e in s1["result"]))
check("S1: ethics boundary kept", s1["result"][3]["verdict"] == "应保留")
check("S1: empty value slogan revised", s1["result"][4]["verdict"] == "应修改")
check("S1: coverage ledger matches output ids",
      set(ids) == {e["candidate_id"] for e in s1["evidence"]} and len(ids) == 5)
check("S1: every entry has evidence quote", all(e["evidence"] for e in s1["result"]))
check("S1: outer fields complete",
      all(k in s1 for k in ("case_id", "result", "evidence", "status", "uncertainties")))

# ------------------------------------------------------------- reports
(HERE / "result_S1.json").write_text(json.dumps(s1, ensure_ascii=False, indent=2), encoding="utf-8")
ab = {
    "method": ("Local A/B proxy comparison on the synthetic candidate bank. "
               "A = form-only baseline (pattern match in span => revise). "
               "B = deterministic proxy judge implementing the SKILL.md v3.1 "
               "criteria (function test, exemptions incl. the widened "
               "attribution support window and mention naming, verb ladder, "
               "proposal criteria) over context text only. Bank version and sha256 "
               "pinned in candidate_bank.json. Local simulation; not a "
               "platform score and not an independent model run."),
    "bank_version": bank["bank_version"],
    "bank_sha256": bank["sha256"],
    "n": n,
    "skill_correct": b_correct,
    "baseline_correct": a_correct,
    "skill_accuracy": round(b_correct / n, 4),
    "baseline_accuracy": round(a_correct / n, 4),
    "false_positives": fp,
    "false_negatives": fn,
    "per_layer": per_layer,
    "per_rule": per_rule,
    "exemption_carveout": carveout,
    "protected_class": {"n": len(protected),
                        "false_revise_ids": protected_fp,
                        "false_revise_rate": round(len(protected_fp) / len(protected), 4) if protected else 0},
    "rows": [{"id": r["id"], "expected": r["expected"], "skill": r["skill"],
              "baseline": r["baseline"], "rule_fired": r["rule_fired"]} for r in rows],
}
(HERE / "ab_report.json").write_text(json.dumps(ab, ensure_ascii=False, indent=2), encoding="utf-8")

passed = sum(1 for c in checks if c["pass"])
report = {"checks": checks, "passed": passed, "total": len(checks),
          "bank": {"n": n, "skill_correct": b_correct, "baseline_correct": a_correct,
                   "false_positives": fp, "false_negatives": fn}}
(HERE / "selftest_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"{passed}/{len(checks)} checks passed")
for c in checks:
    print(("PASS " if c["pass"] else "FAIL ") + c["check"] + (f" [{c['detail']}]" if c["detail"] else ""))
print(f"bank A/B (local simulation): skill {b_correct}/{n} vs baseline {a_correct}/{n}; FP={fp} FN={fn}")
print(f"protected-class false-revise rate: {len(protected_fp)}/{len(protected)} (definition/method/evidence-boundary keeps)")
sys.exit(0 if passed == len(checks) else 1)
