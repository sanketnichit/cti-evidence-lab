# Presentation and technical viva

## Five-minute presentation

| Slide | Main point | Evidence to have available |
| --- | --- | --- |
| 1. CTI Evidence Lab | Ask what an incident graph can support about the sequence of reported actions. | [Technical summary](TECHNICAL_SUMMARY.md) |
| 2. When does a path count as evidence? | Show the projected path A → B → C. Reveal that the original links are A → B₁ and B₂ → C. The two middle actions share a label and have different identities. | [Query-fidelity study](../research/QUERY_FIDELITY_STUDY_v0.1.md) |
| 3. How the project tests that rule | Describe the occurrence join, compatible readings, controlled interventions, and the record of source citations. | [Interpretation report](../research/PROFILE_COHERENCE_REPORT_v0.2.md) |
| 4. What the experiments found | Lead with zero pooled-only witnesses across 3,508 queries in the three full recorded groups. Explain the separate purpose of positive controls and subgroup cases. | [Consolidated results](../research/reconstruction_consolidation_v0.1/CONSOLIDATION_REPORT.md) |
| 5. External baselines and their limits | Explain the ChronoCTI lower-assumption graph calculation, SAGE retained attempts and STIXnet component scope. Mention that existing STIX representations handled the constructed occurrence queries. | [External results](../research/README.md) |
| 6. What you can verify | Open the offline investigator, show the NetSupport WMI identity example, and trace a witness or unresolved answer to its evidence. State which results still need independent field validation. | [Investigator workflow](../research/INVESTIGATION_WORKFLOW_v0.1.md) |

## Viva questions

**What counts as a witness?** For the recorded two-link predicate, three distinct occurrences must match the requested techniques and both directed ordering facts. The middle occurrence must be identical across the two links, with a reading that supports the required facts together.

**Why can the projection fail even in an acyclic graph?** Acyclicity rules out a directed cycle. It places no requirement that two abstract edges use the same concrete middle endpoint. The A → B₁ and B₂ → C example is already acyclic.

**What does zero across 3,508 queries establish?** It is a count on the three full recorded groups under their frozen query frame. The queries reuse cases and source passages. Constructed counterexamples show that the mechanism is possible under specified conditions.

**What did the optimization prove?** With freely selectable edge bindings, splitting a directed feedback vertex set can remove cycles at the stated slot cost. These are minima and certificates for a representation. Actual incident counts require evidence about individual actions.

**Why stop developing a solver or a representation?** Standard solvers and graph operations answered the tested bounded reconstruction queries. Established STIX object types with an explicit crosswalk carried the tested occurrence and evidence fields. The remaining practical question is independent tool and analyst behavior.

**Why can schemas and a parser disagree?** The pinned Bundle schema requires exactly one fallback branch and received objects that satisfied both. The individual schemas passed. Custom-mode parsing can carry a raw object whose extension semantics it does not implement.

**What would count as stronger evidence?** Independent source review of the primary cases, enough reports to characterize selection and coverage, and an analyst study with a defined task and outcome. The frozen human study was suspended before enrollment.

**What did you personally do?** State the work you actually performed, how you verified it and where reviewers or tools assisted. Attribute pre-existing methods and external artifacts. The repository records the evidence and limits.
