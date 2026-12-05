# Sequence witnesses across alternative interpretations

The [v0.1 preprint](https://doi.org/10.5281/zenodo.24533052) studies whether technique-pair projection loses sequence witnesses within a supplied graph. This experiment studies a different failure. An apparent witness can retain all three occurrence identities while combining edges or labels that are never present together in one recorded interpretation.

## Ordering-evidence sensitivity design

Use all six cases already included in the offline investigator and every recorded parent-level profile. Keep unassessed cases visible. This is a fixed artifact cohort of four DFIR reports and two CISA advisories. The case records and their prior review status determine the cohort.

Compare deletion of one ordering row with withdrawal of one source unit at a time. For HTML, a unit is a cited paragraph. For PDFs, it is a cited page. Withdrawing a unit removes every ordering row that cites it, including rows with citations to other units. This conservative rule models loss of jointly cited evidence. It does not decide whether another citation suffices. Occurrences and mappings stay fixed. The vocabulary is the active profile's known parent labels before deletion. The possible-witness calculation admits each of those labels at withheld mappings.

For each intervention report the number of rows removed, witness counts lost and query status changes. A query can retain its status after losing a witness. Report how many distinct supported queries lose support somewhere in each intervention family. Retain evidence IDs and affected row IDs to allow inspection. Compare deletions within each profile. These interventions measure sensitivity to the recorded evidence bindings, with different unit granularity for DFIR and CISA.

The six cases yielded 11 parent profiles, one of which remained unassessed. All 23 supported profile/query instances lost support under at least one single-row deletion. The grouped interventions therefore identified no additional fragile fully supported queries in this cohort. In the constructed control, two alternative witnesses survive every single-row deletion but both disappear when their shared citation page is withdrawn.

| Case and recorded profile | Initially unresolved | Most lost after one row deletion | Most lost after one unit, first citation rule | Most lost after one unit, last citation rule |
|---|---:|---:|---:|---:|
| ScreenConnect to Hive | 526 | 203 | 223 | 223 |
| NetSupport | 907 | 387 | 611 | 596 |
| CISA AA25-266A | 46 | 28 | 34 | 28 |

The first citation rule drops a row when any cited unit is withdrawn. The last citation rule retains it while at least one cited unit remains. Multiple spans on one page still count as one unit. These rules bound witness losses and the number of unresolved queries that become unsupported for policies that retain every intact row and remove every row that loses all its citations. They do not determine whether the surviving passages support a particular edge. In NetSupport, paragraph 5 yields the largest loss under both rules. One of its three ordering rows also cites paragraph 6 and survives under the last citation rule. Across the CISA profile, the largest grouped loss exceeds the individual-row loss only under the first citation rule. The unresolved counts depend on the open mapping assumptions and count conditional queries within a profile. [Detailed results and citations](ordering_evidence_results.json)

For each fully supported query, the analysis searches unit subsets in increasing size and records one smallest set that removes every known witness. The first citation rule gives a one-unit cut for all 23 supported instances. Under the last citation rule, 17 still have a one-unit cut and six domain-controller instances require two units. These six come from three profiles of one incident. The JSON stores the first rule's interventions under `source_unit`. The `last_citation_overrides` entries replace only the units whose affected rows differ. The `minimum_source_unit_cuts` rows list one exact minimum under each rule.

```sh
python -m examples.ordering_evidence_sensitivity
```

Full reproduction checks and includes `ordering_evidence_sensitivity.json`.

### Reading the citations behind the six rule-sensitive instances

All six instances came from the domain-controller report. We examined every ordering row in that report, conditional on the supplied occurrence identities. A passage counts as sufficient when it gives the relative order of those actions. A temporal reference to the preceding paragraph also needs the paragraph identifying its antecedent. The original HTML and all 13 recorded span hashes matched the saved snapshot. This follow-up was selected after observing the difference between the two rules. [Case record and passage locators](../../case_studies/dfir_html_smuggling_v0.1/case.json)

| Row | Sufficient paragraphs under this reading | Basis |
|---|---|---|
| B1 | 9 or 54 | Paragraph 9 describes transfer through the established session. Paragraph 54 places the transfer during that session, assuming the recorded session identity. |
| B2 | 9, 25 or 66 individually | Each places execution of the transferred file after the transfer to the domain controller. |
| B3 | 9 and 10 together | Paragraph 10 orders discovery after a preceding action. Paragraph 9 identifies that antecedent as execution on the domain controller. |
| B4 | 10 or 63 | Both place archiving after discovery completed, given the recorded identity of the discovery run. |
| B5 | 10 | This paragraph explicitly orders the second batch run after archiving. |

Re-executing the queries over paragraph withdrawals gives two distinct outcomes among the six. The session–transfer–execution sequence occurs in three profiles. In each, its only smallest withdrawal set is paragraphs 9 and 54 together. The other three instances depend on B3. Removing either paragraph 9 or paragraph 10 alone breaks their known witness. These counts describe repeated queries in one incident. Independent assessment of the antecedent and occurrence identities remains open. Run `python -m examples.domain_controller_citation_roles` for every minimum set, including the seventh supported instance where the original bounds already agreed.

### Independent review of the citation reading

The review packet gives the publisher link, five proposed action orderings and their candidate passage locators. Provide the ZIP alone to each reviewer. The form asks which passage sets establish the ordering and records uncertainty about the action identities. Generate one packet per reviewer.

```sh
python scripts/review_domain_controller_citations.py --reviewer R01 --output outputs/citation-review-R01.zip
python scripts/review_domain_controller_citations.py --return-form outputs/returned/R01/review.json --output outputs/returned/R01/analysis.json
```

Use `--source-html` when the reviewer supplies their snapshot. The result records the snapshot check, declared exposure, input hash and rows whose sets match the project reading. A complete return recomputes the seven original supported profile/query instances. An empty withdrawal set means the returned judgments already leave the query without a known witness. A partial return records the undecided rows and leaves the cut analysis pending. Report the judgments descriptively for this incident, conditional on the given action pairs and candidate passages. Keep individual returns and analyses private.

## Query and reference

An interpretation profile supplies an acyclic BEFORE graph and sets of known labels. Within an incident and taxonomy level, occurrence IDs must denote the same actions across profiles. Evaluate the same three-label query under four conditions.

| Condition | What suffices |
|---|---|
| Pooled | The two edges and three known labels occur somewhere in the profile union |
| Some profile | One profile supplies all facts for at least one witness |
| Every profile | Each profile supplies a witness, which can differ across profiles |
| Shared witness | The same three occurrences with the queried labels and edges form a witness in every profile |

For a candidate witness, intersect the sets of profiles containing each of its two edges and each of its three occurrence-label facts. With an empty intersection, no profile supports that witness. With a nonempty intersection, each member profile contains all five facts and hence the witness. The union of those intersections across an individual query's witnesses identifies exactly the profiles supporting the query. An intersection over profiles for one witness is stronger than coverage from several different witnesses. The implementation discards repeated endpoints even when pooling creates a cycle. Empty mapping sets supply no known labels.

## Verification and results

An independent enumeration lists distinct occurrence triples in each profile and in the pooled graph. It checks exact support for every candidate witness on 5,886 unordered pairs with replacement. The profiles use three ordered vertices, every subset of the two forward chain edges, and selectors for label A, label B, or no known label at each vertex. Pooling yields at least one query supported by neither profile in 2,040 pairs, with 3,640 such query instances. These counts describe a constructed test space.

Two controls isolate unsupported combinations. One splits the two edges across profiles. Another gives one profile both edges with the middle mapping withheld, and the other the missing label with only one edge. A third control supports the query in every profile through different middle occurrences. A pooled two-edge cycle supplies no distinct-action witness.

| Recorded profile group | Pooled | Some profile | Every profile | Shared witness |
|---|---:|---:|---:|---:|
| RDP, parent labels, 4 profiles | 3 | 3 | 0 | 0 |
| Domain controller, parent labels, 3 profiles | 4 | 4 | 1 | 1 |

These are all groups in the offline artifact with multiple profiles for the same case and taxonomy level. Neither group yields a union-only query or a pooled witness absent from every profile. Each has an extended profile that already contains its pooled known facts. The example with different witnesses proves the distinction under a designed control. The source comparison establishes coverage only for the supplied alternatives. [Machine-readable results](results.json)

An independent extension would need coherent source interpretations recorded before comparison. Use only one-to-one action alignments where identity and scope agree, and retain unresolved alignments separately. The existing [independent review protocol](../incident_holdout_v0.1/README.md#independent-source-review) provides the source-review intake procedure. There are no participant results in this analysis.

```sh
python -m examples.profile_coherence
```

The complete study command verifies and includes `profile_coherence.json`.

### Crossing action identity and profile separation

Evaluate the same fully mapped queries four ways. The reference takes the union of known answers from each occurrence graph. The first relaxation projects each profile to technique pairs before joining the two hops, then takes the union of its answers. Same-technique edges stay in the projection. The second pools occurrence-level edges and labels before joining, while still requiring three distinct action IDs. The last pools those facts before projecting and joining. Each relaxation can only add known answers under these rules. An absent known answer may still have a possible witness under a separate mapping-completion rule.

For the constructed comparison, fix four actions with labels `A,B,B,C`. Each profile can contain any subset of the four edges from the A action to either B action and from either B action to C. Use every unordered pair of the 16 edge subsets, including repeated subsets, and evaluate `A,B,C`. The independent check tests edge combinations directly. For example, put `A→B₁` in one profile and `B₂→C` in the other. Keeping either constraint rejects that apparent sequence. Put both in the same profile and projection alone suffices. Give the second profile `B₁→C` instead, and pooling alone suffices.

In the table, “Either” means either relaxation suffices on its own. “Both removed” means neither relaxation alone suffices. Each row partitions the same query universe into mutually exclusive outcomes. The recorded rows use every ordered triple of known parent-level labels in the same three groups as the main study. Their counts describe those supplied interpretations.

<!-- representation-comparison:start -->
| Group | Queries | Both constraints | Projection alone | Pooling alone | Either | Both removed | No answer |
|---|---:|---:|---:|---:|---:|---:|---:|
| Constructed edge pairs | 136 | 91 | 8 | 7 | 9 | 2 | 19 |
| Domain controller | 125 | 4 | 1 | 0 | 0 | 0 | 120 |
| RDP | 8 | 3 | 2 | 0 | 0 | 0 | 3 |
| NetSupport | 3,375 | 8 | 4 | 0 | 0 | 0 | 3,363 |
<!-- representation-comparison:end -->

Run `python -m examples.profile_representation_comparison` to reproduce the counts and the exact recorded queries. [Results by group](representation_comparison_results.json)

### Paragraph retention and query resilience

Represent each paragraph by a Boolean variable that is true while the paragraph remains. An ordering row survives if every paragraph in at least one of its sufficient groups remains. Combine the two row expressions with AND for a known witness and OR across known witnesses for the query. This composition assumes fixed action identities, mappings and sufficient citation groups. A paragraph variable can occur in more than one row expression.

For the session–transfer–execution query, B1 survives on paragraph 9 or 54. B2 survives on 9, 25 or 66. The known witness therefore survives when 9 remains, or when 54 remains together with either 25 or 66. The inclusion-minimal withdrawals are `{9, 54}` and `{9, 25, 66}`. Only the first has minimum cardinality. The regression check compares this expression with graph replay for every subset of the four paragraphs in all three recorded parent profiles. This is a check of the declared passage reading. The reading itself awaits independent review. [Query resilience for tuple deletion](https://arxiv.org/abs/1907.01129v2)

### Partial citation returns

For each unknown ordering row, the lower bound assumes that none of its listed citation groups suffices. The upper bound assumes that each listed candidate suffices individually. Keep every assessed row fixed, including rows judged unsupported. For any paragraph withdrawal, the surviving edge set under an admissible completion lies between the two extremes. Known witness existence is monotone in that edge set. The least number of paragraphs needed to erase all known witnesses therefore lies between the two minimum cut sizes.

A positive lower bound means every admissible completion has a known witness before withdrawals. A zero upper bound means none does. With a zero lower bound and positive upper bound, only some completions have a known witness. Equal bounds determine the minimum size under the declared candidates. They leave the identity of the minimum withdrawal sets open. The result conditions on the stated action identities, fixed mappings and issued citation candidates. Exact cuts are reserved for a completed assessment.

## Sensitivity to omitting interpretations

For each of the three recorded groups, keep the full group's parent-technique vocabulary and evaluate every nonempty subset of profiles. The coherent query result keeps the best status reached in one retained profile. The analysis holds the open mapping rule fixed, checks each retained subset against direct queries on its constituent profiles, and counts how many omissions produce the first status drop.

| Group | Initially supported | Lose support after one omission | Need two omissions to lose support | Supported in every nonempty subset |
|---|---:|---:|---:|---:|
| Domain controller | 4 | 2 | 1 | 1 |
| RDP | 3 | 1 | 2 | 0 |
| NetSupport | 8 | 1 | 0 | 7 |

Omitting the co-referent NetSupport interpretation makes the WMI sequence unsupported within the remaining readings. The other three single-omission losses shift from supported to unresolved. For queries initially classified as unresolved, eight domain-controller queries and two RDP queries become unsupported under a single omission. In NetSupport, 14 require two omissions and 893 remain unresolved in every nonempty subset. These counts describe sensitivity to the supplied readings. Several profiles reuse the same evidence, so categorical stability does not establish independent corroboration. [Recorded results](profile_omission_results.json)

### Pooling only the retained interpretations

As a follow-up, pool the edges and mapping facts of each retained subset and compare with its coherent answers. The omitted readings contribute no facts. For possible witnesses, complete withheld labels within each retained profile using the fixed group vocabulary before pooling. Enumerate distinct action triples directly as a check on both pooled and coherent witness sets.

Of the 26 proper subsets, three yield pooled-only known witnesses, all in RDP. They contain one, three, and one such witness respectively. Each yields a promotion from unresolved to supported for a distinct query within that subset. Across subsets these are five instances of three distinct queries. No subset adds a pooled-only possible witness. For `T1021,T1021,T1070`, the reading with unresolved cleanup supplies the attempt-to-attempt order, and the reading with local ordering or the completed-actions reading supplies the proposed cleanup label. None of those retained readings supplies both. [Subset counts and exact witnesses](profile_omission_results.json) · [RDP profiles](../../case_studies/dfir_rdp_sequence_v0.2/case.json)

A profile that contains all pooled ordering edges and all eligible node-label facts necessarily supports every pooled witness. The RDP and domain-controller groups have such a profile for known witnesses and a different one under open completion. In RDP, each affected subset omits the known covering profile. NetSupport has no covering profile under either rule, yet each pooled witness is supported by at least one profile. Coverage of the full fact union is therefore sufficient for zero pooled-only witnesses and can be stronger than the query requires.

```sh
python -m examples.profile_omission
```

Full reproduction checks and includes `profile_omission.json`.

### Shared source dependence across profiles

Take all eight query instances supported in every recorded interpretation. Withdraw each cited ordering paragraph in turn from every profile of its incident. Keep mappings and action identities fixed. Recompute each profile's status using both citation rules. Count an instance as losing support across the group when none of its profiles still supports it. RDP contributes no instances to this question because none of its queries is supported by all four profiles.

Under the first citation rule, all eight instances lose support across their group after at least one shared paragraph withdrawal. Under the last citation rule, seven do, all from NetSupport. Six of the seven become unsupported and one becomes unresolved. Paragraph 2 alone accounts for three of the seven losses. The domain-controller instance survives every single withdrawal under the last citation rule, consistent with the passage-level reading that found a two-paragraph minimum for that query. These results concern ordering citations and the declared interpretations of the same source. [Per-profile results after withdrawal](shared_source_results.json)

The joint cut asks how many paragraphs must be withdrawn to erase all known witnesses for every query that was initially supported in every interpretation. The domain-controller minimum is one paragraph under the first citation rule and two under the last citation rule. NetSupport needs five paragraphs under either rule. The search checks each subset in increasing cardinality and retains every minimum solution. A hop keeps its support while any parallel ordering row survives. Mappings and action identities stay fixed. [Exact minimum paragraph sets](joint_citation_cut_results.json)

```sh
python -m examples.shared_source_sensitivity
```

Full reproduction checks and includes `shared_source_sensitivity.json` and `joint_citation_cuts.json`.

## Technique mapping substitutions

For each recorded group, replace one known singleton mapping in one profile with each other parent label in the group's vocabulary. Include every such replacement and hold the action identities, ordering and other mappings fixed. Leave withheld mappings as supplied. For each modified group, compare whether a known witness exists within one profile or only after unioning its facts. The evaluator checks every witness against direct enumeration. These are deterministic stress cases on source-bound graphs. Replacement labels are hypothetical.

| Group | Substitutions | With a pooled-only witness | With a pooled-only query |
|---|---:|---:|---:|
| Domain controller | 56 | 32 | 32 |
| RDP | 12 | 10 | 8 |
| NetSupport | 910 | 126 | 124 |

Four substitutions produce a pooled-only witness while every query's known-support status agrees between the pooled and profile-coherent views. Two come from NetSupport and two from RDP. A NetSupport substitution assigns T1570 to the firewall-change action in the recorded profile. Pooling combines that label with a relation from the co-referent reading and creates an incompatible occurrence witness. A different occurrence witness already supports the query. This illustrates a witness-level error under a controlled substitution. [Counts, examples and minimum conflicts](mapping_stress_results.json)

```sh
python -m examples.profile_mapping_stress
```

Full reproduction checks and includes `profile_mapping_stress.json`.

### Withholding one mapping

Remove one known singleton mapping from one profile at a time. Hold the vocabulary, action identities and ordering fixed. In the possible-witness evaluation, the newly withheld action may take any parent label from the original group vocabulary. Compare pooled answers with the best status reached within a single profile after the same withdrawal. Direct enumeration of each modified graph supplies the profile reference.

| Group | Withdrawals | With a pooled status promotion | Unsupported to unresolved | Unresolved to supported |
|---|---:|---:|---:|---:|
| Domain controller | 14 | 5 | 81 | 4 |
| RDP | 12 | 4 | 2 | 3 |
| NetSupport | 65 | 8 | 581 | 3 |

The last two columns count withdrawal/query pairs. For the NetSupport WMI sequence, withhold the firewall-change mapping in the co-referent interpretation. That profile still contains the two ordering links, so the sequence becomes unresolved. A separate reading still has the firewall-change mapping. Pooling combines it with the two links and preserves the supported verdict. The experiment measures how the open mapping rule and pooling interact under a controlled loss of mapping information. [Counts and worked queries](mapping_stress_results.json)

### Bounding a withdrawn mapping

Repeat each withdrawal with a second completion rule. Restrict the newly withheld action to the union of known labels for the same action ID in the other profiles. Keep the open rule when the other profiles supply no label. A singleton domain remains a possible assignment. It contributes no known fact to the modified profile. All other withheld actions keep their original open domains.

The rule supplied a bound for 90 of 91 withdrawals. Each of those 90 bounds contained the withdrawn label. With these bounds, nine interventions yielded a status promotion. The 664 unsupported-to-unresolved promotions disappeared, and the 10 unresolved-to-supported promotions persisted. The NetSupport WMI example is among the latter. This sensitivity uses labels already in the supplied profiles, and agreement with the withheld label in these cases leaves the validity of the rule on new interpretations open. [Results by group](mapping_stress_results.json)

### Excluding the withdrawn label

For every singleton mapping, withhold the known label and constrain its allowed set to each other parent label in the group's vocabulary, one at a time. Retain original edges, other mappings and all other profiles. For each intervention, start with the queries that the affected profile originally supported. A profile-level loss means there is no longer a known or possible witness in that profile. A group-level loss requires every other profile to lack a known or possible witness as well.

| Group | Deliberately incomplete bounds | Interventions with a profile loss | Profile intervention/query losses | Interventions with a group loss | Group intervention/query losses |
|---|---:|---:|---:|---:|---:|
| Domain controller | 56 | 51 | 83 | 0 | 0 |
| RDP | 12 | 8 | 15 | 0 | 0 |
| NetSupport | 910 | 601 | 797 | 41 | 41 |
| Total | 978 | 660 | 895 | 41 | 41 |

In the NetSupport same-execution profile, withholding the recorded firewall-change mapping and omitting its label from the allowed set makes the original WMI query unsupported. Permitting the original label restores a possible witness. The group-level result depends on the fixed competing profiles. The counts describe deliberately incomplete singleton bounds and do not estimate the accuracy of labels supplied by reviewers. [Raw counts and worked query](mapping_stress_results.json)

### Applying the rule to the recorded withheld mappings

The comparison command can apply the same rule to every withheld mapping for which another profile records a label for the same action ID. The RDP bounds cover two cleanup actions. The domain-controller bound covers one archiving action. The NetSupport profiles provide no such additional labels.

Under these bounds, two RDP queries and eight domain-controller queries move from unresolved to unsupported at group level. All 15 supported queries across the three groups remain supported. The bounded and open evaluations each show zero pooled status promotions on the recorded profiles. Singleton bounds restrict which candidates remain possible without supplying a known mapping in the affected profile.

```sh
python scripts/compare_sequence_profiles.py --group rdp \
  --query T1021 T1021 T1021 --bound-withheld --summary-only \
  --output outputs/rdp-bounded-comparison.json
python scripts/compare_sequence_profiles.py --verify outputs/rdp-bounded-comparison.json
```

The export records the completion rule and each inferred domain. The verifier derives them again from the recorded profiles. Full reproduction includes the worked export and group-level open and bounded results.

In the offline investigator, select **Use labels from other profiles as bounds** in the comparison panel. The panel lists the affected actions and allowed labels, then updates the comparison and its downloadable record. The individual-profile inspector above continues to display its original open-completion answer. The switch appears for parent-level RDP and domain-controller comparisons, where the supplied profiles provide bounds.

### Witness and citation overlap

For each query supported by every profile, the result lists each distinct ordered triple of actions together with the sets of cited paragraphs on each hop. It records the profiles that contain that same action triple and paragraph pattern. This preserves the two hops and the citation groupings of parallel ordering rows. The unit of comparison is the recorded paragraph, so spans from one paragraph count together.

Each of the eight queries had exactly one known occurrence witness per profile. In every case, the action triple and its ordering paragraph pattern were identical across the profiles. For five NetSupport instances, both hops cite the same single paragraph. Three of those use paragraph 2, one uses paragraph 6, and one uses paragraph 7. The other two NetSupport instances each have one hop with a single cited paragraph and one hop with two cited paragraphs. The domain-controller witness cites multiple paragraphs on both hops. These traces explain the overlap in the evaluated readings. They concern ordering evidence and do not address independent support for the action identities or technique mappings. [Witness traces and withdrawal results](shared_source_results.json)

### Combined profile and paragraph omissions

For each of the 15 initially supported instances, cross every single-profile omission with every single-paragraph withdrawal in its incident. A joint-only loss occurs when each change on its own leaves at least one supporting profile, and applying both removes all support. This comparison holds action identities and label assignments fixed alongside the earlier withdrawal analysis.

Of 348 combinations per citation rule, 250 under the first citation rule and 288 under the last citation rule retained support after both separate changes. None of those combinations lost support when the changes were applied together. Every paragraph withdrawal that affected support removed it from all previously supporting profiles for that query. A constructed control with one supporting paragraph per profile produces two joint-only losses, confirming that this pattern is detectable by the procedure. The zero count applies to these recorded profiles and one omission of each type. [Recorded results](shared_source_results.json)

### Withdrawing an ordering row from one profile

For each group, remove one ordering row from a single profile at a time. All mappings, other rows and profiles stay fixed. Evaluate known and possible witnesses under the group's original parent vocabulary and open completion. Parallel relation rows can still supply the same directed edge after one row is removed. The comparison checks coherent statuses against direct enumeration and replays one worked query per promotion type.

| Group | Withdrawals | With a pooled status promotion | Unsupported to unresolved | Unresolved to supported | Unsupported to supported |
|---|---:|---:|---:|---:|---:|
| Domain controller | 12 | 6 | 16 | 4 | 0 |
| RDP | 11 | 4 | 2 | 2 | 0 |
| NetSupport | 65 | 1 | 0 | 0 | 1 |

The last three columns count withdrawal/query pairs. In NetSupport, remove B14 from the co-referent profile. That profile still supplies the first ordering link, and another profile still supplies B14. Pooling combines them and reports the WMI sequence as supported. Every individual profile lacks a witness, even under open completion. The withdrawal is a controlled change to the recorded graph. [Counts and worked conflicts](ordering_stress_results.json)

```sh
python -m examples.profile_ordering_stress
```

Full reproduction checks and includes `profile_ordering_stress.json`.

### Minimum conflicts in controlled changes

Count each pooled-only witness once per intervention and record the size of its smallest incompatible set of facts. The JSON also counts each tied minimum by its fact types, so those totals can exceed the witness count. Profile numbers in explanations refer to the order in the enclosing result.

| Experiment and witness type | Two facts suffice | Three facts required |
|---|---:|---:|
| Single-label substitution, known | 183 | 2 |
| Single-row withdrawal, known | 6 | 1 |
| Single-row withdrawal, possible | 57 | 0 |

All three instances requiring three facts came from controlled changes to the RDP profiles. In the ordering example, the first edge, the second edge and the cleanup label each occur in several profiles. Every pair occurs together somewhere, while the three never coexist in one profile. The mapping substitution changes which facts conflict and also produces three-fact explanations. These cases use the supplied RDP graph as a base and count only the declared interventions. [Ordering examples](ordering_stress_results.json) · [Mapping examples](mapping_stress_results.json)

Select **Repeated RDP attempts** and expand **Replay the RDP three-fact conflict** in the offline investigator. The panel shows the unresolved answer within one profile, the supported answer after pooling and the three incompatible facts. The download identifies the withdrawn row and can be checked with the same `--verify` command as the NetSupport replay. Full reproduction includes `rdp_ordering_withdrawal.json`.

### Exhaustive check of pairwise compatibility

Fix one candidate witness with three actions, two directed ordering edges and three labels. For two through five labeled profiles, give each of the five distinct facts every nonempty set of supporting profiles. Each pattern can be realized on the fixed acyclic chain by including the specified facts in each profile. The design allows identical profiles and includes every assignment of support sets to fact positions. Enumeration groups permutations of the same sets and weights each group by its number of ordered assignments. Inclusion-exclusion independently checks the count of patterns with at least one supporting profile.

| Profiles | Ordered patterns | Minimum of 2 facts | Minimum of 3 | Minimum of 4 | Minimum of 5 | Incompatible patterns that pass every pairwise check |
|---|---:|---:|---:|---:|---:|---:|
| 2 | 243 | 180 | 0 | 0 | 0 | 0 |
| 3 | 16,807 | 13,440 | 390 | 0 | 0 | 390 |
| 4 | 759,375 | 591,540 | 42,420 | 360 | 0 | 42,780 |
| 5 | 28,629,151 | 20,825,760 | 2,827,590 | 50,400 | 120 | 2,878,110 |

Each minimum column counts patterns with no common supporting profile. A pairwise check misses precisely those whose minimum is three or larger. The reference check assigns a proper subset of facts to each labeled profile. For each size, it counts assignments in which every fact group of that size occurs in at least one profile. Differences between adjacent counts give the minimum-conflict histogram and verify each column independently of the fact-by-fact enumeration. These counts describe the finite assignment space. [Exact counts](conflict_results.json)

```sh
python -m examples.profile_conflicts
```

In the offline investigator, select **NetSupport intrusion** and expand **Replay the NetSupport B14 withdrawal** under **Compare interpretations**. The replay shows the unsupported individual-profile answer, the supported pooled answer and the two links that cannot coexist in one profile. Download the withdrawal record and pass it to `python scripts/compare_sequence_profiles.py --verify`. The verifier rebuilds the named withdrawal from the recorded profiles. Full reproduction packages the same record as `netsupport_ordering_withdrawal.json`.

## Open mapping uncertainty

Apply the existing open completion rule separately within each profile. An unknown occurrence can take any label in the fixed query vocabulary. Known labels and BEFORE edges stay fixed in that profile. A coherent answer is **supported** if a known witness exists in at least one profile, **unresolved** if only a witness requiring completion exists in at least one, and **unsupported** if neither exists. This is an existential answer over the recorded interpretations.

For the pooling comparison, union the known facts and union the possible facts separately. If a label is withheld in one profile and known in another, the pooled possible facts still include the open possibilities contributed by the first. Pooling edges and eligible labels can then increase the apparent support of a query. The test checks each coherent answer against direct execution of the existing query engine by profile, and checks the pooled possibilities against distinct-path enumeration.

Across the same 5,886 constructed pairs and all eight queries per pair, pooling increases an answer's status in 2,935 pairs. The 47,088 graph-pair/query instances contain these increases.

| Coherent status | Pooled status | Query instances |
|---|---|---:|
| Unsupported | Unresolved | 9,216 |
| Unsupported | Supported | 2,560 |
| Unresolved | Supported | 1,080 |

The first control splits the required edges across profiles and withholds the middle label. Pooling makes the chain appear possible even though neither profile has a complete path. The second control puts the full path in a profile with a withheld middle label, and the known label in a profile missing one edge. Pooling upgrades that query to supported. The two forms of error affect different decisions.

In the two recorded parent-level profile groups, pooling and coherent evaluation agree on all 133 queries. The RDP group has three supported and two unresolved queries. The domain-controller group has four supported and eight unresolved queries. These matrices enumerate the labels known somewhere in each group. They describe sensitivity to the supplied alternatives and vocabulary. [Detailed uncertainty results](uncertainty_results.json)

```sh
python -m examples.profile_uncertainty
```

Full reproduction includes `profile_uncertainty.json`.

## Sensitivity to cross-profile action alignment

For each recorded group, take every action ID present in at least two profiles. Within each profile, enumerate two changes separately. Detach each eligible ID by giving it a fresh ID unique to that profile. Swap each unordered pair of eligible IDs present in the profile. In each change, carry the action's mappings and all incident ordering edges with the renamed ID. Keep the declared vocabulary and open completion rule fixed. Each row counts changes confined to one profile, including changes that leave all reported measures unchanged.

| Group | Detachments | Detachments with pooled-only known witness | Swaps | Swaps with pooled-only known witness | Swaps with any status promotion |
|---|---:|---:|---:|---:|---:|
| Domain controller | 15 | 7 | 33 | 33 | 31 |
| RDP | 14 | 6 | 19 | 18 | 15 |
| NetSupport | 80 | 3 | 1,027 | 949 | 1,016 |

None of the 109 detachments promoted a pooled answer. A detachment can still make a pooled witness incompatible. In the recorded NetSupport reading, detaching the persistence task preserves the query status across profiles. The pool can then combine the firewall-to-execution link from the co-referent reading with the execution-to-detached-task link from the recorded reading. No one reading has that action triple. The three original profile groups still yield zero pooled-only witnesses. All changes here are controlled identity perturbations, and the denominators count the declared changes rather than independent reports. [Group counts and witness examples](alignment_stress_results.json)

Run `python -m examples.profile_alignment_stress` to verify the checked results. The evaluation checks every renamed profile against direct enumeration and verifies shared known witnesses by intersecting the per-profile witness sets.

### Swaps with matching mappings and citations

Filter the same swap set to pairs with equal, nonempty technique-label sets in the modified profile. Withheld mappings are excluded. For the narrower subset, require the two occurrence records to cite at least one common publisher paragraph. Use occurrence citations for this check. The narrower subset is included in the equal-mapping counts.

| Group | Equal-mapping swaps | With pooled-only known witnesses | With any status promotion | Also share a paragraph | With pooled-only known witnesses | With any status promotion |
|---|---:|---:|---:|---:|---:|---:|
| Domain controller | 2 | 2 | 0 | 2 | 2 | 0 |
| RDP | 6 | 5 | 3 | 6 | 5 | 3 |
| NetSupport | 20 | 10 | 12 | 2 | 1 | 0 |
| Total | 28 | 17 | 15 | 10 | 8 | 3 |

In the unresolved-cleanup RDP profile, swapping the two RDP attempt IDs preserves every action's technique assignment and exchanges two actions citing the same paragraph. The pool then admits a known witness joining the first account removal to the first RDP attempt and then to the second account removal. No one of the modified profiles supplies that witness. These are controlled changes to the recorded graph. The counts describe how far two simple matching checks can go. They do not estimate how often a reviewer would confuse the actions. [Exact counts](alignment_stress_results.json)

## NetSupport action identity sensitivity

The recorded NetSupport graph assigns two T1047 actions to paragraph P6. One represents the broad description of further remote execution. The other represents the specific payload run. The paragraph places a change to firewall settings before the broad activity and task creation after the specific run. Whether the opening description refers to that same payload run determines whether those ordering links share a middle action. [Recorded holdout interpretation](../incident_holdout_v0.1/README.md)

The comparison keeps the recorded graph as one profile. A conservative profile omits B12, the link to the broad execution description. A third profile treats the description as a reference to the specific run, removes the duplicate action and directs the link to that run as B12-aligned. This last reading assumes that the opening time relation applies to the specific run. The paragraph also permits reading the opening as a summary of several actions, so this assumption remains open to review.

| Reading of P6 | T1562 → T1047 → T1053 in the occurrence graph | Ordinary pair traversal |
|---|---|---|
| Separate actions | Unsupported | Returns the query |
| Omit the broad ordering link | Unsupported | No return |
| Same execution | Supported by B12-aligned and B14 | Returns the query |

The separate script-action mismatch (T1105 → T1059 → T1560) remains unsupported in the occurrence graph in all three profiles. The ordinary projection returns it in each. Across the full 3,375-query parent vocabulary, pooled and profile-coherent statuses agree. The WMI change arises within one coherent interpretation. These post-review alternatives identify which finding depends on action identity. They provide no independent adjudication. [Results and witnesses](netsupport_identity_results.json)

```sh
python -m examples.netsupport_identity_sensitivity
python -m examples.netsupport_identity_sensitivity --source-html /path/to/22587.html
```

The second command also verifies the saved HTML and paragraph locators. Full reproduction checks and includes `netsupport_identity_sensitivity.json`.

## Explaining a pooled-only witness

A pooled witness has five facts, comprising two ordering links and three occurrence-label assignments. Each fact occurs in at least one profile. A **minimum conflict** is a smallest subset of those facts that occurs together in no profile. Listing the profiles for each fact makes the conflict inspectable. The explanation reports every smallest subset when several tie. It applies to a single pooled witness. A query can still have a different, coherent witness.

The search tests subsets in increasing size. A conflict needs at most five facts because the full witness is already incompatible. It also needs at most as many facts as there are profiles. Pick one missing fact per profile and take their union. Every profile then lacks at least one selected fact. With two profiles, every incompatible pooled witness therefore has a two-fact conflict.

Direct pair enumeration confirms all conflict explanations for the 3,640 incompatible witnesses in the existing finite two-profile design. New controls reach the bound with three, four and five profiles. In each control, each profile omits a different required fact. In the three-profile control, every pair of facts has a common profile, yet the full witness has none. A test that only checks pairs would miss this case. The examples use known labels and fixed edges under constructed alternatives. They establish a diagnostic and its boundary. [Conflict results](conflict_results.json)

```sh
python -m examples.profile_conflicts
```

Full reproduction checks and includes `profile_conflicts.json`.

## Compare and verify one query

Query status can agree even when a pooled explanation includes an unsupported sequence. In the matched control `same_status_different_witnesses`, two profile pairs have identical fact counts and each contains a shared valid path. Only the pair that splits the other path's edges across profiles has a pooled-only witness. Witness-level enumeration found none in the recorded RDP, domain-controller, or NetSupport groups. The `possible` count includes known witnesses. [Control and original group counts](uncertainty_results.json) · [NetSupport counts](netsupport_identity_results.json)

The comparison export includes the per-profile answers, mappings, relation evidence, and all pooled candidates. Each candidate names its supporting profiles or records a minimum conflict. The possible-witness list includes fully known witnesses. Conflict fact indices are one-based within the fact list, and profile numbers refer to `answer.profile_order`.

```sh
python scripts/compare_sequence_profiles.py --group netsupport-identity --query T1562 T1047 T1053 --output outputs/profile-comparison.json
python scripts/compare_sequence_profiles.py --verify outputs/profile-comparison.json
```

The other groups are `rdp` and `domain-controller`, both at the parent level. The NetSupport export exposes the identity assumption behind the WMI witness. Full reproduction includes the verified example. [v0.2 manuscript draft](../../PROFILE_COHERENCE_REPORT_v0.2.md)

Add `--summary-only` for a compact export. Per-profile witnesses and incompatible joins are counted. The pooled witnesses, minimum conflicts and source records are still included. Verify either export with the same `--verify` command.

The offline investigator displays the same parent-level comparisons. Build it with `python scripts/build_investigation.py` and open `outputs/investigation/index.html`. Choose NetSupport and **Show the WMI identity example** to see which reading connects the firewall change and task creation through the same execution. Expand **Actions and source evidence** for the two ordering relations and their passage locators. The constructed pooling example identifies the split edges and the profiles that provide them. **Download comparison record** saves the compact format used by the verifier above.

## Runtime and storage design

Each synthetic profile contains disjoint three-action paths. One path in four splits its edges between alternating profiles, and the middle mapping is withheld in one path in eight. The query fixes one label at each position. The design varies actions per profile (24, 96, 192 at two profiles), profile count (2, 8, 16 at 96 actions), and label density (one or four known labels at 96 actions and two profiles). Query paths, ordering facts and action IDs are fixed when varying label density. Each workload checks the focused result against filtering the exhaustive masks and checks the exported support against those masks.

The benchmark times exhaustive masks, focused masks, and the full and compact comparisons separately. It warms each operation once, rotates their order over seven timed calls, and reports median wall-clock time. Input construction, serialization and file I/O are outside those timings. One separate `tracemalloc` call measures peak Python allocations for each operation, excluding the prebuilt inputs. Bytes are measured for pretty-printed UTF-8 JSON and gzip for the synthetic inputs alone and with either answer. Verified NetSupport exports supply sizes for a real artifact with evidence and spans included.

```sh
python -m examples.profile_scaling --output outputs/profile-scaling.json
```

### Branching and output size

The separate branching design uses three layers of width `n`, with every possible edge between consecutive layers. Each action has two labels, and the query selects one label per layer. Every profile supplies the same graph. With `p` profiles, there are `2pn²` supplied ordering rows. The query has `n³` distinct action sequences. Each profile has `n⁴` projected joins across its two layers of edges, of which `n³` share the middle action. The benchmark checks the resulting `p(n⁴ − n³)` incompatible joins against the tool and verifies every compact witness count. The compact answer retains the pooled witness list, which still grows with `n³` in this design.

<!-- branching-results:start -->
| Profiles | Actions per layer | Incompatible joins | Full median (ms) | Compact median (ms) | Full JSON (MB) | Compact JSON (MB) |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 4 | 384 | 0.84 | 0.41 | 0.471 | 0.042 |
| 2 | 8 | 7,168 | 14.76 | 2.46 | 7.950 | 0.272 |
| 2 | 12 | 38,016 | 113.90 | 8.03 | 41.124 | 0.861 |
| 4 | 8 | 14,336 | 29.09 | 3.04 | 15.727 | 0.371 |
<!-- branching-results:end -->

Each operation has 11 timed calls after warm-up. The times exclude input construction, serialization, compression and file I/O. Storage includes the synthetic inputs and uses decimal megabytes. At width 12, peak traced Python allocation was 23.55 MB for the full comparison and 1.65 MB for the compact comparison. Gzip reduced the inputs and answers to 556 kB and 15.7 kB, respectively. A second run on the same machine reproduced the counts and bytes, with medians of 111.98 ms and 7.92 ms at width 12. Actual case exports may spend most of their bytes on evidence records. The dense construction measures how enumerating projected joins can dominate an export. [Raw samples and sizes](branching_scaling_results.json)

```sh
python -m examples.profile_scaling --branching --output outputs/profile-branching-scaling.json
```
