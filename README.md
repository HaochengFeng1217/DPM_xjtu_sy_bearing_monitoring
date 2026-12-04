# XJTU-SY Bearing Monitoring

[![English](figures/languages/en-active.svg)](README.md) [![Deutsch](figures/languages/de.svg)](README.de.md) [![中文](figures/languages/zh.svg)](README.zh-CN.md)

HSBI · Diagnostics and Predictive Maintenance · Winter semester 2026/27

**When does vibration become anomalous, what may explain the damage, and how much time remains?** This project compares interpretable monitoring and prognosis methods on five real bearing runs at 35 Hz / 12 kN.

## Final deliverables

| Document | Purpose |
| --- | --- |
| [DPM_Final.ipynb](notebooks/DPM_Final.ipynb) | German, executable final notebook with CRISP-DM, all three experiments, integrated case, and verified embedded CSVs |
| [Final report](docs/final-report.md) · [Deutsch](docs/final-report.de.md) · [中文](docs/final-report.zh-CN.md) | Browser-readable results and discussion |
| [15-minute presentation (German)](docs/presentation.de.md) | Presentation sequence, speakers, figures, and likely questions |
| [Result files](results/README.md) | Seven reproduced CSV tables and six figures |

## Main findings

| Measure | Result |
| --- | --- |
| Data | 616 recordings, six features, five bearings; leave-one-bearing-out |
| Early observations flagged | RMS 20%, original SOM 100%, calibrated SOM 32% |
| RUL mean absolute error | Median baseline **37.79 min**; trajectory matching **32.93 min** |
| Integrated example | Bearing1_2: calibrated SOM at minute 12, RMS at minute 40, last observation at 160 |

![Monitoring and early anomalies](figures/final/anomaly_overview.png)

![RUL error comparison](figures/final/rul_mae.png)

Trajectory matching improves equally weighted overall MAE by 12.9%, but only two of five bearings improve. The calibrated SOM is an exploratory variant; early flags are not confirmed false alarms because time-resolved health labels are unavailable.

## Team contributions

| Member | Completed original work |
| --- | --- |
| Haocheng Feng | [01 · Data and features](docs/01_data_and_features.md) · [Notebook](notebooks/01_data_and_features.ipynb) — preparation, validation, and final integration |
| Sihan Liu | [02 · Anomaly detection and diagnosis](notebooks/02_anomaly_detection.de.ipynb) — RMS, SOM, calibration, diagnosis |
| Zhenning Yu | [03 · RUL](notebooks/03_rul.de.ipynb) — median baseline, trajectory matching, MAE |

All three experimental contributions are included in the final report. The completed 02 and 03 originals are in German; results are available in all three report languages.

## Reproduce

From the repository root, use a separate Python environment (Python 3.12 recommended):

```bash
python -m pip install -r requirements.txt
python scripts/bearing_data.py
python -m scripts.project_report
python -m unittest discover -s tests
python -m jupyter lab notebooks/DPM_Final.ipynb
```

The final notebook can also run independently outside the repository using its verified embedded copies of the four prepared CSVs. No raw-data archive is required for these experiments. [Prepared tables](data/README.md) · [Data dictionary and extraction](docs/data-dictionary.md) · [Source](scripts/project_models.py).

## Evaluation rules

- Each fold trains on four whole bearings and tests on one. Models and scaling use training data only. Each RUL prediction uses only observations available by that time.
- The last recording defines the retrospective endpoint; test endpoints are never used as predictor inputs.
- Damage labels are post-test observations, not verified fault-onset times. Five bearings at one condition do not establish transfer to other operating conditions.

Sources: [XJTU-SY dataset](https://biaowang.tech/xjtu-sy-bearing-datasets/) · [Wang et al. (2020), IEEE Transactions on Reliability](https://doi.org/10.1109/TR.2018.2882682).
