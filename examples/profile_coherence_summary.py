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
