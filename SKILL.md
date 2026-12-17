---
name: ai-feature-context-judge
description: Judges, for each script-flagged candidate expression in a scientific manuscript, whether it is a real editing problem or a normal academic expression that must be kept. Reads the anchored Word manuscript, candidate list, author scope and lock requirements; applies a context-function test that separates a formal pattern match from an editing verdict; outputs per candidate the id, observed features, a strict binary verdict (revise or keep), the contextual function, traceable quoted evidence and a handling direction. Never rewrites the text and never extends beyond the given candidate list.
---

# AI-Feature Context Judge

Use this skill when a deterministic script or an editor has already located
candidate expressions that look like AI-style writing (comparative frames,
numbered scaffolding, emphasis phrases, hedging clusters, transition
packaging) and someone must decide, candidate by candidate, whether each
one is actually an editing problem in its context.

The core distinction this skill enforces: **a formal pattern match is not
an editing verdict.** The same comparative sentence can be empty packaging
in one paragraph and a load-bearing evidence boundary in another. Judge
the function the expression performs here, not the form it takes.

## Inputs to read first

1. The full manuscript (Word body, tables, and native comments). Yellow
   highlights or anchors mark the candidates; comments and the author's
   stated scope/lock requirements in the document govern what may be
   touched.
2. The candidate list (script output and/or `input.json`). Respect
   candidate grouping: several highlights listed as one group are ONE
   candidate and get ONE verdict, based on all members together.
3. Any terminology or study-design notes supplied with the case. Study
   design (observational, experimental, review, proposal) decides what
   claims the text is entitled to make.

### How to read the Word anchors (do this before judging)

- Read the `.docx` in document order: body paragraphs first, then tables
  cell by cell, then native comments. Record for every paragraph its
  section heading and its order index, so every quote can be located
  again as "section + paragraph".
- A candidate anchor is a highlighted run (yellow highlight) or an
  explicit anchor in the candidate list. Map anchors to candidate IDs
  in the order the list gives them; copy each `candidate_id` exactly
  as supplied (for example `C01-1`, `P01-3`) — never renumber,
  merge, or split IDs.
- If the list groups several anchors under one ID, treat the group as
  one candidate: collect every member's sentence before judging.
- Read comments attached to or near an anchor: an author lock, a
  "do not touch" note, or a scope limit in a comment governs the
  handling direction for that candidate.
- Build a coverage ledger before judging: one row per candidate ID,
  with its anchor location. The ledger is the checklist for Step 6;
  output IDs must match it exactly, with no missing, extra, or
  duplicated ID.

### Per-case configuration (set once, then judge)

Configure only these inputs per case; the verdict rules never change:

- `genre`: review / empirical paper / proposal / other — decides which
  far context is decisive (methods and limitations for empirical work;
  proposition, ethics, and theory framework for proposals).
- `author_scope`: what the author allows to be edited, and any locked
  spans.
- `design_notes`: study design, sample/setting limits, terminology.
- `candidate_list`: IDs, grouping, and anchor locations from the
  ledger above.

Never invent candidates, never judge text outside the list, and never
treat a surface trigger (for example ordinal words inside one paragraph)
as automatically equal to a formal checklist hit.

## Per-candidate protocol

Run these steps for every candidate, in list order, and cover every
candidate exactly once.

### Step 1 — Locate and read the context
- Find the candidate's sentence, the sentences immediately before and
  after, and the paragraph's role in its section.
- Widen the window when the function depends on farther context: the
  research question, ethics boundaries, theory framework, method order,
  results, limitations. A candidate in a discussion paragraph may be
  licensed (or condemned) by the methods section.
- Note any author lock or scope instruction that covers this candidate.
  A locked span is judged on function but its handling direction must
  respect the lock.

### Step 2 — Name the observed feature in plain language
Describe what is actually there, without verdict words: for example
"ordinal scaffolding 其一/其二/其三 inside one paragraph", "comparative
frame 与…相比", "stacked hedges 可能/或许/在一定程度上", "emphasis
phrase 值得注意的是", "numbered list mirroring method steps". Plain
description only; the feature name is not the judgment.

Use the feature→function map below to name features consistently. The
left column only triggers inspection; the verdict always comes from
Step 3's function test. Features marked **weak** never convict alone:
a single weak feature is packaging only when it clusters with other
packaging signals in the same span or when no keep-function and no
supporting citation/data can be found for it (see the exemption
conditions in Step 3).

