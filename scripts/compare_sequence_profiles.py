"""Export and verify a sequence answer across aligned case interpretations."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from examples.netsupport_identity_sensitivity import QUERIES, identity_profiles
from examples.profile_coherence import witness_masks
from examples.profile_conflicts import explain
from examples.profile_uncertainty import STATUSES, compare as compare_uncertainty, labels_for_action
from scripts.audit_rdp_case import digest
from scripts.investigate_sequence import load_case, profile_graph
from src.record_json import load_object, same_record
from src.sequence_investigation import investigate

GROUPS = ("domain-controller", "rdp", "netsupport-identity")
OTHER_PROFILE_RULE = "observed_labels_in_other_profiles"
NETSUPPORT_WITHDRAWAL = "netsupport-b14-withdrawal"
RDP_WITHDRAWAL = "rdp-second-attempt-ordering-withdrawal"
ORDERING_WITHDRAWALS = {
    NETSUPPORT_WITHDRAWAL: ("netsupport-identity", "co_referent_execution", "B14", QUERIES["wmi_identity"]),
    RDP_WITHDRAWAL: ("rdp", "proposed_cleanup_full_edges", "second_attempt_to_removal", ("T1021", "T1021", "T1070")),
}


def other_profile_domains(profiles):
    domains = {}
    for name, (mappings, _) in profiles.items():
        others = [other for other_name, (other, _) in profiles.items() if other_name != name]
        bounds = {}
        for action, known in mappings.items():
            if not known:
                observed = labels_for_action(action, others)
                if observed:
                    bounds[action] = sorted(observed)
        if bounds:
            domains[name] = bounds
    return domains


def compare_completion_rules(group):
    _, profiles = comparison_context(group)
    bounds = other_profile_domains(profiles)
    graphs = [
        (mappings, {(row["source_event"], row["target_event"]) for row in relations})
        for mappings, relations in profiles.values()
    ]
    vocabulary = sorted({label for mappings, _ in graphs for labels in mappings.values() for label in labels})
    return {
        "domains": bounds,
        "open": compare_uncertainty(graphs, vocabulary),
        "bounded": compare_uncertainty(graphs, vocabulary, domains=[bounds.get(name, {}) for name in profiles]),
    }


def compare_query(profiles, query, *, summary_only=False, domains=None):
    query = tuple(query)
    graphs = [(mappings, {(row["source_event"], row["target_event"]) for row in relations})
              for mappings, relations in profiles.values()]
    domains = domains or {}
    results = {name: investigate(mappings, relations, query, summary_only=summary_only,
                                 mapping_domains=domains.get(name))
               for name, (mappings, relations) in profiles.items()}
    vocabulary = set(query)
    completed = [({node: labels or domains.get(name, {}).get(node, vocabulary)
                   for node, labels in mappings.items()}, edges)
                 for name, (mappings, edges) in zip(profiles, graphs)]
    pooled = {}
    for kind, inputs in (("known", graphs), ("possible", completed)):
        candidates = []
        for (path, _), mask in sorted(witness_masks(inputs, query=query).items()):
            item = {"occurrence_ids": list(path), "supporting_profiles": [
                name for i, name in enumerate(profiles) if mask & (1 << i)
            ]}
            if not mask:
                item["conflict"] = explain(inputs, path, query)
            candidates.append(item)
        pooled[kind] = candidates
    return {
        "query": list(query),
        "best_profile_status": max((answer["status"] for answer in results.values()), key=STATUSES.index),
        "pooled_status": STATUSES[2 if pooled["known"] else 1 if pooled["possible"] else 0],
        "profile_order": list(profiles),
        "profile_answers": results,
        "pooled_witnesses": pooled,
    }


def comparison_context(group, case=None):
    if group not in GROUPS:
        raise ValueError("Unknown profile group")
    key = "dfir-netsupport" if group == "netsupport-identity" else group
    if case is None:
        case = load_case(key)
    if group == "netsupport-identity":
        profiles = identity_profiles()
    else:
        profiles = {}
        for row in case["profiles"]:
            if row.get("taxonomy_level", "parent") == "parent":
                _, _, mappings, relations = profile_graph(case, row["name"])
                profiles[row["name"]] = (mappings, relations)
    record = {
        "record_version": "1.0", "profile_group": group, "case_key": key,
        "case_sha256": digest(json.dumps(case, sort_keys=True, separators=(",", ":"))),
        "source": case["source"], "evidence": case["evidence"], "occurrences": case["occurrences"],
        "profile_mappings": {
            name: {node: sorted(labels) for node, labels in mappings.items()}
            for name, (mappings, _) in profiles.items()
        }, "relations": {
            name: relations for name, (_, relations) in profiles.items()
        }, "taxonomy_level": "parent",
        "verification_scope": "Exact recomputation against recorded profiles and declared sensitivity alternatives.",
    }
    return record, profiles


def export(group, query, *, summary_only=False, bound_withheld=False, scenario=None):
    record, profiles = comparison_context(group)
    if scenario is not None:
        if scenario not in ORDERING_WITHDRAWALS or group != ORDERING_WITHDRAWALS[scenario][0]:
            raise ValueError("The withdrawal scenario does not apply to this comparison group")
        _, name, relation_id, _ = ORDERING_WITHDRAWALS[scenario]
        mappings, relations = profiles[name]
        retained = [row for row in relations if row["relation_id"] != relation_id]
        if len(relations) - len(retained) != 1:
            raise ValueError(f"Expected exactly one {relation_id} ordering row in {name}")
        profiles[name] = (mappings, retained)
        record["relations"][name] = retained
        record["scenario"] = {"id": scenario, "profile": name, "withdrawn_relation": relation_id}
    domains = other_profile_domains(profiles) if bound_withheld else None
    if bound_withheld:
        record["completion_rule"] = OTHER_PROFILE_RULE
        record["profile_mapping_domains"] = domains
    record["answer"] = compare_query(profiles, query, summary_only=summary_only, domains=domains)
    if summary_only:
        record["detail"] = "summary"
    return record


def ordering_replay(scenario):
    group, _, _, query = ORDERING_WITHDRAWALS[scenario]
    return export(group, query, summary_only=True, scenario=scenario)


def verify(value):
    if not isinstance(value, dict):
        raise ValueError("Expected a profile comparison object")
    group, answer = value.get("profile_group"), value.get("answer")
    if not isinstance(group, str) or not isinstance(answer, dict):
        raise ValueError("Expected a profile comparison with profile group and answer")
    query = answer.get("query")
    if not isinstance(query, list):
        raise ValueError("Expected the exported query as an array")
    scenario = value.get("scenario")
    if scenario is not None and (not isinstance(scenario, dict) or not isinstance(scenario.get("id"), str)):
        raise ValueError("Invalid comparison scenario")
    expected = export(group, query, summary_only=value.get("detail") == "summary",
                      bound_withheld=value.get("completion_rule") == OTHER_PROFILE_RULE,
                      scenario=scenario["id"] if scenario else None)
    if not same_record(value, expected):
        raise ValueError("Comparison differs from recomputation")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--query", nargs=3)
    mode.add_argument("--verify", type=Path)
    parser.add_argument("--group", choices=GROUPS)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--summary-only", action="store_true", help="Count per-profile details without listing them")
    parser.add_argument("--bound-withheld", action="store_true",
                        help="Bound withheld actions by known labels for the same ID in other profiles")
    parser.add_argument("--scenario", choices=ORDERING_WITHDRAWALS, help="Apply a controlled ordering withdrawal")
    args = parser.parse_args()
    if args.verify:
        if args.group or args.output or args.summary_only or args.bound_withheld or args.scenario:
            parser.error("--verify uses only the exported record")
        try:
            verify(load_object(args.verify.read_bytes()))
        except (OSError, ValueError) as error:
            parser.exit(1, f"Profile comparison verification failed: {error}\n")
        print("Verified the profile comparison.")
        return
    if not args.group:
        parser.error("--query requires --group")
    if args.scenario and args.group != ORDERING_WITHDRAWALS[args.scenario][0]:
        parser.error(f"--scenario requires --group {ORDERING_WITHDRAWALS[args.scenario][0]}")
    output = json.dumps(export(args.group, args.query, summary_only=args.summary_only,
                               bound_withheld=args.bound_withheld, scenario=args.scenario), indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output, encoding="utf-8", newline="\n")
    else:
        print(output, end="")


if __name__ == "__main__":
    main()
