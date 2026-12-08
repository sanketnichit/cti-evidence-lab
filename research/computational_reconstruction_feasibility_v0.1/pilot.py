"""Prepare and run the small MAVEN-ERE observation-loss evaluation."""

import argparse
from collections import Counter
from dataclasses import replace
import hashlib
from itertools import combinations, permutations
import json
from pathlib import Path
import platform
import statistics
import time

from model import Observation, enumerate_worlds, solve_smt, truth, world_fits

HERE = Path(__file__).resolve().parent
SEED = "CTI-RECOVERY-B04-MAVEN-20261208"
DATA_SHA = "6faea0e4e16b4a2d5d9631e09ef6e1c6bac6e3f912490bfc48eeaceaf98c6153"
FROZEN = ("BENCHMARK_PROTOCOL.md", "FORMAL_PROBLEM_SPECIFICATION.md",
          "BASELINE_SPECIFICATION.md", "FEASIBILITY_GATE.md")


def digest(*fields):
    return hashlib.sha256("|".join(map(str, (SEED, *fields))).encode()).hexdigest()


def read_cases(path):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != DATA_SHA:
            raise ValueError("MAVEN-ERE validation SHA-256 mismatch")
        stream.seek(0)
        counts = Counter()
        eligible = {"repeated_type": [], "distinct_types": []}
        seen = set()
        for line in stream:
            doc = json.loads(line)
            name = doc["id"]
            if name in seen:
                raise ValueError("duplicate document ID")
            seen.add(name)
            counts["documents"] += 1
            counts["mentions"] += sum(len(event["mention"]) for event in doc["events"])
            counts["temporal_rows"] += sum(map(len, doc["temporal_relations"].values()))
            mentions = sorted((m["sent_id"], *m["offset"], m["id"], e["type"], e["id"])
                              for e in doc["events"] for m in e["mention"])
            sample = mentions[:7]
            for sent, start, end, _, _, _ in sample:
                if not 0 <= sent < len(doc["tokens"]) or not 0 <= start < end <= len(doc["tokens"][sent]):
                    raise ValueError("invalid token locator")
            types = tuple(row[4] for row in sample)
            cluster_ids = tuple(row[5] for row in sample)
            ids = {e: i for i, e in enumerate(dict.fromkeys(cluster_ids))}
            gold = tuple(ids[e] for e in cluster_ids)
            by_event = {e: [i for i, k in enumerate(cluster_ids) if e == k] for e in ids}
            edges = {(u, v) for u, v in doc["temporal_relations"]["BEFORE"] if u in ids and v in ids}
            kept = sorted(edges, key=lambda edge: digest("row", name, *edge))[:7]
            mentions_for_edges = [
                (rid,
                 (min(by_event[u], key=lambda k: digest("anchor-left", name, rid, k)),),
                 (min(by_event[v], key=lambda k: digest("anchor-right", name, rid, k)),))
                for rid, (u, v) in enumerate(kept)
            ]
            candidates = [tuple((i[0], j[0])) for i, j in permutations(mentions_for_edges, 2)
                          if types[i[2][0]] == types[j[1][0]]]
            if len(types) < 3 or not candidates:
                continue
            probes = tuple(sorted(candidates, key=lambda p: digest("probe", name, *p))[:6])
            pairs = sorted(((i, j) for i, j in combinations(range(len(types)), 2) if types[i] == types[j]),
                           key=lambda p: digest("identity", name, *p))
            source_rows = tuple(mentions_for_edges)
            case = {
                "key": digest("document", name), "types": types, "rows": source_rows,
                "probes": probes, "pairs": tuple(pairs), "gold": gold,
                "removed": sorted(range(len(kept)), key=lambda k: digest("drop", name, k))[:max(1, len(kept)//3)],
            }
            eligible["repeated_type" if pairs else "distinct_types"].append(case)
    return dict(counts), eligible


def freeze(census, eligible):
    rows = []
    for stratum, cases in eligible.items():
        ranks = sorted(cases, key=lambda c: c["key"])
        for i, case in enumerate(ranks[:11]):
            # Freeze local observable row/query membership without exporting source data.
            design = (case["types"], case["rows"], case["probes"], case["pairs"], case["removed"])
            rows.append({
                "case_sha256": case["key"], "partition": "development" if i < 3 else "evaluation",
                "stratum": stratum, "design_sha256": hashlib.sha256(json.dumps(design).encode()).hexdigest(),
            })
    return {
        "seed": SEED, "dataset_sha256": DATA_SHA, "dataset_inventory": census,
        "eligible": {key: len(value) for key, value in eligible.items()},
        "method_files_sha256": {name: hashlib.sha256((HERE/name).read_bytes()).hexdigest() for name in FROZEN},
        "cases": rows,
    }


def inputs(case):
    types, rows, gold = case["types"], case["rows"], case["gold"]
    hints = tuple((i, j, gold[i] == gold[j]) for i, j in case["pairs"])
    base = Observation(types, rows, hints[:len(hints)//2])
    domain = {kind: tuple(i for i, t in enumerate(types) if t == kind) for kind in set(types)}
    projections = tuple((r, domain[types[u[0]]], domain[types[v[0]]]) for r, u, v in rows)
    variants = {
        "full": replace(base, hints=hints),
        "half_identity": base,
        "identity_mask": replace(base, hints=()),
        "type_projection": Observation(types, projections),
        "temporal_removal": replace(base, rows=tuple(row for row in rows if row[0] not in case["removed"])),
    }
    merged = case["pairs"][0] if case["pairs"] else ()
    if merged:
        variants["entity_merge"] = replace(base, rows=tuple(
            (rid, merged if left[0] in merged else left, merged if right[0] in merged else right)
            for rid, left, right in rows))
    else:
        variants["entity_merge"] = None
    rid, left, right = rows[case["removed"][0]]
    variants["corruption"] = replace(base, rows=rows + ((len(rows), right, left),))
    return variants


def evaluate_case(case, mode, observation):
    if observation is None:
        return {"status": "inapplicable", "assigned": len(case["probes"])}
    anchors = {row: (left, right) for row, left, right in observation.rows}
    probes = [p for p in case["probes"] if all(r in anchors for r in p)]
    clock = time.perf_counter()
    reference = enumerate_worlds(observation, probes)
    enum_s = time.perf_counter() - clock
    clock = time.perf_counter()
    smt = solve_smt(observation, probes)
    smt_s = time.perf_counter() - clock
    if (reference["base"] != "unknown" and smt["base"] != "unknown" and
            reference["base"] != smt["base"]):
        raise ValueError("complete solvers disagree on consistency")
    if smt["base"] == "sat" and smt["min_blocks"] is not None and reference["base"] == "sat":
        if smt["min_blocks"] != reference["min_blocks"]:
            raise ValueError("complete solvers disagree on minimum slots")
    # Gold is accessed here only, after both methods have returned.
    gold = case["gold"]
    wired = {rid: (gold[left[0]], gold[right[0]]) for rid, left, right in case["rows"]}
    if mode == "corruption":
        rr = case["removed"][0]
        wired[len(case["rows"])] = wired[rr][::-1]
    retained = {row: wired[row] for row in anchors}
    gold_valid = world_fits(observation, gold, retained)
    indexed = {}
    for i, probe in enumerate(probes):
        all_worlds, min_worlds = smt["all"][i], smt["min"][i]
        oracle, optimal_oracle = reference["all"][i], reference["min"][i]
        for lhs, rhs in ((all_worlds, oracle), (min_worlds, optimal_oracle)):
            if "unknown" not in (lhs, rhs) and lhs != rhs:
                raise ValueError("complete decisions disagree")
        joined = observation.types[anchors[probe[0]][1][0]] == observation.types[anchors[probe[1]][0][0]]
        indexed[probe] = {
            "all_worlds": all_worlds, "minimum": min_worlds,
            "oracle_all": oracle, "oracle_minimum": optimal_oracle,
            "projected": "asserted" if joined else "excluded",
            "free": "ambiguous" if joined else "excluded",
            "reference_binding": truth(retained, probe) if gold_valid else None,
        }
    outputs = []
    for probe in case["probes"]:
        outputs.append({
            "rows": probe, **indexed.get(probe, dict.fromkeys(
                ("all_worlds", "minimum", "oracle_all", "oracle_minimum", "projected", "free"), "missing_target")),
        })
    return {
        "status": smt["base"], "gold_binding_feasible": gold_valid, "assigned": len(outputs),
        "partitions": reference["partitions"], "enumerated_bindings": reference["tried"],
        "blocks_minimum": smt["min_blocks"], "enumeration_seconds": enum_s,
        "smt_seconds": smt_s, "probes": outputs,
    }


def summarize(cases):
    groups = {}
    for case in cases:
        for condition, outcome in case["conditions"].items():
            key = (case["partition"], condition)
            group = groups.setdefault(key, {"counts": Counter(), "decisions": {
                name: Counter() for name in ("all_worlds", "minimum", "projected", "free", "oracle_all", "oracle_minimum")}})
            count = group["counts"]
            count["instances"] += 1
            count["assigned"] += outcome["assigned"]
            count[f'base_{outcome["status"]}'] += 1
            count["gold_binding_feasible"] += outcome.get("gold_binding_feasible", False)
            count["nonunique_partition"] += (outcome.get("partitions") or 0) > 1
            for row in outcome.get("probes", []):
                gold = row.get("reference_binding")
                if gold is not None:
                    count["reference_positive" if gold else "reference_negative"] += 1
                count["certified_despite_nonunique"] += bool(
                    (outcome.get("partitions") or 0) > 1 and row["all_worlds"] in ("necessary", "excluded"))
                count["minimum_excludes_possible"] += row["all_worlds"] == "ambiguous" and row["minimum"] == "excluded"
                count["minimum_asserts_necessary"] += row["all_worlds"] == "ambiguous" and row["minimum"] == "necessary"
                for label, table in group["decisions"].items():
                    value = row[label]
                    table[value] += 1
                    if gold is not None and value in ("necessary", "asserted", "excluded"):
                        table["against_reference" if ((value != "excluded") != gold) else "agrees_with_reference"] += 1
                    if gold is True:
                        table["positive_reference_confirmed" if value in ("necessary", "asserted") else
                              "positive_reference_retained_possible" if value == "ambiguous" else
                              "positive_reference_excluded_or_abstained"] += 1
    return {f"{split}/{condition}": data for (split, condition), data in groups.items()}


def aggregate_output(result):
    """Produce a shareable summary without document-level outcome records."""
    samples = {}
    for case in result["cases"]:
        for label, outcome in case["conditions"].items():
            if "smt_seconds" in outcome:
                samples.setdefault(f'{case["partition"]}/{label}', []).append(outcome)
    timing = {
        key: {
            method: {"median_seconds": statistics.median(row[method] for row in values),
                     "max_seconds": max(row[method] for row in values)}
            for method in ("enumeration_seconds", "smt_seconds")
        }
        for key, values in samples.items()
    }
    return {key: value for key, value in result.items() if key != "cases"} | {"timing": timing}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--freeze", action="store_true", help="write the selection lock without solving")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--aggregate", action="store_true", help="write aggregate results only")
    args = parser.parse_args()
    inventory, candidates = read_cases(args.data)
    lock = freeze(inventory, candidates)
    path = HERE / "SPLIT_LOCK.json"
    if args.freeze:
        with path.open("x", encoding="utf-8", newline="\n") as stream:
            json.dump(lock, stream, indent=2)
            stream.write("\n")
        print(lock["eligible"], Counter(row["partition"] for row in lock["cases"]))
        return
    if not args.output:
        parser.error("--output is required outside freeze mode")
    if json.loads(path.read_text()) != lock:
        raise ValueError("the current data/design do not reproduce the frozen selection")
    import z3
    by_key = {c["key"]: c for population in candidates.values() for c in population}
    rows = []
    for entry in lock["cases"]:
        case = by_key[entry["case_sha256"]]
        row = dict(entry)
        row["conditions"] = {mode: evaluate_case(case, mode, observed) for mode, observed in inputs(case).items()}
        rows.append(row)
    result = {
        "scope": "general-domain controlled annotation loss, not a CTI source evaluation",
        "lock_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "versions": {"python": platform.python_version(), "z3": z3.get_version_string(), "os": platform.platform()},
        "results": summarize(rows), "cases": rows,
    }
    output = aggregate_output(result) if args.aggregate else result
    args.output.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"Evaluated {len(rows)} documents.")


if __name__ == "__main__":
    main()
