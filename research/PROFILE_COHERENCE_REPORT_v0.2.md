# When pooled incident interpretations create unsupported sequence witnesses

Sanket Nichit · CTI Evidence Lab · v0.2 manuscript draft

## Abstract

Pooling alternative readings of a threat report can produce a three-action sequence that no reading supports. We compare query answers and their witnesses, and identify smallest sets of facts that cannot coexist in a reading. In 2,935 of 5,886 constructed profile pairs, pooling raises the status of at least one query. In three recorded incident groups, it adds zero pooled-only witnesses across 3,508 queries. All eight queries supported in every reading reuse the same actions and ordering citations. In a separate four-post holdout, two reviewers share three aligned action sequences and zero fully mapped witnesses. These results separate a demonstrated failure of pooling from the evidence dependence and mapping uncertainty observed in the cases.

## Model

Each profile contains distinct action IDs, ATT&CK label sets and explicit directed BEFORE edges. The graph of each profile is acyclic. Profiles in a group describe one incident at one taxonomy level, and shared IDs denote the same action across profiles. The query requires three distinct occurrences with the requested labels and two explicit BEFORE edges from the supplied profile.

A known witness uses three assigned labels. A possible witness may use an allowed label for a withheld mapping. Open completion allows the queried label, and bounded completion allows labels from a stated domain. The query is supported if any profile has a known witness, unresolved if it has a possible witness but no known witness, and unsupported if it has neither. These statuses are relative to the declared profiles, ordering edges and completion rule.

