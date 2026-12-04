# 01 · Daten und Merkmale

**Beitrag:** Haocheng Feng · **Projektteam:** Haocheng Feng, Sihan Liu, Zhenning Yu

[English](01_data_and_features.md) · **Deutsch** · [中文](01_data_and_features.zh-CN.md)

[Ausführbares Notebook öffnen](../notebooks/01_data_and_features.de.ipynb) · [Aufbereitete CSV-Dateien](../data/README.md) · [Projektstartseite](../README.de.md)

Jede Zeile fasst **1,28 Sekunden Schwingung** zusammen, in zwei Richtungen mit 25,6 kHz abgetastet. Jede Minute beginnt eine neue Aufnahme. Minute 1 bezeichnet die zweite Aufnahme, nicht den zweiten Abtastwert eines kontinuierlichen Signals.

## 1 · Datengrundlage prüfen

Wir gleichen die Zeitachse jedes Lagers mit dem Versuchsende und der Zahl der Quelldateien ab. Jedes Lager muss genau einmal als Testlager dienen; die übrigen vier bilden den Trainingssatz. Beginnt die Zählung bei null, liegt die letzte von 123 Messungen bei Minute 122.

| Lager | Anzahl | Endminute | Test-Fold |
| --- | ---: | ---: | --- |
| `Bearing1_1` | 123 | 122 | `fold_1` |
| `Bearing1_2` | 161 | 160 | `fold_2` |
| `Bearing1_3` | 158 | 157 | `fold_3` |
| `Bearing1_4` | 122 | 121 | `fold_4` |
| `Bearing1_5` | 52 | 51 | `fold_5` |

616 Messungen; alle vier Tabellen stimmen überein.

## 2 · Eine Aufnahme lesen

Die sechs Werte unten stammen aus Minute 0 von `Bearing1_1`. Der Effektivwert (RMS) beschreibt die Schwingungsstärke, die Pearson-Kurtosis reagiert auf impulsartige Spitzen, und die Bandleistung erfasst den Beitrag des gewählten Frequenzbands. Beide Modelle können dieselbe Spaltenfolge aus `FEATURE_COLUMNS` verwenden. Die zwei Richtungen können sich unterschiedlich entwickeln.

| Merkmal | Wert |
| --- | ---: |
| `rms_horizontal` | 0.5639 |
| `rms_vertical` | 0.5605 |
| `kurtosis_horizontal` | 3.0714 |
| `kurtosis_vertical` | 2.9753 |
| `bandpower_1_5khz_horizontal` | 0.1739 |
| `bandpower_1_5khz_vertical` | 0.1221 |

## 3 · Beide Richtungen im Verlauf vergleichen

![Horizontale und vertikale RMS-Verläufe von fünf Lagern; Punkte markieren die letzte Messung.](../figures/rms_all_bearings.png)

Beide Diagramme haben dieselbe Skala. Bei `Bearing1_2` beträgt der letzte vertikale RMS-Wert **11,60**, der horizontale **6,96** (in der Einheit des Rohsignals). `Bearing1_5` endet bei **Minute 51**, `Bearing1_2` erst bei **Minute 160**. Ein Punkt markiert die letzte Messung; weder der erste Alarm noch der Schadensbeginn lässt sich daran ablesen.

[Weiter: Anomalieerkennung und Diagnose](../notebooks/02_anomaly_detection.de.ipynb) · [Weiter: RUL-Bewertung](../notebooks/03_rul.de.ipynb) · [Merkmalsdefinitionen und Rohdaten](data-dictionary.de.md)

<details>
<summary>Python-Quellcode</summary>

```python
from pathlib import Path
import sys

ROOT = next(p for p in (Path.cwd(), *Path.cwd().parents)
            if (p / "scripts" / "bearing_data.py").is_file())
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.bearing_data import FEATURE_COLUMNS, load_inputs

features, folds = load_inputs(ROOT / "data")
```

```python
from scripts.bearing_data import validate_prepared

summary = validate_prepared(ROOT / "data")
print('Lager        Anzahl  Endminute   Testdurchlauf')
for bearing, records, last_minute, test_fold in summary:
    print(f"{bearing:<12} {records:>7} {last_minute:>11}   {test_fold}")
print('{} Messungen; alle vier Tabellen stimmen überein.'.format(sum(row[1] for row in summary)))
```

```python
row = next(r for r in features if r["bearing_id"] == "Bearing1_1" and r["measurement_idx"] == 0)
for key in FEATURE_COLUMNS:
    print(f"{key:28s} {row[key]:.4f}")
```

```python
from io import BytesIO
from IPython.display import Image, display
from scripts.extract_features import rms_figure

buffer = BytesIO()
rms_figure(features).savefig(buffer, format="png", dpi=160)
display(Image(data=buffer.getvalue(), alt='Horizontale und vertikale RMS-Verläufe von fünf Lagern; Punkte markieren die letzte Messung.'))
```

</details>
