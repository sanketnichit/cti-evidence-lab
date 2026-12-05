"""Trace numerical claims in selected manuscript paragraphs to research outputs."""

import argparse
import hashlib
import json
import re
from decimal import Decimal
from pathlib import Path

from examples.profile_coherence_summary import ARTIFACTS, MANUSCRIPT, ROOT

NUMBER = re.compile(r"\b\d[\d,]*(?:\.\d+)?\b")
LINK_DESTINATION = re.compile(r"\]\([^)]+\)")
UNRESOLVED = "NOT_SUPPORTED -> UNRESOLVED_MAPPING"
SUPPORTED = "NOT_SUPPORTED -> SUPPORTED"
RESOLVED = "UNRESOLVED_MAPPING -> SUPPORTED"


def verify_counts(results, manuscript=MANUSCRIPT):
    raw = manuscript.read_bytes()
    paragraphs = raw.decode("utf-8").splitlines()
    checks = []
    checksums = {}

    def archive_path(filename):
        if isinstance(filename, Path):
            return "cti-evidence-lab/" + filename.relative_to(ROOT).as_posix()
        return "generated/" + filename

    def read(filename):
        data = (filename if isinstance(filename, Path) else results / filename).read_bytes()
        checksums[archive_path(filename)] = hashlib.sha256(data).hexdigest()
        return json.loads(data)

    def check(prefix, values, *evidence):
        matches = [line for line in paragraphs if line.startswith(prefix)]
        if len(matches) != 1:
            raise ValueError(f"Expected one manuscript paragraph beginning {prefix!r}")
        text = LINK_DESTINATION.sub("]", matches[0])
        reported = [Decimal(value.replace(",", "")) for value in NUMBER.findall(text)]
        if reported != [Decimal(str(value)) for value in values]:
            raise ValueError(f"{prefix}: manuscript counts {list(map(str, reported))} differ from {values}")
        checks.append({"paragraph_begins": prefix, "evidence": [archive_path(name) for name in evidence],
                       "numbers": values})

    uncertainty_name = "profile_uncertainty.json"
    conflict_name = "profile_conflicts.json"
    finite = read(uncertainty_name)["finite"]
    conflicts = read(conflict_name)
    check("Direct enumeration verifies support masks",
          [finite["profile_pairs"], finite["query_instances"],
           *(finite["promotions"][key] for key in (UNRESOLVED, SUPPORTED, RESOLVED)),
           sum(conflicts["finite_minimum_size_counts"].values())], uncertainty_name, conflict_name)
    check("An exhaustive assignment of nonempty profile support sets",
          [conflicts["support_patterns"][str(n)]["incompatible_patterns_accepted_by_pairwise_check"]
           for n in (3, 4, 5)], conflict_name)

    attack_flow = "attack_flow_coverage.json"
    profiles = [profile for group in read(attack_flow)["groups"].values() for profile in group.values()]
    if any(row[key] for row in profiles for key in ("ordering_pairs_with_native_timestamp_evidence",
                                                  "known_witnesses_checkable_from_native_fields")):
        raise ValueError("Recheck the manuscript's Attack Flow coverage conclusion")
    check("Across the ten supplied parent-level profiles",
          [sum(row[key] for row in profiles)
           for key in ("actions_with_native_technique_id", "recorded_ordering_pairs", "known_witnesses")], attack_flow)

    evidence_name = "ordering_evidence_sensitivity.json"
    sweep = read(evidence_name)
    sweep_profiles = [profile for group in sweep.values() for profile in group.values()]
    evaluated = [row for row in sweep_profiles if row["status"] == "ASSESSED"]
    supported = sum(row["supported_queries"] for row in evaluated)
    if supported != sum(len(row["single_row"]["fragile_supported_queries"]) for row in evaluated):
        raise ValueError("Not every supported instance in the ordering sweep is fragile")

    def maximum_loss(rows):
        return max(row["unresolved_to_unsupported"] for row in rows.values())

    def first_citation(profile):
        return profile["source_unit"]["interventions"]

    def last_citation(profile):
        return {**first_citation(profile), **profile["last_citation_overrides"]}

    netsupport = sweep["dfir-netsupport"]["recorded_parent_profile"]
    cisa = sweep["cisa-federal-agency"]["recorded_parent_profile"]
    check("The ordering sweep includes",
          [len(sweep_profiles), supported, maximum_loss(netsupport["single_row"]["interventions"]),
           netsupport["unresolved_queries"], maximum_loss(first_citation(netsupport))], evidence_name)
    check("Allowing a row to survive while any cited unit remains",
          [maximum_loss(last_citation(netsupport)), maximum_loss(first_citation(cisa)),
           maximum_loss(last_citation(cisa))], evidence_name)

    alignment_name = "profile_alignment_stress.json"
    align = list(read(alignment_name).values())

    def alignment_counts(section, keys, subset=None):
        rows = [group[section][subset] if subset else group["interventions"][section]["counts"] for group in align]
        return [sum(row.get(key, 0) for row in rows) for key in keys]

    check("Assigning a fresh ID to one shared action",
          alignment_counts("detach", ("with_pooled_only_known", "interventions")) +
          alignment_counts("swap", ("with_status_promotion", "interventions")), alignment_name)
    check("Among the 28 swaps",
          alignment_counts("swap_subsets", ("interventions", "with_pooled_only_known", "with_status_promotion"),
                           "same_known_mapping"), alignment_name)

    mapping_name = "profile_mapping_stress.json"
    mapping = read(mapping_name)
    rows = [group["counts"] for group in mapping.values()]
    check("Replacing one known mapping in one profile",
          [sum(row[key] for row in rows)
           for key in ("with_pooled_only_witness", "substitutions", "with_pooled_only_query")], mapping_name)
    withdrawals = [group["mapping_withdrawals"] for group in mapping.values()]
    check("Withholding a known mapping produced",
          [sum(row["counts"][k] for row in withdrawals) for k in ("with_promotions", "withdrawals")] +
          [sum(row["promotion_instances"].get(k, 0) for row in withdrawals) for k in (UNRESOLVED, RESOLVED)],
          mapping_name)
    bounds = [row["other_profile_bounds"] for row in withdrawals]
    if any(row["bounds_excluding_original"] or row["promotion_instances"].get(UNRESOLVED) for row in bounds):
        raise ValueError("Recheck the manuscript's result for bounds from other profiles")
    check("Bounding each newly withheld action",
          [sum(row["promotion_instances"].get(UNRESOLVED, 0) for row in withdrawals),
           sum(row["promotion_instances"].get(RESOLVED, 0) for row in bounds),
           sum(row["scenarios_with_a_bound"] for row in bounds)], mapping_name)
    incomplete = {group: row["mapping_withdrawals"]["incomplete_singleton_bounds"]["counts"]
                  for group, row in mapping.items()}
    totals = [sum(row[k] for row in incomplete.values())
              for k in ("interventions", "with_profile_loss", "with_group_loss")]
    check("To test an incomplete bound", [*totals, incomplete["netsupport-identity"]["with_group_loss"]],
          mapping_name)

    branching_source = ARTIFACTS / "branching_scaling_results.json"
    workload = next(row for row in read(branching_source)["workloads"] if row["layer_width"] == 12)
    width = workload["layer_width"]
    if workload["focused_witness_entries"] != width ** 3 * workload["profiles"]:
        raise ValueError("The recorded branching witnesses disagree with the layer design")
    modes = ("full", "compact")
    check("With two profiles, three layers",
          [width, width ** 3, workload["listed_incompatible_joins"],
           *(f"{workload['measurements'][mode + '_comparison']['median_ns'] / 1e6:.1f}" for mode in modes),
           f"{workload['storage']['inputs_and_full_answer']['json_bytes'] / 1e6:.1f}",
           f"{workload['storage']['inputs_and_compact_answer']['json_bytes'] / 1e6:.2f}"], branching_source)

    return {"manuscript_sha256": hashlib.sha256(raw).hexdigest(), "evidence_sha256": checksums, "checks": checks}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path, help="Directory of reproduced JSON results")
    args = parser.parse_args()
    print(json.dumps(verify_counts(args.results), indent=2))
