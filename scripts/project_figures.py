"""German report figures; intentionally shared by the three presentation languages."""
import matplotlib.pyplot as plt
import numpy as np
from .project_models import CASE_BEARING, METHODS, RMS_COLS, first_confirmed_alarm

COLORS = {"RMS": "#0072b2", "SOM": "#939ba3", "SOM kalibriert": "#009e73",
          "Median-Baseline": "#d55e00", "Verlaufsabgleich": "#0072b2"}

def style(ax, grid="y"):
    ax.spines[["right", "top"]].set_visible(False)
    ax.grid(axis=grid, alpha=.22)
    ax.set_axisbelow(True)

def data_overview(features):
    fig, axes = plt.subplots(2,1,figsize=(9,5.4),sharex=True,sharey=True,layout="constrained")
    palette = ["#0072b2","#d55e00","#009e73","#825297","#775500"]
    for ax,col,title in zip(axes,RMS_COLS,["Horizontal","Vertikal"]):
        for (b,rows),color in zip(features.groupby("bearing_id"),palette):
            ax.plot(rows.elapsed_minutes,rows[col],color=color,label=b,linewidth=1.4)
            ax.scatter(rows.elapsed_minutes.iloc[-1],rows[col].iloc[-1],color=color,s=16,zorder=3)
        ax.set_ylabel(f"{title} RMS\n(Rohsignaleinheit)")
        style(ax)
    axes[0].set_ylim(0,1.08*features[RMS_COLS].max().max())
    axes[0].legend(ncols=3,fontsize=8,frameon=False)
    axes[-1].set_xlabel("Zeit seit Messbeginn [min]")
    fig.suptitle("Schwingungsverläufe | 35 Hz · 12 kN",fontweight="bold")
    return fig

def anomaly_overview(evaluation):
    fig,(ax,early)=plt.subplots(1,2,figsize=(11,4.2),layout="constrained",gridspec_kw={"width_ratios":[1.35,1]})
    bearings=sorted(evaluation.bearing_id.unique())
    for i,b in enumerate(bearings):
        rows=evaluation[evaluation.bearing_id==b].set_index("method")
        end=rows.end_min.iloc[0]
        ax.hlines(i,0,end,color="#c3cbd4",linewidth=2)
        ax.scatter(end,i,marker="x",s=45,c="#252525",label="Letzte Messung" if i==0 else None)
        for method,off,marker in zip(METHODS,[-.18,0,.18],["o","s","^"]):
            t=rows.loc[method,"alarm_min"]
            if np.isfinite(t):
                ax.scatter(t,i+off,color=COLORS[method],marker=marker,s=35,label=method if i==0 else None)
    ax.set(yticks=range(len(bearings)),yticklabels=bearings,xlabel="Zeit seit Messbeginn [min]",title="Bestätigte Alarme")
    ax.invert_yaxis()
    ax.legend(loc="lower right",fontsize=8,frameon=False)
    style(ax,"x")
    ax.text(0,-.26,"Kein Marker: kein bestätigter Alarm.",transform=ax.transAxes,fontsize=8)
    for i,method in enumerate(METHODS):
        values=evaluation[evaluation.method==method].set_index("bearing_id").loc[bearings,"early_anomaly_ratio_pct"]
        early.bar(np.arange(len(bearings))+(i-1)*.24,values,.23,color=COLORS[method],label=method)
    early.set(xticks=range(len(bearings)),xticklabels=[b.replace("Bearing","") for b in bearings],
              ylabel="Auffällige Messungen [%]",ylim=(0,110),title="Erste 10 Messungen")
    style(early)
    fig.suptitle("Anomalie-Erkennung | fünf Testlager",fontweight="bold")
    return fig

def rul_overview(mae,prediction):
    fig,(ax,overall)=plt.subplots(1,2,figsize=(10,3.8),layout="constrained",gridspec_kw={"width_ratios":[1.8,1]})
    x=np.arange(len(mae))
    for i,(col,method) in enumerate([("mae_baseline_min","Median-Baseline"),("mae_matching_min","Verlaufsabgleich")]):
        ax.bar(x+(i-.5)*.35,mae[col],.35,color=COLORS[method],label=method)
    ax.set(xticks=x,xticklabels=[b.replace("Bearing","") for b in mae.index],ylabel="MAE [min]",title="Fehler pro Testlager")
    ax.legend(frameon=False,fontsize=8);style(ax)
    y=mae[["mae_baseline_min","mae_matching_min"]].mean()
    bars=overall.bar(["Baseline","Verlauf"],y,color=[COLORS["Median-Baseline"],COLORS["Verlaufsabgleich"]],width=.55)
    overall.bar_label(bars,labels=[f"{v:.2f}" for v in y],padding=4)
    overall.set(ylabel="MAE [min]",ylim=(0,max(y)*1.25),title="Lager gleich gewichtet")
    style(overall)
    fig.suptitle(f"RUL | {len(prediction)} gemeinsame Vorhersagezeitpunkte",fontweight="bold")
    return fig

