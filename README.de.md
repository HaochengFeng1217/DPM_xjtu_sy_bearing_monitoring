# Zustandsüberwachung und Restnutzungsdauer von Wälzlagern

[![English](figures/languages/en.svg)](README.md) [![Deutsch](figures/languages/de-active.svg)](README.de.md) [![中文](figures/languages/zh.svg)](README.zh-CN.md)

**Hochschule Bielefeld (HSBI) · Diagnose und Predictive Maintenance · WS 2026/27**
Prof. Dr. Alexander Maier · Haocheng Feng · Sihan Liu · Zhenning Yu

**Projektziel:** Wann tritt eine anhaltende Auffälligkeit auf, welche Befunde deuten auf einen Schaden hin, und wie viel Zeit bleibt? Wir vergleichen nachvollziehbare Verfahren anhand von fünf realen Lagerversuchen unter einheitlicher Betriebsbedingung.

## Abgabe und Begutachtung

| Dokument | Inhalt |
| --- | --- |
| **[Abschluss-Notebook (DPM_Final.ipynb)](notebooks/DPM_Final.ipynb)** | Zentrale Abgabe: ausführbares deutsches Jupyter Notebook mit CRISP-DM, Datenaufbereitung, allen Experimenten, Diagnose und Evaluation. |
| **[Abschlussbericht](docs/final-report.de.md)** · [English](docs/final-report.md) · [中文](docs/final-report.zh-CN.md) | Vollständige Lesefassung im Browser: Vorgehen, Ergebnisse, Herausforderungen, Interpretation und Grenzen; auch bei fehlgeschlagener Notebook-Vorschau. |
| [Präsentation (.pptx)](presentation/DPM_XJTU_SY_Presentation.pptx) · [Präsentationsübersicht](docs/presentation.de.md) | 20 Folien auf Deutsch, 15–20 Minuten, PowerPoint/WPS-Datei mit Sprechernotizen (DE/ZH). |
| [Ergebnisse und Grafiken](results/README.md) | Sieben reproduzierte CSV-Tabellen und sechs Grafiken, jeweils direkt verlinkt. |

## Zentrale Ergebnisse

| Datenbasis und Evaluation | Anomalie-Erkennung | Restnutzungsdauer (RUL) |
| --- | --- | --- |
| **5 Lager** · 616 Aufnahmen | **100 % → 32 %** | **37,79 → 32,93 min** |
| 35 Hz / 12 kN; sechs Merkmale; fünf Leave-One-Bearing-Out-Durchläufe | Auffällige Anfangsmessungen: ursprüngliche → kalibrierte SOM (RMS: 20 %) | MAE, fünf Lager gleich gewichtet (Median-Baseline → Verlaufsabgleich) |

| RUL-Auswertung | Median-Baseline | RMS-Verlaufsabgleich |
| --- | ---: | ---: |
| Fünf Lager gleich gewichtet | 37,79 min | **32,93 min** |
| 596 Prognosezeitpunkte gleich gewichtet | **31,14 min** | 34,94 min |

Der lagergewichtete MAE sinkt um 12,9 %, der Verlaufsabgleich verbessert jedoch nur zwei von fünf Lagern. Die Rangfolge hängt von der Gewichtung ab. Die SOM-Kalibrierung ist explorativ; Anfangsauffälligkeiten sind ohne zeitpunktbezogene Gesundheitslabels keine gemessene Fehlalarmrate.

**Integrierter Fall – Bearing1_2:** Die kalibrierte SOM bestätigt den Alarm in Minute 12, RMS in Minute 40; letzte Messung in Minute 160. Beide RUL-Verfahren unterschätzen die Restzeit zum jeweiligen Alarmzeitpunkt. Merkmalsbeiträge erklären die Modellentscheidung; der dokumentierte Außenringschaden ist ein nachträglicher Befund. [Fallstudie: Ergebnisse](results/integrated_case.csv).

<details>
<summary><strong>Zentrale Grafiken anzeigen</strong></summary>

![Alarmvergleich](figures/final/anomaly_overview.png)

![RUL-Fehlervergleich](figures/final/rul_mae.png)

[Alle Grafiken und Tabellen](results/README.md)

</details>

## Beiträge der Projektmitglieder

| Teil | Mitglied | Originalbeitrag |
| --- | --- | --- |
| 01 · Daten und Merkmale | Haocheng Feng | [Notebook](notebooks/01_data_and_features.de.ipynb) · [Dokumentation](docs/01_data_and_features.de.md) – Vorbereitung, Merkmalsextraktion und Prüfung |
| 02 · Anomalie-Erkennung und Diagnose | Sihan Liu | [Notebook](notebooks/02_anomaly_detection.de.ipynb) – RMS, SOM, Kalibrierung, Diagnose |
| 03 · Restnutzungsdauer | Zhenning Yu | [Notebook](notebooks/03_rul.de.ipynb) – Median-Baseline, Verlaufsabgleich, MAE |
| 04 · Integration | Haocheng Feng | [Abschluss-Notebook](notebooks/DPM_Final.ipynb) · [Fallstudie und Fazit](docs/final-report.de.md#6-diagnose-und-integrierte-fallstudie--bearing1_2) – gemeinsames Evaluationsprotokoll und Interpretation |

Die konsolidierten [Ergebnisse](results/README.md) sind die Referenz für die Abschlussauswertung; [anomaly_results/](anomaly_results/) enthält die individuellen Exporte. Weitere Sprachfassungen stehen unter [notebooks/](notebooks/).

## Reproduzierbarkeit

Python 3.12 in einer eigenen Umgebung empfohlen. Im Repository-Verzeichnis:

```bash
python -m pip install -r requirements.txt
python scripts/bearing_data.py
python -m scripts.project_report
python -m unittest discover -s tests
python -m jupyter lab notebooks/DPM_Final.ipynb
```

Alternativ das [Abschluss-Notebook](notebooks/DPM_Final.ipynb) herunterladen und nach Installation der Abhängigkeiten alle Zellen in JupyterLab ausführen. Die vier aufbereiteten CSV-Dateien sind überprüft und eingebettet. Der Rohdaten-Download ist zur Reproduktion der Modellversuche nicht erforderlich.

[Abhängigkeiten](requirements.txt) · [Aufbereitete Daten](data/README.md) · [Merkmalsdefinitionen](docs/data-dictionary.de.md) · [Modellcode](scripts/project_models.py) · [Tests](tests/)

## Auswertung und Grenzen

- Vier vollständige Lager zum Training, eines zum Test je Durchlauf. Skalierung und Schwellen verwenden ausschließlich Trainingsdaten. Die RUL-Prognose verwendet nur aktuell und zuvor verfügbare Testbeobachtungen.
- Die letzte Messung definiert den retrospektiven Endpunkt. Testende und Schadensbefund gehen nicht als Eingaben in die Prognose ein.
- Der nachträgliche Schadensbefund ist kein Nachweis des genauen Schadensbeginns. Ohne zeitpunktbezogene Gesundheitslabels sind Accuracy, F1 und eine tatsächliche Fehlalarmrate nicht zuverlässig bestimmbar. Eine industrielle Übertragbarkeit ist für fünf Lager unter einem Lastfall nicht belegt.

**Quellen:** [XJTU-SY-Datensatz](https://biaowang.tech/xjtu-sy-bearing-datasets/) · [Wang et al. (2020), IEEE Transactions on Reliability](https://doi.org/10.1109/TR.2018.2882682) · HSBI DPM-Aufgabenstellung und CRISP-DM-Kursmaterialien.
