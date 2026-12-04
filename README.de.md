# Zustandsüberwachung von Wälzlagern mit XJTU-SY

[![English](figures/languages/en.svg)](README.md) [![Deutsch](figures/languages/de-active.svg)](README.de.md) [![中文](figures/languages/zh.svg)](README.zh-CN.md)

HSBI · Diagnose und Predictive Maintenance · WS 2026/27

**Wann tritt eine anhaltende Auffälligkeit auf, welche Befunde deuten auf einen Schaden hin, und wie viel Zeit bleibt?** Wir vergleichen Methoden anhand von fünf realen Lagerversuchen bei 35 Hz / 12 kN.

## Abschluss

| Dokument | Inhalt |
| --- | --- |
| [DPM_Final.ipynb](notebooks/DPM_Final.ipynb) | Ausführbares deutsches Abschluss-Notebook mit CRISP-DM, allen Experimenten, Fallstudie und eingebetteten Daten |
| [Abschlussbericht](docs/final-report.de.md) · [English](docs/final-report.md) · [中文](docs/final-report.zh-CN.md) | Lesefassung mit Ergebnissen und Diskussion |
| [15-Minuten-Präsentation](docs/presentation.de.md) | Ablauf, Redeanteile, Grafiken und mögliche Rückfragen |
| [Ergebnisdateien](results/README.md) | Sieben reproduzierte CSV-Tabellen und sechs Grafiken |

## Zentrale Ergebnisse

| Kennzahl | Ergebnis |
| --- | --- |
| Daten | 616 Aufnahmen, sechs Merkmale, fünf Lager; Leave-One-Bearing-Out |
| Auffällige Anfangsmessungen | RMS 20 %, SOM 100 %, kalibrierte SOM 32 % |
| Gesamt-MAE der RUL | Median-Baseline **37,79 min**; Verlaufsabgleich **32,93 min** |
| Fallstudie | Bearing1_2: kalibrierte SOM in Minute 12, RMS in Minute 40, letzte Messung in Minute 160 |

![Alarmvergleich](figures/final/anomaly_overview.png)

![RUL-Fehlervergleich](figures/final/rul_mae.png)

Der gleichgewichtete Gesamt-MAE sinkt um 12,9 %, der Verlaufsabgleich verbessert jedoch nur zwei von fünf Lagern. Die SOM-Kalibrierung ist explorativ; anfängliche Auffälligkeiten sind ohne zeitpunktbezogene Gesundheitslabels keine gemessene Fehlalarmrate.

## Team

| Mitglied | Abgeschlossener Beitrag |
| --- | --- |
| Haocheng Feng | [01 · Daten und Merkmale](docs/01_data_and_features.de.md) · [Notebook](notebooks/01_data_and_features.de.ipynb) – Vorbereitung, Prüfung, Integration |
| Sihan Liu | [02 · Anomalieerkennung und Diagnose](notebooks/02_anomaly_detection.de.ipynb) – RMS, SOM, Kalibrierung und Diagnose |
| Zhenning Yu | [03 · Restnutzungsdauer (RUL)](notebooks/03_rul.de.ipynb) – Median-Baseline, Verlaufsabgleich, MAE |

## Lokal ausführen

Python 3.12 in einer eigenen Umgebung empfohlen. Im Repository-Verzeichnis:

```bash
python -m pip install -r requirements.txt
python scripts/bearing_data.py
python -m scripts.project_report
python -m unittest discover -s tests
python -m jupyter lab notebooks/DPM_Final.ipynb
```

Das Abschluss-Notebook funktioniert auch allein mit der überprüften eingebetteten CSV-Kopie. Die Rohdaten sind für die Experimente nicht nötig. [Aufbereitete Daten](data/README.md) · [Merkmalsdefinitionen und Rohdaten](docs/data-dictionary.de.md) · [Quellcode](scripts/project_models.py).

## Auswertung

- Vier vollständige Lager zum Training, eines zum Test je Fold. Anpassung nur anhand der Trainingslager; RUL nur mit bis dahin verfügbaren Beobachtungen.
- Die letzte Messung definiert den retrospektiven Endpunkt. Das Testende wird nicht als Vorhersageeingabe verwendet.
- Der Schadensbefund nach Versuchsende ist kein Nachweis des genauen Schadensbeginns. Ergebnisse gelten für den untersuchten Lastfall.

Quellen: [XJTU-SY-Datensatz](https://biaowang.tech/xjtu-sy-bearing-datasets/) · [Wang et al. (2020)](https://doi.org/10.1109/TR.2018.2882682).
