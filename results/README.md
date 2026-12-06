# Final reproduced results

**Team:** Haocheng Feng · Sihan Liu · Zhenning Yu

Regenerate with `python -m scripts.project_report` from the repository root or run [DPM_Final.ipynb](../notebooks/DPM_Final.ipynb). Data are the team's prepared feature tables; the original raw archive is not included.

| File | Contents |
| --- | --- |
| [anomaly_evaluation.csv](anomaly_evaluation.csv) | 15 rows, 5 bearings × 3 alarm methods |
| [som_feature_contributions.csv](som_feature_contributions.csv) | Six contributions to squared QE at the confirmed calibrated SOM alarm (Bearing1_2) |
| [diagnosis_statistics.csv](diagnosis_statistics.csv) | Retrospective feature means before, during and after alarms |
| [rul_predictions.csv](rul_predictions.csv) | 596 shared prediction times, both methods and errors |
| [rul_mae.csv](rul_mae.csv) | Five bearing-level MAE pairs and prediction counts; use equal bearing weights for the principal MAE |
| [rul_phase_mae.csv](rul_phase_mae.csv) | Retrospective phase comparison, averaged per bearing |
| [integrated_case.csv](integrated_case.csv) | RUL at the two confirmed alarms and final observation for Bearing1_2 |

## Review the evidence

| Topic | Figure | Source table |
| --- | --- | --- |
| Data and vibration | [RMS trajectories](../figures/final/data_rms.png) | [features.csv](../data/features.csv) · [endpoints.csv](../data/endpoints.csv) |
| Alarm comparisons | [Alarm overview](../figures/final/anomaly_overview.png) | [anomaly_evaluation.csv](anomaly_evaluation.csv) |
| RUL errors | [Bearing-level MAE](../figures/final/rul_mae.png) · [All trajectories](../figures/final/rul_trajectories.png) | [rul_mae.csv](rul_mae.csv) · [rul_predictions.csv](rul_predictions.csv) |
| Diagnosis | [Diagnostic features](../figures/final/diagnosis.png) | [som_feature_contributions.csv](som_feature_contributions.csv) · [diagnosis_statistics.csv](diagnosis_statistics.csv) |
| Integrated case | [RUL at alarm times](../figures/final/case_rul.png) | [integrated_case.csv](integrated_case.csv) |

## RUL aggregation

| Aggregation | Median baseline [min] | RMS trajectory matching [min] |
| --- | ---: | ---: |
| Equal weight per bearing | 37.79 | **32.93** |
| Equal weight per prediction time | **31.14** | 34.94 |

The first row averages the five bearing-level MAEs in `rul_mae.csv`; the second averages the absolute errors over all 596 rows in `rul_predictions.csv`. The ranking changes because test runs have different lengths.

[German project overview](../README.de.md) · [Final report](../docs/final-report.de.md) · [Final notebook](../notebooks/DPM_Final.ipynb) · [Presentation](../presentation/DPM_XJTU_SY_Presentation.pptx) · [Tests](../tests/test_project_models.py)
