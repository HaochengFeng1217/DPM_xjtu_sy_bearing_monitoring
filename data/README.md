# Prepared data · XJTU-SY, 35 Hz / 12 kN

[Project home](../README.md) · [English data dictionary](../docs/data-dictionary.md) · [Deutsches Datenwörterbuch](../docs/data-dictionary.de.md) · [中文字段说明](../docs/data-dictionary.zh-CN.md)

Start with [features.csv](features.csv) and [folds.csv](folds.csv). They are the shared inputs for both experiments. Each feature row identifies one bearing and one minute of its test run; the six signal features describe a 1.28-second recording taken at that minute.

| File | Rows | Use |
|---|---:|---|
| [features.csv](features.csv) | 616 | Two channels × three features: RMS, Pearson kurtosis and 1–5 kHz band power |
| [folds.csv](folds.csv) | 25 | Five leave-one-bearing-out splits; join to features by bearing **within a single fold** |
| [endpoints.csv](endpoints.csv) | 5 | Last observed minute and reported damaged component; keep held-out outcomes for scoring or retrospective interpretation |
| [data_quality.csv](data_quality.csv) | 5 | Expected, observed and validated source recordings and sample-pair counts per bearing |
| [rms_all_bearings.png](../figures/rms_all_bearings.png) | — | Horizontal and vertical RMS trajectories; dots mark the final measurements |
| [extract_features.py](../scripts/extract_features.py) | — | Recreates the four tables and the plot from the raw recordings |
| [bearing_data.py](../scripts/bearing_data.py) | — | Loads and validates the prepared tables |

From the repository root, run `python scripts/bearing_data.py` to check the four tables. See the [data dictionary](../docs/data-dictionary.md) to rebuild them from raw waveforms or [Part 01: Data and features](../docs/01_data_and_features.md) to inspect the trajectories.
