"""Original algorithms of Sihan Liu and Zhenning Yu, integrated by Haocheng Feng."""
from statistics import median, pstdev

import numpy as np
import pandas as pd
from minisom import MiniSom
from sklearn.preprocessing import StandardScaler

RMS_COLS = ["rms_horizontal", "rms_vertical"]
FEATURE_COLS = RMS_COLS + ["kurtosis_horizontal", "kurtosis_vertical",
                          "bandpower_1_5khz_horizontal", "bandpower_1_5khz_vertical"]
N_HEALTHY, ALARM_N, WINDOW_SIZE = 10, 3, 5
METHODS = ["RMS", "SOM", "SOM kalibriert"]
CASE_BEARING = "Bearing1_2"


def fold_splits(features, folds):
    for fold, assignment in folds.groupby("fold_id", sort=True):
        train_ids = assignment.loc[assignment.role == "train", "bearing_id"].tolist()
        (test_id,) = assignment.loc[assignment.role == "test", "bearing_id"]
        assert len(set(train_ids)) == 4 and test_id not in train_ids
        yield fold, train_ids, test_id


def validate_data(features, folds, endpoints, quality):
    """Validate the released feature tables and their shared evaluation protocol."""
    assert len(features) == 616 and features.bearing_id.nunique() == 5
    assert not features.duplicated(["bearing_id", "measurement_idx"]).any()
    assert np.isfinite(features[FEATURE_COLS].to_numpy()).all()
    assert (features[[c for c in FEATURE_COLS if "kurtosis" not in c]] >= 0).all().all()
    assert (features[[c for c in FEATURE_COLS if "kurtosis" in c]] >= 1 - 1e-10).all().all()
    assert set(features.condition) == {"35Hz12kN"}
    assert (features.measurement_idx == features.elapsed_minutes).all()
    counts = features.groupby("bearing_id").size()
    assert counts.tolist() == [123, 161, 158, 122, 52]
    bearings = set(counts.index)
    assert len(folds) == 25 and folds.fold_id.nunique() == 5
    assert not folds.duplicated(["fold_id", "bearing_id"]).any()
    assert set(folds.condition) == {"35Hz12kN"}
    assert len(endpoints) == len(quality) == 5
    assert set(endpoints.bearing_id) == set(quality.bearing_id) == bearings
    assert set(endpoints.condition) == {"35Hz12kN"}
    holdout = {}
    for fold, train, test in fold_splits(features, folds):
        assert set(train) | {test} == bearings and test not in holdout
        holdout[test] = fold
    q = quality.set_index("bearing_id")
    e = endpoints.set_index("bearing_id")
    for b, count in counts.items():
        t = features.loc[features.bearing_id == b, "measurement_idx"]
        assert sorted(t) == list(range(count))
        assert e.loc[b, "n_measurements"] == count
        assert e.loc[b, "end_idx"] == e.loc[b, "end_elapsed_minutes"] == count - 1
        assert all(q.loc[b, k] == count for k in ["expected_csv", "observed_csv", "validated_csv"])
        assert q.loc[b, "validated_sample_pairs"] == count * 32768
    return pd.DataFrame({"Lager": counts.index, "Messungen": counts.values,
                         "Endminute": counts.values - 1, "Test-Fold": [holdout[b] for b in counts.index]})


def healthy_reference(rows):
    return rows.sort_values(["bearing_id", "measurement_idx"]).groupby("bearing_id").head(N_HEALTHY)


def first_confirmed_alarm(result, column):
    count = 0
    previous = None
    for idx, flag in result.sort_values("measurement_idx")[["measurement_idx", column]].itertuples(index=False, name=None):
        if previous is not None and idx != previous + 1:
            count = 0
        count = count + 1 if flag else 0
        if count >= ALARM_N:
            return int(idx)
        previous = idx
    return np.nan


def fit_rms(reference):
    return reference[RMS_COLS].mean() + 3 * reference[RMS_COLS].std()


def som_qe(model, x):
    weights = model.get_weights()
    return np.array([np.linalg.norm(row - weights[model.winner(row)]) for row in x])


