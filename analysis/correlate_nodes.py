#!/usr/bin/env python3
"""Correlate RF anomaly JSON reports across multiple distributed nodes.

Repo: https://github.com/J-Messina-OSINT/distributed-rf-osint
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path


def load_reports(paths: list[Path]) -> list[dict[str, object]]:
    events: list[dict[str, object]] = []
    for path in paths:
        if not path.is_file():
            print(f"[WARN] Skipping missing file: {path}", file=sys.stderr)
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, list):
            for entry in data:
                entry["_dt"] = datetime.fromisoformat(str(entry["timestamp"]))
                events.append(entry)
    return events


def correlate_events(
    events: list[dict[str, object]],
    freq_tol_hz: float,
    time_tol_sec: float,
) -> list[dict[str, object]]:
    correlations: list[dict[str, object]] = []
    seen_pairs: set[tuple[int, int]] = set()

    for i, evt_a in enumerate(events):
        for j in range(i + 1, len(events)):
            evt_b = events[j]
            if evt_a["node"] == evt_b["node"]:
                continue

            freq_diff = abs(float(evt_a["freq_hz"]) - float(evt_b["freq_hz"]))
            if freq_diff > freq_tol_hz:
                continue

            time_diff = abs((evt_a["_dt"] - evt_b["_dt"]).total_seconds())
            if time_diff > time_tol_sec:
                continue

            pair_key = (i, j)
            if pair_key in seen_pairs:
                continue
            seen_pairs.add(pair_key)

            correlations.append(
                {
                    "node_a": evt_a["node"],
                    "node_b": evt_b["node"],
                    "timestamp_a": evt_a["timestamp"],
                    "timestamp_b": evt_b["timestamp"],
                    "time_diff_sec": round(time_diff, 1),
                    "freq_a_mhz": evt_a["freq_mhz"],
                    "freq_b_mhz": evt_b["freq_mhz"],
                    "freq_diff_khz": round(freq_diff / 1000.0, 3),
                    "delta_a_db": evt_a["delta_db"],
                    "delta_b_db": evt_b["delta_db"],
                }
            )

    correlations.sort(key=lambda item: (item["timestamp_a"], item["freq_a_mhz"]))
    return correlations


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Correlate RF anomalies across multiple node JSON reports."
    )
    parser.add_argument(
        "reports",
        nargs="+",
        type=Path,
        help="Two or more JSON files produced by baseline_anomaly.py.",
    )
    parser.add_argument(
        "--freq-tol-khz",
        type=float,
        default=25.0,
        help="Maximum frequency difference in kHz to count as a match (default: 25.0).",
    )
    parser.add_argument(
        "--time-tol-sec",
        type=float,
        default=60.0,
        help="Maximum timestamp offset in seconds to count as a match (default: 60.0).",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="Optional output path to save correlated matches as JSON.",
    )
    args = parser.parse_args()

    events = load_reports(args.reports)
    nodes = sorted({str(e["node"]) for e in events})
    if len(nodes) < 2:
        print(
            "[WARN] Need anomaly reports from at least two distinct nodes to correlate.",
            file=sys.stderr,
        )
        return 0

    matches = correlate_events(
        events,
        freq_tol_hz=args.freq_tol_khz * 1000.0,
        time_tol_sec=args.time_tol_sec,
    )

    print(
        f"[INFO] Loaded {len(events)} anomalies across {len(nodes)} nodes "
        f"({', '.join(nodes)}) | Correlated Matches={len(matches)}"
    )
    for match in matches[:25]:
        print(
            f"  {match['timestamp_a']} | {match['node_a']} <-> {match['node_b']} | "
            f"{match['freq_a_mhz']:.6f} MHz (df={match['freq_diff_khz']} kHz, "
            f"dt={match['time_diff_sec']}s) | "
            f"+{match['delta_a_db']} dB / +{match['delta_b_db']} dB"
        )

    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(matches, indent=2), encoding="utf-8")
        print(f"[INFO] Wrote correlated report to {args.out}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
