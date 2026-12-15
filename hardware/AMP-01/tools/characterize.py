"""Offline AMP-01 P0 calculations. No hardware I/O. Times are in microseconds."""
import argparse
import csv
import json
import math
from pathlib import Path


def reference():
    # SLAR129A / SLAR130A and alternate R32 from SLOU441 table 8.
    # This first-order bound excludes the opposing internal MR pull-up.
    decay = math.log(1 / 0.3)
    rows = {}
    for r32 in (9100, 12000):
        def voltage(tol):
            top = r32 * (1 - tol)
            bottom = 3300 * (1 + tol)
            return 15 * bottom / (top + bottom)

        vdd = voltage(0)
        rth = r32 * 3300 / (r32 + 3300)
        rows[r32] = dict(unloaded_V=vdd, min_V=voltage(-0.01), max_V=voltage(0.01),
                         Rth_ohm=rth, MR_low_max_V=0.3*vdd, MR_high_min_V=0.7*vdd,
                         MR_current_at_100ns_per_V_A=100e-9/100e-9)
    return dict(R57_C82_to_0p3_us=[100 * decay * r * c for r, c in
                                  [(0.99, 0.9), (1, 1), (1.01, 1.1)]],
                U7_at_15V_ideal=rows)


def required_storage(power_W, efficiency, high_V, low_V, retained_fraction, seconds):
    """Ideal constant-power converter lower bound. Use post-loss voltage limits."""
    if not all(math.isfinite(v) and v > 0 for v in
               [power_W, efficiency, high_V, low_V, retained_fraction, seconds]):
        raise ValueError("positive finite inputs required")
    if low_V >= high_V or max(efficiency, retained_fraction) > 1:
        raise ValueError("check voltage limits and fractions")
    return 2 * power_W * seconds / (efficiency * retained_fraction * (high_V**2 - low_V**2))


def samples(path, columns):
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or len(set(reader.fieldnames)) != len(reader.fieldnames):
            raise ValueError("missing or duplicate column names")
        if not set(columns) <= set(reader.fieldnames):
            raise ValueError("required columns: " + ", ".join(columns))
        last = None
        for n, row in enumerate(reader, 2):
            if None in row or None in row.values():
                raise ValueError(f"bad field count on line {n}")
            data = {k: float(row[k]) for k in columns}
            if not all(map(math.isfinite, data.values())):
                raise ValueError(f"non-finite sample on line {n}")
            if last is not None and data["time_us"] <= last:
                raise ValueError("timestamps must increase strictly")
            last = data["time_us"]
            yield data


def transient(path, load, level):
    """Use prefiltered, DC-coupled differential volts. Linear between samples."""
    if not all(math.isfinite(v) and v > 0 for v in [load, level]):
        raise ValueError("positive finite load and measurement level required")
    start = previous = None
    area = energy = duration = peak = max_gap = 0.
    for row in samples(path, ("time_us", "v_diff_v")):
        t, v = row["time_us"], row["v_diff_v"]
        if abs(v) > abs(peak):
            peak = v
        if previous is None:
            start = t
        else:
            dt = t - previous
            max_gap = max(dt, max_gap)
            area += dt * (v + old) / 2
            energy += dt * (v*v + v*old + old*old) / 3
            # Fraction of each interval outside the symmetric measurement band.
            lo, hi = sorted((old, v))
            if hi == lo:
                duration += dt if abs(v) > level else 0
            else:
                inside = max(0., min(level, hi) - max(-level, lo))
                duration += dt * (1 - inside / (hi - lo))
        previous, old = t, v
    if previous == start:
        raise ValueError("at least two samples required")
    return dict(signed_peak_V=peak, mean_V=area/(previous-start), energy_J=energy*1e-6/load,
                total_above_level_us=duration, window_us=previous-start, max_gap_us=max_gap)