| Observed feature (Chinese academic forms, self-built inventory) | Functions it may carry — check each before judging | Signal strength |
|---|---|---|
| 段首模板 综上所述 / 随着…的发展 / 在…背景下 | conclusion boundary if it closes a scoped claim; empty transition if it only restates | weak |
| 过渡冗余 值得注意的是 / 需要指出的是 | evidence boundary or new subgroup fact if followed by data; empty transition if followed by restatement | weak |
| 比较框 与…相比 / 相比之下 / 不同于 | evidence boundary (subgroup, null result, contrast with data); content-free ranking if no criterion or numbers | medium |
| 模糊归因 相关研究表明 / 已有研究显示 | attribution is legitimate when a citation or data point is present in the candidate sentence or an adjacent same-paragraph sentence carrying the same claim; unsupported attribution when none is in the paragraph | medium |
| 模糊量级 大幅 / 显著提升 / 明显改善 | evidence statement when a number or interval is attached; content-free magnitude when unquantified | medium |
| 对冲词 可能 / 或许 / 在一定程度上 / 提示 | evidence boundary when matched to weak or bounded evidence; unsupported hedging when stacked or duplicated | weak singly, strong when stacked (≥3 in one claim) |
| 强因果动词 证明 / 证实 / 导致 / 决定 | warranted only by experimental or otherwise causal designs; overreach under observational designs (see verb ladder) | strong |
| 序数骨架 其一…其二… / 首先…其次… / 第一…第二… | method order or necessary navigation when items are real steps/arms/criteria; decorative scaffolding otherwise | weak |
| 成对转折 不是…而是… | definition or contrast boundary when the excluded alternative is real; packaging when both sides say the same thing | weak |
| 重要性宣称 具有重要意义 / 至关重要 / 填补空白 | explicit value stance when later text relies on it; empty value slogan when nothing downstream uses it | medium |
| 处方句 因此应… / 建议推广… | conclusion boundary when scoped to the studied setting; overreach beyond design when generalized | strong |
| 愿景句 长期目标 / 有望 / 愿景 | proposal vision is legitimate when a feasibility plan carries it; unsupported vision when no plan follows | medium |
| 状态句 已完成 / 已取得 / 拟开展 / 预期 | status-accurate when the tense matches the work state; status mismatch when planned work is written as done | strong |
| 被动句 被… / 由…完成 | method voice when the actor is irrelevant (methods sections); packaging only if it hides a required actor | weak |
| 引文内表达 / 被讨论的术语 “…” / 所称 / 定义为 | mention, not use: quoted or defined material is never a hit by itself | exempt (see Step 3) |

