# Zustandsüberwachung von Wälzlagern mit XJTU-SY

[![English](figures/languages/en.svg)](README.md) [![Deutsch](figures/languages/de-active.svg)](README.de.md) [![中文](figures/languages/zh.svg)](README.zh-CN.md)

HSBI · Kursprojekt in Diagnose und Predictive Maintenance

Dieses Projekt untersucht anhand der Schwingungsmessungen von XJTU-SY zwei Fragen: **Wann tritt eine anhaltende Anomalie auf? Wie viel Zeit bleibt mit den bis dahin vorliegenden Messungen voraussichtlich bis zum Versuchsende?**

## Team

| Mitglied | Aufgaben |
|---|---|
| Haocheng Feng | Datenaufbereitung, Merkmalsextraktion und abschließende Zusammenführung der Notebooks |
| Sihan Liu | Anomalieerkennung und Interpretation: RMS-Baseline, SOM und Merkmalsbeiträge |
| Zhenning Yu | Restnutzungsdauer (RUL): Median-Baseline, Vergleich von Zustandsverläufen und Fehleranalyse |

## Projektstand

Der aufbereitete Datensatz umfasst **616 Messungen von fünf Lagern bei 35 Hz und 12 kN**. Für jede Messung werden RMS, Kurtosis und die Leistung im Frequenzband von 1 bis 5 kHz für den horizontalen und vertikalen Schwingungskanal berechnet. Die Grafik zeigt die RMS-Verläufe aller fünf Lager. Die Punkte markieren die letzten Messungen, keine Alarme.

![Horizontale und vertikale RMS-Verläufe für fünf Lager](figures/rms_all_bearings.png)

| Phase | Stand | Notebook oder Dokumentation |
|---|---|---|
| Datenaufbereitung und Merkmale | Abgeschlossen | [Daten und Merkmale](notebooks/01_data_and_features.de.ipynb) · [Datenwörterbuch](docs/data-dictionary.de.md) |
| Anomalieerkennung | Versuchsplan | [RMS-Baseline und selbstorganisierende Karte (SOM)](notebooks/02_anomaly_detection.de.ipynb) |
| Restnutzungsdauer (RUL) | Versuchsplan | [Median als Baseline und Vergleich von Zustandsverläufen](notebooks/03_rul.de.ipynb) |

## Nächste Schritte

- RMS-Baseline und SOM-Erkennung implementieren, einschließlich einer dokumentierten Regel für anhaltende Alarme und einer Interpretation der Merkmalsbeiträge.
- Die Median-Baseline mit dem Vergleich von Zustandsverläufen vergleichen und den RUL-MAE pro Lager sowie insgesamt angeben.
- Die Experimente in einem abschließenden Notebook mit reproduzierbaren Ergebnissen und einer Diskussion der Grenzen zusammenführen.

## Einrichtung und Zusammenarbeit

Verwende eine eigene Python-Umgebung für dieses Projekt. Die englischen Notebooks sind die maßgebliche Implementierung; halte die deutschen und chinesischen Versionen bei Änderungen an Methoden oder Ergebnissen auf demselben Stand.

1. Klone oder aktualisiere das Repository. Die [aufbereiteten Daten](docs/data-dictionary.de.md) liegen bereits unter `data/`: [features.csv](data/features.csv), [folds.csv](data/folds.csv) und [endpoints.csv](data/endpoints.csv). Die Notebooks lesen diese Dateien direkt ein. Die Rohmessungen sind nicht enthalten. Nach der Installation der Abhängigkeiten lassen sich die Dateien mit `python scripts/extract_features.py /path/to/35Hz12kN --out data` aus dem Originaldatensatz neu erzeugen.
2. Führe im Repository-Verzeichnis `python -m pip install -r requirements.txt` und danach `jupyter lab` aus.
3. Beginne mit Notebook 01. Entwickelt für Anomalieerkennung und RUL jeweils in einem eigenen Branch. Fügt ausführbaren Code, die wichtigsten Abbildungen und eine kurze Interpretation hinzu. Startet vor dem Zusammenführen den Kernel neu und führt alle Zellen aus.

Beide Experimente verwenden dieselbe Aufteilung: Pro Falte dienen vier Lager zum Training und ein Lager zum Test. Vorverarbeitung und Schwellenwerte werden ausschließlich anhand der Trainingsdaten festgelegt. Die RUL wird anhand der letzten Messung jedes Versuchs bewertet. Der erste Anomaliealarm belegt keinen Ausfallzeitpunkt. Da wir nur eine Betriebsbedingung betrachten, lassen sich die Ergebnisse nicht ohne weitere Prüfung auf andere Bedingungen übertragen.

Quellen: [Dokumentation zum XJTU-SY-Datensatz](https://biaowang.tech/xjtu-sy-bearing-datasets/) · [Originalpublikation](https://doi.org/10.1109/TR.2018.2882682)
