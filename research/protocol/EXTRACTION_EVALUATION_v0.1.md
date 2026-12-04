# Extraction evaluation protocol draft

This protocol covers extraction from written incident reports. It asks whether a system finds the recorded actions, their technique mappings and explicitly supported ordering links. The v0.2 representation study starts from supplied interpretations. This follow-up requires its own references and evaluation population.

## Freeze the reports and reference

- Choose the target report population and record exclusion rules before reading candidate answers. Freeze separate development and test lists with source hashes, publisher, incident family and taxonomy revision. Keep reports about the same incident and revisions of the same report in one split. Use development reports for prompt, threshold and alignment choices.
- Have reviewers independently annotate the declared incident scope. Preserve their first-pass returns. Record which actions, orderings and mappings were assessed as present, assessed as absent, unresolved or left unassessed. Keep source location and the judgment of evidential support distinct. Record how disagreements and alternative sufficient citations are adjudicated before scoring test predictions.
- Freeze the scored scope and the accepted citations before examining candidate outputs. Document unaligned actions and split or merged descriptions. Exact primary-anchor matching is one strict alignment condition. Report its limits before drawing conclusions about extraction quality.

## Record coverage before scoring

Each planned report gets one outcome per condition. A report whose frozen reference is unavailable or outside the supported annotation scope is `reference_unavailable`; keep its reason in the private run record. For reports with a usable reference, record `scored`, `abstained`, `rejected` or `timeout`. An explicit report-level refusal can be an abstention. A valid completed response with zero claims is scored as an empty prediction. Retain the original outputs and error reasons privately. Freeze the criterion for accepted output and the timeout before the run.

For each scored report, count submitted, validated, and reference-matched claims separately for actions, mappings and BEFORE links. Preserve validation diagnostics, including invalid spans, vocabulary misses and edges whose endpoints could not be aligned. A rejected response without a parseable row count contributes to report coverage. A row count is used only when the validator can account for the submission.

| Quantity | Denominator |
|---|---|
| Scored-report fraction | All report IDs in the frozen frame |
| Claim retention | All submitted claims of that type on scored reports |
| Agreement among retained claims | Retained claims of that type on scored reports |
| Reference matches per submission | All submitted claims of that type on scored reports |
| Reference recall | Assessed reference claims of that type on scored reports |

Aggregate claim counts before dividing and report per-report counts alongside them. A zero denominator gives an undefined rate. Reference matches per submission measures the yield of the submitted rows under the validation and matching rules. A dropped claim cannot match the reference in that calculation. Its semantic correctness may still be unknown. Keep witness and query agreement separate because those units are derived from graph claims. Exact citation agreement measures a locator match. Judge whether a passage supports a claim through independent source review.

## Run the accounting check

```sh
python -m examples.extraction_accounting outputs/extraction/report-outcomes.json
```

The input is a JSON object with `frozen_report_ids` and `reports`. Every report entry has a `report_id` and `outcome`. A scored entry also contains the evaluator result in `evaluation`. The script reads submitted and retained counts in `prediction_validation` and predicted, matched and reference counts in `scores.actions`, `scores.mappings` and `scores.before`. It rejects duplicate IDs, missing planned reports and incompatible claim counts. Keep the separately frozen frame and the per-report ledger with the summary.

In a synthetic ordering control, a submission contains three rows. Two valid rows match the reference and one row has an invalid span. The agreement among retained rows is 2/2, retention is 2/3, and reference matches per submission is 2/3. A separate report-level failure affects report coverage and has no row-level score.

## Readiness

The handover evaluator currently requires an explicitly complete scope and fully mapped reference actions. Extend or replace its reference representation before scoring partially covered cases, withheld reference mappings or one-to-many action alignments. Do not select a convenient scored subset after seeing candidate performance. No extraction benchmark has run. The report frame, reference returns, adjudication and model conditions remain to be frozen.
