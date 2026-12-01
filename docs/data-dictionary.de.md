# XJTU-SY-Datenwörterbuch (35 Hz / 12 kN)

[English](data-dictionary.md) · [Projektstartseite](../README.de.md) · **Deutsch** · [中文](data-dictionary.zh-CN.md)

Der Datensatz umfasst alle fünf Lager unter dieser Betriebsbedingung und dient beiden Experimenten als Grundlage. Beide Experimente verwenden dieselbe Aufteilung nach Lagern.

| Datei | Inhalt und Zweck |
|---|---|
| [features.csv](../data/features.csv) | 616 Zeilen, jeweils eine Schwingungsmessung. Enthält Kennungen, Zeit und sechs Schwingungsmerkmale. |
| [folds.csv](../data/folds.csv) | Pro Lager und Durchlauf eine Zeile, mit der Rolle `train` oder `test`. Jeder der fünf Durchläufe enthält vier Trainingslager und ein Testlager. |
| [endpoints.csv](../data/endpoints.csv) | Anzahl der Messungen, Index und relative Zeit der letzten Messung sowie das gemeldete beschädigte Bauteil je Lager. Dient zur Bildung der Zielwerte, zur Bewertung und zur Fallinterpretation. |
| [data_quality.csv](../data/data_quality.csv) | Erwartete, vorhandene und validierte Quelldateien pro Lager. |
| [rms_all_bearings.png](../figures/rms_all_bearings.png) | Horizontale und vertikale RMS-Verläufe. Die Punkte markieren die letzten Messungen, keine Alarme. |
| [extract_features.py](../scripts/extract_features.py) | Erstellt Tabellen und Grafik aus den Original-CSV-Dateien. |
| [bearing_data.py](../scripts/bearing_data.py) | Lädt und prüft die aufbereiteten Tabellen. |

## Merkmale und Zeitachse

- `bearing_id` und `condition` identifizieren Lager und Betriebsbedingung. `measurement_idx` beginnt bei null und entspricht für die erste Messung der Quelldatei `1.csv`. Die Dateien werden numerisch sortiert. Zwischen zwei Messungen liegt eine Minute, daher haben `elapsed_minutes` und `measurement_idx` denselben Zahlenwert.
- `rms_horizontal` und `rms_vertical`: Quadratwurzel aus dem Mittelwert der quadrierten Rohsignalwerte, in der ursprünglichen Signaleinheit. Vor der Merkmalsextraktion wird kein einzelnes Fenster standardisiert.
- `kurtosis_horizontal` und `kurtosis_vertical`: viertes zentrales Moment geteilt durch das Quadrat der Varianz. Dies ist die dimensionslose Pearson-Kurtosis ohne Abzug von 3. Sie reagiert auf Spitzen und Stoßimpulse.
- `bandpower_1_5khz_horizontal` und `bandpower_1_5khz_vertical`: mittlere quadratische Leistung im Band [1, 5) kHz. Das Signal wird zentriert, mit einem Hann-Fenster gewichtet und mit einer einseitigen FFT ausgewertet; die Fensterenergie wird korrigiert. Die Einheit ist das Quadrat der ursprünglichen Signaleinheit. Das feste Band dient der Exploration und bezeichnet keine spezifische Fehlerfrequenz. Die Abtastrate von 25,6 kHz gilt innerhalb einer Aufnahme; eine neue Aufnahme beginnt einmal pro Minute.

## Gemeinsame Regeln für die Experimente

Lies pro `fold_id` die IDs der Trainings- und Testlager aus `folds.csv` und filtere damit `features.csv`. Verwende die sechs Schwingungsmerkmale als Modelleingaben. Lager-ID, Versuchsende, beschädigtes Bauteil und Messindex gehören nicht in die SOM-Eingaben. Das RUL-Experiment darf für das Alter und die Restzeit die verstrichene Zeit verwenden. Bestimme Skalierung, Schwellenwerte und Modelleinstellungen ausschließlich innerhalb der Trainingsdaten des aktuellen Durchlaufs.

Zu jedem Vorhersagezeitpunkt darf das RUL-Modell nur die bis dahin verfügbaren Beobachtungen des Testlagers nutzen. Berechne nach der Vorhersage den beobachteten Zielwert als `end_elapsed_minutes - elapsed_minutes`. Bei der letzten Messung beträgt die beobachtete RUL null. Veröffentlichte Versuchsdauern und die Anzahl der Aufnahmen sind von der Zeit seit der ersten Messung zu unterscheiden: Bei 123 Aufnahmen liegt die letzte auf dieser Zeitachse bei Minute 122. Der Fehlerbeginn ist nicht für jede Messung markiert; die Angabe des beschädigten Bauteils beruht auf der Untersuchung nach dem Versuch.

## Datensatz reproduzieren

Installiere NumPy und Matplotlib. Übergib das entpackte Verzeichnis der Betriebsbedingung, in dem `Bearing1_1` bis `Bearing1_5` liegen:

```bash
python scripts/extract_features.py /path/to/35Hz12kN --out data --figure figures/rms_all_bearings.png
```

Quellen: [Datensatz und Versuchsbedingungen](https://biaowang.tech/xjtu-sy-bearing-datasets/) · [Archivkopie](https://huggingface.co/datasets/DavidNguyen/XJTU-SY_Bearing_Datasets/blob/main/XJTU-SY_Bearing_Datasets.zip) · B. Wang et al., IEEE Transactions on Reliability 69(1), 401–412 (2020), [DOI](https://doi.org/10.1109/TR.2018.2882682).
