"""Build the five-bearing XJTU-SY 35Hz12kN project dataset from raw CSVs."""
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

CONDITION = "35Hz12kN"
N = 32768
FS_HZ = 25600
INTERVAL_MIN = 1
BAND_HZ = (1000, 5000)
COUNTS = (123, 161, 158, 122, 52)
FAULTS = ("outer race", "outer race", "outer race", "cage", "inner race; outer race")
CATALOG = {f"Bearing1_{i}": (n, fault) for i, (n, fault) in enumerate(zip(COUNTS, FAULTS), 1)}
COLUMNS = (
    "bearing_id", "condition", "measurement_idx", "rms_horizontal", "rms_vertical",
    "elapsed_minutes", "kurtosis_horizontal", "kurtosis_vertical",
    "bandpower_1_5khz_horizontal", "bandpower_1_5khz_vertical",
)


def read_snapshot(path):
    with path.open(encoding="utf-8-sig") as f:
        header = tuple(x.strip().lower() for x in next(csv.reader(f), []))
        if header != ("horizontal_vibration_signals", "vertical_vibration_signals"):
            raise ValueError(f"Unexpected channel header at {path}: {header!r}")
        data = np.loadtxt(f, delimiter=",", ndmin=2)
    if data.shape != (N, 2) or not np.isfinite(data).all():
        raise ValueError(f"Expected {N} finite timestamp pairs at {path}, got {data.shape}")
    return data


def snapshot_features(data):
    rms = np.sqrt(np.mean(data ** 2, axis=0))
    centered = data - data.mean(axis=0)
    var = np.mean(centered ** 2, axis=0)
    if np.any(var <= 0):
        raise ValueError("Constant channel: Pearson kurtosis undefined")
    kurtosis = np.mean(centered ** 4, axis=0) / var ** 2
    window = np.hanning(len(centered))
    spec = np.fft.rfft(centered * window[:, None], axis=0)
    freq = np.fft.rfftfreq(len(centered), d=1 / FS_HZ)
    mask = (freq >= BAND_HZ[0]) & (freq < BAND_HZ[1])
    # Band excludes DC and Nyquist, so each positive bin has a negative partner.
    bandpower = 2 * np.sum(np.abs(spec[mask]) ** 2, axis=0) / (len(centered) * np.sum(window ** 2))
    return rms, kurtosis, bandpower


def build(condition_dir):
    if condition_dir.name != CONDITION:
        raise ValueError(f"Pass the original {CONDITION} directory, got {condition_dir}")
    rows, metadata, quality = [], [], []
    for bid, (n, fault) in CATALOG.items():
        folder = condition_dir / bid
        expected = {f"{i}.csv" for i in range(1, n + 1)}
        actual = {p.name for p in folder.glob("*.csv") if p.is_file()}
        if actual != expected:
            raise ValueError(f"{folder}: missing={sorted(expected-actual)}, unexpected={sorted(actual-expected)}")
        for j in range(n):
            p = folder / f"{j+1}.csv"
            try:
                rms, kurtosis, power = snapshot_features(read_snapshot(p))
            except ValueError as exc:
                raise ValueError(f"{p}: {exc}") from exc
            if not all(np.isfinite(v).all() for v in (rms, kurtosis, power)):
                raise ValueError(f"{p}: nonfinite feature")
            rows.append((bid, CONDITION, j, *rms, j * INTERVAL_MIN, *kurtosis, *power))
        metadata.append((bid, CONDITION, n, n - 1, (n - 1) * INTERVAL_MIN, fault))
        quality.append((bid, n, len(actual), n, n * N))
    folds = [
        (f"fold_{i}", CONDITION, bid, "test" if bid == heldout else "train")
        for i, heldout in enumerate(CATALOG, 1) for bid in CATALOG
    ]
    return rows, metadata, quality, folds


def write_table(path, columns, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(columns)
        writer.writerows(rows)


def plot_rms(rows, output):
    fig, axes = plt.subplots(2, 1, figsize=(10, 6.2), sharex=True, layout="constrained")
    for axis, idx, label in zip(axes, (3, 4), ("Horizontal", "Vertical")):
        for bid in CATALOG:
            series = [(row[5], row[idx]) for row in rows if row[0] == bid]
            xx, yy = zip(*series)
            line, = axis.plot(xx, yy, linewidth=1.5, label=bid)
            axis.scatter(xx[-1], yy[-1], color=line.get_color(), s=14, zorder=3)
        axis.set_ylabel(f"{label} RMS\n(raw signal units)")
        axis.set_ylim(bottom=0)
        axis.grid(alpha=.25)
    axes[0].legend(loc="upper left", ncols=3, frameon=False)
    axes[1].set_xlabel("Minutes since first measurement")
    fig.suptitle("XJTU-SY | 35 Hz / 12 kN | Five bearings", fontweight="bold")
    fig.savefig(output, dpi=160)
    plt.close(fig)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("condition_dir", type=Path)
    p.add_argument("--out", type=Path, default=Path("data"))
    args = p.parse_args()
    rows, meta, quality, folds = build(args.condition_dir)
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    write_table(out / "features.csv", COLUMNS, rows)
    write_table(out / "endpoints.csv", ("bearing_id", "condition", "n_measurements", "end_idx",
                                        "end_elapsed_minutes", "reported_fault_element"), meta)
    write_table(out / "folds.csv", ("fold_id", "condition", "bearing_id", "role"), folds)
    write_table(out / "data_quality.csv", ("bearing_id", "expected_csv", "observed_csv",
                                           "validated_csv", "validated_sample_pairs"), quality)
    plot_rms(rows, out / "rms_all_bearings.png")
    print(f"Wrote {len(rows)} measurements, {len(meta)} endpoints and {len(CATALOG)} folds")


if __name__ == "__main__":
    main()
