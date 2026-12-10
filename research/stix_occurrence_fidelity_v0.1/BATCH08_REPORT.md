# Batch 08 report

Studied semantic identity, occurrence identity and evidence-supported temporal claims at CTI Evidence Lab revision `e01ac8f568eeed5374bd721a28ebec79b771958d`. Both Batch 07 hosted workflows passed. The local repository reproduction completed five suites with 410 passing tests, validated 31 package checksums, and verified 441 clean Git source members in a 493-member submission archive. The local replay used the precompiled PDF of the unchanged revision. All 155 protected artifact hashes and 22 frozen human-study hashes matched. [Hosted regression](https://github.com/sanketnichit/cti-evidence-lab/actions/runs/48113914117) · [Hosted packages](https://github.com/sanketnichit/cti-evidence-lab/actions/runs/48113914026)

- [STIXnet technical audit](STIXNET_TECHNICAL_AUDIT.md) documents the exact upstream pin, full-pipeline blockers and nine successful native component runs.
- [Representation comparison](STIX_REPRESENTATION_COMPARISON.md) reports 42 serializations, the 24-occurrence and 16-claim denominators, the independent oracle and the split between object and Bundle schema results. [Attack Flow](ATTACK_FLOW_COMPATIBILITY.md) and the [Incident Extension](INCIDENT_EXTENSION_ANALYSIS.md) describe the precise crosswalks.
- [Novelty assessment](NOVELTY_ASSESSMENT.md) and [continuation decision](RESEARCH_CONTINUATION_DECISION.md) record which ideas prior work already covers and why no new representation is warranted.
- [Frozen protocol](PROTOCOL.md), [fixtures](FIXTURES.json), [freeze digests](FROZEN_SHA256SUMS.txt), [results](RESULTS.json), [component results](STIXNET_COMPONENT.json) and [evidence manifest](EVIDENCE_MANIFEST.json) provide the replay trail. Five independent verification tests passed. Replay reproduced 49 source and export files byte-for-byte and repeated the nine native component results after accounting for unordered result lists.

## Reproduce from the repository root

Use an isolated Python environment. Core comparison and tests use the standard library. The full replay adds `jsonschema==4.25.1` and `referencing==0.37.0`. Set up a scratch directory called `schema` using the exact pins and file URLs in the evidence manifest. Extract the STIX schema archive into `schema` without flattening its top-level directory. Save the Attack Flow schema as `schema/attack-flow.json` and the two Incident Suite schemas and two example objects under their upstream basenames. All validation runs offline once the files are available.

```powershell
$study = 'research/stix_occurrence_fidelity_v0.1'
python -B -m unittest discover -s $study -v
python -B "$study/compare.py" outputs/stix-occurrence-replay --schemas schema
```

For the native component, obtain the pinned STIXnet checkout outside the tracked tree. Create a separate dependency target with the recorded package versions and pass that directory to the runner. The script loads only the IOC component. The output path must be new. Replay can compare the result and input digests, labels and schema diagnostics independently of timings.

```powershell
python -m pip install --target outputs/stixnet-ioc-replay -r "$study/IOC_REQUIREMENTS.txt"
python -B "$study/stixnet_component.py" path/to/stixnet outputs/stixnet-ioc-replay outputs/stixnet-component-replay.json
```

## Bundle schema and parser compatibility

STIX 2.1 §8 gives the Bundle a transport role. Shared Bundle membership alone implies no relationship between objects. Section 7.3 describes registered extensions and [JSON Schema's `oneOf`](https://json-schema.org/understanding-json-schema/reference/combining#oneof) requires exactly one matching branch. In this pinned Bundle schema, qualifying members outside the enumerated object branch can satisfy both common-core alternatives at once. The unmodified schema reports 184 member failures across 42 Bundles. Both official Incident Suite examples passed their individual object schemas and each triggered the same Bundle diagnostic when wrapped alone. No validator rules were relaxed. [OASIS STIX 2.1 §§7.3 and 8](https://docs.oasis-open.org/cti/stix/v2.1/os/stix-v2.1-os.html) · [Pinned Bundle schema](https://github.com/oasis-open/cti-stix2-json-schemas/blob/9af1db41b7b86c06324f899649ae83480134f66e/schemas/common/bundle.json)

Independent parsing used `stix2==3.0.1`. Strict mode accepted 14 core STIX Bundles and rejected the 28 Bundles containing unfamiliar Attack Flow or Event objects. With `allow_custom=True`, all 42 parsed and reserialized to identical JSON values. Unknown members remained dictionaries, where the parser provides no extension-specific validation. The published Incident example parsed as an Incident object in both modes. The published Event example returned a raw dictionary in both modes when parsed by itself. These outcomes test data carriage by one library. Compatible interpretation of extension fields across tools remains unverified. [Parser documentation](https://stix2.readthedocs.io/en/latest/guide/parsing.html) · [Recorded parser results](PARSER_RESULTS.json)

```powershell
python -m pip install stix2==3.0.1
python -B "$study/check_parser.py" outputs/stix-occurrence-replay schema outputs/stix-parser-replay.json
```

The seven cases are authored checks with known labels. They establish representation fidelity under the stated mappings. The results supply no new human annotation, source interpretation, live-system finding or measurement of cybersecurity effectiveness.
