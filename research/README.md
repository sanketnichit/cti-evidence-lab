# Research

## Studies and results

| Study | Design | Artifacts |
|---|---|---|
| Occurrence identity in technique-level CTI graphs | Exploratory feasibility and controlled representation study | [Report](FEASIBILITY_REPORT_v0.1.md) |
| Connected-sequence query fidelity | Four representations on two sets of constructed graphs | [Methods](QUERY_FIDELITY_STUDY_v0.1.md), [results](experiments/query_fidelity_v0.1/README.md) |
| Evidence-backed investigation | Query witnesses, incompatible joins, mapping-specific uncertainty and export verification | [Workflow and evaluation](INVESTIGATION_WORKFLOW_v0.1.md) |
| Interpretation coherence | Explicit support across alternative profiles, tested against independent witness enumeration | [v0.2 manuscript](PROFILE_COHERENCE_REPORT_v0.2.md), [experiment and export](experiments/profile_coherence_v0.2/README.md) |
| Representation controls | Seven specified graph comparisons and a 4,096-case oracle check | [Controls](experiments/representation_controls_v0.1/README.md), [finite check](experiments/representation_controls_v0.1/finite_checks.json) |
| AnnoCTR feasibility | Five reports selected across publisher groups for exploratory review | [Review](feasibility/exploratory_review_v0.1/README.md), [critical assessment](feasibility/exploratory_review_v0.1/CRITICAL_REVIEW.md) |
| AnnoCTR follow-up | Five additional reports selected before text review | [Review and coverage](feasibility/rank_two_extension_v0.1/README.md), [protocol](feasibility/rank_two_extension_v0.1/PROTOCOL.md) |
| Repeated RDP attempts | Purposive source-bound case with outcome and mapping sensitivities | [Case study](case_studies/dfir_rdp_v0.1/README.md) |
| RDP and account lifecycle | Same-case extension with four actions and explicit unresolved cleanup mapping | [Sequence sensitivity](case_studies/dfir_rdp_sequence_v0.2/README.md) |
| Domain-controller sequence | Second intrusion chosen by chronological metadata before content review | [Core and extended queries](case_studies/dfir_html_smuggling_v0.1/README.md) |
| DFIR holdout | Two incident reports selected by publication order | [Case results](experiments/incident_holdout_v0.1/README.md) |
| Unit 42 holdout | Four posts from a frozen RSS frame, with one scoped episode assessed | [Protocol](experiments/unit42_holdout_v0.2/PROTOCOL.md), [results](experiments/unit42_holdout_v0.2/README.md) |
| CISA extension | Two advisories selected before full text review | [Case results](experiments/cisa_incident_extension_v0.1/README.md) |
| Five-publisher evaluation | Rank-three reports selected before text review | [Case results](experiments/external_sequence_evaluation_v0.1/README.md) |
| External software reproduction | Pinned EXTRACTOR and ChronoCTI artifact audit, including a separate Linux pilot | [Reproduction](experiments/external_software_reproduction_v0.1/REPORT.md), [Linux pilot](experiments/extractor_linux_pilot_v0.1/README.md) |
| External temporal verification | Independent ChronoCTI graph audit, bounded realizability and exact minimum occurrence expansion | [Study](experiments/external_temporal_verification_v0.1/REPORT.md), [proof and replay](experiments/external_temporal_verification_v0.1/minimum_splits/README.md) |
| Computational reconstruction feasibility | Frozen annotation-loss pilot and independent bounded replay | [Consolidation](reconstruction_consolidation_v0.1/CONSOLIDATION_REPORT.md), [protocol](computational_reconstruction_feasibility_v0.1/BENCHMARK_PROTOCOL.md) |
| Microsoft incident reports | First two installments fixed before full-report review | [Prose assessment and coverage](experiments/microsoft_incident_series_v0.1/README.md) |

The source studies are exploratory. The RDP and domain-controller case studies were selected separately from AnnoCTR and before the DFIR holdout. Independent source review of the primary profile groups remains pending. The separate Unit 42 follow-up reports descriptive comparisons of two reviewer returns.

## Data and source access

The study records the AnnoCTR revision, archive hash and screening criteria. Adapted annotation material retains CC BY-SA 4.0 attribution and terms. [Bosch Research corpus](https://github.com/boschresearch/anno-ctr-lrec-coling-2024) · [Screening report](../data/processed/annoctr_screening/SCREENING_REPORT_v0.1.md) · [Source audit](feasibility/exploratory_review_v0.1/source_integrity.json)

The RDP case uses a separately retrieved publisher page. Its [case record](case_studies/dfir_rdp_v0.1/case.json) identifies the source, retrieval time, snapshot hashes and evidence offsets. The source article remains subject to its publisher's rights.

## Methods and provenance

- [Related-work matrix](RELATED_WORK_MATRIX.md) and [query-study comparison](QUERY_FIDELITY_STUDY_v0.1.md#relationship-to-established-work).
- [Protocol v0.5 draft](protocol/CTI_Event_Instance_Annotation_Protocol_v0.5-draft.md) and [schema reconciliation](protocol/PROTOCOL_SCHEMA_RECONCILIATION_v0.1.md).
- [Metric and decision records](metric_contract/), [sampling records](annoctr_sampling/) and [annotation drafts](annotation_drafts/AnnoCTR_Pilot_v0.1/).
- Versioned validation and projection code for the reconstructed package. [Schema reconstruction](schema_reconstruction/)
- Materials for collecting independent judgments. [Calibration protocol](reviewer_kit/COORDINATOR.md) · [Review guide](reviewer_kit/REVIEW_GUIDE.md)
- [Extraction evaluation protocol draft](protocol/EXTRACTION_EVALUATION_v0.1.md) defines report coverage, claim retention and reference requirements for a future benchmark.

The versioned audits document how the study developed. [Current study status](../docs/PROJECT_STATE.md) · [Reproduction guide](../docs/REPRODUCIBILITY.md)
