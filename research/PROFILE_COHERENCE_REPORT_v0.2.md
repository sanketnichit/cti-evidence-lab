# When pooled incident interpretations create unsupported sequence witnesses

Sanket Nichit · CTI Evidence Lab · v0.2

## Abstract

Pooling alternative readings of a cyber threat intelligence (CTI) report can produce a three-action sequence that no reading supports. We compare query answers and their witnesses and find the smallest sets of facts that cannot coexist in one reading. In 2,935 of 5,886 constructed profile pairs, pooling raises the status of at least one query. The three full recorded incident groups yield zero pooled-only witnesses across 3,508 queries. A post hoc analysis finds pooled-only known witnesses in three subsets of the Remote Desktop Protocol (RDP) readings. Each of the eight queries supported by every profile reuses the same actions and ordering citations within its group. In a separate four-post holdout, two reviewers share three aligned action sequences and zero fully mapped witnesses.

## Introduction

An investigator who sees two technique-level ordering links needs to know whether they share a concrete action and whether one reading supports the whole sequence. Collapsing actions to technique labels can erase the first distinction. Pooling alternative readings can erase the second even when action identities are retained. The question is how these choices affect both a query's status and the sequences offered as evidence for it.

This study makes three contributions. It formalizes support for a three-action witness within a reading and identifies a smallest conflicting set of facts for an unsupported pooled witness. It compares action projection and interpretation pooling separately and together on the same inputs. It traces sensitivity to citations, action alignment and technique mappings in supplied incident readings, with a reproducible artifact and a separate descriptive source-review comparison.

## Model

Each profile contains distinct action identifiers (IDs), label sets from MITRE Adversarial Tactics, Techniques, and Common Knowledge (ATT&CK), and explicit directed BEFORE edges. The graph of each profile is acyclic. Profiles in a group describe one incident at one taxonomy level, and shared IDs denote the same action across profiles. The query requires three distinct occurrences with the requested labels and two explicit BEFORE edges from the supplied profile.

A known witness uses three assigned labels. A possible witness may also use an allowed label at a withheld mapping. Open completion admits the query's labels at withheld mappings. Bounded completion uses a stated domain for each constrained action, within its own profile. The query is supported if any profile has a known witness, unresolved if at least one has a possible witness and none has a known witness, and unsupported otherwise. These statuses concern the supplied readings, direct ordering links and completion rule. They make no claim about actions absent from the reports.

