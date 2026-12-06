# CTI Evidence Lab

[![DOI: 10.5281/zenodo.24886125](https://zenodo.org/badge/DOI/10.5281/zenodo.24886125.svg)](https://doi.org/10.5281/zenodo.24886125)

CTI Evidence Lab asks whether three ATT&CK techniques form a sequence of connected actions in an incident report. Two edges can share a technique label even if they refer to different actions. The investigator shows the actions and passages behind each answer.

[Interpretation coherence preprint v0.2](https://doi.org/10.5281/zenodo.24886125) · [v0.2 GitHub release](https://github.com/sanketnichit/cti-evidence-lab/releases/tag/preprint-v0.2) · [Published source revision](https://github.com/sanketnichit/cti-evidence-lab/tree/3843ed909c90d3e6193c446ac9b3803f8172f63a) · [Published artifact and verification](docs/REPRODUCIBILITY.md#interpretation-coherence-preprint-v02)

[Methods preprint v0.1](https://doi.org/10.5281/zenodo.24533052) · [v0.1 GitHub release](https://github.com/sanketnichit/cti-evidence-lab/releases/tag/preprint-v0.1) · [Reproduction and data access](docs/REPRODUCIBILITY.md#methods-preprint-v01)

The v0.2 preprint tests what happens when several readings of one report are combined. Pooling creates unsupported witnesses in controlled experiments and in three subsets of the recorded RDP readings. The three full recorded groups show no pooled-only witnesses. Agreement across readings can still depend on a shared passage. [v0.2 manuscript](research/PROFILE_COHERENCE_REPORT_v0.2.md) · [Review brief](research/REVIEW_V0.2.md)

## Sequence investigator

```sh
python scripts/build_investigation.py
```

Open `outputs/investigation/index.html` in a browser. Five of the six cases offer three-technique queries and JSON exports. The sixth has a source record with the actions and evidence assessed. [Investigator workflow](research/INVESTIGATION_WORKFLOW_v0.1.md)

For a worked example, choose **NetSupport intrusion** and select **Show the WMI identity example** under **Compare interpretations**. The panel shows which readings support the sequence and where to find the evidence. [Profile comparison and verification](research/experiments/profile_coherence_v0.2/README.md#compare-and-verify-one-query)

## Research question

Can a technique-level path establish a connected sequence of source-supported attack occurrences? When several readings of an incident are available, which reading supports the whole sequence?

Two occurrence graphs can produce the same technique graph and give different answers. In the example below, the technique graph merges two distinct occurrences that share a label.

![Identical technique projections with different occurrence-sequence answers](research/experiments/query_fidelity_v0.1/sequence_counterexample.svg)

## Findings and evidence

- An ordering link between two actions with the same technique label disappears if the projection drops same-technique edges.
- A technique path can join two edges at a shared label even when the intermediate actions differ. Keeping occurrence IDs lets the query check that both edges use the same action.
- Pooling three subsets of the recorded RDP readings produced five known witness instances that no retained reading supported. The three full incident groups yielded zero pooled-only witnesses. [v0.2 subset results](research/experiments/profile_coherence_v0.2/README.md#pooling-only-the-retained-interpretations)

The representation experiments enumerate 5,184 graphs with single-label mappings and 4,096 graphs with set-valued mappings. The DFIR and CISA cases illustrate the results on recorded interpretations. The separate Unit 42 follow-up reports a descriptive comparison of two reviewer returns. Independent review of the primary profile groups and analyst evaluation remain pending. [v0.1 manuscript](research/FEASIBILITY_REPORT_v0.1.md) · [Unit 42 review results](research/PROFILE_COHERENCE_REPORT_v0.2.md#separately-completed-unit-42-source-reviews)

## Research artifacts

| Artifact | Contents |
|---|---|
| [Query fidelity](research/QUERY_FIDELITY_STUDY_v0.1.md) | Proof, controlled comparisons and confusion matrices |
| [DFIR holdout](research/experiments/incident_holdout_v0.1/README.md) and [CISA extension](research/experiments/cisa_incident_extension_v0.1/README.md) | Source passages and incident query results |
| [Analyst pilot](research/ANALYST_PILOT_v0.1.md) | Protocol and four task packets |
| [Performance benchmark](research/experiments/profile_coherence_v0.2/README.md#runtime-and-storage-design) | Runtime, memory and export size for sparse and branching workloads |
| [Research index](research/README.md) | Data access, protocols, sampling and provenance records |
| [Study status](docs/PROJECT_STATE.md) | Current evidence and remaining research limitations |

## Reproduction

Run this from a clean checkout with Python 3.11 or later and Git.

```sh
python scripts/reproduce_study.py
```

The command reruns the experiments and writes a ZIP with source code, results and file hashes. Source checks can use local copies of the reports. GitHub Actions builds the manuscript and reproduction package. For the published v0.2 files, use the version DOI above. [Reproduction guide](docs/REPRODUCIBILITY.md) · [Builds](https://github.com/sanketnichit/cti-evidence-lab/actions/workflows/projection-tests.yml)

## Citation and license

Nichit, S. (2026). *When pooled incident interpretations create unsupported sequence witnesses* (v0.2). Zenodo. [Version DOI 10.5281/zenodo.24886125](https://doi.org/10.5281/zenodo.24886125)

Earlier version: Nichit, S. (2026). *When technique graphs lose incident sequence evidence* (v0.1). Zenodo. [Version DOI 10.5281/zenodo.24533052](https://doi.org/10.5281/zenodo.24533052)

Use the corresponding version DOI when citing either paper. The concept DOI identifies the preprint across versions. Citation files cover both the paper and the software. [All versions](https://doi.org/10.5281/zenodo.24533051) · [CITATION.cff](CITATION.cff) · [CITATION.bib](CITATION.bib)

The published v0.2 manuscript and LaTeX source are licensed under CC BY 4.0. Original project software and associated documentation use the MIT license. Source reports retain their own rights. Adapted AnnoCTR material retains CC BY-SA 4.0 attribution and terms. [License](LICENSE)
