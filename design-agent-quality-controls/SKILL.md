---
name: design-agent-quality-controls
description: Identify Agent quality risks, design and verify concrete quality-control Units, and learn from cases where controls failed or residual defects occurred. Use for business Agent quality risk discovery, control design/review, case feedback, root-cause analysis, updating A–D knowledge assets and synchronizing the quality-control skill.
---

# Design Agent quality controls

For a new Agent, move from **business goal → possible failure → evidence → Unit combination → case-specific control → verification**. For a case after implementation, follow the feedback workflow below. Keep proposed controls separate from observed implementation and outcome.

## Reference navigation

- Read [risk-catalog.md](references/risk-catalog.md) for the Q01–Q13 boundaries and 52 concrete A 情形 (risk evidence, consequences, candidate Units and minimum effect). Search by Q number or business failure; do not automatically adopt every candidate Unit.
- Read [unit-catalog.md](references/unit-catalog.md) for B 单元 functionality, ①–④ measures, D 方法 implementation and D 验证 boundaries/tests. Read the entries for each candidate and adjacent Unit before final selection.
- Read [case-flows.md](references/case-flows.md) when sequencing controls, designing exceptional paths or comparing an analogous case. These six cases are *design inferences*, not production evidence.
- Read [concretization-examples.md](references/concretization-examples.md) when turning general D 方法 wording into case-specific instructions. The source workbook's A 情形 H column repeats generic D 方法; do not treat it as an already instantiated control design.
- Read [case-feedback.md](references/case-feedback.md) when the user supplies a new case, reports a quality problem despite a prior design, or asks to update assets A–D or this skill. It defines the case intake, causal comparison, asset routing and release checks.

The bundled A–D references were extracted from `Agent质量管控知识库_V1.0_A情形新增Unit设计方法.xlsx`; each entry retains source sheet and row. If a newer authoritative workbook is supplied or found, inspect that version before editing. Do not invent Q or U IDs, and distinguish source text from proposed designs, actual implementation and observed outcomes.

## Route case feedback and updates

When the user describes a case with residual quality problems, first compare the **planned control → implemented control → observed behavior → required business result**. Follow [case-feedback.md](references/case-feedback.md); work with partial input and request only missing evidence that changes the diagnosis. Distinguish a missing risk or control design from an implementation/configuration failure, an operation that bypassed the control, an environmental change or a measurement error. Identify affected A, B, C and D records individually; do not add a Unit merely because one case failed. For an authorized update, edit the latest authoritative A–D workbook when available, synchronize the bundled references and version/source metadata, and check old and new cases before reporting an updated skill. If the source workbook is unavailable, save the proposed changes as pending with traceable evidence; do not claim the two stores are synchronized.

## Establish the business model

1. State the task's business object, goal, required deliverable, recipient, completion criterion, people/systems affected, and any stated limits. Ask for critical missing details when a specific irreversible action depends on them; keep working on the provisional risk view.
2. Map a minimal chain: receive → interpret → retrieve/check inputs → decide/plan → tool/human action → verify effect → deliver/monitor. Remove stages the Agent does not perform. For each real action, note authority, source of truth, side effects and target-system observability.
3. Label each statement as **supplied fact**, **assumption to confirm**, or **hypothesis**. With only a goal or object, infer plausible workflows and risks conditionally; do not present them as observed defects. An object name alone cannot establish its actual permissions, integrations, error frequency or complete risk coverage.

## Discover risks before choosing controls

1. Traverse the actual/provisional chain and the 13 Q classes. For each relevant failure, articulate: *at which step, under what condition, what deviates from the intended result, how it propagates, and what evidence could distinguish it from normal work*. Match an A 情形 ID only if its failure mechanism really fits; otherwise tag `新情形（待归类）` with a tentative Q class.
2. Include risks of **omission** (never triggered/delivered), wrong positive result, duplicate or wrong-target action, unknown external state, stale/unauthorized source, loss of restrictions during handoff, and change/monitoring where relevant. Do not mechanically list all 52 scenarios; note briefly which Q groups are in scope or excluded by the available workflow.
3. Prioritize using potential business consequence, reversibility, exposure to external side effects, and available evidence. If likelihood is unknown, say so; avoid invented numeric scores. Mark candidates for validation with process owner, log/sample or actual system behavior.

## Select a minimal Unit combination

For each prioritized risk, consult A 情形 candidates, then B 单元's unique function and adjacent distinctions. Choose only Units that address distinct jobs. Identify where a proposed Unit sits in ①发生端、②检测、③防扩散、④修复; these are purposes, not a mandatory four-Unit checklist. Explain why each is included and when a conditional Unit becomes necessary. Do not confuse U02 record keeping with U03 source-of-truth query, U03 facts with U04 state judgment, U04 judgment with U07 release, or U10 business acceptance with mere API success.

## Concretize each selected Unit

Never paste D 方法 text as the case design. For every **risk × Unit**, fill these slots using the specific business nouns:

| Slot | Required content |
| --- | --- |
| Trigger and location | Business step, event and precise point before/after the action. |
| Failure and control purpose | The one wrong outcome this Unit detects, prevents, contains or repairs. |
| Inputs and source | Fields, versions, units, source-of-truth record and required authority; mark unknowns. |
| Decision/action | Check, comparison or rule; success, reject and unknown branches; which specific action is blocked or allowed. |
| Output and handoff | Minimum traceable evidence, state owner, next Unit or human, and deadline if relevant. |
| Verification | A passing example and a counterexample derived from D 验证, adapted to this task. |

Specify business identifiers, allowed scope, evidence freshness and approval version when relevant. Prefer selective blocking: preserve independently valid work while holding only affected downstream actions. If a required input is absent, design a proposal with placeholders and a targeted fact request; do not fabricate a policy threshold or claim full implementation readiness.

Sequence Units along real business steps with conditional branches from C 案例/C 步骤. Distinguish `已发起`、`已受理`、`已生效`、`已验收` and `未知` when external systems are involved. For an uncertain write, query state before replay; never turn a timeout or blank search into proof of non-execution. Bind release and acceptance to the relevant object and version.

## Deliverable format

When asked only whether risks can be identified from a goal/object, answer yes with the conditional limit and show a short example. For actual risk discovery, provide:

1. **Business model and assumptions** (facts versus inferred flow).
2. **Ranked candidate risks**: step, Q/A match, concrete failure mechanism, consequence, testable evidence, confidence/unknown facts.
3. **Next facts to obtain** that most change ranking or feasibility.

For a design request, add:

4. **Unit choice and coverage**: each risk → Units → distinct function/①–④ purpose and exclusions.
5. **Operational control chain**: case-specific checkpoints and success/reject/unknown branches, grouped by step rather than a long generic Unit list.
6. **Validation**: positive and negative tests, target-side business acceptance, residual risk and owner for human decisions.

For a small scope, use a concise table; for a large scope, give a priority overview and detailed cards for the selected risks. State that the design is ready for review, not yet embedded in the Agent; only claim actual execution or effectiveness after observing evidence from the implemented workflow. If asked to amend an Excel file, use the latest user-provided version and preserve unrelated cells and formatting.
