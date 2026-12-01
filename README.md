# XJTU-SY Bearing Monitoring

[![English](figures/languages/en-active.svg)](README.md) [![Deutsch](figures/languages/de.svg)](README.de.md) [![中文](figures/languages/zh.svg)](README.zh-CN.md)

**When does vibration first show a sustained change, what suggests a possible cause, and how much time remains until the last recorded measurement?** This HSBI Diagnostics and Predictive Maintenance project studies five XJTU-SY bearings at one operating condition (35 Hz, 12 kN).

[Start with the data notebook](notebooks/01_data_and_features.ipynb) · [Browse the four CSV tables](data/) · [Look up a feature](docs/data-dictionary.md)

## Read the data

There are **616 recordings**, each with 1.28 seconds of horizontal and vertical vibration. The recordings start one minute apart. Each channel contributes RMS, Pearson kurtosis and 1–5 kHz band power. The two panels below use the same scale. A dot is the last observation of a bearing; it does not mark a detected fault.

![Horizontal and vertical RMS for all five bearing runs; dots mark the final observations](figures/rms_all_bearings.png)

## Who delivers what?

| Owner | Deliverable | Status |
|---|---|---|
| Haocheng Feng | [01 · Data and features](notebooks/01_data_and_features.ipynb): validated tables, feature definitions, RMS trajectories and five bearing-level splits. Integrate 02 and 03 into the final notebook once results are available. | Data ready; final integration pending |
| Sihan Liu | [02 · Anomaly detection and diagnosis](notebooks/02_anomaly_detection.ipynb): compare an RMS threshold with a self-organizing map (SOM), define a sustained alarm and explain one held-out bearing using its feature changes and documented post-test damage. | Experiment outline |
| Zhenning Yu | [03 · Remaining useful life (RUL)](notebooks/03_rul.ipynb): compare median training lifetime with trajectory matching at the same prediction times; report MAE per bearing and the equal-weight mean. | Experiment outline |

For the final presentation, follow one held-out bearing through the team's outputs: **when was an alarm confirmed, how much time did each method predict at that point, and what evidence supports the diagnosis?** If no alarm is confirmed, say so. Separate retrospective evidence from information available at prediction time.

## Run locally

From the cloned repository, in a Python environment of your choice:

```bash
python -m pip install -r requirements.txt
python scripts/bearing_data.py
python -m jupyter lab notebooks/01_data_and_features.ipynb
```

The audit runs with Python alone. It checks measurement keys, the minute axis, finite feature values, fold membership, endpoint labels and the recorded source counts. The notebooks use the prepared tables directly; no raw-data download is needed. To regenerate them, follow the [raw-data instructions](docs/data-dictionary.md). To run the numerical and data-integrity tests: `python -m unittest discover -s tests`.

## Evaluation rules

- **Split by bearing.** For each fold, train on four complete bearings and test on the fifth. Fit scaling, thresholds and model settings on training data only. At prediction time, use only the held-out bearing’s observations available so far.
- **Keep the endpoint out of the inputs.** The RUL target in minutes is `end_elapsed_minutes - elapsed_minutes`. Thus 123 recordings end at minute 122; the last record has target zero. Use the test endpoint only for scoring.
- **Separate observation from diagnosis.** Post-test damage describes which part was damaged; it does not label the onset minute. Results from this single condition do not establish performance under other speeds or loads.

Develop models in the English notebooks, keep translations aligned, and rerun all cells before merging.

Dataset: [authors’ documentation and test table](https://biaowang.tech/xjtu-sy-bearing-datasets/) · [Wang et al., IEEE Transactions on Reliability](https://doi.org/10.1109/TR.2018.2882682).
