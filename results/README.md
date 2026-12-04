# Reproduced results

**Team:** Haocheng Feng · Sihan Liu · Zhenning Yu

Regenerate with `python -m scripts.project_report` from the repository root or run [DPM_Final.ipynb](../notebooks/DPM_Final.ipynb). Data are the team's prepared feature tables; the original raw archive is not included.

| File | Contents |
| --- | --- |
| [anomaly_evaluation.csv](anomaly_evaluation.csv) | 15 rows, 5 bearings × 3 alarm methods |
| [som_feature_contributions.csv](som_feature_contributions.csv) | Six contributions to squared QE at the confirmed calibrated SOM alarm (Bearing1_2) |
| [diagnosis_statistics.csv](diagnosis_statistics.csv) | Retrospective feature means before, during and after alarms |
| [rul_predictions.csv](rul_predictions.csv) | 596 shared prediction times, both methods and errors |
| [rul_mae.csv](rul_mae.csv) | Five bearing-level MAE pairs; aggregate by equal bearing weights |
| [rul_phase_mae.csv](rul_phase_mae.csv) | Retrospective phase comparison, averaged per bearing |
| [integrated_case.csv](integrated_case.csv) | RUL at the two confirmed alarms and final observation for Bearing1_2 |

[Final report](../docs/final-report.de.md) · [Figures](../figures/final/) · [Tests](../tests/test_project_models.py)
