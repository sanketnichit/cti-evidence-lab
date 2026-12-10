# Presentation and technical viva

## Five-minute presentation

| Slide | Main point | Evidence to have available |
| --- | --- | --- |
| 1. CTI Evidence Lab | Ask what an incident graph can support about the sequence of reported actions. | [Technical summary](TECHNICAL_SUMMARY.md) |
| 2. When does a path count as evidence? | Show the projected path A → B → C. Reveal that the original links are A → B₁ and B₂ → C. The two middle actions share a label and have different identities. | [Query-fidelity study](../research/QUERY_FIDELITY_STUDY_v0.1.md) |
| 3. How the project tests that rule | Describe the occurrence join, compatible readings, controlled interventions, and the record of source citations. | [Interpretation report](../research/PROFILE_COHERENCE_REPORT_v0.2.md) |
| 4. What the experiments found | Report 15 supported group/query instances and zero pooled-only witnesses across 3,508 queries. Two groups have a reading covering every known pooled fact. NetSupport has 19 two-edge occurrence paths and requires enumeration. | [Corrected interpretation](../RESEARCH_CORRECTION_NOTICE.md) |
| 5. External baselines and their limits | Explain the ChronoCTI lower-assumption graph calculation, SAGE retained attempts and STIXnet component scope. Mention that existing STIX representations handled the constructed occurrence queries. | [External results](../research/README.md) |
| 6. What you can verify | Show the NetSupport WMI identity example. The same-execution reading supports its witness. Use it to explain action identity. The separate B14 withdrawal illustrates a pooling intervention. | [Investigator workflow](../research/INVESTIGATION_WORKFLOW_v0.1.md) |

## Viva questions

**What counts as a witness?** For the recorded two-link predicate, three distinct occurrences must match the requested techniques and both directed ordering facts. The middle occurrence must be identical across the two links, with a reading that supports the required facts together.

**Why can the projection fail even in an acyclic graph?** Acyclicity rules out a directed cycle. It places no requirement that two abstract edges use the same concrete middle endpoint. The A → B₁ and B₂ → C example is already acyclic.

**What does zero across 3,508 queries establish?** In two groups a single reading has all known pooled facts, so any known pooled witness is already present there. The same argument for possible witnesses needs coverage of the eligible facts under the specified completion policy. Separate enumeration supplied that check. The 3,508 queries reuse cases and passages.

**What is the distinction between identity and interpretation coherence?** Identity asks whether two links share the same actual action. Coherence asks whether a single interpretation contains both links and all required labels. A known witness can establish support. An eligible path with withheld mappings can remain unresolved. If neither exists in the supplied graph, the result is not supported within that evidence.

**What did the optimization prove?** With freely selectable edge bindings, splitting a directed feedback vertex set can remove cycles at the stated slot cost. These are minima and certificates for a representation. Actual incident counts require evidence about individual actions.

**Why stop developing a solver or a representation?** Standard solvers and graph operations answered the tested bounded reconstruction queries. Established STIX object types with an explicit crosswalk carried the tested occurrence and evidence fields. The remaining practical question is independent tool and analyst behavior.

**Why can schemas and a parser disagree?** The pinned Bundle schema requires exactly one fallback branch and received objects that satisfied both. The individual schemas passed. Custom-mode parsing can carry a raw object whose extension semantics it does not implement.

**What would count as stronger evidence?** Independent source review of the primary cases, enough reports to characterize selection and coverage, and an analyst study with a defined task and outcome. The frozen human study was suspended before enrollment.

**How should the Unit 42 returns be described?** My understanding is that both reviewers completed their assessments separately, used Claude and consented to the use of their results. The records do not establish independent human reasoning, the exact assistance or individual declarations. Results describe the returned assessments. Shared tools could correlate errors.

**What changed in software release v0.1.1?** CSV checks now enforce exact register layout and annotator scope. The installed CLI reports exact counts with bounded diagnostics. Directed and symmetric projection keys are separated. The old checksummed packages remain replayable within their original input contracts. [Compatibility and migration](../COMPATIBILITY_AND_MIGRATION.md)

**What did you personally do?** State the work you actually performed, how you verified it and where reviewers or tools assisted. Attribute pre-existing methods and external artifacts. [Author contribution declaration template](CONTRIBUTION_DECLARATION_TEMPLATE.md)

## Verified demonstration

The browser record for `T1562 → T1047 → T1053` reports support both within one reading and after pooling. The figure shows the conditional same-execution reading under the witness. This example concerns identity and contains no pooled-only witness.

![NetSupport WMI comparison showing a witness supported by the same-execution reading](media/netsupport-wmi.png)