def rul_trajectories(prediction):
    fig,axes=plt.subplots(2,3,figsize=(11,6),sharey=True,layout="constrained")
    for ax,(bearing,rows) in zip(axes.flat,prediction.groupby("bearing_id")):
        ax.plot(rows.elapsed_minutes,rows.rul_true,color="#252525",label="Tatsächliche RUL",linewidth=1.5)
        ax.plot(rows.elapsed_minutes,rows.rul_baseline,linestyle="--",color=COLORS["Median-Baseline"],label="Median-Baseline")
        ax.plot(rows.elapsed_minutes,rows.rul_matching,color=COLORS["Verlaufsabgleich"],label="Verlaufsabgleich",linewidth=1.2)
        ax.set(title=bearing,xlabel="Minute",ylabel="RUL [min]");style(ax)
    axes.flat[-1].axis("off")
    handles,labels=axes.flat[0].get_legend_handles_labels()
    axes.flat[-1].legend(handles,labels,frameon=False,loc="center")
    fig.suptitle("RUL-Verläufe | ab der fünften Messung",fontweight="bold")
    return fig

def diagnosis_overview(traces,thresholds,contributions):
    fig,(ax,bars)=plt.subplots(1,2,figsize=(11,4.1),layout="constrained")
    rows=traces[(CASE_BEARING,"RMS")]
    rows=rows[rows.measurement_idx<=60]
    for col,label,color in zip(RMS_COLS,["Horizontal","Vertikal"],["#0072b2","#d55e00"]):
        ax.plot(rows.measurement_idx,rows[col],label=label,color=color)
        ax.axhline(thresholds[(CASE_BEARING,"RMS")][col],color=color,linestyle=":",alpha=.7)
    for method,color in [("SOM kalibriert",COLORS["SOM kalibriert"]),("RMS","#444444")]:
        t=first_confirmed_alarm(traces[(CASE_BEARING,method)],"anomaly")
        ax.axvline(t,color=color,linestyle="--",label=f"{method}: {t} min")
    ax.set(xlim=(0,60),xlabel="Minute",ylabel="RMS (Rohsignaleinheit)",title="Anfangsphase und Alarmzeitpunkte")
    ax.legend(fontsize=8,frameon=False);style(ax)
    names={"rms_horizontal":"RMS H","rms_vertical":"RMS V","kurtosis_horizontal":"Kurtosis H","kurtosis_vertical":"Kurtosis V",
           "bandpower_1_5khz_horizontal":"Bandleistung H","bandpower_1_5khz_vertical":"Bandleistung V"}
    c=contributions.sort_values("Beitrag_pct")
    rects=bars.barh(c.Merkmal.map(names),c.Beitrag_pct,color="#009e73")
    bars.bar_label(rects,labels=[f"{v:.1f} %" for v in c.Beitrag_pct],padding=3,fontsize=8)
    bars.set(xlim=(0,100),xlabel="Anteil am quadrierten QE [%]",title="Merkmalsbeiträge zum SOM-Alarm");style(bars,"x")
    fig.suptitle("Fallstudie Bearing1_2 | Alarm ist kein Nachweis des Schadensbeginns",fontweight="bold")
    return fig

def case_rul(prediction,case):
    rows=prediction[prediction.bearing_id==CASE_BEARING]
    fig,ax=plt.subplots(figsize=(9,4),layout="constrained")
    ax.plot(rows.elapsed_minutes,rows.rul_true,color="#252525",label="Tatsächliche RUL")
    ax.plot(rows.elapsed_minutes,rows.rul_baseline,linestyle="--",color=COLORS["Median-Baseline"],label="Median-Baseline")
    ax.plot(rows.elapsed_minutes,rows.rul_matching,color=COLORS["Verlaufsabgleich"],label="Verlaufsabgleich")
    for event in case.itertuples():
        if event.event=="Versuchsende":continue
        color=COLORS["SOM kalibriert"] if "SOM" in event.event else "#444444"
        ax.axvline(event.elapsed_minutes,linestyle=":",color=color,linewidth=1.6,label=f"{event.event} ({event.elapsed_minutes:.0f} min)")
        ax.scatter([event.elapsed_minutes]*3,[event.rul_true,event.rul_baseline,event.rul_matching],
                   color=["#252525",COLORS["Median-Baseline"],COLORS["Verlaufsabgleich"]],zorder=3,s=22)
    ax.set(xlabel="Zeit seit Messbeginn [min]",ylabel="RUL [min]",title="Bearing1_2 | RUL zu den bestätigten Alarmzeitpunkten")
    ax.legend(frameon=False,fontsize=8,ncol=2);style(ax)
    return fig
