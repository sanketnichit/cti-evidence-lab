# Related-Work Matrix

## Closest-system comparison

Updated 25 November 2026. This is a targeted comparison of published representations and evaluation contracts. It starts from the existing bibliography and follows primary sources for temporal CTI graphs, action representations, sequence benchmarks, and incomplete query answers. The historical survey below documents the wider search and earlier questions.

| System or method | Unit and link semantics | What it establishes for this study |
|---|---|---|
| [ChronoCTI, §§4.5–4.6 and 4.8](https://link.springer.com/article/10.1007/s10115-025-02491-6) | Report and pair of distinct techniques from a fixed vocabulary. Features may originate from text-level events and are aggregated by technique pair. Multiple temporal relation labels can apply to a pair. | Closest baseline for the projection. Its report-level pair graph lacks the endpoint identity needed to tell whether two pair edges share an action. The controlled test supplies the same edges to all representations and therefore evaluates neither ChronoCTI extraction nor its learned classifier. |
| [Attack Flow v4.0, Attack Action and Effects](https://center-for-threat-informed-defense.github.io/attack-flow/language/) | Discrete action objects with optional technique IDs and execution times. Effects can lead to actions, conditions or operators and describe potential outcomes. | Establishes existing action identity, optional mappings and execution-time representation. A valid comparison would require explicit BEFORE evidence or a separately declared timestamp rule. Treating every effect as a source-supported BEFORE edge changes the question. |
| [AttacKG+ preprint, §§2–3](https://arxiv.org/html/2405.04753) | Temporal progression with behavior graphs, technique labels and state summaries. Rewriting organizes reports by tactics and stated chronology before parsing. | Closest overlap with temporally unfolding, technique-aware graphs. Tactic steps can group several actions. An adapter would need to demonstrate what preserves a specific action and explicit ordering through rewriting. The published extraction evaluation answers a different question from projection fidelity. |
| [CRUcialG, §§III.B–D](https://arxiv.org/html/2410.11209) | An attack scenario graph with entity vertices and interaction edges. Temporal information uses relative text positions, and graph repair can supplement the initial graph. | Direct precedent for reconstructing coherent scenarios from narrative. Link origin matters in a comparison because a repaired edge or text-position cue and an explicit ordering span have different evidential force. |
| [AttackSeqBench v3, §§3–4](https://arxiv.org/html/2503.03170v3) | Tactic sequence with technique and procedure mappings plus a report outline. Benchmark questions are generated from the constructed sequences. The paper reports expert evaluation of a sample of questions. | Closest behavioral sequence QA benchmark. Question quality and reasoning scores use a different reference and task than existence of two explicit edges sharing an occurrence. The sampled expert check cannot be treated as gold occurrence-level temporal annotation. |
| [Hou et al., reachable attack chains](https://arxiv.org/abs/2607.19742) | Preconditions, behavior and postconditions define state transitions for reachability. | State compatibility can support a possible chain. The present query asks about supplied pairwise ordering in one interpretation, so reachability results are outside its reference standard. |
| [Explainable Certain Answers](https://ijcai.org/proceedings/2018/233) and [How to Define Certain Answers](https://ijcai.org/proceedings/2015/609) | Certain answers over incomplete data and explanations under defined interpretation semantics. | Completion-based query reasoning and explanations have established foundations. The investigator implements a restricted witness rule with fixed edges and independently bounded unknown labels. A singleton allowed label still requires mapping confirmation. This rule should not be presented as a general certain-answer algorithm. |

### Claims and evidence

1. **Formal result.** Technique-pair projection, even with pair multiplicities and loops, can hide the identity shared by two relation endpoints. The existing indistinguishable-graph counterexample proves the limitation for the stated query. A join on retained endpoint IDs is the positive control. The value of the proof is to fix exactly what information must survive the projection.
2. **Empirical contribution.** The controlled comparison varies diagonal retention and endpoint compatibility independently on identical inputs. The source records show a conditional join error, an ordinary successful chain, and mapping-sensitive results. The frozen five-publisher extension obtained no qualifying incident sequence and found agreement on decidable procedure queries. These results support reporting when the abstraction matters and when it gives the same answer.
3. **Artifact contribution.** Readers can inspect which source actions and ordering relations support a query, which projected edges fail to join, and which explicit label bounds change the answer. The value lies in a reproducible CTI application of established techniques. Independent interpretation reliability, cross-publisher incident generalization and analyst benefit remain open measurements.

An end-to-end head-to-head comparison would need shared reports, a common ATT&CK release, compatible units and relation labels, and reference judgments collected independently of the system outputs. Keep coverage by system visible when an adapter cannot recover an occurrence or explicit ordering. ChronoCTI's versioned Figshare record could not be retrieved through the public endpoints checked in this pass. Its workbook schema and access status remain unverified. The paper's graph definition is sufficient for the controlled representation comparison.

Written narrative is one evidence channel. The [MM-AttacKG preprint](https://arxiv.org/abs/2506.16968) motivates testing whether images add missing details. A source review should record text-only coverage and require a separate interpretation profile for evidence recovered from images.

### Interpretation coherence

The v0.2 comparison targets witness fidelity when alternative readings of one incident share some facts. This targeted update follows the existing temporal CTI comparison, the foundations of incomplete-data query semantics, and recent work on claim provenance and evidence-grounded investigation. It compares published data and answer contracts.

#### Attack Flow field coverage on the supplied profiles

Attack Flow v4 retains discrete action identities and one optional technique ID per action. Its effect links express dependencies. The strict comparison uses the same recorded actions and parent mappings and accepts a supplied BEFORE pair through native timestamp fields only when the first action's recorded end precedes the second's recorded start. Timestamp-implied pairs outside the supplied graph are outside the comparison. Prose descriptions can carry chronology for a reader, but the audit counts only structured fields. [Attack Flow language](https://center-for-threat-informed-defense.github.io/attack-flow/language/) · [Dependency semantics](https://center-for-threat-informed-defense.github.io/attack-flow/introduction/)

| Profile group | Profiles | Action instances | Mapped instances fitting one technique field | Supplied ordering pairs | Pairs checkable by timestamps | Known witness instances |
|---|---:|---:|---:|---:|---:|---:|
| Domain controller | 3 | 15 | 14 | 12 | 0 | 7 |
| RDP | 4 | 14 | 12 | 11 | 0 | 5 |
| NetSupport | 3 | 80 | 65 | 65 | 0 | 22 |

All 91 known mappings fit. The records supply no typed action time bounds, so all 34 known witness instances are unassessable through this timestamp rule. Profile repeats count separately. This is a field-level comparison on existing inputs. It does not measure extraction, the quality of an Attack Flow model authored from the full reports, or the ability of custom STIX extensions to preserve explicit ordering.

Run `python -m examples.attack_flow_coverage` for per-profile counts. A constructed control verifies that a witness becomes checkable when both strict end-to-start comparisons hold and all three technique labels fit.

#### Other related contracts

| Closest work | Contract and implication for v0.2 |
|---|---|
| [Kim and Choi, 2026](https://doi.org/10.3390/electronics15225254) | Builds technique co-occurrence networks from CTI reports and tests sensitivity to corpus composition and extraction settings. Its unit is report-level co-occurrence. It provides a precedent for sensitivity analysis, while the v0.2 study tests joint evidence for specific action witnesses within alternative readings. |
| [Conditional tables, §5](https://www.inf.unibz.it/~nutt/Teaching/FDBs1718/FDBsPapers/imielinskiLipski-JACM-84.pdf) and [Provenance Semirings, §3](https://www.cs.ucdavis.edu/~green/papers/pods07.pdf) | Conditional tuple membership and set-valued annotations provide established ways to keep alternatives through a join. Event-table semirings already use set intersection and union. Profile masks specialize those operations to a finite supplied set of CTI readings. |
| [Grahne, Liu and Shiri, 2022](https://doi.org/10.1145/3530800.3534531) | Universal provenance for regular path queries establishes a general account of how graph paths contribute to an answer. The study uses a fixed three-action query, explicit occurrence IDs and application-specific annotations for incident readings. |
| [Freire et al., 2020](https://arxiv.org/abs/1907.01129v2) | Query resilience asks how many input tuples must be removed to make a Boolean query false, including queries with repeated relations. In the citation experiment the removed units are source paragraphs. A paragraph can affect more than one ordering row, and a row can survive on another sufficient citation group. |
| [Explainable Certain Answers, §§2–3](https://ijcai.org/proceedings/2018/233) | An explanation can certify a certain answer over database completions. The v0.2 diagnostic identifies the smallest set of facts that rules out one witness across specified profiles. Other witnesses can keep the query supported. |
| [ChronoCTI, §§4.5–4.6](https://link.springer.com/article/10.1007/s10115-025-02491-6) | The temporal prediction task aggregates event evidence at technique-pair level. It supplies the closest projection contract. The crossed comparison retains same-technique edges to isolate the loss of action identity from the separate loss of profile membership. It uses supplied readings and measures representation effects. |
| [AttacKG+ preprint, §2](https://arxiv.org/html/2405.04753v1#S2) | The graph represents an incident as temporal steps, each with a behavior graph, technique labels and a state summary. A step groups behavior. The comparison here tests whether two explicit ordering edges and three action-label facts can all be found in the same supplied reading. |
| [Attack Flow v4.0, Attack Condition and Attack Operator](https://center-for-threat-informed-defense.github.io/attack-flow/language/) | Conditions and Boolean operators can express alternative continuations within a flow. An adapter for our query would have to preserve the joint membership of edges and mappings in a declared reading and specify which effects satisfy the BEFORE rule. An OR node alone leaves those decisions unspecified. |
| [TRACE-CTI preprint, §4.2](https://arxiv.org/html/2607.24563) | Evidence units, extraction configurations and validation grounds support auditable individual ATT&CK claims. A sequence comparison would also require occurrence IDs and interpretation-scoped ordering edges. Agreement about individual mappings does not determine whether the two edge facts coexist. |
| [Deidda et al., preprint v2, §§4–5](https://arxiv.org/html/2609.07280v2) | Enriches analyst-defined attack steps with retrieved passages and candidate descriptions, preconditions and effects. Its evidence alignment analysis concerns generated fields. CTI Evidence Lab treats the occurrence mappings and ordering assertions as inputs and checks whether one declared reading supplies a whole witness. |
| [LODESTONE preprint, §§III–IV](https://arxiv.org/html/2611.29932v1) | Links provenance-graph events from telemetry to CTI descriptions and evaluates investigation report quality and evidence retrieval. The v0.2 task starts from supplied incident readings and tests whether a reported sequence has a consistent witness. LODESTONE's results measure a complementary telemetry-grounding task. |

The supported contribution is a controlled CTI representation comparison with a reproducible witness audit and source-backed sensitivity analysis. The three full recorded groups showed no pooled-only witnesses. A post hoc subset analysis found pooled-only known witnesses in three RDP subsets. Establishing real-world frequency or analyst impact requires additional evidence. [v0.2 manuscript](PROFILE_COHERENCE_REPORT_v0.2.md)

## Historical breadth and discovery notes

“Potential gap” is an interpretation to test, not proof of novelty.

| Work / resource | Year / status | Task / representation | Overlap | Limitation for this project | Assessment |
|---|---|---|---|---|---|
| Glavaš & Šnajder, event graphs: https://doi.org/10.1017/S1351324914000060 | 2015 journal | Event-mention nodes with temporal/coreference edges | Establishes event graphs | Not CTI-specific or ATT&CK-grounded | Event graph representation is not novel |
| TIMELINE: https://aclanthology.org/2023.emnlp-main.1016/ | EMNLP 2023 | Long-distance document-level temporal relation annotation | Full-document temporal relations | Not CTI data | Annotation precedent |
| ChronoCTI: https://doi.org/10.1007/s10115-025-02491-6 | 2025 peer-reviewed | Sentence-to-ATT&CK mapping, temporal technique-pair relations, temporal attack graphs | Direct CTI temporal graph baseline | Exact workbook schema and data access/licence need inspection | Primary CTI baseline |
| CSEM-CTI: https://doi.org/10.1016/j.isci.2026.116466 | iScience 2026 | Contrastive evidence mining for CTI classification and tactic/technique prediction | Evidence-aware CTI analysis | Not currently known to provide report-level temporal pair labels | Strong adjacent competitor |
| Yang et al., A Survey of Cyberspace Security Event Extraction Techniques: https://doi.org/10.1049/cmu2.70187 | IET Communications, first published 21 July 2026 | Review of event detection, argument extraction and event relation extraction; identifies ERE as underdeveloped and says no unified, widely adopted public benchmark exists | Direct field-level account of event-relation extraction and benchmark scarcity | A review, not a benchmark; its claim concerns event relations (including temporal/causal/coreference relations), not every entity-relation dataset. SMAH-CTI is later (October 2026) but does not add event-event temporal links; APTIE's relation task is entity-level semantic relations. | Important scope-setting evidence; not proof of novelty |
| SMAH-CTI: https://aclanthology.org/2026.findings-emnlp.1180/ | Findings of EMNLP 2026 | Sentence relevance, NER, ATT&CK mapping, grounded procedure descriptions | Recent human-annotated CTI benchmark | No temporal-edge gold labels as currently understood | Extraction-stage benchmark |
| AnnoCTR: https://arxiv.org/abs/2404.07765 | LREC-COLING 2024 | CTI entity, time-expression, cybersecurity-concept annotations | Report-level CTI corpus | No event-pair temporal labels known | Candidate corpus, subject to rights audit |
| CTI-HAL: https://github.com/dessertlab/CTI-HAL | 2025 workshop | Human passage-to-ATT&CK annotations | Evidence localization | No temporal edges; no licence declared in initial repo inspection | Do not reuse without permission |
| AttacKG: https://github.com/li-zhenyuan/Knowledge-enhanced-Attack-Graph | 2022 | CTI report attack graph construction | Attack graphs from CTI | Not necessarily temporal-edge evidence attribution | Graph construction is not novel |
| MITRE TRAM: https://github.com/center-for-threat-informed-defense/tram | Open source | Report-to-ATT&CK mapping | Practical mapping baseline | Not the same temporal edge task | Established tool |
| Structured STIX CTI dataset: https://arxiv.org/abs/2607.23312 | 2026 preprint | Report-level STIX 2.1 graphs | CTI entities/relations and human review | Temporal-edge labels and licence need checking | Important adjacent work |
| APTIE: https://doi.org/10.1038/s41597-026-07487-7 | Scientific Data, 25 May 2026 | Chinese APT CTI entity, relation and event extraction; 116 reports, 139 event instances | Human-annotated event extraction and entity relations | Its six relation types link entities (e.g. exploits, targets, alias, includes); the event module is separate and does not annotate event-to-event temporal links. Chinese, 360-source corpus. | Adjacent work; narrows event-extraction novelty, not a direct temporal-edge benchmark |
| Open LLM ATT&CK mapping evaluation: https://arxiv.org/abs/2606.18166 | 2026 preprint | Sentence-level technique classification | Mapping difficulty and baselines | Not event-pair temporal relation extraction | Baseline context |
| Digital Precognition: https://doi.org/10.1109/ICAIC67076.2026.11395807 | IEEE ICAIC 2026 | Retrieval plus cross-encoder ATT&CK mapping | Efficient technique retrieval | Not temporal relation extraction | Related mapping work |
| Büchel et al., USENIX Security SoK: https://www.usenix.org/conference/usenixsecurity25/presentation/buechel | 2025 peer-reviewed SoK | Systematizes automated TTP extraction across 40+ papers and evaluates methods in a common setting | Highlights task/ontology/dataset comparability and TTP extraction limits | Does not supply the event-instance temporal relation labels required here | Important framing and reproducibility work; not a direct temporal-edge benchmark |
| AttackSeqBench: https://arxiv.org/abs/2503.03170 | 2025 arXiv preprint | Builds ordered TTP sequences from 408 CTI reports and evaluates LLM sequence understanding through generated Q&A tasks | Directly overlaps attack-sequence reasoning from CTI reports | Sequences are produced by an LLM-based KG pipeline; it is not a human gold dataset of event-instance coreference and pairwise temporal relations | Close adjacent benchmark; distinguish sequence QA from relation annotation |
| Hou et al., reachable attack chains: https://arxiv.org/abs/2607.19742 | 2026 arXiv preprint | Extracts attack units as preconditions, behavior and postconditions; uses Datalog for dependency and reachability reasoning; 20 reports and 334 human-validated steps | CTI attack-chain reconstruction and dependencies among steps | Focuses on executable state transitions and reachability, not a benchmark of same-technique event-instance temporal relations | Close adjacent work; compare dependency semantics carefully |
| MATRES / Ning et al.: https://aclanthology.org/P18-1122/ | ACL 2018 | Multi-axis temporal annotation for main-axis verb events using start-point relations | Provides a clearer relation scheme and IAA precedent | General-domain news events; main-axis verb restriction may omit CTI actions and does not directly solve event identity in CTI | Useful annotation-design precedent, not a drop-in CTI schema |


## Candidate empirical opportunity

A potential study is to measure whether collapsing repeated report-local event mentions into technique-level nodes loses temporal information, then test relation-specific source evidence and selective abstention.

This is a CTI-specific empirical hypothesis, not a proven gap or novel representation. Before proceeding:

1. Obtain lawful access to ChronoCTI temporal labels and inspect their exact schema.
2. Check whether existing data already encode event identity and edge evidence.
3. Compare against temporal event-graph and long-distance relation work outside cybersecurity.
4. Inspect CSEM-CTI and structured STIX graph methods in full.
5. Pilot the annotation design and evaluate inter-annotator agreement.

## Fair comparison rule

Do not compare scores from different corpora, pair-generation methods, label schemes, or scoring definitions as if they were a head-to-head benchmark.


## Addendum — source checks completed 1 November 2026

The rows above are an initial map. The following checks materially change the framing and should be read together with them.

### ChronoCTI: code-level representation check

- The paper describes temporal relations over ATT&CK technique pairs within CTI reports. It points to a Figshare v3 release: https://doi.org/10.6084/m9.figshare.26039518.v3.
- In the public code file `temporal-learner-code/learn_graph_ML_imbalanced_multilabel-v2.py`, graph node names are constructed as `technique@report`. This is one node per technique per report in that graph construction, rather than one node per distinct report-local execution instance.
- The public pair construction uses `idx1 != idx2`, so same-technique pairs are excluded from that candidate pair list. This gives a concrete reason to test whether temporal relations between two separate occurrences of the same technique are omitted by that abstraction.
- This is a code-specific observation. It does not establish what every uninspected intermediate artifact may contain. The paper links Figshare v3, but the full manifest, exact schemas, versioned files and item licence have not yet been inspected in this audit. An earlier audit attempt recorded restricted/private access; current access status remains unresolved.

### CASIE: cybersecurity event extraction is established prior work

Satyapanich et al. (AAAI 2020) annotate 1,000 English cybersecurity news articles with event nuggets, arguments, semantic roles and realis values across five event subtypes. Importantly, the paper says its reported study concentrates on the first four pipeline steps and leaves event coreference and full knowledge-graph integration for future work. The public repository README mentions a later `link_coref.py` helper; inspect that exact code and its data before characterizing its functionality. The README alone is not evidence of a document-level gold coreference or temporal-link benchmark.

Paper: https://doi.org/10.1609/aaai.v34i05.6401  
Repository: https://github.com/Ebiquity/CASIE

**Implication:** do not claim novel cybersecurity event extraction. The candidate needs to isolate occurrence identity under ATT&CK normalization and, especially, the fate of explicit event-to-event temporal relations. A corpus licence for reuse was not confirmed in this check.

### CSEM-CTI: evidence-based technique classification is also prior art

Peng et al., *LLM-guided contrastive evidence mining for explainable cyber threat intelligence classification*, iScience 29(7), 116466 (published 25 June 2026), introduces CSEM-CTI. It mines evidence tokens for sentence-level ATT&CK technique classification and evaluates faithfulness with ERASER. It uses SeqMask (15,300 labelled procedure descriptions), LLM-TIKG (38,946 instances) and CTIBench's CTI-ATE task (approximately 600 real reports). The paper says all corpora are sentence-level and that ERASER results are computed on SeqMask only; faithfulness is therefore corpus-specific. The method does **not** provide event-instance identity or event-to-event temporal-link supervision.

Paper: https://doi.org/10.1016/j.isci.2026.116466  
Full text: https://pmc.ncbi.nlm.nih.gov/articles/PMC13320542/

**Implication:** generic “evidence-grounded CTI classification” or “faithful technique evidence” is not a defensible novelty claim. Our evidence requirement must be relation-specific: evidence must support the temporal relation between two specific event instances, not only a technique label. The article states that code is publicly deposited, but its key-resources table did not identify a repository URL in the material checked; repository identity still needs verification before reuse.

### 2026 STIX 2.1 CTI graph dataset preprint: occurrence-like attack-pattern objects exist

Das et al., arXiv:2607.23312 (submitted 25 July 2026), describe 150 English CTI reports represented as per-report STIX-style graphs, with 4,777 entities, 5,817 relationships and 1,273 attack-pattern objects manually mapped to 269 unique ATT&CK identifiers. Each report has node and edge CSV files; attack-pattern objects have report-local IDs, descriptions and ATT&CK mappings. This representation may already preserve multiple behavior objects associated with a technique, so the project must not assume that technique identity is the only available granularity in all CTI graph work.

The paper explicitly states that it does not model temporal attack sequences and lists temporal relationships as future work. It also says the complete dataset, code and other materials will be made public upon acceptance; no public release was located in this check. Human review covers a random sample of 25 reports, with reported weighted kappa values of 0.64 for entity type, 0.67 for ATT&CK mapping and 0.62 for relationship correctness.

Preprint: https://arxiv.org/abs/2607.23312

**Implication:** this is a particularly close adjacent work. Revisit it if a release appears. Our question should centre on explicit occurrence-to-occurrence temporal relations and their projection/omission, not merely on representing individual attack-pattern objects.

### AnnoCTR: strongest current human-annotation pilot candidate, with caveats

The official paper and repository show 400 English cyber threat reports; 120 receive the cybersecurity-specific annotation layer. The repository contains full report text, cybersecurity linking, general entity annotations and TimeML files for temporal expressions. These TimeML annotations are not event-event TLINKs or event-coreference chains. The paper says report donors permitted republication under CC BY-SA 4.0, and the repository labels the corpus CC BY-SA 4.0. This is separate from the licence shown for the conference paper PDF itself.

Paper: https://aclanthology.org/2024.lrec-main.103/  
Repository: https://github.com/boschresearch/anno-ctr-lrec-coling-2024

The cyber-specific labels on the 120-report subset were produced by one domain expert. The paper reports a limited second-annotator comparison with average document-level technique-set F1 around 0.54. The exact data tree, per-report provenance and raw-text/annotation alignment have not yet been inspected file by file; do that before selecting reports or redistributing anything.

**Implication:** likely the best starting point for a small human pilot because it includes report context and technique spans, but not ready-made temporal or event-identity gold data.

### SMAH-CTI and APTIE: exact schema boundaries

- SMAH-CTI's public JSON schema contains report ID, page/sentence IDs, sentence text, preceding-sentence context, sentence-level Action spans and ATT&CK tactic/technique labels. It contains no event-coreference chains or event-event temporal links. The dataset licence is CC BY-NC 4.0; code is MIT. Underlying source terms still need checking.
  - https://github.com/davidmohaisen/SMAH-CTI
  - https://aclanthology.org/2026.findings-emnlp.1180/
- APTIE is a 2026 Chinese CTI resource with sentence-scoped event and entity-relation annotations. Its paper says cross-sentence aggregation and document-level reasoning are excluded; semantic entity relations such as exploits/targets are not event-event temporal relations.
  - https://doi.org/10.1038/s41597-026-07487-7
  - https://doi.org/10.5281/zenodo.17129303

### Revised gap wording

The reviewed resources establish CTI event extraction (CASIE and others), CTI technique-pair temporal prediction (ChronoCTI), sentence-level ATT&CK evidence mining (CSEM-CTI), and report-level STIX graphs with attack-pattern objects (the 2026 preprint). General-domain event coreference and temporal relation annotation are also established (MAVEN-ERE).

A narrower candidate question remains: **across a transparently sampled set of CTI reports, how often does a report explicitly support a temporal relation between two distinct, resolved report-local activity occurrences that share one or more ATT&CK parent-technique mappings, and what occurrence identity or temporal information is retained, partially represented, conflated or omitted under a named distinct-technique-pair projection?**

This is a candidate descriptive estimand, not a proven research gap. AttacKG+ and the other adjacent systems above require exact schema-level comparison before a novelty claim. AnnoCTR's five-report pilot can test feasibility and source yield, not population prevalence. No ChronoCTI model outputs have been generated on AnnoCTR, so projection measurements must not be described as that model's empirical error rate.


### File-level AnnoCTR screening: one candidate report (not an annotation result)

A first per-document example was opened from the official repository:
- Raw report: `AnnoCTR/all/text/intel471_2020-03-26_analysis-of-an-attempted-attack.txt`
- Token labels: corresponding `AnnoCTR/all/ner_bio/*.bio` and `ner_json/*.json`
- MITRE-linked concepts: corresponding `AnnoCTR/all/linking_mitre_only/*.json`
- Temporal expressions: corresponding `AnnoCTR/all/time/*.tml`

Observed for this single report: 15,211 characters of text; 32 ATT&CK technique-link records across five unique techniques; 24 mention/link records map to T1059; 31 TIMEX3 elements; zero TimeML EVENT, MAKEINSTANCE or TLINK elements. This confirms that the resource can supply full report context plus technique-linked mention candidates, while its TimeML layer does not supply event-event temporal gold links.

**Do not count the 24 mentions as 24 executions.** A repeated linked mention can refer to the same attack occurrence, a different occurrence, an artefact/description, or a general explanatory statement. A human annotator must resolve this from context. This report is a useful candidate for the 5–8 report pilot, but it is not yet selected as a pilot item and is not evidence of repeated-instance prevalence.


### AnnoCTR corpus counts and licence distinction checked against the paper PDF

The AnnoCTR paper's Table 2 reports the 120 cybersecurity-plus-general-layer reports split across five donors: Intel471 30, Lab52 23, Proofpoint 28, QuoIntelligence 12 and ZScaler 27. These five-vendor counts matter for transparent pilot sampling. The paper describes 400 reports with the general layer and 120 with cybersecurity-specific annotations. The Table 1 corpus entry reports 120 documents, 12,179 sentences and 13,244 annotations for the full multi-layer/cybersecurity subset. The paper's Table 3 also reports 3,375 technique mention annotations across that subset (1,098 explicit and 2,292 implicit; sum 3,390, so verify the table's apparent arithmetic discrepancy against the original PDF before quoting a combined total).

**Licence distinction:** the paper proceedings PDF carries a CC BY-NC 4.0 copyright line, while the authors explicitly state that the underlying CTI vendor reports were donated by copyright holders and permitted for republication under CC BY-SA 4.0. The repository likewise labels the corpus folder CC BY-SA 4.0. Do not confuse the paper-PDF licence with the corpus licence; retain attribution and verify any per-report terms/provenance for the actual use. The report text itself is not to be copied into this project repository.

**Annotation reliability caveat:** the general layer (TIMEX, ORG, LOC, SECTOR, CodeSnippet) was annotated by two trained annotators. The cybersecurity-specific layer was created by one specialist annotator. A second professional's document-level technique-set comparison produced average F1 about 0.54, but the paper explicitly says this was not a proper agreement study due to limited training/time. This makes independent human annotation and careful adjudication essential for our new event-instance layer.

Primary source: Lange et al., LREC-COLING 2024, pp. 1147–1160: https://aclanthology.org/2024.lrec-main.103.pdf


### ChronoCTI: same-technique event-pair exclusion is explicit in the paper

Section 4.5.2 defines the possible pair universe over 120 techniques as ((120^2-120)/2), excluding ((T,T)) diagonal pairs. The public code's pair construction confirms `idx1 != idx2`. Thus, an explicitly temporal relation between two distinct event instances carrying the same technique ID cannot be represented in this candidate-pair universe. This is a specific, inspectable limitation we can empirically evaluate; it is not proof that the limitation is common enough to be important.

Paper: https://doi.org/10.1007/s10115-025-02491-6


## Addendum — ChronoCTI agreement materials and cycle-audit prerequisite (1 November 2026)

The ChronoCTI repository includes `temporal-learner-code/IRR_data/` with the final temporal relation workbook and separate `BW` and `QM` annotation workbooks, plus `IRR.py` with a `calculate_IRR_temporal_dataset()` routine. This means an agreement analysis is present in the public repository and must be audited before saying that ChronoCTI has no relation-annotation agreement materials.

The paper reports:
- median Cohen's κ = 0.83 for a 15% sample of ATT&CK procedure-to-technique mappings (Section 4.2); this is mapping agreement, not the temporal relation task;
- Cohen's κ = 0.49 for categorizing the 124 temporal attack patterns (Section 6.3); this is pattern-category agreement, not the 94-report pair labels.

The temporal-relation IRR calculation in the public code and the exact intersection/alignment of the BW and QM pair annotations have not yet been independently reproduced. Audit the workbook schemas, pair-ID overlap, label definitions, duplicates, and the denominator used by `IRR.py` before citing a temporal-label agreement score. A code inspection also raises a denominator concern: the NEXT loop iterates over ordered, non-diagonal pairs for every report (`R × N × (N−1)`), while the code denominator is `R × N² − N`; the unordered-label loop iterates `R × N × (N−1) / 2`, while its denominator is `(R × N² − N) / 2`. Unless an undocumented exclusion is intended, these denominators do not match the loops. Reproduce the calculation from the workbook rows before treating any returned κ as valid.

ChronoCTI paper: https://doi.org/10.1007/s10115-025-02491-6  
IRR code: https://github.com/rayhanur-rahman/ChronoCTI/blob/main/temporal-learner-code/IRR.py  
IRR data directory: https://github.com/rayhanur-rahman/ChronoCTI/tree/main/temporal-learner-code/IRR_data


## Addendum — Focused prior-art coverage and scope correction (4 November 2026)

The following work is directly relevant to the remaining candidate contribution. These entries narrow the claim; they do not establish novelty.

### AttacKG+ — temporally unfolding CTI attack graphs

Zhang et al., *AttacKG+: Boosting Attack Knowledge Graph Construction with Large Language Models*, **Computers & Security 150** (March 2025), article 104220. DOI: https://doi.org/10.1016/j.cose.2024.104220. Preprint: https://arxiv.org/abs/2405.04753.

The paper represents an attack as temporally unfolding steps. Each step contains a behavior graph, MITRE TTP labels, and a state summary; the system constructs attack graphs from CTI reports using an LLM-based pipeline. This is direct prior art for structured, temporally ordered CTI attack representations. It rules out claiming that event-oriented temporal attack-graph construction or attaching ATT&CK labels to behavior is itself new.

**Required comparison:** inspect the paper's exact schema, event/step identity semantics, temporal relation semantics, source-evidence granularity, annotation/evaluation data, and availability of implementation materials. Do not assume that a temporal step is equivalent to our proposed atomic event instance or that the paper evaluates the same report-level projection estimand.

### SecIE — temporal relation extraction in CTI

Park and Lee, *Full-Stack Information Extraction System for Cybersecurity Intelligence*, **EMNLP 2022 Industry Track**, pp. 531–539. DOI: https://doi.org/10.18653/v1/2022.emnlp-industry.54. ACL Anthology: https://aclanthology.org/2022.emnlp-industry.54/.

SecIE extracts cybersecurity entities, relations, and temporal information from CTI reports. The paper reports evaluation on 133 labeled threat reports containing 108,021 tokens. This is established prior art for CTI relation and temporal-information extraction. The exact annotation unit and whether its temporal labels connect event instances, entity mentions, or other relation endpoints must be checked in the primary paper before making a direct schema comparison.

### EXTRACTOR — provenance graphs from threat reports

Satvat, Gjomemo, and Venkatakrishnan, *EXTRACTOR: Extracting Attack Behavior from Threat Reports* (2021). https://arxiv.org/abs/2104.08618.

EXTRACTOR extracts concise attack behaviors from CTI reports as provenance graphs. This is relevant prior work on graph-structured attack-behavior extraction from report text. It should be included when comparing the project's proposed source-grounded activity-unit representation with existing report-to-graph systems. It is not, on the abstract evidence alone, proof that EXTRACTOR solves our narrower event-pair projection measurement.

### TTPDrill — threat-action extraction and ATT&CK-like mapping

Husari et al., *TTPDrill: Automatic and Accurate Extraction of Threat Actions from Unstructured Text of CTI Sources*, **ACSAC 2017**, pp. 103–115. DOI: https://doi.org/10.1145/3134600.3134646.

TTPDrill extracts threat actions from CTI text and maps actions to techniques, tactics, kill-chain phases, and sharing standards such as STIX. It is prior art for threat-action extraction and taxonomy mapping. It should prevent us from presenting action extraction plus ATT&CK mapping as a new contribution.

### ChainSmith — campaign-stage extraction from CTI reports

Zhu and Dumitraș, *ChainSmith: Automatically Learning the Semantics of Malicious Campaigns by Mining Threat Intelligence Reports*, **IEEE EuroS&P 2018**, pp. 458–472. DOI: https://doi.org/10.1109/EuroSP.2018.00039.

ChainSmith extracts indicators of compromise from technical reports and classifies their roles in a four-stage malware-delivery campaign model. It is relevant to campaign- and sequence-oriented CTI mining, but its primary target is IOC extraction and campaign-stage classification rather than the event-instance temporal-relation estimand proposed here.

### TRACE-CTI — evidence provenance and governance of TTP claims

Valletta et al., *TRACE-CTI: Auditable Post-Extraction Governance of TTP Claims with Knowledge Graphs* (arXiv preprint, July 2026). https://arxiv.org/abs/2607.24563.

TRACE-CTI focuses on provenance, validation grounds, versioned trust decisions, and governance of extracted TTP claims across CTI corpora. It is relevant to our evidence and annotation-provenance discipline. It does not, based on its stated task, remove the need to compare event-instance temporal relations and their technique-pair projection separately.

### ChronoCTI — version and evaluation boundary

Rahman et al., *Mining temporal attack patterns from cyberthreat intelligence reports*, **Knowledge and Information Systems 67** (2025), 8941–8981. DOI: https://doi.org/10.1007/s10115-025-02491-6.

The version-of-record paper states in Section 4.1 that the study used MITRE ATT&CK **v12.1**, containing 193 techniques. Its temporal technique-pair task uses a selected 120-technique vocabulary and excludes same-technique diagonal pairs in the candidate-pair universe (Section 4.5.1/4.5.2). This is a source-stated version, not an inference from the repository commit date.

The paper reports technique-mapping and temporal-relation model results on its own dataset. We have not run those models on AnnoCTR. Consequently, this project may measure how source-grounded human annotations behave under a named distinct-technique-pair projection on the selected AnnoCTR sample; it must not present those measurements as ChronoCTI's model error rate on AnnoCTR.

### Revised candidate gap — deliberately narrow

The literature establishes CTI action/entity extraction, ATT&CK mapping, campaign-stage extraction, provenance-graph construction, temporal information extraction, temporally unfolding attack graphs, and technique-pair temporal prediction. The project will not claim these as novel.

The remaining candidate contribution is a **descriptive, source-grounded measurement** on a transparently sampled CTI report set:

1. whether the report explicitly supports a temporal relation between two distinct, resolved report-local activity occurrences;
2. whether those occurrences share one or more ATT&CK parent-technique mappings;
3. what the explicitly supported event relation retains, partially represents, conflates, or omits under a clearly specified projection to distinct technique pairs;
4. how annotation uncertainty, mapping granularity, relation evidence, and report assessability affect that measurement.

This is a proposed estimand and protocol, not a proven research gap. The AnnoCTR feasibility sample does not by itself establish population prevalence. The result is not a direct evaluation of ChronoCTI's trained model on AnnoCTR. AttacKG+ and other temporally structured CTI graph systems require full schema-level comparison before any final novelty claim.


## Addendum — 2026 cybersecurity event-relation literature boundary (5 November 2026)

The recent resources need to be compared by their actual annotation targets, not by the broad words "event", "relation", or "temporal":

- **ChronoCTI** remains the direct temporal CTI baseline. It defines report-level prediction over pairs drawn from a 120-technique vocabulary and aggregates TimeML event-relation features by technique pair. This work already establishes temporal attack-pattern extraction; the project must not claim temporal CTI extraction itself as new. The relevant question is what occurrence-level information survives or disappears under that technique-pair representation.
- **APTIE** (Scientific Data, published 25 May 2026) contains 116 Chinese CTI reports, 808 sentences and 139 event instances. Its event extraction module and relation module are separate. The paper's six relation types are semantic relations between entities (Includes, Related to, Exploits, Located in, Alias and Targets); they are not temporal relations between event instances. Its existence means the project must not claim generic CTI event extraction or entity-relation annotation as novel.
- **Yang et al.** (IET Communications, first published 21 July 2026) review event detection, argument extraction and event relation extraction. They describe ERE as underdeveloped and report no unified, publicly available and widely adopted benchmark for cybersecurity ERE. This is a review-level summary of the field, not proof that no private or specialised dataset exists.
- **SMAH-CTI** (Findings of EMNLP 2026, October 2026) contains 100 public CTI reports and 12,304 sentence instances with relevance, NER, ATT&CK mapping and grounded procedure descriptions. Its released unit is a sentence with preceding context; its public task description does not specify event-coreference chains or event-event temporal-link labels.

**Updated synthesis:** the candidate contribution is not event extraction, ATT&CK mapping, relation extraction in general, or temporal relation extraction in CTI. It is a bounded empirical examination of (i) source-grounded identity of distinct report-local activity occurrences, (ii) explicitly supported temporal relations between those occurrences, especially when endpoints share an ATT&CK technique mapping, and (iii) the retention, conflation or omission of that information under a named distinct-technique-pair projection. The claim remains unvalidated until a full schema-level comparison with ChronoCTI and other temporal CTI graph work is complete and the AnnoCTR pilot demonstrates sufficient assessable source yield.

Sources:
- ChronoCTI: https://doi.org/10.1007/s10115-025-02491-6
- APTIE: https://doi.org/10.1038/s41597-026-07487-7
- Yang et al. survey: https://doi.org/10.1049/cmu2.70187
- SMAH-CTI: https://aclanthology.org/2026.findings-emnlp.1180/ and https://seal.cs.ucf.edu/projects/smah-cti.html
