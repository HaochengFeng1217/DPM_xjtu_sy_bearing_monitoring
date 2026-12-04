"""Regenerate results and figures from the prepared data."""
from pathlib import Path
import pandas as pd
from matplotlib import pyplot as plt
from .project_models import validate_data, evaluate_anomalies, evaluate_rul, integrated_case, phase_errors
from .project_figures import data_overview, anomaly_overview, rul_overview, rul_trajectories, diagnosis_overview, case_rul
ROOT=Path(__file__).resolve().parents[1]

def run_project(root=ROOT):
    features,folds,endpoints,quality=[pd.read_csv(root/"data"/(n+".csv")) for n in ["features","folds","endpoints","data_quality"]]
    summary=validate_data(features,folds,endpoints,quality)
    a,traces,thresholds,c,d,calibration=evaluate_anomalies(features,folds)
    p,m=evaluate_rul(features,folds,endpoints)
    case=integrated_case(a,p); phases=phase_errors(p,endpoints)
    results=root/"results"; figures=root/"figures/final"
    results.mkdir(parents=True,exist_ok=True);figures.mkdir(parents=True,exist_ok=True)
    for name,table,index in [("anomaly_evaluation",a,False),("som_feature_contributions",c,False),
        ("diagnosis_statistics",d,True),("rul_predictions",p,False),("rul_mae",m,True),
        ("rul_phase_mae",phases,True),("integrated_case",case,False)]:
        table.to_csv(results/(name+".csv"),index=index,float_format="%.10g")
    for name,fig in [("data_rms",data_overview(features)),("anomaly_overview",anomaly_overview(a)),
        ("rul_mae",rul_overview(m,p)),("rul_trajectories",rul_trajectories(p)),
        ("diagnosis",diagnosis_overview(traces,thresholds,c)),("case_rul",case_rul(p,case))]:
        fig.savefig(figures/(name+".png"),dpi=140,facecolor="white");plt.close(fig)
    return summary

if __name__=="__main__":
    print(run_project())
