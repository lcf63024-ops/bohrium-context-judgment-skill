# Worked micro-examples (synthetic, written for this skill)

Three short invented cases showing the function test in action. None of
these texts come from any official case.

## Example 1 — Comparative frame carrying a clinical boundary → 应保留

Context (medical review): "与安慰剂相比，该疗法在 65 岁以上合并肾功能不全的
患者中未显示额外获益（HR 0.98，95%CI 0.84–1.15）。"
Candidate: the comparative frame "与安慰剂相比…未显示额外获益".
- Observed feature: comparative frame with a negated result.
- Function test: removing the frame or the negation would delete the
  subgroup boundary and the negative finding itself. The expression
  carries an evidence boundary and a negation scope.
- Verdict: 应保留. Handling: keep as written; the protected content is
  the subgroup limit and the null result with its confidence interval.

## Example 2 — Management prescription from an observational study → 应修改

Context (ecology paper, single-site observational survey): results show a
correlation between canopy cover and bird diversity at one reserve. The
discussion candidate reads: "因此，各地保护区应全面推广该种植模式。"
- Observed feature: prescriptive recommendation sentence.
- Function test: the design is observational and single-site; the
  sentence generalizes a management prescription the evidence cannot
  support. No definition, boundary, or measurement is carried by the
  prescriptive wording itself.
- Verdict: 应修改. Handling: clean only the overreaching prescription;
  the underlying correlation result and its site limit must not be lost.
  No replacement sentence is supplied.

## Example 3 — Grouped ordinals judged as one candidate → 应修改

Context (one paragraph): "其一，急性睡眠限制会降低警觉性；其二，慢性睡眠
限制的影响更持久；其三，恢复睡眠可部分逆转上述影响。" The input lists
其一…其三 as one grouped candidate.
- Observed feature: ordinal scaffolding inside a single paragraph.
- Function test: the three clauses are not procedural steps, parallel
  study arms, or criteria the reader must track separately; the ordinals
  add ceremony, not structure. The claims themselves carry the content.
- Verdict: 应修改 (one verdict for the group). Handling: clean the
  ordinal scaffolding only; all three claims and their qualifiers
  （部分逆转） must be preserved.
