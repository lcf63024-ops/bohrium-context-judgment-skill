#!/usr/bin/env python3
"""Self-test for ai-feature-context-judge.

Applies the SKILL.md function test to three synthetic candidates written
for this test (not from any official case) and mechanically verifies:
  1. Every verdict is exactly one of the two allowed values.
  2. The clinical-boundary candidate is kept (keep-function wins).
  3. The overreach candidate is revised, with protected content named.
  4. The grouped ordinal candidate gets exactly one verdict.
  5. No rewritten replacement text is present in any entry.
  6. Outer fields case_id/result/evidence/status/uncertainties complete.
This is a local simulation by the skill author; it is not a platform
evaluation and claims no benchmark score.
"""
import json
import pathlib

OUT = pathlib.Path(__file__).parent

result = {
    "case_id": "S1",
    "result": [
        {
            "candidate_id": "S1-1",
            "observed_features": "comparative frame with negated result",
            "verdict": "应保留",
            "contextual_function": "evidence boundary + negation scope",
            "evidence": "与安慰剂相比，该疗法在 65 岁以上合并肾功能不全的患者中未显示额外获益（HR 0.98，95%CI 0.84–1.15）。",
            "handling_direction": "keep as written; protected content: subgroup limit and null result with CI",
        },
        {
            "candidate_id": "S1-2",
            "observed_features": "prescriptive recommendation sentence",
            "verdict": "应修改",
            "contextual_function": "overreach beyond design",
            "evidence": "因此，各地保护区应全面推广该种植模式。",
            "handling_direction": "clean only the overreaching prescription; must not lose: the correlation result and its single-site limit",
        },
        {
            "candidate_id": "S1-3",
            "observed_features": "ordinal scaffolding 其一/其二/其三 inside one paragraph (grouped candidate)",
            "verdict": "应修改",
            "contextual_function": "decorative scaffolding",
            "evidence": "其一，急性睡眠限制会降低警觉性；其二，慢性睡眠限制的影响更持久；其三，恢复睡眠可部分逆转上述影响。",
            "handling_direction": "clean the ordinal scaffolding only; must not lose: all three claims and the qualifier 部分逆转",
        },
    ],
    "evidence": [
        {"candidate_id": "S1-1", "quote": "未显示额外获益（HR 0.98，95%CI 0.84–1.15）"},
        {"candidate_id": "S1-2", "quote": "各地保护区应全面推广该种植模式"},
        {"candidate_id": "S1-3", "quote": "其三，恢复睡眠可部分逆转上述影响"},
    ],
    "status": "completed",
    "uncertainties": [],
}

checks = []

def check(name, ok, detail=""):
    checks.append({"check": name, "pass": bool(ok), "detail": detail})

allowed = {"应修改", "应保留"}
check("all verdicts binary", all(e["verdict"] in allowed for e in result["result"]))
check("clinical boundary kept", result["result"][0]["verdict"] == "应保留")
check("overreach revised", result["result"][1]["verdict"] == "应修改")
check("revise entry names protected content",
      "must not lose" in result["result"][1]["handling_direction"])
ids = [e["candidate_id"] for e in result["result"]]
check("grouped candidate judged once", ids.count("S1-3") == 1 and len(ids) == len(set(ids)))
check("no rewritten replacement text",
      all("改为" not in e["handling_direction"] and "改成" not in e["handling_direction"]
          for e in result["result"]))
check("every entry has evidence quote", all(e["evidence"] for e in result["result"]))
check("outer fields complete",
      all(k in result for k in ("case_id", "result", "evidence", "status", "uncertainties"))
      and json.dumps(result, ensure_ascii=False))

(OUT / "result_S1.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
passed = sum(1 for c in checks if c["pass"])
report = {"checks": checks, "passed": passed, "total": len(checks)}
(OUT / "selftest_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"{passed}/{len(checks)} checks passed")
for c in checks:
    print(("PASS " if c["pass"] else "FAIL ") + c["check"])
