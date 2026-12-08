# External research software reproduction protocol v0.1

Frozen on 7 December 2026 before graph-output comparison. The primary unit is a predeclared input and configuration, with the environment and original output hash recorded separately. This is an artifact and semantic comparison, with no estimate of accuracy across a report population.

## Inputs and conditions

- EXTRACTOR upstream sample at revision `f868ce1cee1f9f2b3d4fde34bfdc2c6b0080e438`. Extract the Git blob rather than normalizing text by platform.
- CRUcialG v1 Appendix B rendered HTML text in document order, paragraph-separated and UTF-8 LF. Preserve published irregularities. Treat this as a rendered-text reconstruction until the figure authors confirm the exact input bytes and preprocessing.
- EXTRACTOR full 2 × 2 matrix for `--asterisk` and `--rmdup` on each input, holding documented `--crf true --elip true` fixed. Use the same installed model bytes across cells. Model, dependency, and hardware changes define separate conditions. Unavailable or failed cells are recorded as such. A function-level probe with constructed inputs is a separate diagnostic.
- ChronoCTI Figshare v3 deposit. Inventory every ZIP member and inspect published prediction artifacts if present. Keep existing workbook annotations, predictions, and newly computed inference in separate strata. Verify artifact hashes before analysis.

## Comparison and claim adjudication

Record command, exit status, environment, input and model hashes, graph hash, and graph-level node/edge counts, parallel edges and weak components when DOT exists. Preserve direction and literal types. For changes across cells examine node-label/ID transformations and edge multiplicities before judging semantic loss. A documented wildcard substitution is intended. A divergence from the documented toggle is an implementation defect only if established by traced code or a controlled test. Keep source findings and observed full-pipeline outputs distinct.

Compare published figures qualitatively unless the authors supply exact serialized graphs. Compare EXTRACTOR against itself with one flag changed at a time. Compare ChronoCTI and CTI Evidence Lab only on a verified shared technique-pair representation, and compare occurrence queries only where source-backed occurrence alignment exists. Use a no-inference baseline that returns unresolved and an entity/technique projection baseline that performs only relation-preserving joins. Shared inputs, scope and denominators are required for comparative scores.

Classify claims as supported by direct matching evidence, contradicted by direct incompatible evidence, or unresolved for missing/ambiguous evidence or incompatible semantics. Retain partial runs with separate status. Score no unavailable input or ambiguous adjudication as a negative. Keep native graph serialization as evidence, with stable local IDs, typed directed edges and provenance scope. Figure-level observations cannot establish exact DOT equivalence.

Controls are deliberately separate from the incident inputs. Use a typed system-call path to test rejection of temporal reinterpretation, a technique-only temporal graph to test rejection of occurrence promotion, parallel duplicate links to test multiplicity preservation, and disputed or absent source bindings to test uncertainty preservation. For the existing method, include a constructed pair of independently supported links whose endpoints differ and a case missing an explicit adjacent ordering link. The latter must remain unresolved as an incident claim even if the supplied-graph query is unsupported. Audit missing relations, abstentions and failure to join alongside any supported outputs.

Sources: [EXTRACTOR](https://github.com/ksatvat/EXTRACTOR), [CRUcialG v1](https://arxiv.org/html/2410.11209v1#S2), [ChronoCTI v3](https://doi.org/10.6084/m9.figshare.26039518.v3).
