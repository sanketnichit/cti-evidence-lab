# Final corrective maintenance report

- **Scope.** Software version `0.1.1` closes corrective maintenance. The reviewed implementation is `566aa6bfe2417fa9c5381d3c3cd9534055f88e91`, based on `f69f94fec0502ff7fbe8a441d6fed78566bec8c7`. The project is in maintenance-only status. [PR #38 and hosted checks](https://github.com/sanketnichit/cti-evidence-lab/pull/38/checks)
- **Integrity.** All 155 protected artifact hashes and 22 frozen study hashes matched. The historical publications, tags, submitted manuscript and checksummed RECON packages are outside the change set. Private review materials remain local.
- **Research reporting.** The independent pooling audit verified 3,508 queries, 15 supported group/query instances and zero pooled-only known or possible witnesses under the declared rules. The interpretation now identifies the two covering readings and the 19 NetSupport paths. The Unit 42 wording attributes Claude use, separate completion and consent to the author account. Individual declarations and independent human reasoning remain unresolved. [Draft correction](RESEARCH_CORRECTION_NOTICE.md)
- **Maintenance.** The validator enforces CSV shape, physical locations, local references and normalized strict acyclicity. The CLI bounds input and diagnostics while retaining exact counts. The projection separates directed and unordered symmetric keys. CI verifies generated outputs without writing back into protected packages. [Audit response](EXTERNAL_AUDIT_RESPONSE.md) · [Regression evidence](AUDIT_REGRESSION_REPORT.md)
- **Defense.** The viva includes the graph counterexample, scoped uncertainty, standard baselines and the verified NetSupport demonstration. The author declaration template is left blank. [Viva and screenshot](docs/PRESENTATION_AND_VIVA.md) · [Author declaration template](docs/CONTRIBUTION_DECLARATION_TEMPLATE.md)

## Review and reproduction

Run the [regression commands](AUDIT_REGRESSION_REPORT.md#verification-commands) from the maintenance revision. Use `python scripts/build_report_tex.py --correction-candidate` to build the separately named editable candidate. The default LaTeX build still uses the historical source. The exact merge revision is recorded on PR #38. The software release links its package checksums and workflow results.

The corrected preprint candidate needs the author's approval of the provenance wording before any Zenodo publication. Individual source and reviewer claims were not re-adjudicated during software maintenance.
