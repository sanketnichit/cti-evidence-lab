# Evidence-backed sequence investigation

**Updated 25 November 2026.**

## Decision supported

Given a three-technique query, does the retained interpretation contain three distinct occurrences connected by two supplied BEFORE edges? If a technique graph answers yes, which source occurrences actually connect? If the answer depends on unresolved mappings, which mappings matter?

The investigator returns an inspectable answer record containing occurrence and relation identities, source locators, mapping caveats, profile choices and input hashes. It also shows the specific incompatible edge joins behind projected paths. The record can be exported and recomputed against the repository. This is reproducible evidence accounting, not a digital signature or proof that an interpretation is semantically correct.

## Relationship to the closest work

| Work | Established capability | What this prototype tests |
|---|---|---|
| [Attack Flow language, checked 19 November 2026](https://center-for-threat-informed-defense.github.io/attack-flow/language/) | Discrete action identities, optional technique IDs, action-level source references, confidence and effects | A query-specific diagnostic over explicit BEFORE relations, with occurrence witnesses and incompatible joins. Attack Flow effects are not imported as temporal evidence. |
| [ChronoCTI, sections 4.5–4.6](https://link.springer.com/article/10.1007/s10115-025-02491-6) | Temporal relation extraction over technique pairs and aggregated temporal features | Representational fidelity on supplied occurrence graphs. The technique-pair control is an abstraction baseline, not a run of ChronoCTI or a claim about its extraction scores. |
| [AttackSeqBench v3](https://arxiv.org/abs/2503.03170v3) | Benchmarking reasoning about attack sequences across tactical, technical and procedural dimensions | Recomputable witnesses and abstention for one tightly specified graph query. This is not a replacement for its broader question-answering evaluation. |

Action graphs, provenance and reasoning under incomplete information are established ideas. This prototype does not claim to invent them. Its candidate contribution is the combination of a precise CTI query contract, failure localization, source-bound interpretations and query-specific uncertainty checks. Novelty and practical benefit beyond this combination remain to be demonstrated.

## Answer semantics

- **Supported:** at least one retained path has all three queried labels in its known mapping sets. The answer remains conditional on those sets, identities and relations.
- **Unresolved mapping:** no fully mapped witness exists, but a retained path could match if the listed unknown mappings received the required labels.
- **Not supported:** neither kind of witness exists in the retained graph. This does not establish absence in the incident or report.

Unknown mapping sets may take any queried label. Known sets and supplied edges remain fixed. This is deliberately an open mapping-completion rule, not a closed list of the previously proposed candidate labels. It does not model missing actions, missing temporal edges, mistaken mappings, uncertain coreference or every alternative interpretation.

Query-specific status differs from an aggregate error score. In the archive-withheld profile, only two of four source paths are fully mapped, so the case-level error score remains unassessed. The RDP → transfer → execution query nevertheless has a complete witness and can be supported. No earlier aggregate results are changed.

## Optional mapping bounds

The CLI accepts explicit allowed-label bounds for unknown occurrences. A bounded export retains both the unrestricted answer and the answer under the assumptions, plus paths excluded by those bounds. A singleton candidate remains unresolved. These constraints cannot modify known mappings, and source-reference checks do not establish that a candidate list is exhaustive. The [mapping-bound contract and example](experiments/bounded_mapping_v0.1/README.md) describe the format and 21,952 finite checks. The browser's parent-level profile comparison can apply the recorded labels from other profiles as bounds. The individual-profile browser answer and existing case results use open completion.

In **Compare interpretations**, the investigator reports how many profiles support the query with known mappings and how many fully mapped action sequences they all share. Expand **Actions and source evidence** to see the source locators for each ordering link in each supporting profile. Repeated locators show evidence reuse across readings. They cannot establish independent corroboration.

## Implemented investigation tasks

| Task | Record | Inspectable outcome |
|---|---|---|
| Verify an ordinary sequence | Domain-controller core query | One connected occurrence witness and its source bindings |
| Diagnose a misleading path | Extended archive → script → archive query | The two middle script IDs differ; ordinary traversal joins incompatible edge images |
| Explain a missed answer | RDP full-edge repeated-technique query | A real witness exists, but excluding diagonals removes a required edge image |
| Identify a resolvable uncertainty | Withheld archive mapping on a compatible source path | The unknown occurrence and required technique are named explicitly |
| Check stability | Same query across same-taxonomy profiles | Inclusion, edge and mapping changes remain visible; no probabilities inferred |
| Reproduce an answer | Downloaded JSON record | Exact recomputation against current case records detects changed answers or evidence metadata |

## Evaluation completed

The finite completion oracle checks **1,728** graph-query inputs: three ordered vertices, two labels, singleton-or-unknown mappings and all forward-edge subsets. It independently enumerates assignments to unknown labels and agrees with the three-way query classification. This is a bounded implementation check, not a universal theorem or field evaluation.

The original benchmark covers **532** case/profile/query combinations across two cases and eight profiles. The DOM harness exercises that matrix as well as selected supported and unsupported queries from the two additional DFIR reports. It can also check source matching for both original reports using their saved HTML snapshots.

The benchmark produced 16 supported, 15 mapping-unresolved and 501 not-supported answers. These are constructed coverage counts over overlapping profiles. [Machine-readable results](experiments/investigation_v0.1/results.json) retain the denominators and per-profile breakdown.

The offline bundle adds the two [holdout DFIR reports](experiments/incident_holdout_v0.1/README.md) and both [CISA advisories](experiments/cisa_incident_extension_v0.1/README.md). The four cases contribute one recorded interpretation each. Across the bundle, five assessable cases provide 5,454 query combinations, including combinations with repeated labels. AA24-046A displays its retained actions, ordering evidence and exclusions with query and export disabled. The PDF locators identify the page and character range in the recorded extraction. The CISA source audit verifies the PDF separately.

Chromium, Firefox and WebKit checks cover widths of 320, 390 and 1280 px, keyboard traversal, selector names, and the unassessed state. Each engine opens the local file with HTTP and HTTPS blocked, exports an original answer and an unresolved CISA answer for CLI recomputation, and rejects unrelated HTML containing an external image reference. The test fails if it sees a web request. Chromium and Firefox also use offline emulation. The pinned WebKit build rejects local file navigation with that emulation enabled. Local runs verify a matching publisher snapshot. Safari devices and assistive technology remain untested.

## Fixed external comparison

A [five-publisher extension](experiments/external_sequence_evaluation_v0.1/README.md), selected before content review, retains all five reports and separates incident evidence from conditional procedures. Four procedure graphs yield 70 constructed queries: two supported, four unresolved and 64 not supported in the retained graphs. All four representations agree on the decidable queries. No qualifying incident sequence is established in this group. The password fallback exposes an overbroad possibility under open mapping completion; it is not scored as a proven false positive. These results constrain the prototype claim and do not measure analyst efficacy.

## Remaining efficacy test

The [analyst pilot protocol](ANALYST_PILOT_v0.1.md) fixes eight tasks and crosses the two reports, views and presentation orders. It includes packet generation and scoring for statuses, abstentions and relation witnesses. Participant data collection has yet to begin.

The consequential claim is that witnesses and targeted abstention help resolve an investigation question more accurately or with less effort than a technique-only view. That claim requires a fixed task set and separate scoring for answer correctness, source support, warranted abstention and interpretation errors. Analyst time savings and independent reliability have not been measured. No performance superiority is claimed from a functional interface or passing software checks.

## Reproduction

```sh
python scripts/build_investigation.py
python scripts/investigate_sequence.py --case domain-controller --profile extended_script_sequence --query T1560 T1059 T1560 --output outputs/investigation/answer.json
python scripts/investigate_sequence.py --verify outputs/investigation/answer.json
python -m examples.investigation_benchmark
```

Open `outputs/investigation/index.html` directly in a browser; it needs no service or network connection. The bundled query pickers cover the recorded candidate labels. The CLI accepts other identifiers under the same graph semantics. Raw reports are excluded. Optional local HTML loading displays passages only after the paragraph snapshot hash matches; it transmits no source text.

For DOM integration checks, install `jsdom@26.1.0` into a separate test directory and run `node scripts/test_investigation_ui.cjs /path/to/jsdom`. Two optional source-HTML arguments enable the matching-snapshot and rejection checks. The main Python analysis remains standard-library only.

For the browser check, install `playwright@1.58.2` into that test directory and run its CLI with `install --only-shell chromium`. Build the investigator and run `node scripts/test_investigation_browser.cjs /path/to/playwright`. For Firefox or WebKit, install that browser through the CLI and set `CTI_BROWSER_ENGINE` to `firefox` or `webkit`. An optional domain-controller HTML argument enables the matching snapshot check. The run writes engine-specific screenshots and JSON exports in `outputs/investigation/`. GitHub Actions runs all three and uploads the screenshots alongside the offline file.
