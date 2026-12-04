"""Numerical regression and time-causality checks for the completed student project."""
import unittest
from pathlib import Path
import numpy as np
import pandas as pd
from scripts.project_models import *
ROOT=Path(__file__).resolve().parents[1]
class ProjectTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.f,cls.s,cls.e,cls.q=[pd.read_csv(ROOT/"data"/(n+".csv")) for n in ["features","folds","endpoints","data_quality"]]
        cls.a,cls.traces,cls.t,cls.c,cls.d,cls.cal=evaluate_anomalies(cls.f,cls.s)
        cls.p,cls.m=evaluate_rul(cls.f,cls.s,cls.e)
    def test_data(self):
        self.assertEqual(validate_data(self.f,self.s,self.e,self.q).Messungen.sum(),616)
    def test_alarm_gap(self):
        frame=pd.DataFrame({"measurement_idx":[1,2,4,5,6],"alarm":[True]*5})
        self.assertEqual(first_confirmed_alarm(frame,"alarm"),6)
        frame.loc[3,"alarm"]=False
        self.assertTrue(np.isnan(first_confirmed_alarm(frame,"alarm")))
    def test_original_alarm_results(self):
        a=self.a.pivot(index="bearing_id",columns="method",values="alarm_min").reindex(columns=METHODS)
        np.testing.assert_allclose(a,[[80,2,15],[40,2,12],[96,2,42],[np.nan,2,np.nan],[2,2,2]],equal_nan=True)
        np.testing.assert_allclose(self.a.groupby("method").early_anomaly_ratio_pct.mean().reindex(METHODS),[20,100,32])
        np.testing.assert_allclose(self.c.Beitrag_pct,[78.3391716865,13.5313922606,6.33424478948,.850126719293,.472667505610,.472397038445],rtol=1e-7)
    def test_rul(self):
        self.assertEqual(len(self.p),596)
        np.testing.assert_allclose(self.m.mae_baseline_min,[17,33.6560509554,31.2922077922,18.5,88.5])
        np.testing.assert_allclose(self.m.mae_matching_min,[19.9411764706,54.2484076433,11.737012987,62.1186440678,16.5833333333])
    def test_future_held_out_values_do_not_change_prefix(self):
        f=self.f.copy(); e=self.e.copy()
        f.loc[(f.bearing_id==CASE_BEARING)&(f.elapsed_minutes>40),RMS_COLS]*=20
        e.loc[e.bearing_id==CASE_BEARING,"end_elapsed_minutes"]+=20
        changed,_=evaluate_rul(f,self.s,e)
        def prefix(p):
            return p[(p.bearing_id==CASE_BEARING)&(p.elapsed_minutes<=40)][["rul_baseline","rul_matching"]].reset_index(drop=True)
        pd.testing.assert_frame_equal(prefix(self.p),prefix(changed))
    def test_combined_case(self):
        result=integrated_case(self.a,self.p)
        np.testing.assert_allclose(result[["elapsed_minutes","rul_true","rul_baseline","rul_matching"]],
                                  [[12,148,109.5,65.5],[40,120,81.5,45],[160,0,0,0]])
if __name__=="__main__":unittest.main()
