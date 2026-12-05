"""Check reported results against the reproduced artifacts."""
import json
from statistics import median

from examples.profile_coherence import ROOT

MANUSCRIPT = ROOT / "research/PROFILE_COHERENCE_REPORT_v0.2.md"
ARTIFACTS = ROOT / "research/experiments/profile_coherence_v0.2"
START = "<!-- profile-results:start -->"
END = "<!-- profile-results:end -->"


def recorded_cases(uncertainty, identity):
    recorded = uncertainty["recorded_profiles"]
    return (
        ("domain-controller", "Domain controller", recorded["domain-controller/parent"]),
        ("rdp", "RDP", recorded["rdp/parent"]),
        ("netsupport-identity", "NetSupport", identity["pooling_comparison"]),
    )


def results_table(uncertainty, identity, shared_source):
    lines = [
        "| Profile group | Queries | Supported | Unresolved | Pooled-only known witnesses | Pooled-only possible witnesses | Supported in every profile |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for group, label, row in recorded_cases(uncertainty, identity):
        cells = [
            label, f"{row['query_count']:,}", row["coherent"]["SUPPORTED"],
            f"{row['coherent']['UNRESOLVED_MAPPING']:,}", row["witness_counts"]["known"]["pooled_only"],
            row["witness_counts"]["possible"]["pooled_only"], len(shared_source[group]["stable_queries"]),
        ]
        lines.append("| " + " | ".join(map(str, cells)) + " |")
    return "\n".join(lines)


def verify_table(uncertainty, identity, shared_source):
    verify_marked_table(MANUSCRIPT, START, END, results_table(uncertainty, identity, shared_source))


def verify_abstract(uncertainty, identity):
    text = MANUSCRIPT.read_text(encoding="utf-8")
    _, _, remainder = text.partition("## Abstract\n")
    abstract, _, _ = remainder.partition("\n## ")
    finite = uncertainty["finite"]
    finite_phrase = (f"In {finite['pairs_with_promotions']:,} of {finite['profile_pairs']:,} "
                     "constructed profile pairs")
    cases = recorded_cases(uncertainty, identity)
    queries = sum(row["query_count"] for _, _, row in cases)
    if finite_phrase not in abstract:
        raise ValueError("The abstract's profile-pair counts differ from reproduced results")
    if (f"zero pooled-only witnesses across {queries:,} queries" not in abstract or
            any(witnesses["pooled_only"] for _, _, row in cases for witnesses in row["witness_counts"].values())):
        raise ValueError("The abstract's recorded-query result differs from reproduced results")


def verify_marked_table(path, start, end, expected):
    text = path.read_text(encoding="utf-8")
    _, found_start, rest = text.partition(start)
    table, found_end, trailing = rest.partition(end)
    if not found_start or not found_end or start in trailing or table.strip() != expected:
        raise ValueError(f"The {start} table in {path.name} differs from its research outputs")


def verify_omission_claim(omission):
    affected = [(group, scenario) for group, row in omission.items() for scenario in row["scenarios"]
                if scenario["pooling"]["pooled_only_known"]]
    for group, scenario in affected:
        covering = set(omission[group]["profiles_covering_full_pool"]["known"])
        if group != "rdp" or not covering or not covering.issubset(scenario["omitted"]):
            raise ValueError("Recheck the manuscript's profile-omission result")
    promotions = sum(scenario["pooling"]["promotions"].get("UNRESOLVED_MAPPING -> SUPPORTED", 0)
                     for _, scenario in affected)
    queries = {tuple(witness["query"]) for _, scenario in affected
               for witness in scenario["pooling"]["pooled_only_known"]}
    text = MANUSCRIPT.read_text(encoding="utf-8")
    if (f"{promotions} unresolved-to-supported promotions across {len(affected)} RDP subsets" not in text
            or f"cover {len(queries)} distinct technique queries" not in text):
        raise ValueError("The manuscript's profile-omission counts differ from the reproduced results")


def verify_unit42_alignment_aggregate():
    path = ARTIFACTS.parent / "unit42_holdout_v0.2/alignment_sensitivity_aggregate.json"
    row = json.loads(path.read_bytes())
    matches, shared = row["aligned_action_pairs"], row["shared_action_paths"]
    histogram = row["shared_paths_remaining_after_one_pair_omission"]
    minimum = row["minimum_pairs_to_remove_all_shared_paths"]
    if (sum(histogram.values()) != matches
            or sum((shared - int(left)) * n for left, n in histogram.items()) != 3 * shared
            or any(side["paths_in_alignment"] + side["paths_outside_alignment"] != side["submitted_paths"]
                   or side["paths_in_alignment"] < shared for side in row["returned_path_scope"])):
        raise ValueError("The Unit 42 alignment and path counts do not reconcile")
    known = row["shared_paths_with_matching_known_labels"]
    compatible = row["shared_paths_with_compatible_partial_labels"]
    one_sided = row["shared_paths_with_compatible_labels_and_one_fully_mapped_return"]
    if known != 0 or compatible != one_sided or compatible != shared:
        raise ValueError("Recheck the manuscript's Unit 42 mapping-compatibility result")
    if f"at least {minimum} of {matches} matched action pairs" not in MANUSCRIPT.read_text(encoding="utf-8"):
        raise ValueError("The manuscript's Unit 42 omission count differs from the checked aggregate")


def verify_representation_comparison(comparison, uncertainty, identity):
    counts = comparison["finite"]["counts"]
    text = MANUSCRIPT.read_text(encoding="utf-8")
    added = sum(len(row["answers"]["projection_only"]) for row in comparison["recorded"].values())
    if (f"In {counts['both_required']} of {comparison['finite']['pairs']} edge-subset pairs" not in text
            or f"projection alone adds {added} queries" not in text):
        raise ValueError("The manuscript's crossed comparison differs from its research output")
    headings = ("Both constraints", "Projection alone", "Pooling alone", "Either", "Both removed", "No answer")
    keys = ("coherent", "projection_only", "pooling_only", "either_relaxation", "both_required")
    lines = ["| Group | Queries | " + " | ".join(headings) + " |", "|---|" + "---:|" * 7]
    lines.append("| " + " | ".join(map(str, ("Constructed edge pairs", comparison["finite"]["pairs"],
                                           *(counts[key] for key in keys), counts["no_answer"]))) + " |")
    for group, label, earlier in recorded_cases(uncertainty, identity):
        row = comparison["recorded"][group]
        answers = row["answers"]
        if row["queries"] != earlier["query_count"] or len(answers["coherent"]) != earlier["coherent"]["SUPPORTED"]:
            raise ValueError(f"Known-support count or query universe disagrees for {group}")
        if any(answers[key] for key in ("pooling_only", "either_relaxation", "both_required")):
            raise ValueError(f"Recheck the manuscript's recorded pooling result for {group}")
        cells = (label, f"{row['queries']:,}", *(len(answers[key]) for key in keys), f"{row['no_answer']:,}")
        lines.append("| " + " | ".join(map(str, cells)) + " |")
    verify_marked_table(ARTIFACTS / "README.md", "<!-- representation-comparison:start -->",
                        "<!-- representation-comparison:end -->", "\n".join(lines))


def verify_branching_table():
    result = json.loads((ARTIFACTS / "branching_scaling_results.json").read_bytes())
    for row in result["workloads"] + result["repeat_measurements"]:
        for measure in row["measurements"].values():
            samples = measure["samples_ns"]
            if len(samples) != result["timed_trials_per_operation"] or median(samples) != measure["median_ns"]:
                raise ValueError("A branching benchmark median differs from its recorded samples")
    lines = [
        "| Profiles | Actions per layer | Incompatible joins | Full median (ms) | Compact median (ms) | Full JSON (MB) | Compact JSON (MB) |",
        "|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in result["workloads"]:
        cells = [row["profiles"], row["layer_width"], f"{row['listed_incompatible_joins']:,}"]
        for mode in ("full", "compact"):
            cells.append(f"{row['measurements'][mode + '_comparison']['median_ns'] / 1e6:.2f}")
        for mode in ("full", "compact"):
            cells.append(f"{row['storage']['inputs_and_' + mode + '_answer']['json_bytes'] / 1e6:.3f}")
        lines.append("| " + " | ".join(map(str, cells)) + " |")
    verify_marked_table(ARTIFACTS / "README.md", "<!-- branching-results:start -->",
                        "<!-- branching-results:end -->", "\n".join(lines))


if __name__ == "__main__":
    inputs = ("uncertainty_results.json", "netsupport_identity_results.json", "shared_source_results.json")
    uncertainty, identity, shared_source = (json.loads((ARTIFACTS / name).read_bytes()) for name in inputs)
    verify_table(uncertainty, identity, shared_source)
    verify_abstract(uncertainty, identity)
    verify_branching_table()
    print("Verified the abstract's headline counts, manuscript results table and branching benchmark table.")
