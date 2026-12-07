# EXTRACTOR Linux reproduction pilot (v0.1)

Status: exploratory external software evaluation, one report and one configuration.

## Run

On 2026-12-07, the historical EXTRACTOR implementation at revision `f868ce1cee1f9f2b3d4fde34bfdc2c6b0080e438` completed on Kali Linux in an offline, read-only Docker environment with writable disk-backed temporary and output directories. The local image tag was `cti-extractor-legacy`. The input was a reconstructed text of the AsyncRAT report excerpt in Appendix B. The parameters were asterisk=true, rmdup=true, crf=true, elip=true. A headless compatibility wrapper was used; this is not a byte-for-byte reproduction of the original authors' environment.

The recorded start and finish times were 17:57:15.045930417Z and 18:06:23.875010045Z (approximately 549 seconds). Exit code 0; Docker reported OOMKilled=false. The tracked checkout was reported unchanged, with the model archive untracked.

Earlier attempts encountered missing dependencies, a kernel OOM kill, temporary storage exhaustion and an output permission error. The final run used additional swap, disk-backed temporary storage and a write preflight. Temporary usage was observed at 25 GiB during execution. Inspection of role_generator.py lines 45–48 showed that Predictor.from_path is called inside the sentence loop, consistent with repeated archive extraction. No model-loading optimization has been evaluated yet.

## Structural audit

The evidence archive's nine listed files passed SHA-256 verification. Graphviz 2.42.4 successfully parsed the DOT output. See audit.json for measurements and recorded identities. Counts include parallel edges.

| Measure | Count |
| --- | ---: |
| Vertices | 21 |
| Directed edges | 94 |
| Self-loop edges | 47 |
| Edges with literal asterisk in either endpoint | 90 |
| Edges with literal asterisk in both endpoints | 64 |
| Distinct numeric edge-label prefixes | 72 |
| Numeric prefixes occurring more than once | 22 |
| Unique directed endpoint pairs | 29 |
| Unique endpoint/action triples | 47 |

The execution log contains 36 sentence records, 59 NEW Exception markers, 24 exception banner markers and no Traceback markers. These are log markers, not counts of fatal errors. Input and log contain character-encoding defects.

## Verification

The original evidence archive is retained locally as extractor-pilot05-evidence.tar.gz. It includes the input, DOT, run log, checksum manifest, exit code, container state, image metadata, model digest and revision/status records. The raw report, log, DOT and model are not redistributed here pending source rights review. This public directory contains only derived aggregate evidence and the verifier.

With Python 3 and Graphviz installed, a holder of the original archive can run:

    python research/experiments/extractor_linux_pilot_v0.1/verify_extractor_pilot.py /path/to/extractor-pilot05-evidence.tar.gz

The archive hash is recorded in audit.json. The verifier reads the tar members without extracting them to disk and checks manifest coverage and file contents before invoking Graphviz. The script and archive were run together locally and the resulting JSON matched the saved audit.

## Scope and limits

Manifest verification establishes internal consistency, not authenticity. Model and image bytes are absent from the archive; their recorded identities were not independently recomputed. The input reconstruction and encoding defects can affect output. Literal asterisk counts are not a semantic classification of wildcard behavior. Numeric labels are not assumed to be event IDs or timestamps. Self-loops and parallel edges alone do not establish unsupported incident sequence answers. This is a single exploratory run, not a full reproduction of the published evaluation or a comparison of configurations. No new preprint claim follows from this result alone.

Next: source-aligned graph evaluation, then a separately documented predictor-reuse experiment with output equivalence checks if useful.
