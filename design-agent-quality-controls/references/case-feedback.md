# Case feedback and A–D update

Use when a real case exposes a residual quality problem after a proposed or implemented Agent control plan. Also use when the user supplies independently revised A–D assets. This is a structured **conversation/file intake**, not a running software endpoint. Accept prose and attachments; do not force the user to complete a form before beginning.

## Intake: preserve the comparison

Capture or mark unknown for each field:

| Field | Minimum content |
| --- | --- |
| Case and scope | Agent, business object, task, date/period, workflow and affected business outcome. |
| Expected result | Acceptance rule and the specific result expected in this case. |
| Planned controls | Risk/Q or A 情形, selected Units, ①–④ purpose, design version, trigger, decision and release rule. |
| Actual deployment | Which controls/versions were implemented, configured and actually invoked; what was skipped or bypassed. |
| Observation and evidence | Event order, input/output, logs, target-side records, user report and evidence location; label disputed or missing facts. |
| Residual effect | What failed, where it propagated, who/what was affected, whether resolved or still open. |

Ask only for the facts that distinguish competing causes. A user report is valid case input but is not proof of a particular cause. Keep source identifiers, timestamps, workbook/skill versions and links to evidence; avoid embedding unnecessary private raw data in the skill.

## Diagnose before editing the library

1. Reconstruct the actual path and find the earliest evidenced departure from the expected result. Compare plan, deployed configuration, invocation and observed business effect. Mark claims as observed, inferred or unknown.
2. Classify the actionable cause: **risk absent from A**, **necessary control function absent or mischosen in B**, **Unit combination/order/branch missing in C**, **Unit method/boundary/test insufficient in D**, **correct design not implemented or bypassed**, **changed environment/requirements**, or **insufficient/incorrect measurement**. More than one may apply; distinguish causal evidence from correlation.
3. Test a counterfactual: if the existing Unit had run exactly as designed, would this failure still occur? If no, repair the implementation or adoption path and record the case; changing the Unit definition is not automatically justified. If yes, find the smallest reusable design change and its triggering conditions.
4. Compare near cases and adjacent Units. Reject duplicate Q/Unit IDs, overgeneralization from one case, and controls that merely restate the failed mechanism. If evidence is inadequate, retain a candidate finding and specify a discriminating check.

## Route the learning to A–D

| Asset | Update when | Minimum traceable change |
| --- | --- | --- |
| A problem taxonomy and situations | A new observable failure mechanism or corrected boundary/evidence/impact appears. | Q/A identifier or candidate `新情形（待归类）`, distinguishing evidence, consequence, candidate Units and minimum effect. |
| B Unit catalog | A missing **independent quality-control function** is proved; or an existing Unit's unique duty/boundary is wrong. | Definition, ①–④ mapping, trigger, minimum output and distinction from adjacent Units. Preserve IDs; introduce a new one only after overlap review. |
| C combination cases and steps | A real combination, ordering, conditional branch or handoff is learned, including when the design was correct but not executed. | Actual workflow, selected Units, branch conditions, evidence/handoffs, outcome, case status `真实已核实`/`部分核实`/`推演` and source. |
| D Unit design and validation | A method, threshold source, applicable boundary, exception handling or positive/negative test changes. | Case-specific trigger, fields, action, reject/unknown branch, evidence and test that would distinguish success from failure. |

Propose only supported edits. An isolated implementation defect may require just a C case plus a system fix, with no new A/B/D rule. Do not insert unverified case in a production-evidence category; a provisional case can be kept separately with its uncertainty explicit. Never silently overwrite original evidence or historical versions.

## Apply an authorized update

1. Find the latest authoritative A–D workbook by exact file/version, compare with bundled references and the user's supplied changes; prefer the current source, not this skill's V1.0 snapshot. If ambiguous, identify the candidate versions and continue analysis without altering either.
2. Present a compact change map: evidence → cause → asset/record → proposed before/after → reason and confidence. Carry out a user-requested update without a redundant approval step; hold only changes that lack a reliable target or essential evidence.
3. Apply the smallest edit to the workbook, keeping unrelated sheets, values, formulas, IDs and formatting intact. For new Unit IDs, update dependent references and queries. Keep a case source and verification status so design inference is never presented as observed effectiveness.
4. Regenerate or edit bundled references to match the workbook. Update the stated source version in `SKILL.md` and any affected counts, case examples, Q/Unit cross-links, methods and validation boundaries. If the skill cannot access or update the workbook, provide a pending patch proposal and state that the bundled and master copies are not synchronized.
5. Validate the skill structure and run at least two meaningful checks: replay the new failure against the revised rule, and check a prior case whose controls should still work. Check mappings in both directions (A 情形 → B Unit → C case → D method/test). Publish only after the edits and checks succeed; report source/version, changed assets, checks and remaining uncertainty.

For a question asking only how to improve the skill, explain the intake and update workflow. For a request to update the skill's *procedure* without a new case or workbook, change the workflow instructions only; do not fabricate asset entries, source versions or test outcomes.
