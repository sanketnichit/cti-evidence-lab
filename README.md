# CTI Evidence Lab

Can two ordering links in an incident report establish a three-step attack sequence? CTI Evidence Lab checks whether both links refer to the same intermediate action. The offline investigator shows the actions, passages and interpretations behind its answers.

[Preprint v0.2 · Interpretation coherence](https://doi.org/10.5281/zenodo.24886125) · [Preprint v0.1 · Technique projection](https://doi.org/10.5281/zenodo.24533052) · [Research results](research/README.md)

## Findings

- **Occurrence identity matters.** Projecting actions to ATT&CK technique labels can remove genuine links and create paths that join different occurrences. The controlled study gives counterexamples and checks when a query survives projection. [Query-fidelity study](research/QUERY_FIDELITY_STUDY_v0.1.md)
- **Pooling can create unsupported sequences.** Controlled examples and subsets of recorded readings exhibit the effect. The three full recorded groups produced zero pooled-only witnesses across 3,508 queries. That is a bounded negative finding. [Interpretation results](research/PROFILE_COHERENCE_REPORT_v0.2.md) · [Consolidation](research/reconstruction_consolidation_v0.1/CONSOLIDATION_REPORT.md)
- **Original SAGE exports preserved the synthetic attempts tested.** The native DOT order distinguished paths that became ambiguous when reduced to unordered edges. An ordinary attempt index resolved the tested task. [External SAGE audit and replay](research/sage_observed_attempt_fidelity_v0.1/REPORT.md)

The evidence includes constructed graphs, recorded report interpretations and a synthetic external replay. These studies do not estimate error rates on real incidents. The separate Unit 42 comparison reports two reviewer returns. [Evidence scope and limitations](research/README.md#limits-of-the-evidence)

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

Run this from a clean Git checkout. The command regenerates the study results and writes a reproduction ZIP with hashes. The [reproduction guide](docs/REPRODUCIBILITY.md) distinguishes local source verification, the published artifacts and the open replay. [GitHub Actions](https://github.com/sanketnichit/cti-evidence-lab/actions/workflows/projection-tests.yml)

## Citation and license

- **v0.2.** Nichit, S. (2026). *When pooled incident interpretations create unsupported sequence witnesses*. Zenodo. [Version DOI](https://doi.org/10.5281/zenodo.24886125) · [GitHub release](https://github.com/sanketnichit/cti-evidence-lab/releases/tag/preprint-v0.2) · [Published source revision](https://github.com/sanketnichit/cti-evidence-lab/tree/3843ed909c90d3e6193c446ac9b3803f8172f63a)
- **v0.1.** Nichit, S. (2026). *When technique graphs lose incident sequence evidence*. Zenodo. [Version DOI](https://doi.org/10.5281/zenodo.24533052) · [GitHub release](https://github.com/sanketnichit/cti-evidence-lab/releases/tag/preprint-v0.1)

Use the version DOI when citing a specific paper. The repository specifies CC BY 4.0 for the v0.2 manuscript and LaTeX source. Original project software is MIT. Adapted AnnoCTR material retains CC BY-SA 4.0 terms. [All versions](https://doi.org/10.5281/zenodo.24533051) · [CITATION.cff](CITATION.cff) · [CITATION.bib](CITATION.bib) · [License and attribution](docs/REPRODUCIBILITY.md#interpretation-coherence-preprint-v02)
