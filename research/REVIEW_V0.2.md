# CTI Evidence Lab v0.2 review brief

Read the [manuscript](PROFILE_COHERENCE_REPORT_v0.2.md) first. The question is whether pooling alternative interpretations of an incident can create a three-action witness that no interpretation supports. The study applies established provenance semantics, demonstrates failure under controlled changes, and traces why the eight queries supported by every recorded interpretation share actions and citations. No pooled-only witness occurred among the 3,508 queries in the three recorded groups.

## Claims to check

1. **Endpoint identity.** Give four actions `u, v, w, x` labels `A, B, B, C` respectively. With edges `u→v, v→x`, the query `A,B,C` has a witness. With edges `u→v, w→x`, it has none. Both graphs have the same action inventory and technique-edge multiplicities. Any answer function that uses only those projected data must return the same answer for both graphs. [v0.1 proof and scope](QUERY_FIDELITY_STUDY_v0.1.md)
2. **Profile support.** For each of the five facts in a witness, let its support set contain exactly the profiles that supply it. A profile supplies the entire witness if and only if it belongs to all five sets. For a fixed query, taking the union over witness intersections yields exactly its supporting profiles. This assumes consistent action IDs, explicit directed edges and distinct path actions. For possible witnesses, first substitute the declared allowed labels for a withheld mapping within its own profile.
3. **Minimum conflict.** In an incompatible pooled witness, every fact occurs somewhere but no profile supplies all of them. For each of the *p* profiles choose one absent fact. Their deduplicated set excludes every profile, so a smallest conflict has size at most `min(5, p)`. To attain the bound for `p ≥ 2`, use `k = min(5, p)` facts that each exclude a different nonempty block in a partition into `k` blocks. Give every remaining fact full support. All `k` exclusions are needed. With three blocks, every pair of facts can coexist while the whole witness cannot.
4. **Evidence dependence.** A withdrawal deletes facts according to a stated rule and reruns the query. A cut is a withdrawal set that eliminates all qualifying witnesses. These comparisons are conditional on fixed action alignment and mappings. They estimate neither the probability that a paragraph is wrong nor reviewer agreement. [Experiments and scope](experiments/profile_coherence_v0.2/README.md)
5. **Mapping bounds.** A previously known witness remains possible after open withdrawal of one of its labels because the original label is still admissible. If a bound excludes that label, the witness can disappear. To lose query support, every admissible witness must disappear. A profile-level loss becomes a group-level loss only when no other profile has a known or possible witness. Check the 978 controls and the worked NetSupport example. [Design and counts](experiments/profile_coherence_v0.2/README.md#excluding-the-withdrawn-label)

## Reproduce

Use Python 3.11 or later and Git. Check out the recorded revision or replay directly from the extracted study ZIP. [Archive replay instructions](../docs/REPRODUCIBILITY.md#replay-directly-from-the-study-zip)

```sh
python scripts/reproduce_study.py
python scripts/compare_sequence_profiles.py --group netsupport-identity --query T1562 T1047 T1053 --output outputs/review-wmi.json
python scripts/compare_sequence_profiles.py --verify outputs/review-wmi.json
```

The [reproduction guide](../docs/REPRODUCIBILITY.md) lists optional publisher snapshots for fresh evidence-binding checks. A binding check confirms source identity and location. The source-review instruments ask whether those passages support the interpretation.

The archived Unit 42 metadata reproduces the four-post selection. An exact source audit additionally requires the saved RSS feed and four article snapshots. The live feed and scoped article no longer matched the recorded bytes when checked on 5 December 2026. [Unit 42 snapshot verification](experiments/unit42_holdout_v0.2/README.md#source-snapshot-verification)

For the numerical claims, open `generated/manuscript_counts.json` inside the study ZIP. It identifies checked paragraphs by their opening text and lists the archive paths and hashes of the supporting result files. [How to rerun the checks](../docs/REPRODUCIBILITY.md)

## Questions for the academic reviewer

- Does an occurrence-level sequence capture the intended question, and do the assumptions about identifiers, order and missing labels hold for the evidence supplied?
- Which baseline could provide a comparable result on the same action and ordering units? Which result materially extends v0.1?
- In the crossed comparison, does retaining same-technique edges isolate the effect of dropping action IDs? Do the two constructed cases that require both relaxations justify reporting profile membership and action identity separately? [Crossed comparison](experiments/profile_coherence_v0.2/README.md#crossing-action-identity-and-profile-separation)
- In RDP, how does omitting the profile that contains every known pooled fact change the evidentiary meaning of a pooled answer? Which subset choices are defensible for a follow-up study? [Subset results](experiments/profile_coherence_v0.2/README.md#pooling-only-the-retained-interpretations)
- Would disagreements about action boundaries, source scope or alternative evidence change the reported source findings?
- What evidence would justify treating a candidate-label list as exhaustive, and how would incomplete lists affect the interpretation of unsupported queries?
- Which new source population and sampling frame would test transfer beyond the recorded cases?

## Independent source review

Give each first-pass reviewer only their assigned instrument and source links. Keep manuscripts, expected answers, baseline profiles and other returns out of that first pass. Record prior exposure and retain the original submissions. Keep participant identities and raw returns private. Where necessary, settle consent and institutional requirements before collecting responses. The separate [analyst pilot](ANALYST_PILOT_v0.1.md) tests the investigator interface and requires its own participants and analysis.

For the chronological holdout, validate both returns against the packet schema and record completion before aligning anything. Align by cited evidence using the blank alignment generated by `scripts/compare_incident_reviews.py`. Freeze the completed alignment and rerun with `--alignment`. Report completion, exposure, shared one-to-one actions, splits, merges, unmatched actions and the number outside the comparison universe. Compare status, coherent witnesses and projected gaps on the shared universe. Report descriptive counts with denominators. Preserve unassessed cases and report missing decisions separately. Keep reconciliation after the frozen comparison. [Holdout instrument and analysis](experiments/incident_holdout_v0.1/README.md#independent-source-review)

For the domain-controller citation task, use the separate answer-free packet. The unit is one ordering row. Before comparison, validate evidence IDs against each row's candidate list. Count exact agreement on sets of sufficient evidence groups among rows both reviewers assessed. Report explicitly unsupported rows and unknown rows separately. Then compare each completed return with the recorded interpretation and show which of the six rule-sensitive query instances change under the returned citation rules. These are descriptive comparisons for one selected case, so keep the raw row counts alongside any proportion. [Citation task and interpretation](experiments/profile_coherence_v0.2/README.md#reading-the-citations-behind-the-six-rule-sensitive-instances)

Reviewers can open `review.html` from the extracted packet and download their completed JSON. The form runs locally. A blank JSON template is also included.

```sh
python scripts/review_domain_controller_citations.py \
  --return-form left.json --compare-with right.json \
  --output outputs/review-intake/citation-comparison.json
```

Keep that output private. Supply `--source-html` and `--second-source-html` to check the respective reviewer snapshots when available. The comparison retains exposure and snapshot status. Assessed rows from a partial return still contribute to agreement. Exact cuts require a decision on every row. For a partial return, report the bounds and unresolved status separately from the exact cuts. [Bounds and assumptions](experiments/profile_coherence_v0.2/README.md#partial-citation-returns)

For the Unit 42 follow-up, use the two separate four-post packets. Compare post coverage before aligning episode and action boundaries. Report the shared, comparable witness universe and preserve unassessed posts in the denominator table. [Packet commands and analysis procedure](experiments/unit42_holdout_v0.2/PROTOCOL.md#independent-follow-up)

For the RDP subset finding, use the separate answer-free instrument. It fixes four action prompts and four ordering pairs and asks reviewers to assess the occurrences, nominate parent labels where justified, and cite evidence. The instruction to assess each ordering pair directly preserves the distinction between a stated edge and transitive inference. [Reviewer instructions](case_studies/dfir_rdp_sequence_v0.2/REVIEW_GUIDE.md)

```sh
python scripts/review_rdp_interpretation.py --reviewer R03 --output outputs/rdp-interpretation-R03.zip
python scripts/review_rdp_interpretation.py --return-form left.json --compare-with right.json --output outputs/review-intake/rdp-comparison.json
```

Freeze the original returns and their exposure declarations before comparison. Use `--source-html` and `--second-source-html` to check publisher snapshots when provided. Compare exact occurrence and ordering decisions among rows both reviewers assessed. For actions both reported, distinguish matching known labels from mappings unresolved by both. Replay the three affected queries separately on each return with fully assessed occurrence and ordering rows, retaining open completion for unresolved labels. Keep the individual returns and comparison private. Use these descriptive counts for the one selected case, conditional on the fixed action prompts. Unverified snapshots and prior exposure limit claims of independent corroboration.

For NetSupport, use the separate three-row instrument for the identity-sensitive WMI example. It asks about each ordering independently and about whether two descriptions refer to the same execution. Share only the assigned packet before the first pass. [Reviewer instructions](experiments/incident_holdout_v0.1/NETSUPPORT_REVIEW_GUIDE.md)

```sh
python scripts/review_netsupport_identity.py --reviewer R03 --output outputs/netsupport-identity-R03.zip
python scripts/review_netsupport_identity.py --return-form left.json --compare-with right.json --output outputs/review-intake/netsupport-comparison.json
```

Freeze returns before comparison. Use the optional snapshot flags to verify the local publisher copies when supplied. Compare exact decisions only on rows both reviewers assessed. For each return separately, the scoped sequence is supported if both forward orders and the shared identity are established. If any required fact is assessed and unestablished, the sequence is unestablished within this scope. Otherwise, undecided rows leave it unassessed. These outcomes condition on the recorded technique mappings and the proposed action descriptions. This instrument does not adjudicate the mappings or other NetSupport sequences. A report-level assessment would require a separate review.
