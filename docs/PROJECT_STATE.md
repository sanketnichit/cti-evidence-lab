# Study status

The recovery program is closed. Standard methods sufficed for the tested reconstruction and trace tasks. The final STIX comparison supports an explicit mapping for the tested evidence. The [research index](../research/README.md) and [final closeout](../FINAL_CLOSEOUT_REPORT.md) cover the later batches.

The v0.1 methods preprint covers what technique graphs lose when they merge incident actions. The v0.2 preprint studies what can go wrong when facts from several readings of one report are combined. [v0.1 preprint](https://doi.org/10.5281/zenodo.24533052) · [Corrected v0.2.1 preprint](https://doi.org/10.5281/zenodo.25050409) · [Original v0.2](https://doi.org/10.5281/zenodo.24886125)

## Results

| Question | Result |
|---|---|
| Can a technique path join edges from different actions? | Yes. The study compares four graph representations on 5,184 single-label graphs and 4,096 set-valued graphs. [Query fidelity](../research/QUERY_FIDELITY_STUDY_v0.1.md) |
| Does pooling interpretations introduce unsupported witnesses? | The three full groups yielded zero pooled-only witnesses across 3,508 queries and 15 supported group/query instances. Two groups have a single reading covering every known pooled fact. NetSupport has no covering reading and contains 19 pooled occurrence paths. Three RDP subsets yielded five pooled-only known witness instances. [Correction and scope](../RESEARCH_CORRECTION_NOTICE.md) |
| Does agreement across readings mean several passages support the sequence? | Each of the eight queries supported by every profile reused the same actions and ordering citations across readings. In NetSupport, seven lost support across all profiles after removing a shared paragraph under the stated citation rule. [Shared source evidence](../research/experiments/profile_coherence_v0.2/README.md#shared-source-dependence-across-profiles) |
| Can pairwise checks detect every conflict? | The exhaustive test finds incompatible witnesses that pass every pairwise check with three or more profiles. The controlled RDP replay shows a three-fact conflict on a supplied incident graph. [Pairwise experiment](../research/experiments/profile_coherence_v0.2/README.md#exhaustive-check-of-pairwise-compatibility) |

The ChronoCTI v3 deposit has 18 graphs with 308 vertices and 156 unique NEXT edges. Under freely selectable endpoint bindings, the exact minimum expansion totals 17 additional slots across 16 cyclic strongly connected components. These are graph-model requirements. Actual incident occurrence counts remain unresolved. [Proof, certificates and replay](../research/experiments/external_temporal_verification_v0.1/minimum_splits/README.md)

## Cases and review

The investigator includes four DFIR reports and two CISA advisories. Five have query results. Separate AnnoCTR and Microsoft studies record what evidence the selected reports supplied, including cases where a sequence could not be assessed. The study uses Enterprise ATT&CK v12.1 for its parent-technique comparisons. [Study and case index](../research/README.md)

The two Unit 42 returns agreed on coverage for two of three eligible posts. On the aligned evidence of one jointly assessable post, they shared three action sequences and zero fully mapped witnesses. My understanding is that the reviewers completed their assessments separately, used Claude and consented to the use of the results. Individual declarations and independent human reasoning remain unverified. Independent review of the primary groups and analyst performance tests were not completed. [Correction notice](../RESEARCH_CORRECTION_NOTICE.md) · [Analyst pilot design](../research/ANALYST_PILOT_v0.1.md)

The reproduction command reruns the analyses and verifies the packaged files. Earlier audits, draft protocols and schema versions document the development history. [Reproduction guide](REPRODUCIBILITY.md)
