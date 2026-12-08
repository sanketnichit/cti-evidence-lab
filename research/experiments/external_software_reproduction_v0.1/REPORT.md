# External CTI graph reproduction

ChronoCTI v3 publication graphs were verified and replayed. EXTRACTOR's graph-building component reproduced under controlled inputs. Full-pipeline execution and paper-figure equivalence remain separate claims.

## Repository baseline and artifacts

The local baseline was clean on `main` at `dbb1578fc2c69363811f68e7038a1b2590945a66`. The audit inventoried 370 tracked files and inspected the CI test entry points, study reproduction pipeline, external-evaluation experiments, bibliography metadata, and the two release snapshots. The v0.1 archive manifest names `2ba65fad217dcdc4979e7dc45ae6d8f9d3d421eb` and all 326 listed files verified. The v0.2 archive names `3843ed909c90d3e6193c446ac9b3803f8172f63a` and all 422 listed files verified. Published artifact SHA-256 lists also verified. A direct match against tagged source found 370 byte-identical v0.2 files. Of 296 matching v0.1 paths, 284 were byte-identical and 12 differed only in line endings. The study pipeline passed on the current checkout using locally recorded evidence; optional raw-source checks were outside this run. [v0.1](https://doi.org/10.5281/zenodo.24533052) · [v0.2](https://doi.org/10.5281/zenodo.24886125)

| Test group | Baseline passing | After adapter |
| --- | ---: | ---: |
| Core standard-library suite | 176 | 180 |
| Schema reconstruction v0.1–v0.4 | 81 + 104 + 15 + 30 | Unchanged |
| Total | 406 | 410 with unchanged schema suites |

Investigator checks passed with jsdom 26.1.0 and in Chromium via Edge, Firefox and WebKit. Desktop and narrow viewports, keyboard interaction and offline exports were exercised. Twenty generated exports passed the corresponding command-line verifier. Optional matching publisher snapshots were omitted from those interface runs.

The comparison protocol was frozen before measuring graph outputs and has SHA-256 `ed84157901f9fb0a12c3d4f00cd88b98a5f697604f9cd0d76ff6b6f0a1e744b2` for the frozen local bytes. See [the protocol](PROTOCOL.md).

## EXTRACTOR and the CRUcialG motivating example

EXTRACTOR was checked out at `f868ce1cee1f9f2b3d4fde34bfdc2c6b0080e438`. Its submodule gitlinks are AllenNLP `4535f5c84462ee1bc673df60a1afc35c7913cf55` and BERT `eedf5716ce1268e56f0a50264a88cafad334ac61`. The checkout remains local under ignored outputs, with GPL-3.0 and bundled third-party notices intact. The core project imports none of its code or dependencies. Python temporarily rewrote 12 bytecode caches that upstream tracks. The recorded cache paths were restored from the pinned commit, and the final matrix was run with bytecode writes disabled. [Pinned source](https://github.com/ksatvat/EXTRACTOR/tree/f868ce1cee1f9f2b3d4fde34bfdc2c6b0080e438)

| Input | Acquisition | SHA-256 |
| --- | --- | --- |
| Upstream sample | 33-byte Git blob `HEAD:input.txt` | `1fe789c2644f5996308eb8f235fa427107e47768f2867acd229bba87428f2bdd` |
| AsyncRAT | 3,290-byte UTF-8 rendering of v1 Appendix B, with HTML entities decoded and whitespace normalized | `be75b5ebb0f462fe97d0a1efefa3c122e5b38b800fab188b81e791e143cd0962` |

CRUcialG identifies Figure 1A as EXTRACTOR, 1B as AttackG, and 1C as a partial view of its own graph. Panel A visibly contains wildcard nodes and omitted content marked by ellipses, consistent with a displayed abstraction. These marks do not identify the command-line flag values. The authors describe split and star-like subgraphs. Appendix B supplies redundancy-filtered public text derived from Edmund Brumaghin's 5 April 2022 Cisco Talos report. The vendor article contains additional analysis, figures and captions. The shorter prose printed beneath Figure 1 uses ellipses and differs from the appendix in some entity spellings. Those variants were kept separate. The paper does not bind the figure to exact input bytes, an EXTRACTOR revision, model hashes, the `asterisk` or `rmdup` values, or serialized graph outputs. The archived SVG is a figure and cannot establish edge-for-edge equivalence. The appendix-text rerun is therefore a reconstruction candidate. [CRUcialG v1 Figure 1](https://arxiv.org/html/2410.11209v1#S2) · [Appendix B](https://arxiv.org/html/2410.11209v1#A1.SS2) · [Cisco Talos report](https://blog.talosintelligence.com/asyncrat-3losh-update/)

The isolated Windows Python 3.7.9 install first failed because PyPI did not provide the pinned Pattern 3.6 distribution. The checkout bundles Pattern 3.6. With that copy and the remaining upstream pins, resolution then selected `murmurhash 1.0.15`, whose build requires Cython ≥3.1, unavailable on Python 3.7. An older spaCy dependency constraint set advanced resolution to package downloads. The first constrained pass timed out at the package host. A longer-timeout retry installed the upstream direct packages using bundled Pattern, and a separate range download verified the selected Windows CPU PyTorch 1.13.1 wheel against PyPI. In dependency preflight, `overrides 7.7.0` rejected an AllenNLP method signature, and scikit-learn 1.0.2 lacked the legacy `linear_assignment_` module. Isolated pins to `overrides 1.9` and `scikit-learn 0.21.3` restored the predictor import. Vendored Pattern 3.6 passed a conjugation smoke test after adding WordNet, WordNet IC and SentiWordNet. The final headless matrix exited with code 1 in all eight cells at spaCy error E050, missing `en_core_web_lg`. There were no DOT files from either documentary input. The spaCy model prefix confirmed version 2.1.0 and the AllenNLP archive prefix contained an SRL configuration. Full historical weights were unavailable locally after repeated timeouts for the 730,942,854-byte SRL download. The separately inspected 826,931,143-byte spaCy archive prefix is not a complete model. See [Linux rerun](LINUX_RERUN.md) for the model URLs, pinned NLTK data, logs, compatibility pins and replay commands.

### Component results

A controlled probe ran the pinned abstraction, triplet, deduplication and graph-builder functions in Python 3.7.9 with Python Graphviz 0.13.2. The probe supplies four constructed semantic-role records and a fixed indicator recognizer. The headless shim saves DOT through Graphviz's own serializer.

| Abstraction | Duplicate removal | Emitted edge statements |
| --- | --- | ---: |
| Off | Off | 4 |
| Off | On | 3 |
| On | Off | 4 |
| On | On | 3 |

Wildcarding collapsed two generic actor names into one literal wildcard node. The duplicate-removal function retained the repeated record bearing the fixed indicator and removed the repeated generic record. The output therefore supports the narrower claim that the option removes some duplicate records, with indicator-bearing duplicates excepted. A separate malformed-list control raised `IndexError` in the graph builder because it removes short records while enumerating the same list. This establishes a component defect on the constructed input. Its effect on Figure 1 remains unresolved.

The later Linux pilot produced one full-pipeline DOT on reconstructed Appendix B prose. The Windows attempts and synthetic component probes above are separate executions. [Linux pilot](../extractor_linux_pilot_v0.1/README.md)

## ChronoCTI v3

The complete 140,926,901-byte ZIP was assembled from 34 HTTP range requests after a whole-file timeout. Figshare's MD5 `fc2b16d95933371b0918c33505987ec4` matched; SHA-256 is `74ac4d12aa723887225b7815f90c8aae87d8ef1a43edbfd435ca8a54e9dc8237`. All member CRCs verified. The central-directory inventory counts 10,789 entries including directories and macOS metadata, and 5,285 regular member entries under the project root. The bundled Apache-2.0 LICENSE was inspected. Figshare's API has null top-level license fields. The code license alone does not establish redistribution rights for republished CTI report text or third-party resources. [Figshare v3](https://doi.org/10.6084/m9.figshare.26039518.v3) · [ChronoCTI paper](https://doi.org/10.1007/s10115-025-02491-6)

The deposit contains report text and temporal-label workbooks; sentence-to-technique and discourse data; spaCy training corpora; saved output and prediction JSON; TimeML, coreference, feature and learner code; Pipfiles and lockfiles; and the 18 GEXF graphs. A count of rows with all four report, technique-pair and relation fields populated gives 1,994 rows across 94 report IDs in the learner workbook. Of those rows, 1,338 are NEXT, 564 OVERLAP and 92 CONCURRENT. This is a workbook inventory, independent of output graph counts and reported evaluation sample sizes.

All 18 GEXF files match the report IDs in the outputs link workbook. Their literal native graphs contain 308 nodes and 226 edges in aggregate. Edge attributes identify 156 NEXT, 52 OVERLAP and 18 CONCURRENT edges. Ten graphs contain a directed NEXT cycle. For example, the deposited `r-dfir-8_graph.gexf` has a mutual NEXT edge pair between T1114 and T1005. This is a property of the technique-level serialization. It does not identify a contradiction between two resolved occurrence-level timestamps. The adapter retains all three native relation labels and keeps occurrence alignment unresolved.

The assessed v3 archive lacks both `temporal_features/all_reports_threshold_*.json` and `dataset_df_threshold_*.pkl`, which the included feature-table and evaluation entry points read. The alternate final-evaluation utility reads `unseen_reports_features/dataset_df_threshold_95.pkl`, also absent. All 40 `bagging_models/dump/` files are zero-byte entries. The included `Features.xlsx` supplies feature descriptions and does not supply the required feature dataframe. The README describes additional trained models of approximately 250 GB and a hosted model-training step. The GitHub checkout at `4906a0a5e399b6e2aa10435fd6e3894e041e4549` was inspected as a separate source snapshot. Published graph inspection is independently executable. Exact end-to-end inference and metric reproduction remain unresolved with the public files and the local CPU/no-paid-services constraint. [ChronoCTI source](https://github.com/rayhanur-rahman/ChronoCTI/tree/4906a0a5e399b6e2aa10435fd6e3894e041e4549)

## Interpretation and outputs

| Claim | Decision |
| --- | --- |
| EXTRACTOR wildcard abstraction can erase actor distinctions | Supported by a controlled component probe |
| Enabling duplicate removal removes every duplicate | Contradicted by the indicator-bearing control |
| The EXTRACTOR figure from CRUcialG is numerically reproducible | Unresolved without matching bytes, flags, models and serialized graph |
| The ChronoCTI deposit lets a reader replay published graph counts and detect native NEXT cycles | Supported by checksum-verified GEXF parsing |
| A directed EXTRACTOR system-entity path establishes an occurrence-level ordering witness | Unresolved as an incident claim; interaction edges alone supply no such ordering |

The constructed disconnected-middle control gave a technique-pair path and no occurrence witness. The missing-link control gave neither; absence of the direct link leaves the incident sequence unresolved. The connected positive control gave both. An always-unresolved baseline makes no unsupported assertions and contributes no positive witnesses. No cross-system ranking or incident-level accuracy estimate was computed.

Outputs are local under `outputs/external-reproduction/`. Use `matrix-verified/matrix.json` and per-cell logs for the final full-pipeline attempts, `component-probe/` for the four original DOT emissions from the controlled probe, `chronocti-audit/graph-audit.json` and `chronocti-audit/graphs/` for the publication graph results, and `chrono-v3-member-index.json` for the ZIP inventory. The local `EVIDENCE_SHA256SUMS.txt` binds the key inputs, logs and derived evidence. The adapter and report are local changes for review. The original publisher inputs and outputs stay in ignored storage.

The versioned [adapter](../../../src/external_graphs.py) accepts flat directed EXTRACTOR Graphviz `dot_json` and static directed ChronoCTI GEXF. It keeps native records, parallel edges, endpoints, labels and artifact provenance. For a local flat EXTRACTOR DOT file, pass the output of `dot -Tdot_json graph.dot` to `from_extractor_dot_json` and bind the original DOT digest. The raw DOT and GEXF remain the authoritative serialization. Per-claim evidence and occurrence alignment require separate source-backed work. The adapter exposes no conversion to the occurrence query engine.

## Next priorities

1. Finish a pinned Linux CPU environment and run both text inputs under the frozen matrix, preserving every exit status and DOT hash.
2. Request from CRUcialG's authors the Figure 1A input bytes, revision, model hashes, exact preprocessing and flags, and raw graph. Compare only equivalent configurations.
3. Obtain ChronoCTI's missing feature tables or reproducible offline model assets with permission. Compare against the published splits and retain abstentions.
4. For any future incident-level comparison, freeze source-backed occurrence alignment and adjudication with ambiguity and technical failures visible in the denominator.