The v0.1 study shows how technique-pair projection merges actions even in one profile. Our comparison keeps occurrence identities and varies whether the five witness facts must coexist in a profile. [v0.1 preprint](https://doi.org/10.5281/zenodo.24533052)

![Occurrence identity loss. Separate B-labeled actions v and w appear as one B in the projection, which displays A to B to C without a shared middle action.](figures/occurrence-identity-loss.svg)

## Related work and contribution

Conditional tables and event-table semirings already support query evaluation over alternatives. Graph provenance extends this analysis to regular path queries. The profile masks here encode a finite set of incident interpretations. Intersection keeps the profiles supporting all facts in a witness, and union combines alternative witnesses. The contribution is a controlled comparison of answer status and witness fidelity for supplied CTI readings. [Imieliński and Lipski, 1984, §5](https://www.inf.unibz.it/~nutt/Teaching/FDBs1718/FDBsPapers/imielinskiLipski-JACM-84.pdf) · [Green, Karvounarakis and Tannen, 2007, §3](https://www.cs.ucdavis.edu/~green/papers/pods07.pdf) · [Grahne, Liu and Shiri, 2022](https://doi.org/10.1145/3530800.3534531)

ChronoCTI predicts temporal relations between technique pairs. Attack Flow preserves action identity and supports Boolean effect operators. TRACE-CTI records evidence for individual technique claims. AttacKG+ groups behavior graphs, technique labels and state summaries into ordered steps. Our comparison asks whether the five facts of a sequence coexist within one supplied reading. [Closest-system comparison](RELATED_WORK_MATRIX.md#interpretation-coherence) · [Zhang et al., 2025](https://doi.org/10.1016/j.cose.2024.104220)

Across the ten supplied parent-level profiles, all 91 known mappings fit Attack Flow's single technique field. The records provide no structured action times for the 88 supplied ordering-pair instances. A strict end-to-start timestamp check therefore leaves all 34 known witness instances unassessable. This measures coverage of the supplied fields. Attack Flow effect links encode dependencies, so the comparison does not substitute them for observed ordering. [Field coverage and reproduction](RELATED_WORK_MATRIX.md#attack-flow-field-coverage-on-the-supplied-profiles)

Kim and Choi study technique co-occurrence across reports and test the sensitivity of that network to corpus and extraction choices. Our interventions instead vary ordering and mapping evidence within aligned readings of an incident. They measure sensitivity of an occurrence-level witness to those choices. [Kim and Choi, 2026](https://doi.org/10.3390/electronics15225254)

## Witness support and explanation

Let P be the profile group. For a fact f, let S(f) be the set of profiles in P that supply it under the chosen rule for known or possible labels. For a query q with labels (a, b, c), a candidate witness w uses distinct actions (u, v, x). Its required facts F(w) are the two edges u→v and v→x and the three assignments (u, a), (v, b) and (x, c). Let W(q) be the set of candidate witnesses formed from the pooled facts.

<!-- math: S(w) = ⋂ [f ∈ F(w)] S(f),     S(q) = ⋃ [w ∈ W(q)] S(w). -->
$$
S(w) = \bigcap_{f \in F(w)} S(f), \qquad S(q) = \bigcup_{w \in W(q)} S(w).
$$

A profile supplies w exactly when it supplies every fact in F(w), which proves the intersection rule. A query can hold in every profile through different witnesses. A shared witness requires S(w) to equal P for one witness.

Pooling checks whether each fact has a nonempty support set before joining. Two nonempty sets can be disjoint, so checking nonemptiness before the join can introduce a witness. Even per-fact support counts cannot recover that joint information. Suppose the two required edges each occur in one of two profiles. Both edges can be in the first profile, or one edge can be in each profile. The pooled edges and counts are identical. With the three labels fixed in both profiles, the first arrangement supports the witness and the split arrangement does not. Add the same second path carrying the same three labels to both profiles in both arrangements. Both now answer the query as supported, but the split arrangement still contains an unsupported pooled witness.

![Interpretation pooling. With the labels and occurrences fixed, Profile 1 provides the first edge and Profile 2 provides the second. The pooled graph shows both edges, although neither profile supplies the full path.](figures/interpretation-pooling.svg)

For a pooled witness w whose support set is empty, define its minimum conflict size as follows.

<!-- math: κ(w) = min { |C| : ∅ ≠ C ⊆ F(w),  ⋂ [f ∈ C] S(f) = ∅ } ≤ min(5, |P|). -->
$$
\kappa(w) = \min \left\{ |C| : \emptyset \ne C \subseteq F(w),\ \bigcap_{f \in C} S(f) = \emptyset \right\}
\le \min(5, |P|).
$$

Any set attaining this minimum is a minimum conflict. The full set of five facts has empty intersection, and choosing one missing fact per profile also excludes every profile. Pairwise compatibility need not imply joint support. With three profiles, three facts can each exclude a different profile, so every pair shares a profile while all three share none.

## Verification and results

### Study design

The finite experiment uses three actions, two candidate edges and three mapping states per action. The case series uses the RDP and domain-controller parent profiles and the recorded NetSupport reading with two identity alternatives. The ordering sweep varies rows and citations across the investigator's six cases, retaining one unassessed profile. The domain-controller passage audit followed the observed sensitivity to citation rules. [Experiment specifications](experiments/profile_coherence_v0.2/README.md)

### Pooling and witness fidelity

Direct enumeration verifies support masks across 5,886 constructed profile pairs. For mapping uncertainty, direct per-profile query execution provides a separate answer reference. Across 47,088 pair/query instances, pooling promotes 9,216 unsupported answers to unresolved, 2,560 unsupported answers to supported, and 1,080 unresolved answers to supported. Independent pair enumeration verifies the minimum conflicts of all 3,640 incompatible known witnesses from the two-profile construction. These are finite design counts.

The control with a second path preserves the supported answer and adds exactly one unsupported pooled witness in the split arrangement. Direct per-profile enumeration also checks witness fidelity on the recorded groups. The table counts parent-level queries once per group. Each possible-witness count includes known witnesses.

<!-- profile-results:start -->
| Profile group | Queries | Supported | Unresolved | Pooled-only known witnesses | Pooled-only possible witnesses | Supported in every profile |
|---|---:|---:|---:|---:|---:|---:|
| Domain controller | 125 | 4 | 8 | 0 | 0 | 1 |
| RDP | 8 | 3 | 2 | 0 | 0 | 0 |
| NetSupport | 3,375 | 8 | 907 | 0 | 0 | 7 |
<!-- profile-results:end -->

The co-referent NetSupport reading connects a firewall change and task creation through one reported Windows Management Instrumentation (WMI) execution. In all three readings, technique-pair projection alone returns the separate script-action query without a coherent witness. [Experiment records and source rationale](experiments/profile_coherence_v0.2/README.md)

Crossing the two choices separates their effects on known answers. In 2 of 136 edge-subset pairs, the query appears only after both action identity and profile separation are removed. In the recorded groups, projection alone adds 7 queries with no known coherent witness. Pooling alone adds none, and combining it with projection adds no further query. The projection retains same-technique edges to isolate the effect of dropping action IDs. [Crossed comparison](experiments/profile_coherence_v0.2/README.md#crossing-action-identity-and-profile-separation)

### Dependence on ordering evidence

The ordering sweep includes 11 parent profiles, one of them unassessed. Every one of the 23 supported profile/query instances depended on at least one individual ordering row. Grouped withdrawals use two citation rules. The first-citation rule drops a row when any of its cited units is withdrawn. The last-citation rule keeps it while any cited unit remains. In NetSupport, the largest single-row loss was 387 of 907 unresolved answers. The largest single-paragraph loss was 611 under the first-citation rule. [Design, scope and results](experiments/profile_coherence_v0.2/README.md#ordering-evidence-sensitivity-design)

Allowing a row to survive while any cited unit remains reduces the maximum NetSupport loss to 596. In Cybersecurity and Infrastructure Security Agency (CISA) advisory AA25-266A this alternative reduces the maximum from 34 to 28, equal to the largest single-row loss. Exhaustive search finds that six domain-controller profile/query instances require at least two citation units to be withdrawn under the last citation rule. Each loses all known witnesses after one unit under the first citation rule. These are bounds under stated citation-retention assumptions. They do not adjudicate the individual citations. [Exact cuts and intervention results](experiments/profile_coherence_v0.2/ordering_evidence_results.json)

The post hoc passage reading examines the six rule-sensitive instances with action identities held fixed. Under that reading, the unique smallest cut for each of three session–transfer–execution instances is the pair of paragraphs 9 and 54. The other three depend on a temporal reference across paragraphs 9 and 10, and withdrawal of either paragraph removes support. These citation judgments remain open to independent review. [Passage-level rationale and reproducible cuts](experiments/profile_coherence_v0.2/README.md#reading-the-citations-behind-the-six-rule-sensitive-instances)

Query resilience is the minimum number of input tuples whose deletion makes a true Boolean query false. Here, one removed paragraph can affect several ordering rows. For the session–transfer–execution query, paragraphs 9 and 54 form a minimum-cardinality cut. Paragraphs 9, 25 and 66 form a larger inclusion-minimal cut. Both calculations use the post hoc citation reading and fixed action identities. [Freire et al., 2020](https://doi.org/10.1145/3375395.3387647) · [Worked paragraph calculation](experiments/profile_coherence_v0.2/README.md#paragraph-retention-and-query-resilience)

### Dependence on interpretation profiles

Across 26 leave-out scenarios in the three profile groups, four of 15 initially supported profile-group/query instances lose support when one profile is omitted. Three become unresolved, and the NetSupport WMI sequence becomes unsupported when the co-referent profile is omitted. Three further instances require two omissions. The remaining eight stay supported under every nonempty subset. [Omission design and results](experiments/profile_coherence_v0.2/README.md#sensitivity-to-omitting-interpretations)

Pooling yields 5 unresolved-to-supported promotions across 3 RDP subsets. All three omit the reading containing every known pooled fact. The retained edges and labels stay intact. The promotions count repeated queries across subsets and cover 3 distinct technique queries. The domain-controller group also has a reading covering the full known fact union. NetSupport has no such reading, although every pooled witness belongs to some reading. [Omission and pooling results](experiments/profile_coherence_v0.2/profile_omission_results.json)

Among the eight instances supported in every interpretation, seven lose support in every profile after withdrawal of one shared paragraph, even when rows survive on remaining citations. All seven come from NetSupport. The domain-controller instance survives each single withdrawal under that rule and loses support under the first citation rule. This analysis holds action identities and mappings fixed and measures how stability across readings can coexist with dependence on one source passage. [Shared-source analysis](experiments/profile_coherence_v0.2/README.md#shared-source-dependence-across-profiles)

Erasing support for all seven NetSupport queries jointly requires five paragraphs under either citation rule. For the single domain-controller query in this comparison, the minimum is one under the first-citation rule and two under the last-citation rule. These minima use the recorded witness and citation alternatives. [Minimum joint cuts](experiments/profile_coherence_v0.2/joint_citation_cut_results.json)

Crossing one profile omission with one paragraph withdrawal exposed zero additional support losses among combinations that survived both changes separately. There were 250 such combinations under the first citation rule and 288 under the last citation rule. A withdrawal that removed support from one profile removed it from all profiles that previously supported that query. A constructed control with different paragraph support across profiles exhibited the joint failure. [Combined omission analysis](experiments/profile_coherence_v0.2/README.md#combined-profile-and-paragraph-omissions)

The eight queries supported by every interpretation each have one known action triple in each profile. Their action triples and ordering paragraph patterns repeat across the profiles. Five NetSupport instances use the same single paragraph for both ordering hops. This provenance trace shows how repeated support arises from the same actions and citations in this cohort. [Witness and citation overlap](experiments/profile_coherence_v0.2/README.md#witness-and-citation-overlap)

Withdrawing a single ordering row from one profile yields pooled status promotions in 11 of 88 interventions. There are 18 unsupported-to-unresolved cases, six unresolved-to-supported cases and one unsupported-to-supported case. In the last case, pooling reconstructs the NetSupport WMI witness with ordering links from different profiles. These counts describe controlled changes in ordering and leave mappings fixed. [Single-profile ordering withdrawals](experiments/profile_coherence_v0.2/README.md#withdrawing-an-ordering-row-from-one-profile)

### Sensitivity to action alignment

Assigning a fresh ID to one shared action in one profile produced pooled-only known witnesses in 16 of 109 controlled detachments, without changing any pooled query status. Swapping two shared IDs in one profile raised at least one pooled query status in 1,062 of 1,079 swaps. Both changes preserve every individual profile's answers because they rename vertices together with their mappings and edges. The swap counts measure deliberately imposed identity errors across the full declared set of pairs. They give no estimate of how often those errors occur in source review. [Design and group results](experiments/profile_coherence_v0.2/README.md#sensitivity-to-cross-profile-action-alignment)

Among the 28 swaps that preserved the entire technique assignment by action ID, 17 introduced pooled-only known witnesses and 15 raised a pooled query status. Ten of those swaps also exchanged actions citing a shared source paragraph. Eight still introduced pooled-only known witnesses, and three raised a query status. In these controls, matching technique assignments and a shared paragraph could leave the action identities ambiguous. [Restricted swap counts and example](experiments/profile_coherence_v0.2/README.md#swaps-with-matching-mappings-and-citations)

### Sensitivity to technique mapping substitutions

Replacing one known mapping in one profile with another parent technique from its group's vocabulary produced pooled-only witnesses in 168 of 978 controlled substitutions. In 164 of those substitutions, pooling also introduced a query with no known witness in any one profile. The other four produced unsupported pooled witnesses while the pooled and profile-coherent views agreed on all known-support statuses. This intervention holds the recorded action identities and ordering fixed. Its denominator measures the declared substitution space. [Design and results](experiments/profile_coherence_v0.2/README.md#technique-mapping-substitutions)

Withholding a known mapping produced at least one pooled status promotion in 17 of 91 interventions. Pooling moved 664 withdrawal/query pairs from unsupported to unresolved and 10 from unresolved to supported. In the NetSupport example, withholding the firewall-change label in the co-referent profile leaves its WMI sequence unresolved. A separate profile supplies the missing label to the pooled graph. These counts depend on the open completion rule and use one mapping withdrawal per intervention. [Withdrawal design and results](experiments/profile_coherence_v0.2/README.md#withholding-one-mapping)

Bounding each newly withheld action by the labels for the same action in the remaining profiles removes all 664 unsupported-to-unresolved promotions in this design. It leaves the 10 unresolved-to-supported promotions. A bound was available in 90 interventions and contained the original label in each. The result distinguishes promotions caused by broad completion from promotions caused by pooling a known fact across interpretations. [Bounded completion experiment](experiments/profile_coherence_v0.2/README.md#bounding-a-withdrawn-mapping)

Applying the same bounds to the originally withheld mappings makes two RDP and eight domain-controller queries unsupported under the stated assumptions. They were unresolved under open completion. The 15 supported queries keep their status. Neither rule yields a pooled status promotion in the recorded profiles. The verified RDP export records the labels used as bounds and the candidates excluded by them. [Recorded-profile application](experiments/profile_coherence_v0.2/README.md#applying-the-rule-to-the-recorded-withheld-mappings)

To test an incomplete bound, withhold one known label and permit exactly one different label from the same vocabulary. Across 978 such interventions, 660 make a previously supported query unsupported in the affected profile. In 41 interventions, the query also becomes unsupported across the group. All 41 occur in NetSupport. The controls hold ordering fixed and deliberately omit the original label. They show how an incomplete candidate list can exclude a recorded witness. [Design and counts](experiments/profile_coherence_v0.2/README.md#excluding-the-withdrawn-label)

Across the controlled mapping substitutions and ordering withdrawals, three pooled-only known witness instances require a three-fact explanation. All three arise from the RDP profiles. In the ordering case, each pair drawn from the two required edges and the cleanup label occurs in some profile. Their joint intersection is empty. Thus a pairwise check would accept this witness under the controlled withdrawal. [Conflict sizes and worked examples](experiments/profile_coherence_v0.2/README.md#minimum-conflicts-in-controlled-changes)

An exhaustive assignment of nonempty profile support sets to the five facts finds 390 incompatible patterns that pass every pairwise check with three profiles, 42,780 with four profiles and 2,878,110 with five. All incompatible two-profile patterns have a two-fact conflict. A separate count over fact subsets assigned to whole profiles verifies the histogram at each minimum conflict size. These counts describe a fixed synthetic witness with labeled profiles and unrestricted fact memberships. [Enumeration and reference check](experiments/profile_coherence_v0.2/README.md#exhaustive-check-of-pairwise-compatibility)

## Computational cost and storage

For a single query, the focused evaluator tests the three requested labels on each candidate path and avoids enumerating every label combination. Across five workloads with four labels per mapped action, it matched the exhaustive mask results and was 1.5–3.3 times as fast, using about 17% of the peak Python allocations. At one label per mapped action, the speed difference was small. These figures are from one Windows machine with CPython 3.12.14 and exclude input construction, file input and output, and serialization.

The number of incompatible projected joins can grow with the product of the two edge counts, even in sparse graphs. On a sparse workload with 16 profiles and 96 actions per profile, the compact comparison reduced median time from 32.9 milliseconds (ms) to 13.6 ms. The storage difference was smaller in the source-backed NetSupport export, where evidence and case data make up most of the record. [Sparse workloads and storage](experiments/profile_coherence_v0.2/README.md#runtime-and-storage-design) · [Raw measurements](experiments/profile_coherence_v0.2/scaling_results.json)

With two profiles, three layers of 12 actions each and complete joins between consecutive layers, the selected query has 1,728 distinct witnesses. The full comparison lists 38,016 incompatible joins across profiles. Its median time was 113.9 ms, compared with 8.0 ms for the compact comparison. Inputs and answers occupied 41.1 megabytes (MB) and 0.86 MB of JavaScript Object Notation (JSON), respectively. The compact answer preserves exact counts and the pooled witnesses, whose number grows cubically with layer width in this construction. [Branching design, repeat and raw data](experiments/profile_coherence_v0.2/README.md#branching-and-output-size)

## Separately completed Unit 42 source reviews

The Unit 42 holdout selected four posts from a frozen feed before source review. One exploratory episode yielded an assessed graph. Across eight queries, distinct technique pairs missed its known witness, loop-preserving traversal returned one unsupported query, and pooling two declared mapping readings added no witness. [Selection and case results](experiments/unit42_holdout_v0.2/README.md)

The coordinator confirmed separate completion of the same four-post instrument. The analysis was specified after exploration and before collection. One post was excluded because a reviewer had seen the project's reading. Alignment used cited sections and occurrence descriptions. Snapshot equivalence, reviewer qualifications and tool assistance remain unverified. Individual returns stay private. [Review and analysis protocol](experiments/unit42_holdout_v0.2/PROTOCOL.md#independent-follow-up)

The reviewers assigned the same coverage category to two of the three posts eligible by declared exposure. Both found an explicit three-action chain on one post and an uncertain incident boundary on another. They disagreed on whether a laboratory demonstration established an in-scope chain. The protocol targets real reported incidents, including attempted actions, and the comparison preserves the returned disagreement. Both judged the exposure-excluded post to have no separable incident.

On the post both reviewers found assessable, 16 actions aligned one to one. They submitted 19 and 26 action rows, respectively. Of 33 submitted relation rows, 15 fell outside the alignment. They agreed on all nine jointly submitted ordering decisions within the alignment, including seven explicit BEFORE links. The aligned portions shared three action sequences across two episodes.

The reviewers agreed on 11 known parent labels. Four aligned actions had a label unresolved in one return, and one in both. The returns shared zero fully mapped witnesses. A follow-up on the frozen alignment found that at least 2 of 16 matched action pairs had to be removed to lose all three shared sequences. All three were mapping-compatible because the known labels agreed where both returns provided them. This compatibility is conditional on the submitted labels. [Post hoc sensitivity](experiments/unit42_holdout_v0.2/README.md#sensitivity-of-the-frozen-alignment)

Both returns supplied the original exploratory sequence's two links and agreed on two labels. One withheld the third, leaving its query unresolved while the other supported it. Pooling added no witness across the eight queries in the original vocabulary. Using the other return's label as a bound removed one possible witness and left the original query unresolved.

## Artifact and limitations

The three case groups describe the supplied readings. Estimating failure rates across incident reports requires a larger sample with a defined sampling frame. The export records profile support, conflicting facts, citations and the case hash. Its verifier recomputes answers under the declared ordering, alignment and mapping rules. Independent review of the primary case claims and evidence of analyst benefit remain pending. The companion archive contains code, derived inputs, results and source hashes. Publisher snapshots and individual review returns are stored separately. [Reproduction and source access](../docs/REPRODUCIBILITY.md)

The chronological holdout specifies a blinded review and compares witnesses on one-to-one aligned actions. It keeps reviewer edges and mappings separate and reports splits, merges and unmatched actions outside that comparison. [Independent review and analysis](experiments/incident_holdout_v0.1/README.md#independent-source-review)

```sh
python scripts/reproduce_study.py
python scripts/compare_sequence_profiles.py --group netsupport-identity \
  --query T1562 T1047 T1053 --output outputs/profile-comparison.json
python scripts/compare_sequence_profiles.py --verify outputs/profile-comparison.json
```

## Use of generative artificial intelligence (AI)

Generative AI tools assisted manuscript drafting and editing, software implementation, and preparation and checking of computational experiments. The recorded interpretations are exploratory. The Unit 42 reviewer results are reported descriptively, and any tool assistance in those reviews remains unspecified. The study reports no analyst outcomes.
