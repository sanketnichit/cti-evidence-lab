# Correction to the CTI Evidence Lab v0.2 preprint

The corrected preprint v0.2.1 was published on 10 December 2026. [Corrected preprint](https://doi.org/10.5281/zenodo.25050409) The original Zenodo deposit and submitted journal manuscript remain part of the historical record. [Original preprint](https://doi.org/10.5281/zenodo.24886125)

## Unit 42 assessment provenance

My understanding is that both reviewers completed the same assessment instrument separately, used Claude during their assessments, and consented to the use of their results. The available records establish the instrument and the reported aggregate analysis. They do not independently establish how each reviewer used Claude, what each reviewer checked or changed, the conditions of separate completion, or the scope of each reviewer's consent. I have not independently verified individual reviewer declarations. I therefore treat the two returns as descriptive assessments rather than independent human corroboration. Independence of human reasoning remains unestablished. Shared model or prompt conventions could induce correlated action, mapping, or ordering errors.

The corrected version replaces the preprint's unspecified assistance statement with this qualified disclosure. It preserves the original coverage and alignment counts. The remaining gaps concern the scope of each reviewer's consent, exposure to other readings, the tasks assisted by Claude, and the extent of source checking and human verification. I keep reviewer identities and private returns outside the publication package.

## Interpretation of the pooling result

| Recorded group | Queries | Supported group/query instances | Pooled-only known witnesses | Pooled-only possible witnesses under open completion |
| --- | ---: | ---: | ---: | ---: |
| Domain controller | 125 | 4 | 0 | 0 |
| Remote Desktop Protocol (RDP) | 8 | 3 | 0 | 0 |
| NetSupport | 3,375 | 8 | 0 | 0 |
| Total | 3,508 | 15 | 0 | 0 |

The domain-controller and RDP groups each contain a single reading with the full union of accepted ordering edges and known occurrence-label facts. A known pooled witness needs two ordering facts and three occurrence-label facts. Every such witness already exists in the covering reading. For possible witnesses one must check the eligible label facts under the completion policy. Under the declared open policy, which lets withheld mappings take any query label while retaining edges and known labels within each reading, different readings cover the eligible facts in those two groups. NetSupport has no covering reading under either policy. Its pooled graph contains 19 distinct two-edge occurrence paths, and enumeration found a supporting reading for every known and possible pooled witness. A path count and a supported-query count use different units.

In 2,935 of 5,886 constructed profile pairs at least one of eight query statuses increased. The 47,088 pair/query instances include 9,216 not-supported to unresolved, 2,560 not-supported to supported, and 1,080 unresolved to supported promotions. The separate known-witness enumeration found 3,640 pooled witness instances lacking any supporting reading. These are counts from a finite designed experiment. The three recorded groups and the constructed pairs do not estimate real-incident prevalence.

The NetSupport WMI demonstration changes whether two mentions refer to the same execution. Its witness is already supported in the same-execution reading. The B14 withdrawal is a separate constructed intervention on the recorded graph. [Independent replay](scripts/verify_corrective_pooling.py)
