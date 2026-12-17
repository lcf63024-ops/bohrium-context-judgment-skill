# Worked micro-examples (synthetic, written for this skill)

Six short invented cases showing the function test in action. None of
these texts come from any official case or any published paper.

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

## Example 4 — Ethics boundary in a sociology proposal → 应保留 (and its slogan twin → 应修改)

Context (project proposal): the proposition studies delivery riders'
income instability; the ethics section states "访谈录音仅用于本研究编码，
未经受访者再次同意不得向平台或第三方披露原始录音。" A candidate in the
methods section reads: "为保护受访者，原始录音不向平台披露，编码后即删除
可识别信息。"
- Observed feature: protective/restrictive phrasing that resembles
  defensive hedging.
- Function test: the sentence operationalizes the ethics boundary from
  the ethics section (far context). Removing or weakening it would
  delete a participant-protection limit the study is bound by.
- Verdict: 应保留. Handling: keep as written; protected content is the
  non-disclosure limit and the de-identification step. Evidence quotes
  both the candidate sentence and the ethics-section span.

Contrast in the same proposal: "本研究具有重要的理论意义和现实意义。"
- Observed feature: importance claim with no criterion.
- Function test: no later sentence relies on this claim to bound the
  interpretation, and no criterion or evidence is attached; it is an
  empty value slogan, not an explicit value stance.
- Verdict: 应修改. Handling: clean the slogan only; the proposition
  and framework statements around it must not be lost.

## Example 5 — Causal verb above the evidence ceiling → 应修改 (typed direction)

Context (review of observational cohorts): "本综述纳入的均为观察性队列
研究。现有证据证明了补充剂导致心血管事件减少。"
- Observed feature: strong causal verbs 证明/导致 on correlational
  evidence.
- Function test: the design is observational, so the verb ceiling is
  提示/可能提示 on the ladder 证明→证实→表明→提示→可能提示. The
  verbs claim a causal warrant the evidence cannot carry; the
  correlation itself and its scope limits are real content.
- Verdict: 应修改. Handling (typed: 降动词强度）: lower the verb to
  the rung the design supports; protected content is the correlation
  result, the sample and setting limits, and every number. No
  replacement sentence is supplied.

## Example 6 — Proposal status mismatch → 应修改 (typed direction)

Context (project proposal): "研究计划于第二年开展骑手访谈。项目已完成
全部访谈并形成了完整的编码框架。"
- Observed feature: completed-state wording 已完成 for work the plan
  schedules next year.
- Function test: status isolation keeps 已有基础 / 正在开展 / 拟开展 /
  预期产出 apart. The candidate writes planned interviews as done —
  a status mismatch, not a boundary statement.
- Verdict: 应修改. Handling (typed: 拆状态表述）: split the status
  statement so each clause carries its true state; protected content
  is the underlying plan and its timeline.
