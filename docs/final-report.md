# XJTU-SY bearing monitoring — Final results

**Team:** Haocheng Feng · Sihan Liu · Zhenning Yu
HSBI · Diagnostics and Predictive Maintenance · Winter semester 2026/27

**English** · [Deutsch (full report)](final-report.de.md) · [中文](final-report.zh-CN.md)

[Executable final notebook (German)](../notebooks/DPM_Final.ipynb) · [Presentation (20 slides, PPTX)](../presentation/DPM_XJTU_SY_Presentation.pptx) · [Presentation overview (German)](presentation.de.md) · [Result files](../results/README.md)

## CRISP-DM and data — Haocheng Feng

We investigate when sustained vibration abnormalities appear, how much time remains until the final observation, and which evidence supports a possible damage cause. Following CRISP-DM, we define the maintenance objective, understand and prepare data, model, evaluate and discuss deployment. The overly sensitive original SOM motivates an exploratory iteration. Industry deployment has not been tested.

Five real bearing runs at **35 Hz / 12 kN**, 616 recordings. Each minute a 1.28-second recording is taken in two directions at 25.6 kHz. We extract RMS, Pearson kurtosis and 1–5 kHz band power per channel. The time axis starts at zero. We hold out one entire bearing per fold, fit only on the four training bearings, and use no future test values for RUL prediction. The final observation is the evaluation endpoint. We validate the four prepared CSVs, not reprocess the raw archive.

![RMS trajectories](../figures/final/data_rms.png)

[Prepared data](../data/README.md) · [Feature extraction script](../scripts/extract_features.py)

## Anomaly detection — Sihan Liu

RMS uses separate mean + 3 sample standard deviations thresholds on the first ten reference recordings of each training bearing. A 5×5 self-organizing map (SOM) learns six standardized features; the original threshold is the 95th percentile of training quantization errors. An exploratory variant trains on three bearings and calibrates on one of the four training bearings. A sustained alarm is confirmed at the third consecutive exceedance.

| Bearing | RMS alarm | SOM alarm | Calibrated SOM | Last minute |
| --- | ---: | ---: | ---: | ---: |
| Bearing1_1 | 80 | 2 | 15 | 122 |
| Bearing1_2 | 40 | 2 | 12 | 160 |
| Bearing1_3 | 96 | 2 | 42 | 157 |
| Bearing1_4 | — | 2 | — | 121 |
| Bearing1_5 | 2 | 2 | 2 | 51 |

All times in minutes; — means no confirmed alarm.

![Alarm comparisons](../figures/final/anomaly_overview.png)

Mean fraction of flagged observations in the first ten measurements: RMS 20%, original SOM 100%, calibrated SOM 32%. The reduction is exploratory; training and scaling also change. Early flags cannot be called false alarms without time-resolved health labels.

## RUL — Zhenning Yu

The median baseline predicts the median of the training endpoints minus age, clipped to zero. Trajectory matching takes the latest five RMS pairs, scales each channel with the training standard deviation, finds the closest historical window for each training bearing and takes the median of their historical remaining times. Both methods use the same 596 query times.

| Bearing | Predictions | Median MAE [min] | Matching MAE [min] |
| --- | ---: | ---: | ---: |
| Bearing1_1 | 119 | 17.00 | 19.94 |
| Bearing1_2 | 157 | 33.66 | 54.25 |
| Bearing1_3 | 154 | 31.29 | 11.74 |
| Bearing1_4 | 118 | 18.50 | 62.12 |
| Bearing1_5 | 48 | 88.50 | 16.58 |
| **Five bearings equally weighted** | **596** | **37.79** | **32.93** |
| **596 prediction times equally weighted** | **596** | **31.14** | **34.94** |

![RUL error comparison](../figures/final/rul_mae.png)

The equal-bearing MAE decreases 12.9%, but matching improves only two out of five bearings. With equal weighting of all prediction times, the median baseline performs better (31.14 vs. 34.94 min). Bearing1_5 has the largest improvement but contributes only 48 of 596 prediction times. The method ranking depends on the weighting. Similar RMS trajectories need not imply similar remaining lifetimes.

[All five RUL curves](../figures/final/rul_trajectories.png) · [Phase errors](../results/rul_phase_mae.csv)

## Integrated diagnosis — Bearing1_2

![Diagnostic features](../figures/final/diagnosis.png)

At the calibrated SOM alarm (minute 12), vertical and horizontal kurtosis contribute 78.34% and 13.53% of squared quantization error. At minute 40 the RMS alarm is driven by vertical RMS. The documented post-test damage is on the outer race. Feature contributions explain the model decision, not a specific causal defect or onset time.

| Event | Minute | Observed RUL | Median prediction | Matching prediction |
| --- | ---: | ---: | ---: | ---: |
| Calibrated SOM | 12 | 148 | 109.5 | 65.5 |
| RMS alarm | 40 | 120 | 81.5 | 45 |
| Final observation | 160 | 0 | 0 | 0 |

![RUL at alarm times](../figures/final/case_rul.png)

## Conclusion

An early alarm does not establish accurate RUL or a confirmed fault cause. With five bearings, one operating condition, an assumed initial healthy reference and no verified onset labels, independent validation is needed. Alarms can help prioritize inspections, with RUL as an uncertain planning input and raw waveform analysis needed for stronger fault localization.

[Full German report](final-report.de.md) · [Presentation](presentation.de.md) · [Model source](../scripts/project_models.py) · [Tests](../tests/test_project_models.py).

Sources: [Dataset](https://biaowang.tech/xjtu-sy-bearing-datasets/) · [Wang et al. (2020)](https://doi.org/10.1109/TR.2018.2882682) · HSBI DPM project brief and Chapter 1.
