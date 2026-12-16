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
- **Necessary navigation**: numbering or signposting that maps onto real
  structure the reader must follow (genuine parallel arms, stages,
  criteria), where removing it would blur distinct items.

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
- When genuinely uncertain after widening context, protect the
  information: choose 应保留 if a plausible keep-function exists and
  record the uncertainty; choose 应修改 only when no keep-function
  survives inspection. Never output a third verdict.

### Step 4 — Evidence
Quote the candidate's own sentence and the neighboring span that proves
the function, verbatim, with location (paragraph anchor or section).
The evidence must show the function, not merely repeat the feature:
for a keep verdict, quote the definition/condition/boundary the
expression carries; for a revise verdict, quote enough context to show
nothing would be lost. If the decisive context is farther away (methods,
limitations), quote that span too and name its location.

### Step 5 — Handling direction (no rewriting)
- For **应修改**: state precisely what is to be cleaned (the packaging
  element only) and what must not be lost in the process (the claim,
  numbers, conditions, citations it surrounds). Do not supply a rewritten
  sentence.
- For **应保留**: state the protected function by name (definition /
  method order / evidence boundary / …) and that the expression stays
  as written. Do not soften, shorten, or "improve" it.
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

## Worked micro-examples
See `examples/worked-examples.md` for three short synthetic cases: a
clinical boundary kept against a comparative-frame trigger, an
observational-study management prescription judged revise, and grouped
ordinal scaffolding judged as one candidate.

## Reuse notes
- The function taxonomy and the loss test are domain-independent: swap
  the example signals for another field's packaging forms and the same
  protocol applies to legal, technical, or grant writing.
- Configure per case only the inputs: manuscript, candidate list with
  grouping, author scope/locks, and design notes. The verdict rules do
  not change between cases.
