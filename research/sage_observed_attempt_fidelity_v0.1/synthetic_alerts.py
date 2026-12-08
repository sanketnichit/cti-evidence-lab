"""Create deterministic historical-format synthetic alert records, with no traffic."""

import argparse
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import sys


def write_alerts(source, output):
    sys.path.insert(0, str(source.resolve()))
    from signatures.alert_signatures import usual_mapping
    from signatures.attack_stages import MicroAttackStage as Stage

    stages = (Stage.SERVICE_DISC, Stage.ARBITRARY_CODE_EXE, Stage.DATA_EXFILTRATION,
              Stage.PRIV_ESC)
    signatures = {stage: min(key for key, value in usual_mapping.items() if value == stage)
                  for stage in stages if stage in usual_mapping.values()}
    if stages[-1] not in signatures:
        stages = (*stages[:3], Stage.ROOT_PRIV_ESC)
        signatures[stages[-1]] = min(key for key, value in usual_mapping.items()
                                      if value == stages[-1])
    epoch = datetime(2020, 1, 1, tzinfo=timezone.utc)
    output.mkdir()
    for team in range(2):
        alerts = []
        for stream in range(6):
            for attempt in range(2):
                middle = stages[1 if (team + stream + attempt) % 2 == 0 else 3]
                trace = (stages[0], middle, stages[2])
                for index, stage in enumerate(trace):
                    for burst in range(3):
                        offset = 120 + attempt * 1200 + 300 * index + 3 * burst
                        stamp = epoch + timedelta(seconds=offset, milliseconds=stream + 10 * team)
                        alerts.append({
                            "event_type": "alert",
                            "timestamp": stamp.strftime("%Y-%m-%dT%H:%M:%S.%f%z"),
                            "src_ip": f"198.51.100.{1 + 8 * team + stream}",
                            "dest_ip": "192.0.2.1",
                            "src_port": 50000 + stream,
                            "dest_port": 80,
                            "alert": {"signature": signatures[stage], "category": "Constructed"},
                        })
        alerts.sort(key=lambda record: record["timestamp"], reverse=True)
        (output / f"constructed-team-{team}.json").write_text(
            json.dumps(alerts, indent=2) + "\n", encoding="ascii"
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    write_alerts(args.source, args.output)
