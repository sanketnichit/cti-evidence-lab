"""Read-only fidelity checks for original DOT written by the pinned SAGE exporter."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
import hashlib
from itertools import combinations
import json
from pathlib import Path
import re
from time import perf_counter


COLORS = dict(enumerate(("maroon", "orange", "darkgreen", "blue", "magenta", "purple",
                         "brown", "tomato", "turquoise", "skyblue")))
STAMP = "%d/%m/%y, %H:%M:%S"
ARROW = re.compile(r'^"[^"]+" -> "', re.M)
STATEMENT = re.compile(r'^"([^"]+)" -> "([^"]+)"((?:[ \t]*\[[^\]]*\])*)[ \t]*$', re.M)
LABEL_CAP = 2500
EDGE_CAP = 150
PAIR_CAP = 1000


@dataclass(frozen=True)
class Edge:
    source: str
    target: str
    color: str
    start: str
    end: str
    gap: int
    attacker: str | None

    @property
    def signature(self):
        return self.source, self.target, self.color, self.start, self.end, self.gap, self.attacker


def parse_dot(path, victim):
    raw = path.read_text(encoding="utf-8")
    statements = STATEMENT.findall(raw)
    if len(statements) != len(ARROW.findall(raw)) or not raw.rstrip().endswith("}"):
        raise ValueError("Unsupported or truncated native DOT")
    if f'"Victim: {victim}\n' not in raw:
        raise ValueError("DOT victim fails scope check")
    edges, objectives = [], set()
    summary = 0
    for source, target, attrs in statements:
        if not attrs and target.startswith(f"Victim: {victim}\n"):
            objectives.add(source)
            summary += 1
            continue
        color = re.search(r'\bcolor\s*=\s*"?([a-z]+)', attrs)
        # DOT uses raw newlines for regular labels and HTML line breaks for first edges.
        start = re.search(r"start_next: (\d\d/\d\d/\d\d, \d\d:\d\d:\d\d)", attrs)
        end = re.search(r"end_prev: (\d\d/\d\d/\d\d, \d\d:\d\d:\d\d)", attrs)
        gap = re.search(r"gap: (-?\d+)sec", attrs)
        attacker = re.search(r"Attacker: ([^<]+)", attrs)
        if not all((color, start, end, gap)) or color[1] not in COLORS.values():
            raise ValueError("Missing or unsupported metadata on observed edge")
        edges.append(Edge(source, target, color[1], start[1], end[1], int(gap[1]),
                          attacker[1] if attacker else None))
    return edges, objectives, summary


def compatible(left, right, objectives):
    if (left.target in objectives or left.target != right.source or left.color != right.color
            or right.attacker is not None):
        return False
    start = datetime.strptime(left.start, STAMP)
    return (start <= datetime.strptime(right.start, STAMP)
            and start <= datetime.strptime(right.end, STAMP))


def ordered_blocks(edges, objectives):
    def terminated():
        return bool(current) and edges[current[-1]].target in objectives

    blocks, current = [], []
    for i, edge in enumerate(edges):
        start, end = datetime.strptime(edge.start, STAMP), datetime.strptime(edge.end, STAMP)
        if abs((start - end).total_seconds() - edge.gap) > 1:
            return None
        if edge.attacker is not None:
            if current:
                if not terminated():
                    return None
                blocks.append(current)
            current = [i]
        else:
            if not current or not compatible(edges[current[-1]], edge, objectives):
                return None
            current.append(i)
    if current:
        if not terminated():
            return None
        blocks.append(current)
    return blocks


def labels_from_blocks(edges, blocks):
    return [(edges[row[0]].source, *(edges[i].target for i in row)) for row in blocks]


def native_traces(attempts):
    labels, signatures = [], defaultdict(list)
    for team_attacker, paths in attempts.items():
        team, attacker = team_attacker.split("-", 1)
        color = COLORS[int(team[1:])]
        for path in paths:
            attempt = len(labels)
            labels.append(tuple(event["label"] for event in path))
            for i, (left, right) in enumerate(zip(path, path[1:])):
                start = datetime.fromisoformat(right["start"])
                end = datetime.fromisoformat(left["end"])
                edge = Edge(left["label"], right["label"], color, start.strftime(STAMP),
                            end.strftime(STAMP), round((start - end).total_seconds()),
                            attacker if i == 0 else None)
                signatures[edge.signature].append((attempt, i))
    return labels, signatures


def reference_labels(traces, mode):
    if mode == "contiguous":
        return {tuple(seq[i:i + 3]) for seq in traces for i in range(len(seq) - 2)}
    return {tuple(seq[i] for i in indices) for seq in traces
            for indices in combinations(range(len(seq)), 3)}


def exact_membership(traces, query, mode):
    for trace in traces:
        if mode == "contiguous":
            if any(tuple(window) == query for window in zip(trace, trace[1:], trace[2:])):
                return True
        else:
            position = 0
            for item in trace:
                if item == query[position]:
                    position += 1
                    if position == len(query):
                        return True
    return False


def graph_labels(arcs, mode):
    if mode == "subsequence":
        reach = {}
        for node in arcs:
            pending, seen = list(arcs[node]), set()
            while pending:
                nxt = pending.pop()
                if nxt not in seen:
                    seen.add(nxt)
                    pending.extend(arcs.get(nxt, ()))
            reach[node] = seen
        arcs = reach
    return {(a, b, c) for a, middles in arcs.items() for b in middles for c in arcs.get(b, ())}


def ranked_labels(labels):
    return sorted(labels, key=lambda label: (hashlib.sha256(
        json.dumps(label, separators=(",", ":")).encode()).digest(), label))


def edge_truth(first, second):
    possible = {a == b and i + 1 == j for a, i in first for b, j in second
                if (a, i) != (b, j)}
    return next(iter(possible)) if len(possible) == 1 else None


def score(expected, predictions):
    result = Counter(dict.fromkeys((
        "true_support", "false_support", "true_absence", "false_absence",
        "abstain_positive", "abstain_negative", "unknown_reference",
        "assertions_on_unknown_reference"), 0))
    for query, truth in expected.items():
        answer = predictions[query]
        if truth is None:
            result["unknown_reference"] += 1
            result["assertions_on_unknown_reference"] += answer is True
        elif answer is None:
            result["abstain_positive" if truth else "abstain_negative"] += 1
        elif answer:
            result["true_support" if truth else "false_support"] += 1
        else:
            result["false_absence" if truth else "true_absence"] += 1
    n = len(expected)
    answer_count = sum(x is not None for x in predictions.values())
    result["queries"] = n
    result["covered"] = answer_count
    result["coverage"] = answer_count / n if n else None
    resolved_assertions = result["true_support"] + result["false_support"]
    result["false_support_denominator"] = resolved_assertions
    result["false_support_rate"] = result["false_support"] / resolved_assertions if resolved_assertions else None
    positive = result["true_support"] + result["false_absence"] + result["abstain_positive"]
    result["reference_positives"] = positive
    result["positive_recall"] = result["true_support"] / positive if positive else None
    return dict(result)


def force_chains(edges, forced):
    chains = []
    for first in forced:
        chain, visited = [first], {first}
        while chain[-1] in forced and forced[chain[-1]] not in visited:
            chain.append(forced[chain[-1]])
            visited.add(chain[-1])
        chains.append(chain)
    return labels_from_blocks(edges, chains)


def audit_graph(path, reference):
    started = perf_counter()
    edges, objectives, summary = parse_dot(path, reference["victim"])
    if objectives != set(reference["variants"]):
        raise ValueError("Objective variants differ across inputs")
    labels, bindings = native_traces(reference["attempts"])
    observed_counts = Counter(edge.signature for edge in edges)
    reference_counts = Counter({signature: len(ids) for signature, ids in bindings.items()})
    counts_match = observed_counts == reference_counts
    unordered_fingerprint = hashlib.sha256(json.dumps(
        sorted([edge.signature[:-1] + (edge.attacker or "",) for edge in edges]),
        separators=(",", ":"), ensure_ascii=True
    ).encode()).hexdigest()
    result = {
        "observed_edges": len(edges), "excluded_summary_edges": summary,
        "native_attempts": len(labels), "reference_attempt_lengths": [len(t) for t in labels],
        "attempt_counts_by_team_attacker": {k: len(v) for k, v in reference["attempts"].items()},
        "native_edge_metadata_multiset_matches": counts_match,
        "unordered_edge_sha256": unordered_fingerprint,
    }
    if len(edges) > EDGE_CAP:
        return {**result, "excluded": "observed_edge_resource_cap"}
    blocks = ordered_blocks(edges, objectives)
    decoded = None if blocks is None else labels_from_blocks(edges, blocks)
    result["decoded_attempts_match"] = None if decoded is None else Counter(decoded) == Counter(labels)
    native_by_position = {position: signature for signature, positions in bindings.items()
                          for position in positions}
    reference_blocks = Counter(
        tuple(native_by_position[attempt, edge_index] for edge_index in range(len(trace) - 1))
        for attempt, trace in enumerate(labels)
    )
    decoded_blocks = None if blocks is None else Counter(
        tuple(edges[i].signature for i in block) for block in blocks
    )
    result["decoded_attempt_metadata_matches"] = (
        None if decoded_blocks is None else decoded_blocks == reference_blocks
    )
    arcs = defaultdict(set)
    for edge in edges:
        arcs[edge.source].add(edge.target)
    pairs = [(i, j) for i, a in enumerate(edges) for j, b in enumerate(edges)
             if i != j and a.target == b.source]
    compatible_pairs = {(i, j) for i, j in pairs if compatible(edges[i], edges[j], objectives)}
    successors, predecessors = defaultdict(list), defaultdict(list)
    for i, j in sorted(compatible_pairs):
        successors[i].append(j)
        predecessors[j].append(i)
    forced = {i: js[0] for i, js in successors.items()
              if len(js) == 1 and len(predecessors[js[0]]) == 1}
    # Unordered metadata alone should not certify a cycle or an incomplete export.
    if not counts_match:
        forced = {}
    else:
        for i in list(forced):
            seen, current = set(), i
            while current in forced and current not in seen:
                seen.add(current)
                current = forced[current]
            if current in seen:
                forced.pop(i)
    certain = force_chains(edges, forced)
    possible_triples = {(edges[i].source, edges[i].target, edges[j].target)
                        for i, j in compatible_pairs}
    results = {}
    for mode in ("contiguous", "subsequence"):
        observed = reference_labels(labels, mode)
        projected = graph_labels(arcs, mode)
        universe = observed | projected
        selected = ranked_labels(universe)[:LABEL_CAP]
        expected = {q: q in observed for q in selected}
        possible = possible_triples if mode == "contiguous" else projected
        views = {
            "native_reference": expected,
            "unconstrained_graph": {q: q in projected for q in selected},
            "unordered_context": {q: True if exact_membership(certain, q, mode) else
                                  (None if q in possible else False) for q in selected},
            "raw_dot_order": {q: None if decoded is None else exact_membership(decoded, q, mode)
                              for q in selected},
            "exact_attempt_index": {q: exact_membership(labels, q, mode) for q in selected},
        }
        results[mode] = {"candidates": len(universe), "selected": len(selected),
                         "excluded_by_cap": max(0, len(universe) - LABEL_CAP),
                         "reference_label_sha256": hashlib.sha256(json.dumps(
                             sorted(observed), separators=(",", ":")).encode()).hexdigest(),
                         "queries": [{"labels": q, "answers": {name: v[q] for name, v in views.items()}}
                                     for q in selected],
                         "scores": {name: score(expected, answers) for name, answers in views.items()}}
    if len(pairs) > PAIR_CAP:
        results["edge_instances"] = {"excluded": "edge_pair_resource_cap", "candidate_pairs": len(pairs)}
    else:
        expected = {(i, j): edge_truth(bindings[edges[i].signature], bindings[edges[j].signature])
                    if counts_match else None for i, j in pairs}
        positional = set() if blocks is None else {pair for block in blocks for pair in zip(block, block[1:])}
        views = {
            "unconstrained_graph": {p: True for p in pairs},
            "unordered_context": {p: True if forced.get(p[0]) == p[1] else
                                  (None if p in compatible_pairs else False) for p in pairs},
            "raw_dot_order": {p: None if blocks is None else p in positional for p in pairs},
        }
        results["edge_instances"] = {
            "scores": {name: score(expected, answers) for name, answers in views.items()},
            "cross_team_pairs": sum(edges[i].color != edges[j].color for i, j in pairs),
            "compatible_pairs": len(compatible_pairs),
            "queries": [{"statements": p, "reference": expected[p],
                         "answers": {name: v[p] for name, v in views.items()}} for p in pairs],
        }
    return {**result, "metrics": results, "runtime_seconds": perf_counter() - started}


def audit(root):
    output = {"graphs": [], "scopes_without_export": [], "incomplete": []}
    for sidecar in sorted(root.glob("*/attempts.json")):
        refs = json.loads(sidecar.read_text(encoding="utf-8"))
        if not refs:
            output["incomplete"].append({"capture": sidecar.parent.name, "reason": "empty_reference"})
        files = set()
        for entry in refs:
            target = sidecar.parent / "observed" / entry["file"]
            scope = {"capture": sidecar.parent.name, "victim": entry["victim"], "objective": entry["objective"]}
            if not any(entry["attempts"].values()):
                output["scopes_without_export"].append(scope)
                continue
            if not target.is_file():
                output["incomplete"].append({**scope, "reason": "missing_dot"})
                continue
            files.add(target.name)
            try:
                output["graphs"].append({**scope, **audit_graph(target, entry)})
            except ValueError as exc:
                output["incomplete"].append({**scope, "reason": str(exc)})
        for name in sorted({p.name for p in (sidecar.parent / "observed").glob("*.dot")} - files):
            output["incomplete"].append({"capture": sidecar.parent.name, "unmapped_dot": name})
    if not output["graphs"]:
        raise ValueError("No eligible mapped graph exports")
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture_directory", type=Path)
    parser.add_argument("results", type=Path)
    args = parser.parse_args()
    with args.results.open("x", encoding="utf-8") as destination:
        json.dump(audit(args.capture_directory), destination, indent=2, sort_keys=True)
        destination.write("\n")
