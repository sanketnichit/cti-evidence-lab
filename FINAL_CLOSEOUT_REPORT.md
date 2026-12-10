# CTI Evidence Lab final closeout

The research program closes after Batch 08. Existing graph and constraint methods covered the tested reconstruction tasks. Existing STIX representations, with explicit mappings, preserved the tested occurrence queries. The repository retains the two Zenodo preprints, the offline investigator, positive controls, negative findings and documented reproduction limits. [Research index](research/README.md) · [Technical summary](docs/TECHNICAL_SUMMARY.md) · [Presentation and viva](docs/PRESENTATION_AND_VIVA.md)

## Verification

| Check | Result |
| --- | --- |
| Batch 08 fixtures and answers | Independent enumeration agreed on seven cases: one supported, three no-witness and three unresolved. All three profiled mappings preserved 24 occurrence identities and 16 source-bound claims on those cases. |
| Replay and evidence | All 90 original evidence digests matched. A fresh replay reproduced all 49 source and export JSON files byte-for-byte. Timing fields were excluded from result comparison. All nine native STIXnet replay cases matched after normalizing unordered return lists. |
| Schema and parser boundary | Type-specific schemas passed. The pinned Bundle schema rejected all 42 fixture exports and the two one-object Bundles formed from official Incident Suite examples. The independent `stix2` parser accepted 14 of 42 fixture Bundles in strict mode and all 42 in custom-object mode. See the [compatibility results](research/stix_occurrence_fidelity_v0.1/BATCH08_REPORT.md#bundle-schema-and-parser-compatibility). |
| Protected material | 155 protected publication, journal and related artifact digests matched their recorded snapshots. The 22 frozen human-study inputs matched their recorded hashes. |
| Software checks | The repository reproduction completed 410 tests across five suites and verified 31 immutable package checksums. Separately, five STIX, nine SAGE, five reconstruction and one exact-split check passed. |
| Repository review | Inventoried 441 baseline tracked paths and scanned 427 UTF-8 text files. Local Markdown destinations resolved. Of 117 existing HTTPS destinations probed, 100 returned a successful status and 17 could not be confirmed by that probe. Both tagged GitHub releases responded successfully. Reviewed the public entry points, research claims, attribution, package boundaries and versioned reproduction instructions. |

## Publication scope and unresolved limitations

The public Batch 08 files contain project-authored code, synthetic cases, results and a manifest of public files and upstream pins. Upstream reports, source bytes, package logs, private correspondence and local study packets are excluded. The selected source files and schemas are obtainable separately from the pinned upstream repositories. The v0.1 and v0.2 releases and submitted manuscript were preserved. Both version DOIs resolved in DataCite. The rights entries for v0.2 include CC BY 4.0 alongside the other record-level terms. Consult the component notices for reuse. [License and reproduction notes](docs/REPRODUCIBILITY.md#interpretation-coherence-preprint-v02)

STIXnet full execution remains blocked by the unavailable curated knowledge base, integrated runner, relation extractor and export configuration. The Bundle and parser findings apply to the exact pinned tools and fixtures. Real-incident error rates, end-to-end interchange between production tools, analyst performance and independent review of the main interpretation groups remain unresolved. The suspended feasibility study supplied no participant data. The manuscripts remain preprints.

## Reproduce and identify the sealed revision

```sh
git log -1 --format=%H -- FINAL_CLOSEOUT_REPORT.md
python scripts/reproduce_study.py
python scripts/verify_study_archive.py outputs/submission/CTI_Evidence_Lab_Submission.zip --verify-git .
python -B -m unittest discover -s research/stix_occurrence_fidelity_v0.1 -v
```

Use the [Batch 08 replay instructions](research/stix_occurrence_fidelity_v0.1/BATCH08_REPORT.md#reproduce-from-the-repository-root) for the pinned inputs, offline schemas and optional parser. The final report's Git revision is identified by the command above. Hosted workflow results are attached to that exact SHA. [Regression workflow](https://github.com/sanketnichit/cti-evidence-lab/actions/workflows/projection-tests.yml) · [Packaging workflow](https://github.com/sanketnichit/cti-evidence-lab/actions/workflows/package-tests.yml)