The v0.1 study shows how technique-pair projection merges actions even in one profile. Our comparison keeps occurrence identities and varies whether the five witness facts must coexist in a profile. [v0.1 preprint](https://doi.org/10.5281/zenodo.24533052)

## Related work and contribution

Conditional tables and event-table semirings already support query evaluation over alternatives. Graph provenance extends this analysis to regular path queries. The profile masks here encode a finite set of incident interpretations. Intersection keeps the profiles supporting all facts in a witness, and union combines alternative witnesses. The contribution is a controlled comparison of answer status and witness fidelity for supplied CTI readings. [Imieliński and Lipski, 1984, §5](https://www.inf.unibz.it/~nutt/Teaching/FDBs1718/FDBsPapers/imielinskiLipski-JACM-84.pdf) · [Green, Karvounarakis and Tannen, 2007, §3](https://www.cs.ucdavis.edu/~green/papers/pods07.pdf) · [Grahne, Liu and Shiri, 2022](https://doi.org/10.1145/3530800.3534531)

ChronoCTI predicts temporal relations between technique pairs. Attack Flow preserves action identity and supports Boolean operators on input effects. TRACE-CTI records the evidence and validation state of individual technique claims. Each addresses a different unit of analysis from the joint support of two explicitly reported ordering facts and three mappings within one reading. We compare these published contracts and evaluate the representation on identical supplied inputs. Extraction accuracy and analyst performance require separate evaluations. [Closest-system comparison](RELATED_WORK_MATRIX.md#interpretation-coherence)

Across the ten supplied parent-level profiles, all 91 known mappings fit Attack Flow's single technique field. The records provide no structured action times for the 88 supplied ordering-pair instances. A strict end-to-start timestamp check therefore leaves all 34 known witness instances unassessable. This measures coverage of the supplied fields. Attack Flow effect links encode dependencies, so the comparison does not substitute them for observed ordering. [Field coverage and reproduction](RELATED_WORK_MATRIX.md#attack-flow-field-coverage-on-the-supplied-profiles)

Kim and Choi study technique co-occurrence across reports and test the sensitivity of that network to corpus and extraction choices. Our interventions instead vary ordering and mapping evidence within aligned readings of an incident. They measure sensitivity of an occurrence-level witness to those choices. [Kim and Choi, 2026](https://doi.org/10.3390/electronics15225254)

## Witness support and explanation

For each of the two required edges and three occurrence-label assignments, let the fact's support set contain the profiles that supply it. A profile supplies the witness exactly when it supplies every required fact, so intersecting the five sets gives its exact profile support. Taking the union of these intersections over all witnesses gives the query's profile support. A query can hold in every profile through different witnesses. A shared witness requires one intersection covering every profile.

Pooling checks whether each fact has a nonempty support set before joining. Two nonempty sets can be disjoint, so checking nonemptiness before the join can introduce a witness. Even per-fact support counts cannot recover that joint information. Suppose the two required edges each occur in one of two profiles. Both edges can be in the first profile, or one edge can be in each profile. The pooled edges and counts are identical. With the three labels fixed in both profiles, the first arrangement supports the witness and the split arrangement does not. Add the same second path carrying the same three labels to both profiles in both arrangements. Both now answer the query as supported, but the split arrangement still contains an unsupported pooled witness.

For a pooled witness that no profile supports, a minimum conflict is a smallest subset of facts whose support sets have empty intersection. Its size is at most five because the full witness has five facts. Its size is also at most the number of profiles because selecting one missing fact per profile excludes every profile. Pairwise checks can miss such a conflict. With three profiles, three facts can each exclude a different profile, so every pair shares a profile while all three share none.

## Verification and results

### Study design

The finite experiment enumerates profile pairs from a three-occurrence graph with two candidate ordering edges and three mapping states per occurrence. The source comparison uses the existing RDP and domain-controller parent profiles and the recorded NetSupport reading with two declared identity alternatives. These three groups form a case series of available interpretations. The separate ordering-evidence sweep uses the six cases bundled in the investigator, retaining one unassessed profile. It varies the recorded ordering rows and citations while holding the actions and mappings fixed. The passage-level domain-controller audit was selected after observing sensitivity to the citation rules. [Experiment specifications](experiments/profile_coherence_v0.2/README.md)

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

In NetSupport, the co-referent reading connects a firewall change and task creation through the same reported WMI execution. The conventional technique-pair projection continues to return the separate script-action query in all three readings without a coherent witness. This latter finding concerns pooling across occurrences within a reading, while the table concerns pooling across readings. [Experiment records and source rationale](experiments/profile_coherence_v0.2/README.md)

### Dependence on ordering evidence

The ordering sweep includes 11 parent profiles, one of them unassessed. Every one of the 23 supported profile/query instances depended on at least one individual ordering row. Grouped withdrawals use two citation rules. The first-citation rule drops a row when any of its cited units is withdrawn. The last-citation rule keeps it while any cited unit remains. In NetSupport, the largest single-row loss was 387 of 907 unresolved answers. The largest single-paragraph loss was 611 under the first-citation rule. [Design, scope and results](experiments/profile_coherence_v0.2/README.md#ordering-evidence-sensitivity-design)

Allowing a row to survive while any cited unit remains reduces the maximum NetSupport loss to 596. In CISA AA25-266A this alternative reduces the maximum from 34 to 28, equal to the largest single-row loss. Exhaustive search finds that six domain-controller profile/query instances require at least two citation units to be withdrawn under the last citation rule. Each loses all known witnesses after one unit under the first citation rule. These are bounds under stated citation-retention assumptions. They do not adjudicate the individual citations. [Exact cuts and intervention results](experiments/profile_coherence_v0.2/ordering_evidence_results.json)

The post hoc passage reading examines the six rule-sensitive instances with action identities held fixed. Under that reading, the unique smallest cut for each of three session–transfer–execution instances is the pair of paragraphs 9 and 54. The other three depend on a temporal reference across paragraphs 9 and 10, and withdrawal of either paragraph removes support. These citation judgments remain open to independent review. [Passage-level rationale and reproducible cuts](experiments/profile_coherence_v0.2/README.md#reading-the-citations-behind-the-six-rule-sensitive-instances)

Query resilience counts the input tuples that must be deleted to make a Boolean query false. Here, a withdrawal removes a publisher paragraph, which may support several ordering rows. For the session–transfer–execution query, paragraphs 9 and 54 form the smallest cut. Paragraphs 9, 25 and 66 form another cut in which every withdrawn paragraph is necessary. Both calculations use the post hoc citation reading and fixed action identities. [Freire et al., 2020](https://arxiv.org/abs/1907.01129v2) · [Worked paragraph calculation](experiments/profile_coherence_v0.2/README.md#paragraph-retention-and-query-resilience)

### Dependence on interpretation profiles

Across 26 leave-out scenarios in the three profile groups, four of 15 initially supported profile-group/query instances lose support when one profile is omitted. Three become unresolved, and the NetSupport WMI sequence becomes unsupported when the co-referent profile is omitted. Three further instances require two omissions. The remaining eight stay supported under every nonempty subset. [Omission design and results](experiments/profile_coherence_v0.2/README.md#sensitivity-to-omitting-interpretations)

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

For a single query, the focused evaluator tests the three requested labels on each candidate path and avoids enumerating every label combination. Across five workloads with four labels per mapped action, it matched the exhaustive mask results and was 1.5–3.3 times as fast, using about 17% of the peak Python allocations. At one label per mapped action, the speed difference was small. These figures are from one Windows machine with CPython 3.12.14 and exclude input construction, file I/O and serialization.

The number of incompatible projected joins can grow with the product of the two edge counts, even in sparse graphs. On a sparse workload with 16 profiles and 96 actions per profile, the compact comparison reduced median time from 32.9 ms to 13.6 ms. The storage difference was smaller in the source-backed NetSupport export, where evidence and case data make up most of the record. [Sparse workloads and storage](experiments/profile_coherence_v0.2/README.md#runtime-and-storage-design) · [Raw measurements](experiments/profile_coherence_v0.2/scaling_results.json)

With two profiles, three layers of 12 actions each and complete joins between consecutive layers, the selected query has 1,728 distinct witnesses. The full comparison lists 38,016 incompatible joins across profiles. Its median time was 113.9 ms, compared with 8.0 ms for the compact comparison. Inputs and answers occupied 41.1 MB and 0.86 MB of JSON, respectively. The compact answer preserves exact counts and the pooled witnesses, whose number grows cubically with layer width in this construction. [Branching design, repeat and raw data](experiments/profile_coherence_v0.2/README.md#branching-and-output-size)

## Separately completed Unit 42 source reviews

A separate Unit 42 holdout selected four posts from a frozen publication feed before source review. In the exploratory analysis, one scoped episode yielded an assessed graph. Across eight queries, distinct technique pairs missed its known witness and ordinary loop-preserving traversal returned one unsupported query. Pooling two declared mapping readings added no witness. The episode illustrates occurrence loss in another publisher's reporting and is separate from the three primary profile groups. [Selection and case results](experiments/unit42_holdout_v0.2/README.md)

The project coordinator confirmed that two reviewers completed the same four-post instrument separately. The follow-up analysis was specified after the exploratory reading and before collecting returns. One post was outside the primary comparison because one reviewer had seen the project's interpretation. Actions were aligned by cited publisher section and occurrence description. Reviewer-supplied HTML snapshots were unavailable, so exact snapshot equivalence remains unverified. Reviewer qualifications and tool assistance remain unverified. The study reports anonymized aggregates and retains the individual returns privately. [Review and analysis protocol](experiments/unit42_holdout_v0.2/PROTOCOL.md#independent-follow-up)

The reviewers assigned the same coverage category to two of the three posts eligible by declared exposure. Both found an explicit three-action chain on one post and an uncertain incident boundary on another. They disagreed on whether a laboratory demonstration established an in-scope chain. The protocol targets real reported incidents, including attempted actions, and the comparison preserves the returned disagreement. Both judged the exposure-excluded post to have no separable incident.

On the post both reviewers found assessable, 16 actions aligned one to one. The reviewers submitted 19 and 26 action rows, respectively. Together they submitted 33 relation rows, of which 15 fell outside the alignment. They agreed on all nine ordering decisions submitted by both within the alignment, including seven explicit BEFORE links. The two graphs yielded the same three action sequences across two episodes.

The reviewers gave the same known ATT&CK parent label to 11 aligned actions. Four had an unresolved label in one return, and one was unresolved in both. At least one label remained unresolved in one of the two returns for each shared sequence, leaving zero shared fully mapped witnesses. These descriptive counts apply to the submitted evidence and the one-to-one alignment. A larger sample with verified source snapshots would be needed to estimate reliability.

After freezing the reviewer comparison, we checked the original exploratory sequence against both returns. Both retained its two ordering links. They supplied the same parent label for two actions, and one return withheld the third label. The original technique query was supported in one return and unresolved in the other.

With the original two-label vocabulary, pooling added no witnesses across the eight ordered queries. Using the other reviewer's label as a conditional bound removed one possible witness admitted by open completion and left the original query unresolved in the return with the withheld mapping.

## Artifact and limitations

The constructed controls establish that pooling can introduce unsupported witnesses. The recorded groups show where the method instead finds shared citation dependence and unresolved mappings. These three groups are too few and were selected too narrowly to estimate the frequency of pooling failures in incident reporting.

The comparison command records each profile's answer, the profiles that support a sequence, the conflicting facts, the source citations and the case hash. The verifier recomputes the export. The results depend on which ordering links the case retains, how it aligns actions and which labels it allows for withheld mappings. The controlled tests establish where pooling can fail. Independent source review of the primary profile groups and analyst outcomes remain pending.

The chronological holdout has an answer-free review instrument and a predefined analysis for two matching, completed returns. The witness audit restricts the comparison to actions both reviewers retained and aligned one to one, with each reviewer's edges and mappings kept separate. It reports how much of the submitted evidence falls outside that shared universe. This design measures witness agreement conditional on alignment. Reviewer choices about action boundaries remain visible through the split, merge and unmatched counts. [Independent review and analysis](experiments/incident_holdout_v0.1/README.md#independent-source-review)

```sh
python scripts/reproduce_study.py
python scripts/compare_sequence_profiles.py --group netsupport-identity \
  --query T1562 T1047 T1053 --output outputs/profile-comparison.json
python scripts/compare_sequence_profiles.py --verify outputs/profile-comparison.json
```

## Use of generative AI

Generative AI tools assisted manuscript drafting and editing, software implementation, and preparation and checking of computational experiments. The recorded interpretations are exploratory. The Unit 42 reviewer results are reported descriptively, and any tool assistance in those reviews remains unspecified. The study reports no analyst outcomes.
