"""Run the upstream IOC component without importing a model or fetching a corpus."""
import argparse
from importlib.metadata import distributions
from pathlib import Path
import sys
from time import perf_counter

from compare import dump, fixtures, narrative, sha


def run(repository, dependencies, output):
    component = repository / "Entity-Extraction" / "IOC-Finder"
    sys.path[:0] = [str(component), str(dependencies)]
    from ioc_finder import find_iocs, parse_enterprise_attack_techniques

    inputs = [(case["id"], " ".join(narrative(case))) for case in fixtures()]
    inputs += [
        ("mixed-case", "T1059.001 then T1059.001 and t1059.001"),
        ("published-example-paraphrase", "APT29 used 7-Zip to decode Raindrop."),
    ]
    outcomes = []
    for name, text in inputs:
        start = perf_counter()
        ids, positions = parse_enterprise_attack_techniques(text)
        row = dict(id=name, input_sha256=sha(text.encode()), technique_ids=sorted(ids),
                   technique_positions=positions, native_output=None, full_component_error=None)
        try:
            ids_by_kind, positions_by_kind = find_iocs(text)
            row["native_output"] = dict(values=ids_by_kind, positions=positions_by_kind)
        except Exception as error:
            row["full_component_error"] = f"{type(error).__name__}: {error}"
        row["seconds"] = perf_counter() - start
        outcomes.append(row)
    evidence = dict(python=sys.version.split()[0],
                    packages={d.metadata["Name"]:d.version for d in distributions(path=[str(dependencies)])},
                    upstream_files={p.name:sha(p.read_bytes()) for p in (component/"ioc_finder").glob("*.py")},
                    cases=outcomes)
    with output.open("xb") as handle:
        handle.write(dump(evidence))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repository", type=Path)
    parser.add_argument("dependencies", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    run(args.repository.resolve(), args.dependencies.resolve(), args.output)
