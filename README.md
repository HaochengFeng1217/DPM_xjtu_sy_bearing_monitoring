# XJTU-SY Bearing Monitoring

[![English](figures/languages/en-active.svg)](README.md) [![Deutsch](figures/languages/de.svg)](README.de.md) [![中文](figures/languages/zh.svg)](README.zh-CN.md)

HSBI course project in Diagnostics and Predictive Maintenance

This project uses vibration measurements from XJTU-SY rolling bearings to answer two questions: **When does a sustained anomaly appear? Given the measurements available now, how much time remains until the end of the test?**

## Team

| Member | Responsibility |
|---|---|
| Haocheng Feng | Data preparation, feature extraction, and final notebook integration |
| Sihan Liu | Anomaly detection and interpretation: RMS baseline, SOM, and feature contributions |
| Zhenning Yu | Remaining useful life (RUL): median lifetime baseline, trajectory matching, and error analysis |

## Project status

The prepared dataset contains **616 measurements from five bearings at 35 Hz and 12 kN**. Each measurement provides RMS, kurtosis, and 1–5 kHz band power for the horizontal and vertical vibration channels. The plot shows the RMS trajectories for all five bearings. The dots mark the final measurements, not alarms.

![Horizontal and vertical RMS trajectories for five bearings](figures/rms_all_bearings.png)

| Stage | Status | Notebook or documentation |
|---|---|---|
| Data preparation and features | Complete | [Data and features](notebooks/01_data_and_features.ipynb) · [Data dictionary](docs/data-dictionary.md) |
| Anomaly detection | Experiment outline | [RMS baseline and self-organizing map (SOM)](notebooks/02_anomaly_detection.ipynb) |
| Remaining useful life (RUL) | Experiment outline | [Median lifetime baseline and trajectory matching](notebooks/03_rul.ipynb) |

## Next milestones

- Implement the RMS baseline and SOM detector, with a documented sustained-alarm rule and feature-level interpretation.
- Compare the median lifetime baseline with trajectory matching; report per-bearing and overall RUL MAE.
- Combine the experiments into one final notebook with reproducible outputs and a discussion of limitations.

## Setup and collaboration

Use a separate Python environment for this project. English notebooks are the primary implementation; keep the German and Chinese versions aligned when updating methods or results.

1. Clone or update the repository. The [prepared data](docs/data-dictionary.md) is already in `data/`: [features.csv](data/features.csv), [folds.csv](data/folds.csv), and [endpoints.csv](data/endpoints.csv). The notebooks read these files directly. Raw vibration recordings are not included. To regenerate the files from the original dataset, run `python scripts/extract_features.py /path/to/35Hz12kN --out data` after installing the dependencies.
2. From the repository root, run `python -m pip install -r requirements.txt`, then `jupyter lab`.
3. Start with Notebook 01. Develop the anomaly detection and RUL experiments in separate branches. Include runnable code, key figures, and a short interpretation. Restart the kernel and run all cells before merging.

Both experiments use the same **leave-one-bearing-out** split: train on four bearings and test on the fifth. Fit preprocessing and thresholds on training data only. RUL is evaluated against the last measurement in each test. The first anomaly alarm does not establish the time of failure. The current scope covers one operating condition, so it does not establish performance under other conditions.

Sources: [XJTU-SY dataset documentation](https://biaowang.tech/xjtu-sy-bearing-datasets/) · [Original paper](https://doi.org/10.1109/TR.2018.2882682)
