# Observed-attempt fidelity in SAGE exports

We used SAGE as an external comparator for a narrow research question: can one recover the historical alert-episode attempts behind an exported attack graph? The reference was the attempt list retained by the native implementation. It measures fidelity to retained observations, not ground truth about an underlying incident.

We ran the pinned SAGE and FlexFringe pipeline on 216 constructed alert records. The implementation thresholds of 4/2/5 and the paper parameters of 5/5/5 yielded identical models and DOT in that cohort. A separate exporter exercise added repeated labels, multiple teams and victims, overlapping times and deliberately ambiguous joins. The original DOT declaration order and first-edge attacker markers recovered all 14 attempts from the eight constructed exports and all 24 attempts per full replay profile.

The distinction was in a downstream representation. Two constructed captures exposed the same unordered observed-edge metadata, including timestamps and team colors, but supported different historical sequences. Unconstrained traversal asserted six unsupported contiguous triples among 28 candidates. That comparison deliberately discarded attempt identity. The original ordered exports preserved the tested distinctions. The paper describes time-guided reading of paths, and the observed declaration order follows the pinned writer. We found no documented order guarantee for arbitrary DOT consumers.

Standard trace indexing resolved the tested membership task. The result is a bounded reproduction and export-interpretation finding. Historical prevalence and analyst impact were outside the available evidence. The public package contains synthetic native DOT, attempt sidecars, hashes, and a decoder that consumes DOT alone.

[Full report and replay](REPORT.md) · [SAGE paper](https://doi.org/10.1109/TDSC.2021.3117348) · [AG–IDS systematization](https://arxiv.org/html/2603.08295v1)
