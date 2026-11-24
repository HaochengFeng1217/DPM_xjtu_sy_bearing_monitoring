# XJTU-SY data dictionary (35 Hz / 12 kN)

[Project home](../README.md) · **English** · [Deutsch](data-dictionary.de.md) · [中文](data-dictionary.zh-CN.md)

These four tables cover one operating condition (35 Hz, 12 kN). Both experiments use the same measurements and bearing-level splits.

| File | Contents and purpose |
|---|---|
| [features.csv](../data/features.csv) | 616 rows, one vibration measurement per row. Includes identifiers, time and six vibration features. |
| [folds.csv](../data/folds.csv) | One row per bearing per fold, with `role` set to `train` or `test`. Each of the five folds has four training bearings and one test bearing. |
| [endpoints.csv](../data/endpoints.csv) | Measurement count, final measurement index, final time relative to the first measurement, and the reported damaged component for each bearing. Use for target construction, scoring, and case interpretation. |
| [data_quality.csv](../data/data_quality.csv) | Expected, observed, and validated source file counts by bearing. |
| [rms_all_bearings.png](../figures/rms_all_bearings.png) | Full horizontal and vertical RMS trajectories. The dots mark the final records, not alarms. |
| [extract_features.py](../scripts/extract_features.py) | Recreates the tables and plot from the original CSVs. |
| [bearing_data.py](../scripts/bearing_data.py) | Loads and validates the prepared tables. |

## Features and time

- `bearing_id` and `condition` identify the bearing and operating condition. `measurement_idx` starts at zero and corresponds to source file `1.csv` for the first record. Files are sorted numerically. The measurements are one minute apart, so `elapsed_minutes` has the same numerical value as `measurement_idx`.
- `rms_horizontal` and `rms_vertical`: square root of the mean squared raw signal in each channel, in the original signal units. No per-window standardization is applied before feature extraction.
- `kurtosis_horizontal` and `kurtosis_vertical`: fourth central moment divided by the squared variance. This is dimensionless Pearson kurtosis, with no subtraction of 3. It is sensitive to spikes and impacts.
- `bandpower_1_5khz_horizontal` and `bandpower_1_5khz_vertical`: mean-square power in [1, 5) kHz. The signal is demeaned and Hann-windowed, then processed with a one-sided FFT and corrected for window energy. Units are the square of the original signal unit. This fixed band is exploratory and does not identify a specific fault frequency. The 25.6 kHz sample rate applies within each vibration recording; a new recording is taken once per minute.

## Shared experiment rules

For each `fold_id`, read train and test bearing IDs from `folds.csv`, then filter `features.csv` by those IDs. Use the six vibration features as model inputs. Keep bearing ID, test endpoints, damaged components, and measurement index out of the SOM inputs. The RUL experiment may use elapsed time to calculate age and remaining time. Fit scaling and thresholds and select model settings on the current training fold only. If tuning is needed, validate within the training bearings.

At each prediction time, the RUL model may use only the test bearing's observations up to that time. After prediction, calculate the observed target as `end_elapsed_minutes - elapsed_minutes`. The last record has an observed RUL of zero. Published test durations and record counts are distinct from elapsed time measured from the first record: for example, with 123 records, the last is at minute 122 on this time axis. Fault onset is not labeled at every measurement; the component labels describe damage observed after testing.

## Reproduce the dataset

Install NumPy and Matplotlib. Pass the extracted operating-condition directory containing `Bearing1_1` through `Bearing1_5`:

```bash
python scripts/extract_features.py /path/to/35Hz12kN --out data --figure figures/rms_all_bearings.png
```

Sources: [Dataset documentation and test conditions](https://biaowang.tech/xjtu-sy-bearing-datasets/) · [Archive mirror](https://huggingface.co/datasets/DavidNguyen/XJTU-SY_Bearing_Datasets/blob/main/XJTU-SY_Bearing_Datasets.zip) · B. Wang et al., IEEE Transactions on Reliability 69(1), 401–412 (2020), [DOI](https://doi.org/10.1109/TR.2018.2882682).
