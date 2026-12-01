# Zustandsüberwachung von Wälzlagern mit XJTU-SY

[![English](figures/languages/en.svg)](README.md) [![Deutsch](figures/languages/de-active.svg)](README.de.md) [![中文](figures/languages/zh.svg)](README.zh-CN.md)

**Wann verändert sich die Schwingung anhaltend, was deutet auf eine mögliche Ursache hin und wie viel Zeit bleibt bis zur letzten Messung?** Dieses HSBI-Kursprojekt zur Diagnose und vorausschauenden Instandhaltung untersucht fünf XJTU-SY-Lager unter einer Betriebsbedingung (35 Hz, 12 kN).

[Mit dem Daten-Notebook beginnen](notebooks/01_data_and_features.de.ipynb) · [Vier CSV-Tabellen ansehen](data/) · [Merkmale nachschlagen](docs/data-dictionary.de.md)

## Die Daten lesen

Es gibt **616 Aufnahmen** mit jeweils 1,28 Sekunden horizontaler und vertikaler Schwingung. Jede Minute beginnt eine neue Aufnahme. Pro Richtung berechnen wir den Effektivwert (RMS), die Pearson-Kurtosis und die Leistung im Frequenzband von 1 bis 5 kHz. Beide Diagramme haben dieselbe Skala. Ein Punkt markiert die letzte Messung eines Lagers, keinen erkannten Schaden.

![Horizontale und vertikale RMS-Verläufe der fünf Lager mit Markierungen an den letzten Messpunkten](figures/rms_all_bearings.png)

## Wer liefert welchen Beitrag?

| Mitglied | Beitrag | Stand |
|---|---|---|
| Haocheng Feng | [01 · Daten und Merkmale](notebooks/01_data_and_features.de.ipynb): geprüfte Tabellen, Merkmalsdefinitionen, RMS-Verläufe und fünf Testaufteilungen nach Lager. Führt 02 und 03 nach Vorliegen der Ergebnisse im Abschluss-Notebook zusammen. | Daten bereit; Zusammenführung steht aus |
| Sihan Liu | [02 · Anomalieerkennung und Diagnose](notebooks/02_anomaly_detection.de.ipynb): RMS-Schwelle und selbstorganisierende Karte (SOM) vergleichen, anhaltenden Alarm definieren und einen Fall anhand der Merkmalsänderungen und des späteren Schadensbefunds erklären. | Versuchsplan |
| Zhenning Yu | [03 · Restnutzungsdauer (RUL)](notebooks/03_rul.de.ipynb): Median der Laufzeiten im Trainingssatz mit einem Abgleich von Zustandsverläufen vergleichen. Gleiche Vorhersagezeitpunkte verwenden und den MAE je Lager sowie den ungewichteten Mittelwert berichten. | Versuchsplan |

Für die Präsentation begleiten wir ein Testlager durch alle drei Teile: **Wann wurde ein Alarm bestätigt, welche Restzeit sagten beide Verfahren zu diesem Zeitpunkt voraus und welche Befunde stützen die Diagnose?** Bleibt der Alarm aus, halten wir das fest. Wir trennen nachträgliche Befunde von den Informationen, die zum Vorhersagezeitpunkt verfügbar waren.

## Lokal ausführen

Im geklonten Repository mit einer eigenen Python-Umgebung:

```bash
python -m pip install -r requirements.txt
python scripts/bearing_data.py
python -m jupyter lab notebooks/01_data_and_features.de.ipynb
```

Die Tabellenprüfung benötigt nur Python. Sie prüft Messschlüssel, Zeitachse, endliche Merkmalswerte, Testaufteilungen, Versuchsenden, Schadensangaben und die dokumentierten Quelldateizahlen. Die Notebooks lesen die mitgelieferten Tabellen; die Rohdaten sind dafür nicht nötig. Die [Anleitung zur Neuberechnung](docs/data-dictionary.de.md) beschreibt die Verarbeitung der Rohdaten. Numerische Tests und Datenprüfungen starten mit `python -m unittest discover -s tests`.

## Auswertung

- **Nach Lager aufteilen.** In jedem Durchlauf dienen vier vollständige Lager zum Training und das fünfte zum Test. Skalierung, Schwellenwerte und Modellparameter ausschließlich anhand der Trainingslager festlegen. Für eine Vorhersage nur bis dahin verfügbare Messungen des Testlagers verwenden.
- **Versuchsende von den Eingaben trennen.** Zielwert in Minuten: `end_elapsed_minutes - elapsed_minutes`. Bei 123 Aufnahmen liegt die letzte bei Minute 122; ihre Restzeit ist null. Das Ende des Testversuchs erst bei der Bewertung verwenden.
- **Beobachtung und Diagnose unterscheiden.** Der Befund nach dem Versuch nennt beschädigte Bauteile, aber keinen Schadensbeginn. Eine einzige Betriebsbedingung erlaubt keine Aussage über andere Drehzahlen oder Lasten.

Modelle im englischen Notebook entwickeln, die Übersetzungen nachführen und vor dem Zusammenführen alle Zellen erneut ausführen.

Datensatz: [Dokumentation und Versuchstabelle der Autoren](https://biaowang.tech/xjtu-sy-bearing-datasets/) · [Wang et al., IEEE Transactions on Reliability](https://doi.org/10.1109/TR.2018.2882682).