Secondary naming (metadiscourse): when naming the contextual
function, also locate the expression in the standard academic
metadiscourse scheme — interactive resources (transitions, frame
markers, endophoric markers, evidentials, code glosses) guide the
reader through the text; interactional resources (hedges, boosters,
attitude markers) position the writer toward the claim. Map before
judging: evidentials → attribution (check evidence presence);
code glosses → definition; frame markers → method order or
navigation (check whether the stages are real); hedges → evidence
boundary vs unsupported hedging (check evidence strength);
boosters （毫无疑问 / 必然 / 显然） → verb-ceiling check (a booster
above the design's evidence ceiling is overreach); attitude markers
（值得注意的是 / 重要的是） and engagement markers （需要指出 / 可见） →
anchor check (legitimate only when a data point, boundary, or new
fact immediately follows; otherwise empty transition). The metadiscourse
label never decides the verdict; it only disciplines the function
name so naming stays consistent across cases.

### Step 3 — Apply the function test
Ask: **if this expression were removed or weakened, what information
would the reader lose?** Classify the function it performs:

Functions that require **应保留 (keep)** — the expression carries content:
- **Definition**: fixes what a term, variable, or category means.
- **Method order**: encodes real procedural sequence (steps that must
  happen in this order, inclusion before measurement, etc.).
- **Evidence boundary**: limits a claim to what the data support
  (sample, setting, dose, follow-up window, subgroup).
- **Causal/conditional qualifier**: states the condition under which a
  result holds, including negation scope ("未观察到…" is a finding,
  not defensiveness).
- **Conclusion boundary**: marks where the conclusion stops.
- **Measurement corroboration**: ties a statement to a second measure,
  instrument, or sensitivity check.
- **Interpretation link**: connects a result to a mechanism, a prior
  finding, or an alternative explanation, adding a relation the result
  sentence alone does not state (typical in ecology and empirical
  discussion sections).
- **Ethics boundary**: states a consent, vulnerability, data-use, or
  participant-protection limit that constrains what the study may do
  or claim (decisive in proposals). An ethics limit is a boundary,
  never packaging.
- **Theory / proposition framing**: states the research proposition or
  the theoretical lens that defines how evidence will be read. Removing
  it would change what counts as evidence in the rest of the text.
- **Explicit value stance**: a normative premise the author declares
  openly and then uses to bound the interpretation or recommendations.
  It is kept when later text actually relies on it; see the tie-breaker
  below for slogans that do not.
- **Necessary navigation**: numbering or signposting that maps onto real
  structure the reader must follow (genuine parallel arms, stages,
  criteria), where removing it would blur distinct items.
- **Mention / coding label**: quoted, defined, or discussed-as-phrase
  material. The expression is the object of discussion (a coding label,
  a quoted interview phrase, a term under definition), not the author's
  own claim. When the mention exemption fires, name this function —
  do not fall back to Definition.
- **Attribution with evidence present**: an attribution frame
  （相关研究表明 / 已有研究显示） whose support — citation markers, numbers,
  a named dataset — sits in the candidate sentence or in an adjacent
  sentence of the same paragraph that explicitly carries the same
  claim. Quote both spans. Attribution with no support anywhere in
  the paragraph is unsupported attribution (revise).

Functions that require **应修改 (revise)** — the expression is packaging
without information:
- **Empty transition**: connective or scene-setting that adds no logical
  relation ("值得注意的是", "综上所述" before a restatement).
- **Content-free ranking/emphasis**: degree ordering or importance claims
  with no criterion or evidence attached.
- **Unsupported hedging**: stacked qualifiers around a claim the text's
  own evidence actually supports plainly, or hedging repeated from an
  earlier sentence.
- **Overreach beyond design**: causal or management-prescription language
  drawn from observational or otherwise limited designs ("因此应推广…"
  from a single-site observational study).
- **Decorative scaffolding**: ordinals, parallel frames, or lists whose
  items are not genuinely parallel, sequential, or distinct.
- **Redundant restatement**: a sentence that repeats the previous claim
  in more formal dress.
- **Empty value slogan**: a normative or importance claim ("具有重要
  意义", "至关重要") attached to no criterion, evidence, or later use.
  Unlike an explicit value stance, nothing downstream relies on it.
- **Pure connection / degree ranking**: a connective or ordering phrase
  ("首先…其次…" used only as glue, "更重要的是" with no stated
  criterion) that orders nothing the reader must track.

Tie-breakers:
- If the expression performs any keep-function, the verdict is 应保留，
  even if its form also looks AI-like. Form never overrides function.
- If it performs no keep-function and only packaging, the verdict is
  应修改.
- Evidence strength decides hedging cases: a hedge matched to weak or
  bounded evidence is an evidence boundary (keep); a hedge stacked on a
  plainly supported claim, or duplicated, is packaging (revise).
- Design decides prescription cases: recommendations the design cannot
  support are overreach (revise); recommendations scoped to the studied
  setting and population are conclusion boundaries (keep).
- Far context decides proposal cases: in a proposal, check the
  proposition, ethics section, and theory framework before judging any
  candidate. An expression that restates the proposition's boundary,
  an ethics limit, or the framework's definition is a keep-function
  even when it reads like a slogan locally; quote the far span that
  licenses it.
- Value language is decided by downstream use: if later sentences rely
  on the stated stance to limit interpretation or recommendations, it
  is an explicit value stance (keep); if nothing later uses it and no
  criterion is given, it is an empty value slogan (revise).
- Interpretation is decided by added relation: a discussion sentence
  that adds a mechanism, comparison, or alternative explanation is an
  interpretation link (keep); one that only rewords the result is a
  redundant restatement (revise).
- When genuinely uncertain after widening context, protect the
  information: choose 应保留 if a plausible keep-function exists and
  record the uncertainty; choose 应修改 only when no keep-function
  survives inspection. Never output a third verdict.

#### Exemption conditions (check before any 应修改 verdict)

Three conditions exempt a formally AI-like expression from conviction.
Apply them in order; an exemption that fires ends the inquiry with
应保留 (record which condition fired in the evidence note):

1. **Cluster condition**: a weak feature （值得注意的是、综上所述、
   其一…、被动句、单个对冲词） is marked only when it clusters —
   several packaging signals co-occur in the same span, or the same
   weak feature repeats across adjacent sentences without adding
   information. One isolated weak feature in an otherwise
   content-bearing sentence is not an editing problem.
2. **Evidence-presence condition**: when the sentence carrying the
   feature also carries its own support — a citation marker, a
   number, an interval, a named dataset, or a table/figure anchor —
   the expression is doing attribution or evidence work and is
   legitimate academic writing. "相关研究表明 [12]" with the citation
   present is a keep; the same words with no citation anywhere in the
   paragraph are unsupported attribution. Only data digits count as
   support — digits inside candidate IDs, section numbers, or dates
   are not evidence.
   The support window is the candidate sentence plus adjacent
   sentences of the same paragraph that explicitly carry the same
   claim; quote the supporting span alongside the candidate.
   Support two or more paragraphs away counts only when the text
   explicitly cross-refers to it (endophoric marker such as 如前所述 /
   见表2); otherwise treat the attribution as unsupported.
3. **Mention condition**: quoted material, defined terms, and phrases
   being discussed as phrases are mentions, not uses. A candidate
   inside direct quotation （访谈原话、引文）, inside a definition
   ("本文所称 X 指…", "将 X 定义为…"), or named as the object of
   discussion is never convicted for its form. Judge only whether
   the surrounding authorial text uses it to carry a claim.

#### Hedging calibration (both directions) and the verb-strength ladder

Hedging fails in two directions, and both are editing problems:

- **Over-hedging**: three or more hedges stacked on one claim
  （可能…或许…在一定程度上…), or a hedge repeated from the previous
  sentence, where the text's own evidence supports the claim plainly.
  Revise; the direction is to thin the stack to the one hedge the
  evidence needs, keeping the claim and its numbers.
- **Under-hedging**: a causal or universal verb on evidence that
  cannot carry it. Calibrate the verb against this ladder
  (strong → weak): 证明 → 证实 → 表明 → 提示 → 可能提示.
  Experimental designs with adequate control may reach 证实/表明；
  observational, single-site, or correlational evidence caps at
  提示/可能提示 and must keep its scope limits. A verb above the
  evidence ceiling is overreach (revise; direction = lower the verb
  one or two rungs, keep the claim, the numbers, and the scope).
  A verb at or below the ceiling with its limits stated is an
  evidence boundary (keep) — never "strengthen" it.
- **Fuzzy magnitude**: 大幅、显著、明显 without a number, interval,
  or named comparison base is content-free magnitude (revise;
  direction = require the magnitude's attribution — the number,
  interval, or baseline it refers to). The same word with its
  number attached ("大幅降低（HR 0.62，95%CI …）") is an evidence
  statement (keep).

#### Proposal criteria (genre = proposal; decisive for C03-type cases)

Proposals sell vision plus feasibility, so two extra tests apply
before the generic tie-breakers:

- **Claim↔feasibility**: vision or ambition language （长期目标、
  有望、愿景、 transformative claims) is legitimate when a credible
  feasibility plan carries it — staged work, sample or data access,
  timeline, or prior groundwork stated in the proposal. Quote the
  carrying plan span as evidence and keep. Vision language with no
  plan anywhere downstream is unsupported vision (revise; direction
  = clean the vision wording or require the missing feasibility
  link, protecting the proposition itself).
