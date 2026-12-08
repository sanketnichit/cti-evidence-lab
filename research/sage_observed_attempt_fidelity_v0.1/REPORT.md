# SAGE observed-attempt fidelity

The original DOT emitted by the audited SAGE revision preserved the tested retained attempts. Across six pre-encoded synthetic captures, the decoder recovered all 14 attempts in eight graphs. In a separate alert-to-graph Windows replay, it recovered all 24 attempts in each of two threshold profiles. These are statements about the retained observations of the implementation under the tested inputs.

## What the output guarantees

SAGE groups paths by victim and objective and describes tracing attempts through edge timestamps, colors and contextual vertices. The paper (§§4.3–4.4, author PDF pp. 7–8) describes each attempt as a separate path and identifies time progression as a guide. The pinned README explains how to keep DOT. These sources do not specify DOT statement order as a stable interchange contract. The order-aware result is implementation-specific. The pinned writer iterates over each attacker and each attempt, adds its consecutive edges before moving to the next attempt, and writes its statement list in that order. Only the first edge of a block contains the attacker label. Compatibility is established here for byte-preserved output from this writer, with complete start and objective markers. A generic DOT serializer can reorder statements without preserving that provenance. [SAGE paper](https://azqanadeem.github.io/assets/pdf/papers/SAGE-for-TDSC.pdf) · [Pinned writer](https://github.com/tudelft-cda-lab/SAGE/blob/707a190e7ace8ebbe0800c68f3bd934e58006b50/ag_generation.py#L248-L326) · [Pinned README](https://github.com/tudelft-cda-lab/SAGE/blob/707a190e7ace8ebbe0800c68f3bd934e58006b50/README.md)

The public `decode_export.py` takes only a DOT file and derives victim scope from its root. It parses each edge and groups statements using the exported start markers and sequence constraints. It neither loads attempt lists nor queries reference labels. A regression test restricts all decoder file reads to that DOT, with a deliberately invalid sidecar alongside it. The separate scoring harness does read the native attempt lists to construct the reference, validate graph scope and compare answers. Its unordered metadata baseline also uses reference multiset equality as a completeness gate. Report those coverage results as conditional audit results.

## Results and independent checks

| Evaluation | Result |
| --- | --- |
| Pre-encoded synthetic exports | 14 attempts across eight exports. Every attempt block and its metadata matched. One singleton-only scope did not emit a graph under the native attempt rule. |
| Unconstrained graph control | Six unsupported assertions among 28 contiguous triples and nine among 52 ordered-subsequence triples. The exact index and ordered DOT decoder agreed with the native reference throughout. |
| Unordered metadata | The paired fixture preserves the same multiset of observed edges, timestamps, colors and start annotations across two captures with different reference sequences. The unordered checker abstained on 11 of 28 contiguous and 25 of 52 subsequence queries. These limits concern the unordered representation, not the original exporter. |
| Synthetic alert-to-graph replay | Both threshold profiles processed the same 216 alerts, retained 214 and generated 24 training traces, a five-node/five-transition learned model, one DOT and 48 observed edges. Raw DOT and model bytes matched across profiles. Original DOT recovered all 24 retained attempt blocks per profile. |
| Edge instances | The pre-encoded captures had 51 pairs, of which 26 were adjacent within one attempt. Each full replay profile had 288 pairs, including 72 unresolved under the independent duplicate-aware edge-binding reference. Raw ordered blocks matched the retained attempt metadata. |

Closeout independently rebuilt the retained attempts from pre-encoded inputs and recorded encoded states, then parsed native DOT separately, checked all 715 label/edge-instance decisions and their scoring counts, and verified 135 original Batch 06 evidence entries. The controls and capture runs emitted identical graph files. The individual input and output digests are in the [public evidence manifest](PUBLIC_EVIDENCE_MANIFEST.json). Full results are in [RESULTS.json](RESULTS.json). The [threshold analysis](THRESHOLD_SENSITIVITY.md) explains the effective state/symbol/sink settings of 4/2/5 for the implementation and 5/5/5 for the paper-parameter profile. No historical threshold or release environment equivalence was established.

This analysis relates to established trace conformance and path-preservation evaluation. An exact case index resolves same-attempt membership with the retained attempts. That leaves an empirical issue for consumers that discard order, rather than a new solver problem. SAGE's learned or forecast paths have a different interpretation from historical witnesses. An absence from a bounded observation cannot disprove an attack. [Conformance checking §2](https://doi.org/10.1007/978-3-031-08848-3_5) · [Robust Attack Graph Generation](https://arxiv.org/pdf/2206.07776v1) · [Attack Path Completeness](https://doi.org/10.1186/s42400-026-00648-6) · [Study limitations](LIMITATIONS.md)

## Reproduce the public audit

From a checkout, use Python 3.11 or later. This replay has no network or third-party dependencies.

```sh
python -m unittest discover -s research/sage_observed_attempt_fidelity_v0.1 -v
python -m zipfile -e research/sage_observed_attempt_fidelity_v0.1/CONSTRUCTED_EXPORTS.zip outputs/sage-public-fixtures
python research/sage_observed_attempt_fidelity_v0.1/verify_attempts.py outputs/sage-public-fixtures outputs/sage-public-results.json
```

The archive contains eight native DOTs and six synthetic attempt sidecars. To inspect the isolated decoder, point it at an original DOT. Its output lists ordered edge blocks; an unresolved export exits with status 2.

```sh
python research/sage_observed_attempt_fidelity_v0.1/decode_export.py outputs/sage-public-fixtures/collision/observed/graph-attack-graph-for-victim-192.0.2.1-DATAEXFILTRATIONhttp.dot
```

The full alert-to-graph replay requires separately obtained [pinned SAGE source](SAGE_SOURCE_SHA256SUMS.txt), [FlexFringe and IANA inputs](ENVIRONMENT_MANIFEST.json), Graphviz and the isolated Python requirements. Use the verified IANA digest because a current registry download may differ. Keep third-party bytes in an ignored directory. Use the matching Windows runtime, compiler and Graphviz options documented in the environment manifest for byte comparisons. The frozen generator writes Windows CRLF alert bytes; on another platform ensure the regenerated JSON uses CRLF before checking its manifest. These commands preserve per-run outputs and fail on wrong input hashes, empty graphs or unequal captured and control DOT.

```sh
python research/sage_observed_attempt_fidelity_v0.1/synthetic_alerts.py /path/to/pinned-sage outputs/sage-alerts
python research/sage_observed_attempt_fidelity_v0.1/run_profiles.py /path/to/pinned-sage outputs/sage-alerts /path/to/iana-ports.csv /path/to/flexfringe outputs/sage-cli
python research/sage_observed_attempt_fidelity_v0.1/compare_cli_runs.py outputs/sage-cli outputs/sage-cli-results.json
```

SAGE's original code is MIT, copyright (c) 2020 Cyber Analytics Lab. The pinned FlexFringe source is GPL-3.0. This repository publishes original research code, constructed evidence and aggregate results. The archive excludes upstream source and binaries, historical competition data, the IANA response, report PDFs, private research materials and local logs. It is possible to reproduce the bounded evaluation without competition data. [Evidence inventory](PUBLIC_EVIDENCE_MANIFEST.json) · [Dataset provenance](DATASET_MANIFEST.json)
