#!/usr/bin/env python3
"""Parse rtl_power CSV sweeps and flag RF power spikes above a median baseline.

Repo: https://github.com/J-Messina-OSINT/distributed-rf-osint
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import statistics
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path


def parse_sweep_file(csv_path: Path) -> list[tuple[str, float, float]]:
    """Return (iso_timestamp, freq_hz, power_db) tuples from an rtl_power CSV."""
    observations: list[tuple[str, float, float]] = []

    with csv_path.open("r", encoding="utf-8", errors="replace", newline="") as handle:
        reader = csv.reader(handle)
        for row in reader:
            if len(row) < 7:
                continue
            try:
                date_str = row[0].strip()
                time_str = row[1].strip()
                ts = datetime.strptime(
                    f"{date_str} {time_str}", "%Y-%m-%d %H:%M:%S"
                ).replace(tzinfo=timezone.utc)
                hz_low = float(row[2].strip())
                hz_step = float(row[4].strip())
            except ValueError:
                continue

            iso_ts = ts.isoformat()
            for idx, raw_db in enumerate(row[6:]):
                try:
                    db_val = float(raw_db.strip())
                except ValueError:
                    continue
                if math.isnan(db_val) or math.isinf(db_val):
                    continue
                freq_hz = round(hz_low + idx * hz_step, 1)
                observations.append((iso_ts, freq_hz, db_val))

    return observations


def collect_csv_paths(target: Path) -> list[Path]:
    if target.is_file():
        return [target]
    if target.is_dir():
        return sorted(target.glob("*.csv"))
    raise FileNotFoundError(f"Path not found: {target}")


def detect_anomalies(
    observations: list[tuple[str, float, float]],
    node_id: str,
    threshold_db: float,
    min_samples: int,
) -> list[dict[str, object]]:
    bins: dict[float, list[float]] = defaultdict(list)
    for _, freq_hz, db_val in observations:
        bins[freq_hz].append(db_val)

    baselines = {
        freq_hz: statistics.median(values)
        for freq_hz, values in bins.items()
        if len(values) >= min_samples
    }

    anomalies: list[dict[str, object]] = []
    for iso_ts, freq_hz, db_val in observations:
        baseline = baselines.get(freq_hz)
        if baseline is None:
            continue
        delta = db_val - baseline
        if delta >= threshold_db:
            anomalies.append(
                {
                    "node": node_id,
                    "timestamp": iso_ts,
                    "freq_hz": freq_hz,
                    "freq_mhz": round(freq_hz / 1_000_000, 6),
                    "power_db": round(db_val, 2),
                    "baseline_db": round(baseline, 2),
                    "delta_db": round(delta, 2),
                }
            )

    anomalies.sort(key=lambda item: (item["timestamp"], -float(item["delta_db"])))
    return anomalies


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Detect RF signal anomalies from rtl_power CSV sweeps."
    )
    parser.add_argument(
        "input_path",
        type=Path,
        help="Path to a single rtl_power CSV file or a node directory of CSVs.",
    )
    parser.add_argument(
        "--node",
        default=None,
        help="Node label for output metadata (defaults to folder or file stem).",
    )
    parser.add_argument(
        "--threshold-db",
        type=float,
        default=10.0,
        help="Minimum dB above median bin baseline to flag (default: 10.0).",
    )
    parser.add_argument(
        "--min-samples",
        type=int,
        default=3,
        help="Minimum observations per frequency bin to build a baseline (default: 3).",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="Optional output path to save anomalies as JSON.",
    )
    args = parser.parse_args()

    try:
        csv_paths = collect_csv_paths(args.input_path)
    except FileNotFoundError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1

    if not csv_paths:
        print(f"[WARN] No CSV files found in {args.input_path}", file=sys.stderr)
        return 0

    node_id = args.node or (
        args.input_path.name if args.input_path.is_dir() else args.input_path.stem
    )

    all_obs: list[tuple[str, float, float]] = []
    for path in csv_paths:
        all_obs.extend(parse_sweep_file(path))

    anomalies = detect_anomalies(
        all_obs,
        node_id=node_id,
        threshold_db=args.threshold_db,
        min_samples=args.min_samples,
    )

    print(
        f"[INFO] Node={node_id} | Files={len(csv_paths)} | "
        f"Observations={len(all_obs)} | Anomalies={len(anomalies)}"
    )
    for hit in anomalies[:25]:
        print(
            f"  {hit['timestamp']} | {hit['freq_mhz']:>10.6f} MHz | "
            f"{hit['power_db']:>6.2f} dB (base {hit['baseline_db']:>6.2f}, "
            f"+{hit['delta_db']:.2f} dB)"
        )
    if len(anomalies) > 25:
        print(f"  ... ({len(anomalies) - 25} more; use --out to export all)")

    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(anomalies, indent=2), encoding="utf-8")
        print(f"[INFO] Wrote JSON report to {args.out}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
