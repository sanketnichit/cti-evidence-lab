# CTI Evidence Lab

**Status: Maintenance only.** Software version 0.1.1 records the corrective changes, verification, and research limitations. [Final maintenance report](FINAL_MAINTENANCE_REPORT.md) · [Software changelog](CHANGELOG.md) · [Software release v0.1.1](https://github.com/sanketnichit/cti-evidence-lab/releases/tag/v0.1.1)

CTI Evidence Lab studies when a cyber threat intelligence report supports an attack sequence. To support a three-step sequence, both ordering links must identify the same middle action in a compatible reading of the report. The project includes controlled experiments, recorded report interpretations and an offline investigator that shows the passages behind each answer.

[Corrected preprint v0.2.1 · Interpretation coherence](https://doi.org/10.5281/zenodo.25050409) · [Preprint v0.1 · Technique projection](https://doi.org/10.5281/zenodo.24533052) · [Research results](research/README.md)

## Findings

- **Technique labels can hide distinct actions.** The controlled experiments show how merging action occurrences can create or remove sequence witnesses. [Query-fidelity study](research/QUERY_FIDELITY_STUDY_v0.1.md)
- **The recorded pooling result has a structural limit.** The full groups yielded zero pooled-only witnesses across 3,508 queries, with 15 supported group/query instances. In two groups, one reading already contained every known pooled fact. The third had 19 two-edge occurrence paths and no covering reading. Controlled cases and selected subsets exhibited unsupported combinations. [Correction and precise scope](RESEARCH_CORRECTION_NOTICE.md)
- **Existing methods handled the tested tasks.** Standard constraint solving and graph operations handled the bounded reconstruction problem. An attempt index verified the SAGE synthetic traces. Existing STIX objects preserved the seven occurrence-query answers when the mapping carried explicit identities and evidence links. [Research results and baselines](research/README.md)

These findings describe the tested inputs and assumptions. Incident-wide error rates and analyst performance remain unmeasured. I treat the two Unit 42 returns as descriptive assessments. My understanding is that the reviewers completed them separately, used Claude, and consented to their use. Individual declarations and independent human reasoning remain unverified. The two publications are Zenodo preprints. [Evidence scope and limitations](research/README.md#limits-of-the-evidence)

[Technical summary](docs/TECHNICAL_SUMMARY.md) · [Presentation and viva guide](docs/PRESENTATION_AND_VIVA.md) · [Final verification](FINAL_CLOSEOUT_REPORT.md)

## Try the investigator

With Python 3.11 or later, run:

```sh
python scripts/build_investigation.py
```

Open `outputs/investigation/index.html`. Choose **NetSupport intrusion**, then **Show the WMI identity example** under **Compare interpretations**. The investigator shows which readings support the sequence and identifies their evidence. [Investigator guide](research/INVESTIGATION_WORKFLOW_v0.1.md)

## Reproduction

```sh
python scripts/reproduce_study.py
```

Run this from a clean Git checkout. It regenerates the preprint study results and writes a reproduction ZIP with hashes. The research index links the separate external replays. [Reproduction guide](docs/REPRODUCIBILITY.md) · [GitHub Actions](https://github.com/sanketnichit/cti-evidence-lab/actions/workflows/projection-tests.yml)

## Citation and license

- **v0.2.1 (corrected, 10 December 2026).** Nichit, S. (2026). *When pooled incident interpretations create unsupported sequence witnesses*. Zenodo. [Version DOI](https://doi.org/10.5281/zenodo.25050409) · [Correction notice](RESEARCH_CORRECTION_NOTICE.md)
- **v0.2 (historical).** Nichit, S. (2026). *When pooled incident interpretations create unsupported sequence witnesses*. Zenodo. [Version DOI](https://doi.org/10.5281/zenodo.24886125) · [GitHub release](https://github.com/sanketnichit/cti-evidence-lab/releases/tag/preprint-v0.2) · [Published source revision](https://github.com/sanketnichit/cti-evidence-lab/tree/3843ed909c90d3e6193c446ac9b3803f8172f63a)
- **v0.1.** Nichit, S. (2026). *When technique graphs lose incident sequence evidence*. Zenodo. [Version DOI](https://doi.org/10.5281/zenodo.24533052) · [GitHub release](https://github.com/sanketnichit/cti-evidence-lab/releases/tag/preprint-v0.1)

Use the version DOI when citing a specific paper. The repository specifies CC BY 4.0 for the v0.2 manuscript and LaTeX source. Original project software is MIT. Adapted AnnoCTR material retains CC BY-SA 4.0 terms. [All versions](https://doi.org/10.5281/zenodo.24533051) · [CITATION.cff](CITATION.cff) · [CITATION.bib](CITATION.bib) · [License and attribution](docs/REPRODUCIBILITY.md#interpretation-coherence-preprint-v02)
