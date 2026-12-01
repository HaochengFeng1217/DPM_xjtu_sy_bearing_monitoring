"""Build the five-bearing XJTU-SY 35Hz12kN project dataset from raw CSVs."""
import argparse
import csv
from pathlib import Path

from matplotlib.figure import Figure
import numpy as np

if __package__:
    from . import bearing_data as schema
else:  # Invoked as python scripts/extract_features.py
    import bearing_data as schema

CATALOG, CONDITION, N = schema.CATALOG, schema.CONDITION, schema.N
FS_HZ = 25600
BAND_HZ = (1000, 5000)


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
            rows.append((bid, CONDITION, j, *rms, j * schema.INTERVAL_MIN, *kurtosis, *power))
        metadata.append((bid, CONDITION, n, n - 1, (n - 1) * schema.INTERVAL_MIN, fault))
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


def rms_figure(rows):
    """Plot chronological, typed rows from features.csv or the extractor."""
    fig = Figure(figsize=(9.4, 6.0), layout="constrained")
    axes = fig.subplots(2, 1, sharex=True, sharey=True)
    colors = ("#0072b2", "#d55e00", "#009e73", "#825297", "#775500")
    for axis, direction in zip(axes, ("horizontal", "vertical")):
        for bid, color in zip(CATALOG, colors):
            series = [r for r in rows if r["bearing_id"] == bid]
            xx = [r["elapsed_minutes"] for r in series]
            yy = [r[f"rms_{direction}"] for r in series]
            axis.plot(xx, yy, color=color, linewidth=1.45, label=bid)
            axis.scatter(xx[-1], yy[-1], color=color, s=23, zorder=3)
        axis.set_ylabel(f"{direction.title()} RMS\n(raw signal units)")
        axis.grid(axis="y", alpha=.22)
        axis.spines[["top", "right"]].set_visible(False)
    # Set the common range only after both channels have been drawn.
    peak = max(max(r["rms_horizontal"], r["rms_vertical"]) for r in rows)
    axes[0].set_ylim(0, 1.08 * peak if peak else 1)
    axes[0].legend(loc="upper left", ncols=3, frameon=False, fontsize=9)
    axes[1].set_xlabel("Minutes since first measurement")
    fig.suptitle("Vibration over each bearing’s test run  |  35 Hz · 12 kN", fontweight="bold")
    return fig


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("condition_dir", type=Path)
    p.add_argument("--out", type=Path, default=Path("data"))
    p.add_argument("--figure", type=Path, default=None,
                   help="PNG path (default: figures/ for repository data, otherwise alongside the tables)")
    args = p.parse_args()
    rows, meta, quality, folds = build(args.condition_dir)
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    write_table(out / "features.csv", schema.COLUMNS, rows)
    write_table(out / "endpoints.csv", schema.END_COLUMNS, meta)
    write_table(out / "folds.csv", schema.FOLD_COLUMNS, folds)
    write_table(out / "data_quality.csv", schema.QUALITY_COLUMNS, quality)
    figure_dir = schema.ROOT / "figures" if out.resolve() == schema.ROOT / "data" else out
    figure = args.figure if args.figure is not None else figure_dir / "rms_all_bearings.png"
    figure.parent.mkdir(parents=True, exist_ok=True)
    rms_figure([dict(zip(schema.COLUMNS, row)) for row in rows]).savefig(figure, dpi=160)
    print(f"Wrote {len(rows)} measurements to {out} and the RMS figure to {figure}")


if __name__ == "__main__":
    main()
