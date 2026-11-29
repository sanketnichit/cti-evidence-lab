"""Measure strict Attack Flow action-field coverage on recorded profiles."""
from __future__ import annotations

import json
from datetime import datetime

from examples.profile_coherence import enumerate_witnesses
from scripts.compare_sequence_profiles import GROUPS, comparison_context


def timestamp(value):
    if value is None:
        return None
    parsed = datetime.fromisoformat(value)
    if parsed.utcoffset() is None:
        raise ValueError("Execution timestamps need a UTC offset")
    return parsed


def coverage(mappings, relations, occurrences):
    records = {row["event_id"]: row for row in occurrences}
    # Only a single technique_id fits in the native structured action field.
    native_mappings = {node: labels if len(labels) == 1 else set() for node, labels in mappings.items()}
    starts = {node: timestamp(records[node].get("execution_start")) for node in mappings}
    ends = {node: timestamp(records[node].get("execution_end")) for node in mappings}
    edges = {(row["source_event"], row["target_event"]) for row in relations}
    timed_edges = {(a, b) for a, b in edges if ends[a] is not None and starts[b] is not None and ends[a] < starts[b]}
    known = enumerate_witnesses(mappings, edges)
    native = enumerate_witnesses(native_mappings, timed_edges)
    return {
        "actions": len(mappings),
        "mapped_actions": sum(bool(labels) for labels in mappings.values()),
        "actions_with_native_technique_id": sum(bool(labels) for labels in native_mappings.values()),
        "recorded_ordering_pairs": len(edges),
        "ordering_pairs_with_native_timestamp_evidence": len(timed_edges),
        "known_witnesses": len(known),
        "known_queries": len({query for _, query in known}),
        "known_witnesses_checkable_from_native_fields": len(native),
    }


def run():
    groups = {}
    for group in GROUPS:
        record, profiles = comparison_context(group)
        groups[group] = {
            name: coverage(mappings, relations, record["occurrences"])
            for name, (mappings, relations) in profiles.items()
        }
    return {
        "design": "strict_native_attack_flow_v4_action_fields_on_recorded_parent_profiles",
        "groups": groups,
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