def bracket(path, uncertainty, guard, flags):
    """Bracket event edges. Require one annotated collapse per capture."""
    if not all(math.isfinite(v) and v >= 0 for v in [uncertainty, guard]):
        raise ValueError("finite nonnegative time allowances required")
    edges = {}
    prev = None
    for row in samples(path, ("time_us", *flags)):
        t = row["time_us"]
        for key, active in flags.items():
            if row[key] not in (0, 1):
                raise ValueError(f"{key} must be 0/1")
            if row[key] == active and key not in edges:
                if prev is None:
                    raise ValueError(f"missing pre-trigger for {key}")
                edges[key] = (prev - uncertainty, t + uncertainty)
            if row[key] != active and key in edges:
                raise ValueError(f"{key} changed back, inspect bounce or split capture")
        prev = t
    missing = flags.keys() - edges.keys()
    if missing:
        raise ValueError("missing events: " + ", ".join(sorted(missing)))
    return edges


def warning(path, uncertainty, guard, worst_ramp):
    """Screen a stock-system warning before a detector or controller exists."""
    if not math.isfinite(worst_ramp) or worst_ramp <= 0:
        raise ValueError("a measured positive worst-case ramp bound is required")
    edges = bracket(path, uncertainty, guard, dict(warning=1, unsafe=1))
    available = edges["unsafe"][0] - edges["warning"][1]
    residual = available - 100 - 100 - worst_ramp - guard
    return dict(warning_min_us=available, assumed_detect_plus_assert_us=200,
                ramp_bound_us=worst_ramp, guarded_margin_min_us=residual,
                edges_us=edges, candidate_has_headroom_only=residual > 0)


def shutdown(path, uncertainty, guard):
    edges = bracket(path, uncertainty, guard, dict(warning=1, detect=1, reset_n=0, quiet=1, unsafe=1))
    for a, b in [("warning", "detect"), ("detect", "reset_n"), ("reset_n", "quiet")]:
        if edges[a][1] > edges[b][0]:
            raise ValueError(f"ambiguous or reversed order {a} -> {b}")
    detect = edges["detect"][1] - edges["warning"][0]
    reset = edges["reset_n"][1] - edges["detect"][0]
    margin = edges["unsafe"][0] - edges["quiet"][1] - guard
    return dict(detection_max_us=detect, assertion_max_us=reset,
                ramp_max_us=edges["quiet"][1]-edges["reset_n"][0],
                warning_min_us=edges["unsafe"][0]-edges["warning"][1],
                guarded_margin_min_us=margin, edges_us=edges,
                within_timing_targets_only=detect < 100 and reset < 100 and margin > 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="mode", required=True)
    commands.add_parser("reference")
    for mode, names in (("storage", "power_W efficiency high_V low_V retained_fraction seconds"),
                        ("warning", "uncertainty_us guard_us worst_ramp_us"),
                        ("shutdown", "uncertainty_us guard_us"), ("transient", "load_ohm level_V")):
        command = commands.add_parser(mode)
        if mode != "storage":
            command.add_argument("csv", type=Path)
        for name in names.split():
            command.add_argument(name, type=float)
    a = parser.parse_args()
    try:
        if a.mode == "reference":
            result = reference()
        elif a.mode == "storage":
            result = dict(ideal_minimum_F=required_storage(a.power_W, a.efficiency, a.high_V,
                                                          a.low_V, a.retained_fraction, a.seconds))
        elif a.mode == "warning":
            result = warning(a.csv, a.uncertainty_us, a.guard_us, a.worst_ramp_us)
        elif a.mode == "shutdown":
            result = shutdown(a.csv, a.uncertainty_us, a.guard_us)
        else:
            result = transient(a.csv, a.load_ohm, a.level_V)
        print(json.dumps(result, indent=2, allow_nan=False))
        return 1 if False in (result.get("within_timing_targets_only"),
                              result.get("candidate_has_headroom_only")) else 0
    except (OSError, ValueError, OverflowError, csv.Error) as error:
        parser.error(str(error))


if __name__ == "__main__":
    raise SystemExit(main())