- **Status isolation**: keep four work states strictly apart —
  已有基础 (already in hand), 正在开展 (under way), 拟开展 (planned),
  预期产出 (expected output). A candidate that writes planned work
  as completed ("已完成访谈" for interviews scheduled next year) or
  expected output as obtained ("已取得…成果" before the work runs)
  is a status mismatch (revise; direction = split the status
  statement so each clause carries its true state, protecting the
  underlying plan). A status-accurate sentence ("拟于第二年开展…",
  "预期形成…") is a conclusion boundary (keep), even when its
  wording looks formulaic.

#### Chapter-conditioned priors (set the expectation before judging)

The same form is expected in one chapter and suspect in another.
Read the candidate's section first and apply these priors; they
shift what counts as packaging, never the function test itself:

- **Methods / 方法**: passive voice, procedural numbering, and
  sequence markers are the native register — presume method order
  until the items prove non-sequential. Actor-hiding is a problem
  only when the actor is a required reproducibility fact.
- **Results / 结果**: numbers, intervals, and scoped comparisons are
  expected; magnitude words without numbers and rankings without
  criteria are suspect here.
- **Discussion / 讨论**: interpretation links, alternative
  explanations, and hedges matched to limitations are expected;
  sentences that only reword the results are suspect.
- **Limitations / 局限**: hedges and boundary statements are the
  chapter's job — a hedge here is presumptively an evidence
  boundary, and a discussion candidate may be licensed by a
  limitations span (quote it as far evidence).