def fit_som(reference, calibration):
    scaler = StandardScaler()
    x_train = scaler.fit_transform(reference[FEATURE_COLS])
    model = MiniSom(5, 5, len(FEATURE_COLS), sigma=1.0, learning_rate=0.5,
                    neighborhood_function="gaussian", random_seed=42)
    model.random_weights_init(x_train)
    model.train_random(x_train, num_iteration=1000)
    x_cal = scaler.transform(calibration[FEATURE_COLS])
    threshold = float(np.percentile(som_qe(model, x_cal), 95))
    return scaler, model, threshold


def evaluate_anomalies(features, folds):
    features = features.sort_values(["bearing_id", "measurement_idx"])
    bearings = sorted(features.bearing_id.unique())
    evaluation, traces, thresholds, calibration_ids = [], {}, {}, {}
    case_som_model = case_scaler = None
    for fold, train_ids, test_id in fold_splits(features, folds):
        train = features[features.bearing_id.isin(train_ids)]
        test = features[features.bearing_id == test_id].copy()
        reference = healthy_reference(train)
        rms_thresholds = fit_rms(reference)
        rms = test.copy()
        for col in RMS_COLS:
            rms[col + "_anomaly"] = rms[col] > rms_thresholds[col]
        rms["anomaly"] = rms[[col + "_anomaly" for col in RMS_COLS]].any(axis=1)
        traces[(test_id, "RMS")] = rms
        thresholds[(test_id, "RMS")] = rms_thresholds
        # Deterministic independent calibration bearing, never the outer test bearing.
        calibration_id = bearings[(bearings.index(test_id) + 1) % len(bearings)]
        assert calibration_id in train_ids
        calibration_ids[test_id] = calibration_id
        for method, fit, cal in [
            ("SOM", reference, reference),
            ("SOM kalibriert", healthy_reference(train[train.bearing_id != calibration_id]),
             healthy_reference(train[train.bearing_id == calibration_id])),
        ]:
            scaler, model, threshold = fit_som(fit, cal)
            result = test.copy()
            result["som_qe"] = som_qe(model, scaler.transform(test[FEATURE_COLS]))
            result["anomaly"] = result.som_qe > threshold
            traces[(test_id, method)] = result
            thresholds[(test_id, method)] = threshold
            if test_id == CASE_BEARING and method == "SOM kalibriert":
                case_som_model, case_scaler = model, scaler
        # Endpoint used only after calculating alarms, for retrospective evaluation.
        end = int(test.measurement_idx.max())
        for method in METHODS:
            result = traces[(test_id, method)]
            alarm = first_confirmed_alarm(result, "anomaly")
            evaluation.append(dict(fold_id=fold, bearing_id=test_id, method=method, end_min=end,
                 first_anomaly_min=result.loc[result.anomaly, "measurement_idx"].min(),
                 alarm_min=alarm, lead_time_min=end-alarm, anomaly_count=int(result.anomaly.sum()),
                 anomaly_ratio_pct=result.anomaly.mean()*100,
                 early_anomaly_ratio_pct=result.head(N_HEALTHY).anomaly.mean()*100))
    evaluation = pd.DataFrame(evaluation)
    som_case = traces[(CASE_BEARING, "SOM kalibriert")]
    rms_case = traces[(CASE_BEARING, "RMS")]
    som_alarm = first_confirmed_alarm(som_case, "anomaly")
    rms_alarm = first_confirmed_alarm(rms_case, "anomaly")
    window = som_case[som_case.measurement_idx.between(som_alarm-ALARM_N+1, som_alarm)]
    x = case_scaler.transform(window[FEATURE_COLS])
    weights = case_som_model.get_weights()
    squared = np.array([(r - weights[case_som_model.winner(r)]) ** 2 for r in x])
    np.testing.assert_allclose(squared.sum(axis=1), window.som_qe.to_numpy()**2)
    sums = squared.sum(axis=0)
    contributions = pd.DataFrame({"Merkmal": FEATURE_COLS, "Beitrag": sums,
                                  "Beitrag_pct": sums / sums.sum()*100})
    contributions = contributions.sort_values("Beitrag_pct", ascending=False).reset_index(drop=True)
    periods = {}
    for name, alarm in [("SOM", som_alarm), ("RMS", rms_alarm)]:
        periods.update({name+" davor": (alarm-7, alarm-3), name+" Alarm": (alarm-2, alarm),
                        name+" danach": (alarm+1, alarm+5)})
    end = int(som_case.measurement_idx.max())
    periods["Endphase"] = (end-10, end)
    diagnosis = pd.DataFrame({name: som_case.loc[som_case.measurement_idx.between(start,stop), FEATURE_COLS].mean()
                              for name,(start,stop) in periods.items()})
    return evaluation, traces, thresholds, contributions, diagnosis, calibration_ids


