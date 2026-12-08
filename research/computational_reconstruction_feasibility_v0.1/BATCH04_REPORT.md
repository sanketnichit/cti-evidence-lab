# Research Recovery Batch 04

**Decision.** The bounded computational benchmark is feasible with general-domain annotations. Standard constraint inference and a simpler special-case graph check already cover the observed task. Stop new-solver development on this evidence. The missing prerequisite for a cybersecurity claim is a matched CTI reference that links distinct occurrences, types, and temporal assertions to independently interpretable source evidence.

## Dataset and design

The pilot uses the pinned labeled validation file of MAVEN-ERE v1.0. Its 710 documents contain 17,780 annotated mentions and 188,928 temporal rows of all types. A pre-measurement selection lock froze six development and 16 evaluation documents. It ranked structurally eligible cases with a fixed seed and equal strata for repeated versus distinct visible types. No model was fit. A scope capped at first seven mentions, seven sampled BEFORE rows, and six designated row pairs per document supplied 55 evaluation target probes. None of those counts estimates incident prevalence or performance on cyber threat reports. [Dataset audit](DATASET_FEASIBILITY.md) · [Manifest](DATASET_MANIFEST.json) · [Protocol](BENCHMARK_PROTOCOL.md) · [Split lock](SPLIT_LOCK.json)

Only the mirror validation JSONL and relevant metadata were acquired; other corpora were assessed through papers, versioned schemas and notices. Annotation identities stay separate from the observable objects passed to inference. Positive and negative reference judgments concern the nominated endpoints of two annotator-derived BEFORE rows, using published cluster membership. Missing relations do not supply ground-truth negatives. Person/host/entity merging remains unmeasured; the benchmark includes an explicitly scoped graph-node merge proxy.

## Held-out results

| Condition | Necessary | Excluded | Ambiguous | Unavailable or inconsistent |
| --- | ---: | ---: | ---: | ---: |
| Full annotation observations | 49 | 6 | 0 | 0 |
| Half identity hints, fixed anchors | 46 | 6 | 3 | 0 |
| Identity masking, fixed anchors | 46 | 5 | 4 | 0 |
| Type projection with bounded inventory | 41 | 0 | 14 | 0 |
| Temporal removal | 18 | 1 | 0 | 36 missing-target abstentions |
| Graph-node handle merge | 13 | 0 | 14 | 28 probes on inapplicable reports |
| Deliberate conflicting edge | 0 | 0 | 0 | 55 probes across 16 inconsistent reports |

These are **all-feasible** answers, including negative cases and technical distinctions. Full observations gave 49 positive and six negative annotation bindings. Ordinary projected traversal asserted all 55 because eligible probes were type-compatible by design; six contradicted the reference binding. Free incidence splitting returned ambiguity for all 55 unremoved, uncorrupted targets. It cannot enforce the singleton-anchor conflicts and is not an equal-identity-information competitor.

- **Identifiable queries with nonunique reconstructions.** Under half hints, seven of 16 documents retained more than one occurrence partition. Nineteen probe decisions were still identifiable in those documents. Those 19 include both necessary and excluded outcomes.
- **Parsimony can create unsupported certainty.** With identity masking, minimum slots promoted one ambiguous probe to necessary and disagreed with its annotated binding. Under type projection it promoted five, with one disagreement. The same held-out probe accounts for both disagreements. These are condition-level counts. The held-out data showed no minimum-induced exclusion of a *possible* join; a constructed adversarial control demonstrates that failure.
- **Missing rows limit preservation.** Temporal removal left only 19 of 55 nominated probes evaluable, including 18 of the 49 original positive reference probes. The other 36 abstained, including 31 positives. The claim concerns the fixed two-row predicate, not a transitive path substitute.
- **Exact agreement.** Generic SMT and exhaustive enumeration agreed on all consistency and optimum results across the applicable conditions, and on all-feasible and minimum-witness decisions for 321 present-row evaluation probes and 140 development probes. No real-data comparison hit the solver or enumeration cap. Equality with the released annotation is separate from correctness with respect to the model.
- **Performance and limits.** On Windows 11, Python 3.12.14 and Z3 4.13.3.0 CPU, median per evaluated condition instance was about **0.047 ms for enumeration** and **12.84 ms for SMT** across 104 applicable held-out condition instances. These include framework overhead and measure tiny cases only. In a synthetic widening stress test, at seven mentions with two broad-domain rows the enumerator reached its 100,000-combination cap and returned unknown. SMT resolved that case in about 28 ms. The stress result alone cannot establish scaling on real documents. [Aggregate pilot results](PILOT_RESULTS.json) · [Constructed checks](FORMAL_CHECK_RESULTS.json)

## Mathematical result and interpretation

With fixed anchors, contract the must-links and test the resulting digraph for cycles. Among surviving same-type blocks, a pair is mergeable exactly when no cannot-link or path separates it. Thus a two-edge query can be decided by the shared-middle tests even if unrelated parts of the partition remain unresolved. This uses established graph techniques under an explicit restriction. Exhaustive checking compared the criterion and partition uniqueness on 6,750 constructed designs and checked sound monotonic bounds on the 1,232 feasible cases. Five local tests passed. All observed claims concern bounded annotations and specified assumptions. [Formal study](CANDIDATE_THEOREMS.md) · [Closest work](CLOSEST_PRIOR_WORK.md)

## Replay and remaining blockers

The standard-library experiment driver uses the already isolated Z3 environment. With that environment on Python's module path, run from the repository root. The runner verifies the dataset hash and frozen selection before solving. Use aggregate mode for sharing. Full per-case output belongs in ignored local storage. The `--freeze` option creates an initial lock exclusively and should not be used for ordinary replay.

```powershell
$env:PYTHONPATH = (Resolve-Path 'outputs/external-temporal-verification/z3-verified').Path
python -B research/computational_reconstruction_feasibility_v0.1/pilot.py --data outputs/recovery-batch04/data/maven-ere/valid.jsonl --aggregate --output outputs/recovery-batch04/replay.json
python -B -m unittest discover -s research/computational_reconstruction_feasibility_v0.1 -v
```

Where only a clean environment exists, install `z3-solver==4.13.3.0` into an isolated environment rather than adding a project dependency. The reference corpus was retrieved from a pinned mirror whose manifest hash matched the file. The original archive was not acquired separately, so original-to-mirror equivalence remains reported provenance.

**What remains:** a suitable CTI occurrence/temporal/source benchmark, actual participant-entity identity annotations for the corresponding merge experiment, and a distinct question that cannot be answered by the standard baselines. Preserve the negative finding rather than expanding the solver or interpreting general-domain numbers as real-world security effects. The original feasibility batch was conducted locally. The public consolidation preserves the frozen human-study materials, published artifacts and submitted manuscript.