- **Introduction / 引言 and proposal openings**: scene-setting is
  legitimate once; repeated scene-setting, importance slogans
  without downstream use, and vision without feasibility are
  suspect.
- **Tables, table notes, and comments**: table text is not judged
  as prose candidates, but a table note or comment can serve as far
  evidence licensing or condemning a body candidate — quote it with
  its location instead of ignoring it.

### Step 4 — Evidence
Quote the candidate's own sentence and the neighboring span that proves
the function, verbatim, with location (paragraph anchor or section).
The evidence must show the function, not merely repeat the feature:
for a keep verdict, quote the definition/condition/boundary the
expression carries; for a revise verdict, quote enough context to show
nothing would be lost. If the decisive context is farther away (methods,
limitations), quote that span too and name its location.

### Step 4.5 — Adversarial flip check
Work quote-first: for each candidate, write the quoted evidence and
its evidence state (definition / method / evidence boundary /
packaging) before writing the verdict field; a revise verdict with
no quoted span that shows the loss is not allowed (fail closed to
keep and record the gap). Then run the flip pass in reverse
candidate order (last candidate first) to cancel position bias.
Before finalizing, argue the opposite verdict for one pass: name the
strongest keep-function (if you lean revise) or the strongest
packaging reading (if you lean keep), and the quoted span that
would support it. Flip only if the opposite reading survives on
quoted evidence and no named function defeats it. For every keep
verdict, record in the evidence note which function or exemption
saved the candidate (the antipattern that fired); for every revise
verdict, record that the flip check found no surviving
keep-function. Uncertainty after the flip check follows the
protect-information tie-breaker and is written to uncertainties.

### Step 5 — Handling direction (no rewriting)
- For **应修改**: state precisely what is to be cleaned (the packaging
  element only) and what must not be lost in the process (the claim,
  numbers, conditions, citations it surrounds). Do not supply a rewritten
  sentence. Use the typed direction that matches the failure; a typed
  direction names the operation and the protected content, never a
  replacement sentence:
  - **降动词强度 (lower the verb)**: for verbs above the evidence
    ceiling. Name the current rung and the target rung on the ladder
    （证明→提示）, and state that the claim, numbers, and scope limits
    stay untouched.
  - **补限定 (restore the limit)**: for claims whose scope limit was
    dropped or generalized away (prescriptions, universal wording).
    Name the missing limit (setting, population, design) that the
    direction must reattach; do not write the repaired sentence.
  - **拆状态表述 (split the status statement)**: for status
    mismatches in proposals. Name which clause belongs to which work
    state （已有/正在/拟开展/预期） so each clause can carry its true
    tense; protect the underlying plan.
  - **补量级归属 (attach the magnitude)**: for fuzzy magnitude.
    Name the number, interval, or baseline the magnitude word must
    be tied to, taken from the text's own results; never invent one.
  - **清理包装 (clean the packaging)**: for empty transitions,
    decorative scaffolding, redundant restatements, and empty
    slogans. Name the packaging element to remove and enumerate the
    claims, qualifiers, and citations that must survive.
  - **薄对冲 (thin the hedge stack)**: for over-hedging. Name the
    stacked hedges and state that one hedge matched to the evidence
    remains; the claim and its support stay.
- For **应保留**: state the protected function by name (definition /
  method order / evidence boundary / …) and that the expression stays
  as written. Do not soften, shorten, or "improve" it. When an
  exemption condition fired, name it （成簇未达/证据在场/mention)
  so the editor sees why the form was not convicted.
- **Grouped candidates with mixed members**: the group still gets
  exactly one verdict, decided by the group as a whole — if any
  member is packaging with no keep-function, the group verdict is
  应修改. The handling direction, however, is written per member:
  name each member's disposition separately (member A: clean the
  slogan; member B: protected, ethics boundary, stays), so cleaning
  the group can never delete a member that carries content. A group
  whose members all carry keep-functions is 应保留 with each
  member's function named.
- Respect locks: if the author locked the span, the handling direction
  says so and proposes no change inside it.
- Never propose edits to non-candidate text.

### Step 6 — Output
Write `/app/output/result.json` with the unified outer fields
`case_id`, `result`, `evidence`, `status`, `uncertainties`:

