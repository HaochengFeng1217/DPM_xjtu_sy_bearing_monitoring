# XJTU-SY Bearing Monitoring

[![English](figures/languages/en-active.svg)](README.md) [![Deutsch](figures/languages/de.svg)](README.de.md) [![中文](figures/languages/zh.svg)](README.zh-CN.md)

**Hochschule Bielefeld (HSBI) · Diagnostics and Predictive Maintenance · WS 2026/27**
Prof. Dr. Alexander Maier · Haocheng Feng · Sihan Liu · Zhenning Yu

When does vibration become anomalous, what may explain the damage, and how much time remains? We compare interpretable monitoring and prognosis methods on five real bearing runs under a fixed operating condition.

> **Für die Begutachtung:** [Deutsche Projektübersicht](README.de.md) · [Abschluss-Notebook](notebooks/DPM_Final.ipynb) · [Abschlussbericht](docs/final-report.de.md) · [Präsentation (PPTX)](presentation/DPM_XJTU_SY_Presentation.pptx)

## Final deliverables

| Start here | Contents |
| --- | --- |
| **[DPM_Final.ipynb](notebooks/DPM_Final.ipynb)** | Primary deliverable: executable German notebook with CRISP-DM, all experiments, diagnosis, evaluation and embedded prepared data. |
| [Final report (German)](docs/final-report.de.md) · [English](docs/final-report.md) · [中文](docs/final-report.zh-CN.md) | Complete browser-readable account of methods, results, challenges and limitations; useful if the Notebook preview fails. |
| [Final presentation (.pptx)](presentation/DPM_XJTU_SY_Presentation.pptx) · [Presentation overview](docs/presentation.de.md) | 20 slides in German; 15–20 min; PowerPoint/WPS download with speaker notes (DE/ZH). |
| [Results and figures](results/README.md) | Seven reproduced CSV tables and six figures, with direct links to the evidence. |

## Results at a glance

| Data and evaluation | Anomaly detection | Remaining useful life (RUL) |
| --- | --- | --- |
| **5 bearings** · 616 recordings | **100% → 32%** | **37.79 → 32.93 min** |
| 35 Hz / 12 kN; six features; five leave-one-bearing-out folds | Early flagged observations: original → calibrated SOM (RMS: 20%) | MAE, five bearings equally weighted (median baseline → trajectory matching) |

| RUL aggregation | Median baseline | RMS trajectory matching |
| --- | ---: | ---: |
| Five bearings equally weighted | 37.79 min | **32.93 min** |
| 596 prediction times equally weighted | **31.14 min** | 34.94 min |

Trajectory matching improves the equal-bearing MAE by 12.9%, but only two of five bearings improve. The method ranking changes with the weighting. The calibrated SOM is exploratory; early flags are not confirmed false alarms because no time-resolved health labels are available.

**Integrated case — Bearing1_2:** calibrated SOM confirms an alarm at minute 12; RMS at minute 40; last observation at minute 160. Both RUL methods underestimate the observed remaining time at both alarms. Feature contributions explain the model decision, while the documented outer-race damage is a retrospective observation. [Case evidence](results/integrated_case.csv).

<details>
<summary><strong>View key figures</strong></summary>

![Monitoring and early anomalies](figures/final/anomaly_overview.png)

![RUL error comparison](figures/final/rul_mae.png)

[All figures and tables](results/README.md)

</details>

## Review by project component

| Component | Team member | Individual contribution |
| --- | --- | --- |
| 01 · Data and features | Haocheng Feng | [Notebook](notebooks/01_data_and_features.de.ipynb) · [Documentation](docs/01_data_and_features.md) — data preparation, feature extraction and validation |
| 02 · Anomaly detection and diagnosis | Sihan Liu | [Notebook](notebooks/02_anomaly_detection.de.ipynb) — RMS, SOM, calibration, diagnosis |
| 03 · RUL | Zhenning Yu | [Notebook](notebooks/03_rul.de.ipynb) — median baseline, trajectory matching, MAE |
| 04 · Integration | Haocheng Feng | [Final notebook](notebooks/DPM_Final.ipynb) · [Case and conclusion](docs/final-report.de.md#6-diagnose-und-integrierte-fallstudie--bearing1_2) — shared evaluation protocol and interpretation |

The consolidated [results/](results/README.md) are the final reference; [anomaly_results/](anomaly_results/) retains the individual anomaly-detection exports. Further notebook language versions remain in [notebooks/](notebooks/).

## Reproduce the final experiments

Use Python 3.12 (recommended) in a separate environment. From the repository root:

```bash
python -m pip install -r requirements.txt
python scripts/bearing_data.py
python -m scripts.project_report
python -m unittest discover -s tests
python -m jupyter lab notebooks/DPM_Final.ipynb
```

Alternatively, download the [final notebook](notebooks/DPM_Final.ipynb) and run all cells in JupyterLab after installing the listed dependencies. It contains a verified embedded copy of the four prepared CSVs. The original raw-data archive is not required to reproduce the model experiments.

[Dependencies](requirements.txt) · [Prepared data](data/README.md) · [Data dictionary](docs/data-dictionary.md) · [Model code](scripts/project_models.py) · [Tests](tests/)

## Evaluation and limitations

- Train on four complete bearings and hold out the fifth in every fold. Fit scaling and thresholds using training data; predict RUL only from the current and past test observations.
- Use the last recording as a retrospective endpoint. Neither the test endpoint nor the reported damage location serves as a prediction feature.
- Damage labels are post-test observations. No time-resolved health or fault-onset labels are available; accuracy, F1 and false-alarm rates cannot be measured reliably. Five bearings under one condition do not establish industrial generalizability.

**Sources:** [XJTU-SY Bearing Datasets](https://biaowang.tech/xjtu-sy-bearing-datasets/) · [Wang et al. (2020), IEEE Transactions on Reliability](https://doi.org/10.1109/TR.2018.2882682) · HSBI DPM project brief and CRISP-DM course materials.
