# 01 · Data and features

**Contributor:** Haocheng Feng · **Team:** Haocheng Feng, Sihan Liu, Zhenning Yu

**English** · [Deutsch](01_data_and_features.de.md) · [中文](01_data_and_features.zh-CN.md)

[Open the runnable notebook](../notebooks/01_data_and_features.ipynb) · [Prepared CSV files](../data/README.md) · [Project home](../README.md)

Each row summarizes **1.28 seconds of vibration**, sampled at 25.6 kHz in two directions. A new recording starts once per minute. Minute 1 is the second recording, not the second sample of a continuous signal.

## 1 · Check what enters the experiments

We check the timeline of every bearing against its endpoint and source counts. Each bearing must be held out exactly once, with the other four used for training. With 123 recordings numbered from zero, the final record is at minute 122.

| Bearing | Records | Last minute | Test fold |
| --- | ---: | ---: | --- |
| `Bearing1_1` | 123 | 122 | `fold_1` |
| `Bearing1_2` | 161 | 160 | `fold_2` |
| `Bearing1_3` | 158 | 157 | `fold_3` |
| `Bearing1_4` | 122 | 121 | `fold_4` |
| `Bearing1_5` | 52 | 51 | `fold_5` |

616 measurements; all four tables agree.

## 2 · Read one recording

For `Bearing1_1` at minute 0, compare the six values below. RMS measures overall amplitude, Pearson kurtosis responds to sharp impacts, and band power measures the contribution of the chosen frequency band to the mean-square signal. The same column order is available to both models as `FEATURE_COLUMNS`. The two axes need not tell the same story.

| Feature | Value |
| --- | ---: |
| `rms_horizontal` | 0.5639 |
| `rms_vertical` | 0.5605 |
| `kurtosis_horizontal` | 3.0714 |
| `kurtosis_vertical` | 2.9753 |
| `bandpower_1_5khz_horizontal` | 0.1739 |
| `bandpower_1_5khz_vertical` | 0.1221 |

## 3 · Follow both directions over time

![Horizontal and vertical RMS for five bearings; dots mark their last observations.](../figures/rms_all_bearings.png)

Both panels use the same scale. For `Bearing1_2`, the last vertical RMS is **11.60** and the horizontal RMS is **6.96** (raw signal units). `Bearing1_5` ends at **minute 51**, while `Bearing1_2` runs to **minute 160**. A dot marks the last observation; it gives neither the first alarm nor the time damage began.

[Next: anomaly detection and diagnosis](../notebooks/02_anomaly_detection.de.ipynb) · [Next: RUL evaluation](../notebooks/03_rul.de.ipynb) · [Feature definitions and raw-data recipe](data-dictionary.md)

<details>
<summary>Python source</summary>

```python
from pathlib import Path
import sys

ROOT = next(p for p in (Path.cwd(), *Path.cwd().parents)
            if (p / "scripts" / "bearing_data.py").is_file())
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.bearing_data import FEATURE_COLUMNS, load_inputs

features, folds = load_inputs(ROOT / "data")
```

```python
from scripts.bearing_data import validate_prepared

summary = validate_prepared(ROOT / "data")
print('Bearing      Records  Last minute   Test fold')
for bearing, records, last_minute, test_fold in summary:
    print(f"{bearing:<12} {records:>7} {last_minute:>11}   {test_fold}")
print('{} measurements; all four tables agree.'.format(sum(row[1] for row in summary)))
```

```python
row = next(r for r in features if r["bearing_id"] == "Bearing1_1" and r["measurement_idx"] == 0)
for key in FEATURE_COLUMNS:
    print(f"{key:28s} {row[key]:.4f}")
```

```python
from io import BytesIO
from IPython.display import Image, display
from scripts.extract_features import rms_figure

buffer = BytesIO()
rms_figure(features).savefig(buffer, format="png", dpi=160)
display(Image(data=buffer.getvalue(), alt='Horizontal and vertical RMS for five bearings; dots mark their last observations.'))
```

</details>