def evaluate_rul(features, folds, endpoints):
    """Five-observation RMS window matching and median-duration baseline."""
    records = {b: group.sort_values("elapsed_minutes").to_dict("records")
               for b,group in features.groupby("bearing_id")}
    end_by_bearing = endpoints.set_index("bearing_id").end_elapsed_minutes.to_dict()
    predictions = []
    for fold,train_ids,test_id in fold_splits(features, folds):
        median_end = median(end_by_bearing[b] for b in train_ids)
        scales = [pstdev(float(r[col]) for b in train_ids for r in records[b]) or 1.0 for col in RMS_COLS]
        def window(rows,end):
            return tuple(float(r[col])/scale for r in rows[end-WINDOW_SIZE+1:end+1]
                         for col,scale in zip(RMS_COLS,scales))
        training_windows = {
            b: [(window(records[b],i), end_by_bearing[b]-float(records[b][i]["elapsed_minutes"]))
                for i in range(WINDOW_SIZE-1,len(records[b]))] for b in train_ids}
        test = records[test_id]
        for i in range(WINDOW_SIZE-1,len(test)):
            time = float(test[i]["elapsed_minutes"])
            query = window(test,i)
            matches = [min(candidates,key=lambda pair: sum((a-b)**2 for a,b in zip(query,pair[0])))[1]
                       for candidates in training_windows.values()]
            baseline,matching = max(0.,median_end-time),median(matches)
            actual = end_by_bearing[test_id]-time
            predictions.append(dict(fold_id=fold,bearing_id=test_id,elapsed_minutes=time,
                 rul_true=actual,rul_baseline=baseline,rul_matching=matching,
                 error_baseline=abs(baseline-actual),error_matching=abs(matching-actual)))
    prediction = pd.DataFrame(predictions)
    mae = prediction.groupby("bearing_id").agg(n_predictions=("elapsed_minutes","size"),
            mae_baseline_min=("error_baseline","mean"),mae_matching_min=("error_matching","mean"))
    return prediction,mae


def integrated_case(evaluation,prediction):
    case = prediction[prediction.bearing_id==CASE_BEARING].set_index("elapsed_minutes")
    events = evaluation[(evaluation.bearing_id==CASE_BEARING)&evaluation.method.isin(["SOM kalibriert","RMS"])]
    rows=[]
    for event in events.sort_values("alarm_min").itertuples():
        if not pd.isna(event.alarm_min) and event.alarm_min in case.index:
            rows.append({"event":event.method+" Alarm","elapsed_minutes":event.alarm_min,
                         **case.loc[event.alarm_min,["rul_true","rul_baseline","rul_matching"]].to_dict()})
    last=case.index.max()
    rows.append({"event":"Versuchsende","elapsed_minutes":last,
                 **case.loc[last,["rul_true","rul_baseline","rul_matching"]].to_dict()})
    return pd.DataFrame(rows)


def phase_errors(prediction,endpoints):
    phase=prediction.assign(phase=pd.cut(prediction.elapsed_minutes /
                    prediction.bearing_id.map(endpoints.set_index("bearing_id").end_elapsed_minutes),
                    [-.01,1/3,2/3,1],labels=["Anfang","Mitte","Ende"]))
    return (phase.groupby(["bearing_id","phase"],observed=True)[["error_baseline","error_matching"]]
            .mean().groupby("phase",observed=True).mean())