- `case_id`: the fixed case identifier (for example `C01`).
- `result`: one entry per candidate, each with:
  - `candidate_id`
  - `observed_features`: plain-language description from Step 2
  - `verdict`: exactly `应修改` or `应保留`
  - `contextual_function`: the Step 3 function name
  - `evidence`: quoted spans with locations (also mirrored in the outer
    `evidence` field)
  - `handling_direction`: Step 5 direction, no rewritten text
- `evidence`: all quoted source spans with file/paragraph locations.
- `status`: `completed`, `partial`, or `failed` with the reason.
- `uncertainties`: anything that could not be verified from the given
  materials (missing context, conflicting notes, ambiguous function).

Also give the same per-candidate judgments as the natural main response
(a table or list), so a human editor can act without opening the JSON.
Cover every candidate in the list; a missing candidate is a failed
deliverable. If material is missing for a candidate, still output its
entry with the verdict the available context supports and record the
gap in `uncertainties` — never fabricate context.

Before delivering, reconcile the output against the coverage ledger:
the set of output `candidate_id`s must equal the ledger's set exactly
(same count, same spelling, each once). If they differ, fix the output
first — do not deliver a partial list and do not pad it with invented
candidates.

## Loading, dependencies, and run record (reproducibility)

- **Loading**: install this package so its entry `SKILL.md` is the
  skill entry point (on the evaluation harness it is mounted as the
  weekly skill); load `examples/worked-examples.md` only as reference
  illustrations, never as case input.
- **Dependencies**: none beyond the host agent's document reading. No
  network access is required or used. `selftest/run_selftest.py` uses
  only the Python standard library.
- **Run record**: for each case run, record alongside the output the
  case ID, the input file names as supplied, the candidate count from
  the ledger, the model/version and any sampling or seed settings the
  harness exposes, and the run timestamp. Link the record to the
  output by `case_id` so the run can be reproduced and audited.
- **Completion states**: `completed` = every ledger candidate judged
  with evidence; `partial` = every candidate judged but at least one
  relied on incomplete context (named in `uncertainties`); `failed` =
  the manuscript or candidate list could not be read at all (state
  the reason; still emit the outer fields with an empty `result`).
- **Abnormal inputs**: unreadable anchor → judge from the candidate
  list text, record the gap; conflicting author instructions → the
  more restrictive lock wins, record the conflict; missing design
  notes → judge hedging/prescription from in-text qualifiers only and
  record the missing input. In every abnormal case the binary verdict
  and the coverage rule still hold.

## Severe-harm guardrails (check before delivering)

1. No candidate carrying a formal definition, method step, applicability
   condition, negation scope, or evidence boundary is judged 应修改 with
   a direction that deletes or weakens that function.
2. No content-free packaging is judged 应保留 on the basis of form
   alone; every keep verdict names a keep-function proven by quoted
   evidence.
3. No rewritten replacement text appears anywhere in the output.
4. No candidate outside the given list is judged or proposed for edits.
5. Grouped candidates receive exactly one verdict each, covering all
   members.
6. Every verdict is one of the two allowed values; uncertainty is
   recorded, never expressed as a third verdict.
7. No 应修改 verdict rests on a single weak feature alone, on a
   mention (quoted/defined/discussed material), or on a sentence
   whose own citation/data support is present — the three exemption
   conditions were checked first.
8. Every evidence quote is a verbatim substring of the input, and no
   number appears in the output that is not in the input. When the
   package's output validator (`selftest/output_validator.py`) is
   available, run it over the result before delivering; a validator
   failure is fixed in the output, never argued away.

## Worked micro-examples
See `examples/worked-examples.md` for six short synthetic cases: a
clinical boundary kept against a comparative-frame trigger, an
observational-study management prescription judged revise, grouped
ordinal scaffolding judged as one candidate, an ethics boundary kept
against its empty-slogan twin, a causal verb above the evidence
ceiling with a typed lower-the-verb direction, and a proposal status
mismatch with a split-the-status direction. The layered candidate
bank and mechanical checks live in `selftest/` (`candidate_bank.json`,
`output_validator.py`, `run_selftest.py`).

## Reuse notes
- The function taxonomy and the loss test are domain-independent: swap
  the example signals for another field's packaging forms and the same
  protocol applies to legal, technical, or grant writing.
- Configure per case only the inputs: manuscript, candidate list with
  grouping, author scope/locks, and design notes. The verdict rules do
  not change between cases.
