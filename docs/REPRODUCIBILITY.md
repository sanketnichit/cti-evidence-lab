# Reproducibility

The experiments require Python 3.11 or later and Git. Analysis and validation use the Python standard library. PDF rendering optionally requires ReportLab.

## Installed query engine

Build a wheel from this checkout with `python -m pip wheel --no-deps --wheel-dir outputs/wheels .`. Install the resulting wheel in a virtual environment and run `cti-lab --version` or `cti-lab query --input record.json --query A B C`.

The input is a JSON object with `mappings` and `relations`. Map action IDs to arrays of technique labels and use an empty array for a withheld mapping. A relation row supplies `relation_id`, `source_event`, `target_event` and `relation` set to `BEFORE`. The command evaluates the supplied graph. The investigator, case certificates and full research reproduction use the checkout and its case records.

## Methods preprint v0.1

The [preprint release](https://github.com/sanketnichit/cti-evidence-lab/releases/tag/preprint-v0.1) distributes the paper and artifact from the tagged source revision. From a clone with the tag available, run:

```sh
git switch --detach preprint-v0.1
python -m pip install reportlab==4.4.9
python scripts/reproduce_study.py --pdf --output-dir outputs/preprint-v0.1
```

The PDF footer identifies the source commit. Repository links inside the PDF use that commit. The output archive includes the manuscript, results, offline investigator, and a SHA-256 manifest. The release records the available source rechecks described below. The preprint addresses representation fidelity, with source interpretation and analyst efficacy left as separate empirical questions.

Use the version DOI to cite this exact paper and archive. The concept DOI points to the preprint's version series. The PDF, reproduction ZIP and checksum file on Zenodo match the corresponding files on the tagged GitHub release by SHA-256. [Zenodo record](https://zenodo.org/records/24533052) · [Version DOI](https://doi.org/10.5281/zenodo.24533052) · [Concept DOI](https://doi.org/10.5281/zenodo.24533051)

## Interpretation coherence preprint v0.2

The v0.2 deposit contains the standalone LaTeX manuscript PDF, its source ZIP, a reproduction ZIP, and `SHA256SUMS.txt`. The reproduction ZIP is bound to commit `3843ed909c90d3e6193c446ac9b3803f8172f63a`. Use the separately supplied `CTI_Evidence_Lab_v0.2.pdf` as the published manuscript. The deposit's reproduction ZIP includes an alternate PDF rendered from the Markdown manuscript at that revision. Current GitHub Actions builds instead package the LaTeX PDF both inside and alongside their reproduction ZIP. [v0.2 record and files](https://zenodo.org/records/24886125) · [Version DOI](https://doi.org/10.5281/zenodo.24886125)

The `preprint-v0.2` GitHub release targets the published research commit. All four uploaded files, including `SHA256SUMS.txt`, match the Zenodo copies by SHA-256. [GitHub release and downloads](https://github.com/sanketnichit/cti-evidence-lab/releases/tag/preprint-v0.2)

The repository specifies CC BY 4.0 for the manuscript and LaTeX source. A 6 December 2026 Zenodo check listed MIT. On 10 December, DataCite returned MIT, CC BY-SA 4.0, CC BY 4.0 and an In Copyright rights statement on the v0.2 DOI. These are record-level entries. The repository and artifact notices identify the terms for each component. [Repository license statement](../README.md#citation-and-license) · [DataCite DOI metadata](https://api.datacite.org/dois/10.5281/zenodo.24886125)

## Complete reproduction

From a clean checkout:

```sh
python scripts/reproduce_study.py
```

The command runs five test suites, verifies 31 immutable RECON v0.1 package checksums, regenerates representation controls and query-fidelity experiments, and evaluates the recorded exploratory RDP case and its sequence extension. It records the Git commit, runtime, source-verification modes and SHA-256 file manifest. A dirty tree is rejected unless `--allow-dirty` is explicitly supplied; such runs are marked as development builds.

The output archive is `outputs/submission/CTI_Evidence_Lab_Submission.zip`. It contains repository files under `cti-evidence-lab/`, generated results under `generated/`, and `manifest.json`. A clean run reads source files from the recorded commit so checkout line endings do not affect their hashes. A development run captures the working files and marks the manifest as dirty. The archive excludes Git history, raw source reports and private review packets.

## Source verification

Without source paths, reproduction uses the recorded audits and labels their verification modes. Fresh checks require local copies:

```sh
python scripts/reproduce_study.py --corpus-root /path/to/AnnoCTR/all --recover-crlf
python scripts/audit_rdp_case.py --source-html /path/to/saved/publisher.html
```

The AnnoCTR audit checks 120 source identities, 33 pilot pointers and 22 critical-review passages. `--recover-crlf` accepts line-ending recovery only when it exactly matches the previously recorded source hash; original files are unchanged. The separate RDP audit verifies three passages against its publisher-paragraph snapshot convention. Its sequence extension verifies seven bindings, including those original three, against the same snapshot. All checks can be included in one reproduction run by adding `--rdp-source-html /path/to/saved/publisher.html`.

Hash equality verifies source identity and evidence locations, not semantic correctness. Source acquisition and attribution are documented in the [research index](../research/README.md).

The fixed rank-two extension adds five source readings and 22 passage bindings. With `--corpus-root`, reproduction rechecks those bindings against the same corpus; without it, the recorded audit must match the exact selection and review records. `python scripts/audit_rank_two_review.py --corpus-root /path/to/AnnoCTR/all --recover-crlf` runs that audit separately.

The second external intrusion has a separate publisher snapshot and 13 passage bindings. Supply it with `--incident-source-html /path/to/saved/source.html`; this option is distinct from `--rdp-source-html`, which verifies the original intrusion and its same-case extension.

### Recheck all available inputs in one run

Use the `all/` directory from the pinned Bosch Research AnnoCTR revision. The audit checks individual report text against the frozen frame hashes. Publisher URLs and snapshot identities are documented in the case records. [Pinned AnnoCTR revision](https://github.com/boschresearch/anno-ctr-lrec-coling-2024/tree/d510b6949e1938d47c93a43eedd562dc538439dc), [DFIR holdout](../research/experiments/incident_holdout_v0.1/README.md), [CISA advisories](../research/experiments/cisa_incident_extension_v0.1/README.md), [Microsoft reports](../research/experiments/microsoft_incident_series_v0.1/README.md)

```sh
python -m pip install pypdf==6.21.4
python scripts/reproduce_study.py \
  --corpus-root /path/to/AnnoCTR/all --recover-crlf \
  --rdp-source-html /path/to/rdp.html \
  --incident-source-html /path/to/domain-controller.html \
  --holdout-source-directory /path/to/dfir-holdout \
  --cisa-pdf-directory /path/to/cisa \
  --microsoft-pdf-directory /path/to/microsoft \
  --attack-taxonomy /path/to/enterprise-attack-12.1.json \
  --unit42-source-directory /path/to/unit42
```

The DFIR holdout directory uses `21520.html` and `22587.html`. The CISA directory uses `AA24-046A.pdf` and `AA25-266A.pdf`. The Microsoft directory uses `report-1.pdf` and `excluded-report-4.pdf`, whose cover documents the link mismatch for installment 2. The taxonomy argument rechecks the discovery and execution parent lists against the pinned STIX file.

Each source argument is optional. The archive's `validation.json` records the verification mode for each input group. If a provided file fails its integrity check, the run fails. The archive records source locators and audit results without including the downloaded files.

The Unit 42 audit requires the original `feed.xml` and the four saved articles named by their URL slugs with `.html` appended. The standalone check is `python -m examples.unit42_holdout --verify-sources /path/to/unit42`. It replays the feed selection and checks the article hashes. Use the saved bytes from the recorded retrieval. Fetching the same URLs later may yield a different feed or different HTML. [Snapshot names and scope](../research/experiments/unit42_holdout_v0.2/README.md#source-snapshot-verification)

## Individual analyses

```sh
python -m examples.representation_controls
python -m examples.exhaustive_projection_checks
python -m examples.query_fidelity_benchmark
python scripts/analyze_rdp_case.py
python scripts/analyze_sequence_case.py
python scripts/analyze_incident_sequences.py
python scripts/audit_rank_two_review.py
```

The original conditional RDP illustration remains a historical method-development example. The source-bound case is analyzed by `analyze_rdp_case.py`.

Run `python -m examples.profile_scaling --output outputs/profile-scaling.json` to repeat the sparse profile benchmark. Add `--branching` and use a separate output path to repeat the dense workloads. The script checks focused masks and compact answers against the detailed comparison. The dense design also checks exact counts from the layer widths. The repository preserves the raw samples and sizes. Timing and peak allocation depend on the local runtime. [Benchmark design](../research/experiments/profile_coherence_v0.2/README.md#runtime-and-storage-design)

## Generated artifacts

| Artifact | Contents |
|---|---|
| `representation_controls.json` / `.md` | Seven controlled representation comparisons |
| `finite_checks.json` | Edge-state and cycle-oracle checks over 4,096 graphs |
| `query_fidelity.json` / `.md` | Four representations, full confusion matrices, query strata and counterexamples |
| `rdp_case_results.json` | Outcome and mapping sensitivities for the separate exploratory case |
| `rdp_source_integrity.json` | Publisher snapshot and passage-binding verification |
| `sequence_case_results.json` | Mapping coverage and conditional sequence comparison for the same intrusion |
| `sequence_source_integrity.json` | Seven passage bindings against the same publisher snapshot |
| `incident_sequence_results.json` | Core, extended, exact-technique and withheld-mapping profiles for the second intrusion |
| `incident_source_integrity.json` | Thirteen bindings against the second publisher snapshot |
| `investigation_checks.json` | Finite mapping-completion oracle and case-query coverage |
| `sequence_investigator.html` | Portable offline query inspector with evidence locators and answer export |
| `exploratory_review.json` | Recorded five-report feasibility judgments |
| `rank_two_review.json` | Complete five-report extension coverage and unassessed query status |
| `rank_two_source_integrity.json` | Source hashes and 22 extension passage bindings |
| `source_integrity.json` | AnnoCTR source and evidence-pointer audit |
| `profile_coherence.json`, `profile_uncertainty.json`, `profile_conflicts.json` | Profile-aware witness checks and finite controls |
| `profile_representation_comparison.json` | Known answers under the four combinations of action identity and profile separation |
| `ordering_evidence_sensitivity.json`, `profile_omission.json`, `shared_source_sensitivity.json` | Sensitivity to ordering evidence and available interpretations |
| `joint_citation_cuts.json` | Minimum joint paragraph withdrawals for queries supported in every recorded interpretation |
| `profile_mapping_stress.json`, `profile_ordering_stress.json`, `recorded_profile_completion_rules.json` | Controlled interventions and mapping-completion rules |
| `profile_alignment_stress.json` | Sensitivity to detaching or swapping shared action IDs in one interpretation |
| `attack_flow_coverage.json`, `unit42_holdout.json` | External field coverage and queries for the scoped publisher holdout |
| `unit42_source_integrity.json` | Unit 42 sampling replay and count of exact article snapshots checked |
| `manuscript_counts.json` | Checked numerical claims in selected v0.2 paragraphs, with evidence paths and SHA-256 bindings |
| `validation.json` | Suite results, commit, runtime and verification modes |
| `manifest.json` | SHA-256 for every packaged file except the manifest itself |

The [Unit 42 alignment aggregate](../research/experiments/unit42_holdout_v0.2/README.md#sensitivity-of-the-frozen-alignment) describes the sensitivity of the completed follow-up. Public reproduction checks its count identities and manuscript wording. Recomputing from the original forms requires the private returns and their frozen alignment.

Run `python -m examples.profile_manuscript_counts outputs/submission` to repeat the paragraph checks against an existing reproduction directory. The checks cover selected numerical statements. The abstract, results table and Unit 42 alignment claims have separate checks. The raw reviewer forms and the meaning of the source passages remain outside these checks.

### Replay directly from the study ZIP

Verify the downloaded archive with `verify_study_archive.py` before extracting it. Extract it to a new directory, keep the original ZIP beside that directory, and run from the extracted `cti-evidence-lab` directory. Adjust the archive path for your extraction location.

```sh
python scripts/reproduce_study.py --from-archive /path/to/CTI_Evidence_Lab_Submission.zip --output-dir outputs/archive-replay
```

This runs the same test suites and analyses as a checkout. Git must be installed for the tests. The extracted source files must match the supplied ZIP exactly. The output manifest marks the source as `VERIFIED_ARCHIVE` and records the input ZIP's SHA-256. Use the standalone verifier with `--verify-git` and a trusted checkout to verify the original ZIP against its declared Git revision. Source snapshot rechecks still require the optional local inputs listed above.

`python scripts/build_investigation.py` also builds a standalone inspector at `outputs/investigation/index.html`. Its embedded answers are generated by the same Python engine as the CLI, rather than a separate browser implementation. Export verification uses `python scripts/investigate_sequence.py --verify /path/to/sequence-answer.json`. This compares against current case records, not a digital signature or independent source interpretation.

The comparison panel uses compact parent-level records for NetSupport, RDP and the domain-controller case. The build shares common fields across queries. Verify a download with `python scripts/compare_sequence_profiles.py --verify /path/to/profile-comparison.json`. The browser tests open the WMI witness, inspect its evidence locators, expand a constructed conflict and download the comparison at desktop width. The workflow checks the downloaded JSON with the same verifier after each browser run.

## Report rendering

```sh
python -m pip install reportlab
python scripts/build_report_pdf.py
```

To render the v0.2 manuscript draft, use ReportLab with Arial or DejaVu Sans installed. Provide the checked-out commit as `--revision` if the PDF should link to that specific snapshot.

```sh
python scripts/build_report_pdf.py --version 0.2
```

To generate the standalone TeX source from the same v0.2 Markdown manuscript, run:

```sh
python scripts/build_report_tex.py
```

The command creates `outputs/submission/CTI_Evidence_Lab_v0.2_TeX.zip` with a single `main.tex`. It checks the bibliography and the repository paths and section anchors in the evidence index. The source ZIP uses fixed metadata so repeated builds produce the same bytes. Extract it and compile `main.tex` with a LaTeX distribution such as Tectonic. Keep the companion reproduction archive available for the evidence index.

To package the draft with the computed results and source code, run:

```sh
python scripts/reproduce_study.py --profile-pdf --output-dir outputs/v02-reproduction
```

The archive manifest records the PDF's SHA-256 alongside the generated results. On a clean checkout the Markdown-rendered PDF links point to the manifest's commit. To package the standalone LaTeX edition, substitute `--profile-pdf-file /path/to/main.pdf` and supply the PDF compiled from the same revision. GitHub Actions compiles the standalone source and checks that the uploaded PDF and the PDF inside the reproduction ZIP have identical bytes. The `cti-evidence-lab-v02-draft` artifact contains both the PDF and its LaTeX source ZIP. [Workflow runs](https://github.com/sanketnichit/cti-evidence-lab/actions/workflows/projection-tests.yml)

The same download includes a standalone verifier. Run it beside the study ZIP with Python 3.11 or later.

```sh
python verify_study_archive.py CTI_Evidence_Lab_Submission.zip
```

The verifier reads the ZIP in place and checks exact membership and every SHA-256 against the enclosed manifest. It reports the manifest's commit and whether the package was built from a dirty checkout. Add `--expect-commit` with a full commit ID from the GitHub run to compare against that recorded revision. This verifies package integrity against the supplied manifest. The repository also provides a copy of the script. [Standalone verifier](../scripts/verify_study_archive.py)

To check a clean package against a trusted clone containing the declared commit, add `--verify-git /path/to/cti-evidence-lab`. The verifier compares every bundled source path and its bytes with the committed Git blobs. The generated results still need to be reproduced to establish that they follow from those sources and the declared inputs. GitHub Actions runs the source check before uploading the draft artifact.

### Academic review package

After reproducing with `--profile-pdf`, assemble the private review package from the same clean revision.

```sh
python scripts/build_academic_review.py --reproduction outputs/v02-reproduction/CTI_Evidence_Lab_Submission.zip --output outputs/v02-review.zip --reviewers R03 R04
```

The command checks the study archive against Git and copies the draft PDF from that archive. It builds the TeX source and eight blank packets from the same checkout and prints the review ZIP's SHA-256. Share the complete ZIP with an academic reviewer. For blinded first-pass source review, share only the assigned instrument ZIP.

`--pdf` on the complete reproduction command includes the rendered manuscript in the archive. `scripts/build_query_figure.py` generates the vector counterexample figure. The archive includes recomputed `incident_holdout_results.json`, `cisa_extension_results.json` and `microsoft_series_results.json`. The main reproduction checks those results against the committed records. To verify paragraph or page hashes against saved publisher copies, use the optional source checks for [DFIR](../research/experiments/incident_holdout_v0.1/README.md), [CISA](../research/experiments/cisa_incident_extension_v0.1/README.md) and [Microsoft](../research/experiments/microsoft_incident_series_v0.1/README.md).

## Continuous integration

[GitHub Actions](https://github.com/sanketnichit/cti-evidence-lab/actions/workflows/projection-tests.yml) runs the root and RECON v0.1–v0.4 suites, verifies base-package checksums, validates blank schema bundles and packages the tested source revision. Software checks do not establish the accuracy of source interpretations or independent annotation agreement.

## Fixed five-publisher comparison

`python scripts/evaluate_external_sequences.py` recomputes the committed rank-three results without source files. Add `--corpus-root /path/to/AnnoCTR/all --recover-crlf` to verify all five texts and 17 evidence bindings. Full reproduction includes `external_sequence_results.json` and `external_sequence_source_integrity.json`; the validation record distinguishes a reused source audit from a fresh local check.

## Explicit mapping bounds

The [bounded-mapping example](../research/experiments/bounded_mapping_v0.1/README.md) demonstrates `--mapping-constraints` and version 2 answer verification. Full reproduction adds `bounded_mapping_checks.json` and `bounded_mapping_assumption_example.json`. Bounds are explicit sensitivity assumptions, not newly accepted annotations. Existing unrestricted outputs remain unchanged.

## Corrected interpretation coherence preprint v0.2.1

The 10 December 2026 corrected deposit provides the manuscript, editable LaTeX source, reproduction archive and SHA-256 manifest. It clarifies the recorded pooling result and reviewer provenance without changing the original numerical findings. Use the corrected version DOI when citing the revised manuscript. [Corrected record](https://doi.org/10.5281/zenodo.25050409) · [Correction notice](../RESEARCH_CORRECTION_NOTICE.md) · [Original v0.2](https://doi.org/10.5281/zenodo.24886125)

The software maintenance release is [v0.1.1](https://github.com/sanketnichit/cti-evidence-lab/releases/tag/v0.1.1), targeting `7afaf862f3c6bea357039ad38064ba1da15fa462`. It is separate from the preprint version.
