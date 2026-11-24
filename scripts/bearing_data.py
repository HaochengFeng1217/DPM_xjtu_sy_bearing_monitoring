"""Read and check the prepared XJTU-SY tables. Run directly to audit a checkout."""
import argparse
import csv
import math
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONDITION = "35Hz12kN"
N = 32768
INTERVAL_MIN = 1
# Counts and post-test damage from the authors' dataset table, condition 1.
CATALOG = {
    "Bearing1_1": (123, "outer race"),
    "Bearing1_2": (161, "outer race"),
    "Bearing1_3": (158, "outer race"),
    "Bearing1_4": (122, "cage"),
    "Bearing1_5": (52, "inner race; outer race"),
}
FEATURE_COLUMNS = tuple(f"{kind}_{axis}" for kind in ("rms", "kurtosis", "bandpower_1_5khz")
                        for axis in ("horizontal", "vertical"))
COLUMNS = ("bearing_id", "condition", "measurement_idx", *FEATURE_COLUMNS[:2],
           "elapsed_minutes", *FEATURE_COLUMNS[2:])
FOLD_COLUMNS = ("fold_id", "condition", "bearing_id", "role")
END_COLUMNS = ("bearing_id", "condition", "n_measurements", "end_idx",
               "end_elapsed_minutes", "reported_fault_element")
QUALITY_COLUMNS = ("bearing_id", "expected_csv", "observed_csv", "validated_csv", "validated_sample_pairs")
TEXT = {"bearing_id", "condition", "fold_id", "role", "reported_fault_element"}


def _read(path, columns):
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if tuple(reader.fieldnames or ()) != columns:
            raise ValueError(f"{path}: expected header {columns}")
        rows = []
        for line, row in enumerate(reader, 2):
            try:
                if None in row or any(v in (None, "") for v in row.values()):
                    raise ValueError("missing or extra field")
                for key in columns:
                    if key in FEATURE_COLUMNS:
                        row[key] = float(row[key])
                        if not math.isfinite(row[key]):
                            raise ValueError(f"non-finite {key}")
                    elif key not in TEXT:
                        row[key] = int(row[key])
            except ValueError as exc:
                raise ValueError(f"{path}:{line}: {exc}") from exc
            rows.append(row)
        return rows


def load_inputs(data_dir=ROOT / "data"):
    """Return chronological feature rows and fold assignments, without test outcomes."""
    rows = _read(data_dir / "features.csv", COLUMNS)
    rows.sort(key=lambda r: (r["bearing_id"], r["measurement_idx"]))
    return rows, _read(data_dir / "folds.csv", FOLD_COLUMNS)


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def validate_prepared(data_dir=ROOT / "data"):
    """Cross-check the released tables, not the raw waveforms. Return one summary per bearing."""
    rows, folds = load_inputs(data_dir)
    endpoints = _read(data_dir / "endpoints.csv", END_COLUMNS)
    quality = _read(data_dir / "data_quality.csv", QUALITY_COLUMNS)
    bearings = set(CATALOG)
    for name, table in (("features", rows), ("endpoints", endpoints), ("folds", folds), ("quality", quality)):
        _require({r["bearing_id"] for r in table} == bearings, f"{name}: unexpected bearing IDs")
        if name != "quality":
            _require(all(r["condition"] == CONDITION for r in table), f"{name}: unexpected condition")
    _require(len(endpoints) == len(quality) == len(bearings), "Expected one endpoint and quality row per bearing")
    for r in rows:
        for key in FEATURE_COLUMNS:
            lower = 1.0 - 1e-10 if key.startswith("kurtosis") else 0.0
            _require(r[key] >= lower, f"{r['bearing_id']} at {r['measurement_idx']}: invalid {key}")

    fold_ids = {r["fold_id"] for r in folds}
    _require(fold_ids == {f"fold_{i}" for i in range(1, len(bearings) + 1)}, "Unexpected fold IDs")
    held_out = {}
    for fold in sorted(fold_ids):
        split = [r for r in folds if r["fold_id"] == fold]
        roles = Counter(r["role"] for r in split)
        _require({r["bearing_id"] for r in split} == bearings and roles == {"train": 4, "test": 1},
                 f"{fold}: expected four distinct training bearings and one distinct test bearing")
        test = next(r["bearing_id"] for r in split if r["role"] == "test")
        _require(test not in held_out, f"{test}: used as test in multiple folds")
        held_out[test] = fold

    summary = []
    for bid, (count, fault) in CATALOG.items():
        series = [r for r in rows if r["bearing_id"] == bid]
        _require([r["measurement_idx"] for r in series] == list(range(count)),
                 f"{bid}: missing or duplicate measurement index")
        _require(all(r["elapsed_minutes"] == r["measurement_idx"] * INTERVAL_MIN for r in series),
                 f"{bid}: time axis mismatch")
        end = next(r for r in endpoints if r["bearing_id"] == bid)
        final = series[-1]
        _require((end["n_measurements"], end["end_idx"], end["end_elapsed_minutes"], end["reported_fault_element"])
                 == (count, final["measurement_idx"], final["elapsed_minutes"], fault), f"{bid}: endpoint mismatch")
        q = next(r for r in quality if r["bearing_id"] == bid)
        _require(all(q[key] == count for key in ("expected_csv", "observed_csv", "validated_csv"))
                 and q["validated_sample_pairs"] == count * N, f"{bid}: source count mismatch")
        summary.append((bid, count, end["end_elapsed_minutes"], held_out[bid]))
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=ROOT / "data")
    summary = validate_prepared(parser.parse_args().data)
    for bid, count, minutes, fold in summary:
        print(f"{bid}: {count:3d} records | last minute {minutes:3d} | held out in {fold}")
    print(f"Validated {sum(row[1] for row in summary)} measurements across {len(summary)} bearings.")
