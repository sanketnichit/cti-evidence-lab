# External temporal-graph verification

The independent audit covers the 18 graphs in the checksum-verified ChronoCTI v3 deposit. The source pilot covers two frozen reports. Solver and traversal results describe bounded models and constructed controls.

## EXTRACTOR status

The pinned revision is `f868ce1cee1f9f2b3d4fde34bfdc2c6b0080e438`. Its `spaCy==2.1.0` pin and Explosion's `en_core_web_lg==2.1.0` metadata identify a compatible pair. The example's original model bytes and flags remain unknown. The published spaCy archive SHA-256 is `a260a236354a4cac47ff1260c84ee4cb980249f947753bb9bbb56b9bda678c7b`. The official pip install attempt reached the model download and hit its 65-second bound before installing. Range recovery completed all three candidate model archives. The 826,931,143-byte spaCy archive matched Explosion's published checksum. The 730,942,854-byte AllenNLP SRL archive and 40,155,833-byte neuralcoreference archive passed gzip integrity checks. Their locally computed SHA-256 values are recorded in the evidence manifest. Publisher SHA-256 values for these two weights were unavailable. The eight runs before successful local installation reached spaCy E050 and produced no DOT. Installation from the fully verified local archive succeeded in a separate Windows target. Preflight loaded spaCy model 2.1.0 and imported both neuralcoref and the AllenNLP Predictor class. The original Git sample has 33 bytes and no final period. In a separate tokenizer diagnostic the pinned sentence filter retained zero sentences from those bytes and one after a terminal period was added. This was a component test. The full benchmark retained the exact published sample bytes. In the post-install matrix, all four original-sample cells raised `IndexError` at the empty preprocessed result and all four Appendix B cells stopped with TextBlob's `MissingCorpusError` for the NLTK averaged perceptron tagger. Every cell exited 1, and none emitted DOT. These are distinct from the four previously emitted graph-builder component-probe DOT files. The tagger was then downloaded at the pinned NLTK data revision and passed POS-tagging preflight in the isolated runtime. One supplemental Appendix B run with the tagger reached AllenNLP's SRL predictor initialization. It stopped when the predictor tried to download its additional `en_core_web_sm` tokenizer model, which is explicitly named in AllenNLP 0.8.4's predictor code. The official `en_core_web_sm` 2.1.0 archive then matched its published SHA-256 `4db16860a8cdef56d436038ace6abeb9181a5176bdc8c16c755a20dced51e5f1` and a local load confirmed version 2.1.0. [Small model release](https://github.com/explosion/spacy-models/releases/tag/en_core_web_sm-2.1.0)

With both compatible spaCy models and the tagger staged, a separate default-flag Appendix B retry reached the 130-second CPU execution limit without a DOT or a terminal exception. This is an observed timeout, with completion under a longer budget unresolved. The staged EXTRACTOR tracked tree still matches the pinned revision. The published sample failure precedes abstraction and duplicate removal. The Appendix B results cannot establish the effect of those options on the full report. [Explosion release](https://github.com/explosion/spacy-models/releases/tag/en_core_web_lg-2.1.0) · [EXTRACTOR rerun recipe](EXTRACTOR_RERUN.md)

A subsequent isolated Linux run at the same upstream revision completed one Appendix B configuration using the headless wrapper. It produced 21 nodes and 94 edges including 47 self-loops, with exception markers in its logs. This is evidence for that reconstructed input and flag configuration. Exact Figure 1A equivalence and an eight-cell Linux replication remain unresolved. [Linux pilot and verification](../extractor_linux_pilot_v0.1/README.md)

## Independent ChronoCTI audit

The new checker parses GEXF directly and uses transitive closure to find strongly connected components. The first checker adapted GEXF before using topological sorting. Both agree on each graph's checksum, node count, edge count, typed totals, duplicate and self-loop counts, and presence of a NEXT cycle.

| Scope | Graphs with a cycle | Cyclic strongly connected components | Reciprocal node pairs, summed by graph | Self-loops |
| --- | ---: | ---: | ---: | ---: |
| Native NEXT only | 10 of 18 | 16 | 21 | 0 |
| All native relation types | 18 of 18 | 30 | 51 | 0 |

The verified ZIP contains 308 node rows and 226 edge rows, with 156 NEXT, 52 OVERLAP and 18 CONCURRENT edges. The latter two labels do not assert strict chronological order. Applying strict acyclicity to the mixed graph would erase that distinction.

The deposit's output directory supplies 18 GEXFs and a graph-viewer link for each. A separate publisher URL workbook identifies all 18 underlying reports. The temporal annotation workbook marks 21 evaluation reports and 73 training reports. The 18 GEXFs all belong to the evaluation split. The three evaluation IDs absent from the GEXF directory are `r-1011`, `r-1100` and `r-1274`. The journal describes 21 generated evaluation knowledge graphs. Those IDs have 24, 2 and 6 unique annotated triples respectively in the workbook. These facts establish the three missing IDs in this deposit. The reason for their absence and exact equality of the 18 files to the paper's evaluated graphs remain unverified. [Journal §5.6](https://link.springer.com/article/10.1007/s10115-025-02491-6) · [Figshare v3](https://doi.org/10.6084/m9.figshare.26039518.v3)

After stripping human-readable descriptions from the workbook technique IDs, 116 of the 226 unique native output triples exactly match a workbook annotation for the same report, direction and literal relation label. This is evidence that the GEXFs are published output examples distinct from the annotation workbook, consistent with predictions. The repository does not bind them to a verified classifier run and exact configuration. The 110 unmatched triples are not an error count.

## Source pilot and bounded feasibility

The [frozen protocol](PROTOCOL.md) selected r-1117 in the cyclic stratum and r-dfir-5 in the acyclic stratum. The reciprocal Ryuk pair is unresolved because the narrative does not uniquely identify the required service-creation occurrences and their order. The Ursnif narrative supports a candidate order from earlier credential-related access to the remote management pivot. It describes multiple access occurrences, so the deposited label alone does not settle the endpoint. No case establishes an extraction error. No new independent human ratings were collected. [Source pilot and locators](SOURCE_PILOT.md)

An exploratory sensitivity analysis applied strict NEXT constraints under two endpoint-binding assumptions. With one occurrence slot per technique, Z3 returned eight SAT and ten UNSAT, matching the independent topology result. With two slots per technique and independent endpoint selection for each edge, all 18 were SAT. In the latter model every edge can use an early source slot and a late target slot. The feasibility result therefore establishes how relaxed occurrence identity can eliminate a projected cycle. It supplies no evidence that the corresponding repetitions happened in the source report. SAT assignments were verified with standard-library checks.

The minimum-expansion extension verifies exact optima and every alternative optimal split set against the raw archive. Across the 18 graphs, the sum of minimum costs is 17 additional slots. These values describe the free-endpoint model. The extension identifies the report with zero NEXT edges and records three report-specific mandatory split identities. [Proof, certificates and replay](minimum_splits/README.md)

## Independent oracle and matched controls

The existing `src/occurrence_queries.py` already enumerates distinct triples and joins compatible endpoint IDs. `scripts/compare_sequence_profiles.py` already recomputes its comparison certificate. The isolated Z3 oracle instead tests whether a realizable interpretation satisfies a claim and whether another realizes its negation, with strict partial time order and bounded integer timestamps. SAT for both means unresolved. UNSAT for both means the assumptions admit no world. Concrete positive and negative worlds bind the input digest, validate strict facts and replay the claim independently. There is no standalone UNSAT proof export. The checked aggregate finding is finite-model entailment under supplied assumptions.

| Method | False support on contradicted controls | Assertions on unresolved controls | Missed support | Abstentions | Coverage |
| --- | ---: | ---: | ---: | ---: | ---: |
| Ordinary technique traversal | 2 | 2 | 0 | 2 | 7/9 |
| Cycle-aware technique traversal | 2 | 1 | 1 | 4 | 5/9 |
| Occurrence-preserving traversal | 0 | 0 | 0 | 2 | 7/9 |
| Z3 explicit-evidence oracle | 0 | 0 | 0 | 2 | 7/9 |

The two technique methods use a pooled projection of the same explicit inputs. The cycle-aware variant removes edges within a cyclic technique component. This avoids a support assertion on one inconsistent control and misses a valid repeated-technique chain. The occurrence and solver methods retain identity and interpretation membership. On the separate chronological question, missing order can make both claim and negation feasible. A supplemental transitive-order example gives a supported chronological claim without a direct-edge witness, exposing the scope of the existing occurrence query. It is excluded from the matched-task scores.

The machine-readable results include seven CPU wall-time repeats and a separate traced-allocation measurement per control. In this run, medians across control medians were about 0.8, 5.5, 13 and 3,731 microseconds in table order. Maximum traced Python peaks were 600, 3,480, 3,592 and 9,458 bytes. The native Z3 heap is outside that measurement. The controls are too small and deliberately constructed for performance or incident-accuracy ranking.

## Review and replay

The original local verification started at `dbb1578fc2c69363811f68e7038a1b2590945a66`. The separately published Linux pilot is recorded at `55014fb511336614fb90734527b4a896793c7b92`. The original review archive and patch were retained locally.

The five existing Python suites passed with 410 tests in total, and the research reproduction pipeline passed. The 180-test core suite and six isolated study tests passed. The latter include all 512 three-node directed graphs checked against an independent DFS, 64 occurrence DAGs checked against enumeration, renaming and order invariance, plus witness and slot certificate tampering. Existing jsdom, Chromium via Edge, Firefox and WebKit checks passed, and 20 generated exports verified. The optional publisher-snapshot matching path was not exercised in this batch. Published v0.1/v0.2 files were rehashed against the published manifests. There are no tracked edits to published or manuscript source files.

Use Python 3.11 or later and keep optional dependencies in a separate environment. Z3 was installed from a wheel verified against PyPI SHA-256. The workbook reader used openpyxl 3.1.5. No third-party software, model, corpus, publisher text, manuscript or raw graph files are included in the review archive.

```bash
study=research/experiments/external_temporal_verification_v0.1
out=outputs/external-temporal-verification
archive=outputs/external-reproduction/ChronoCTI-v3-verified.zip
python -m venv /tmp/cti-temporal-study
. /tmp/cti-temporal-study/bin/activate
python -m pip install z3-solver==4.13.3.0 openpyxl==3.1.5
mkdir -p "$out"
python "$study/audit_deposit.py" "$archive" "$out/deposit-audit.json"
python "$study/check_realizability.py" "$archive" "$out/realizability.json"
python "$study/compare_controls.py" "$out/controls.json"
python -m unittest discover -s "$study" -p 'test_formal.py'
```

A complete matched Linux matrix remains open. Run additional cells only if needed for an attributable configuration comparison. Retain logs and any DOT hashes. Keep the unchanged sample and any punctuation-adjusted diagnostic separate. Request ChronoCTI's missing three graphs and export provenance, and obtain independent source adjudication before any incident-level score.
