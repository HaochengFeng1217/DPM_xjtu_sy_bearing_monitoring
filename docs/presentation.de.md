# DPM – Ergebnispräsentation (15 Minuten)

**Projektteam:** Haocheng Feng · Sihan Liu · Zhenning Yu

[Abschlussbericht](final-report.de.md) · [Notebook](../notebooks/DPM_Final.ipynb)

| Zeit | Person | Schwerpunkt |
| --- | --- | --- |
| 0–3 min | Haocheng Feng | Ziel, CRISP-DM, Daten |
| 3–8 min | Sihan Liu | RMS, SOM, Kalibrierung, Diagnose |
| 8–12 min | Zhenning Yu | RUL-Modelle und MAE |
| 12–15 min | Haocheng Feng | Integrierter Fall, Fazit |

## 1 · Ziel und CRISP-DM (1 min · Haocheng)

**Wann wird ein Lager auffällig, was könnte die Ursache sein, wie viel Zeit bleibt?**

```mermaid
flowchart TD
 A["Wartungsziel verstehen"] --> B["Daten verstehen"]
 B --> C["Merkmale vorbereiten"]
 C --> D["RMS, SOM, RUL"]
 D --> E["Evaluation und Diagnose"]
 E -. "SOM neu kalibrieren" .-> D
 E --> F["Inspektion und Planung (Konzept)"]
```

Wir verwenden CRISP-DM und iterieren, nachdem die erste SOM zu empfindlich reagiert hat.

## 2 · Datensatz und Merkmale (2 min · Haocheng)

**5 Lager · 616 Messungen · 35 Hz / 12 kN · 6 Merkmale**

![RMS-Verläufe](../figures/final/data_rms.png)

Pro Minute 1,28 Sekunden Schwingung in zwei Kanälen (25,6 kHz). RMS, Pearson-Kurtosis und Bandleistung pro Kanal. Vier ganze Lager im Training, eines im Test. Die Punkte markieren Endzeitpunkte, keine Alarme.

*Übergang:* Wie erkennen wir eine anhaltende Auffälligkeit auf diesen Merkmalen?

## 3 · Anomalie-Erkennung (3 min · Sihan)

RMS: Mittelwert + 3 Standardabweichungen. SOM: sechs standardisierte Merkmale, 5×5 Neuronen, QE-Schwelle am 95. Perzentil. Einheitlich drei aufeinanderfolgende Überschreitungen.

![Alarmvergleich](../figures/final/anomaly_overview.png)

Ursprüngliche SOM: 100 % anfängliche Auffälligkeit; separate Kalibrierung: 32 %; RMS: 20 %. Kalibrierung ist explorativ. Bearing1_4 ohne bestätigten RMS-/kalibrierten SOM-Alarm, Bearing1_5 sofort auffällig. Ohne zeitbezogene Labels keine echte Fehlalarmrate.

## 4 · Diagnose (2 min · Sihan)

**Bearing1_2:** kalibrierte SOM Minute 12, RMS Minute 40.

![Diagnose](../figures/final/diagnosis.png)

Vertikale Kurtosis 78,34 % von QE². Später vertikale RMS erhöht. Der nachträgliche Befund des Außenrings ist plausibel, aber kein eindeutiger Nachweis des Schadensbeginns.

*Übergang:* Eine Anomalie liefert noch keine verlässliche Restzeit.

## 5 · RUL (4 min · Zhenning)

Median-Baseline = Median der Trainingsendminuten − Alter (mind. null). Verlaufsabgleich = letzte fünf RMS-Paare → ähnlichste Historie je Trainingslager → Median ihrer vier Restzeiten. Je 596 gemeinsame Prognosen, lagergewichteter MAE.

![MAE](../figures/final/rul_mae.png)

37,79 → 32,93 min, ca. 12,9 % niedriger. Nur zwei von fünf Lagern verbessern sich. Bearing1_5 profitiert, Bearing1_4 verschlechtert sich.

[Alle fünf RUL-Verläufe](../figures/final/rul_trajectories.png)

*Übergang:* Was hätten beide Methoden zu den Alarmzeitpunkten von Bearing1_2 prognostiziert?

## 6 · Integrierter Fall (2 min · Haocheng)

| Ereignis | Minute | Tatsächliche RUL | Median | Verlauf |
| --- | ---: | ---: | ---: | ---: |
| SOM kalibriert | 12 | 148 | 109,5 | 65,5 |
| RMS | 40 | 120 | 81,5 | 45 |
| Letzte Messung | 160 | 0 | 0 | 0 |

![RUL an den Alarmzeitpunkten](../figures/final/case_rul.png)

Früher Alarm bedeutet keine genaue RUL und keinen Nachweis des Schadensbeginns.

## 7 · Fazit (1 min · Haocheng)

SOM und RMS liefern unterschiedliche Informationen. Kalibrierung reduziert frühe Auffälligkeiten, löst aber nicht alle Probleme. Verlaufsabgleich verbessert den mittleren Fehler, nicht jedes Lager. Fünf Lager, eine Betriebsbedingung und keine zeitpunktbezogenen Gesundheitslabels begrenzen die Übertragbarkeit. Inspektion und fachliche Diagnose bleiben nötig.

## Mögliche Rückfragen

- **Warum keine Accuracy/F1?** Keine Gesundheitslabels je Aufnahme; stattdessen Alarme, Vorlaufzeiten, anfängliche Auffälligkeiten und RUL-MAE.
- **Wie Data Leakage vermieden?** Ganze Lager aufteilen; Skalierung, Modell und Schwellen ausschließlich aus Trainingsdaten; RUL nur aktuelle und vergangene Testmessungen. Endpunkte zur Bewertung.
- **Warum CRISP-DM?** Die Evaluation der empfindlichen SOM führte zur explorativen Kalibrierung und erneuten Bewertung.
- **Beweist Kurtosis einen Außenringschaden?** Nein. Der Anteil erklärt den QE; der Außenring ist nachträglich dokumentiert. Rohsignale/BPFO könnten die Diagnose stützen.
- **Warum einheitlicher Lastfall?** Drehzahl und Radiallast nicht mit Verschleiß verwechseln.
- **Warum RUL an letzter Messung manchmal nicht null?** Endpunkt für Prognose unbekannt; eine erzwungene Null wäre Zukunftsinformation.
- **Welche Wartungsaktion?** Inspektion priorisieren; RUL vorsichtig als Planungshilfe. Keine automatische Abschaltung.

Quellen: [XJTU-SY](https://biaowang.tech/xjtu-sy-bearing-datasets/) · [Wang et al. (2020)](https://doi.org/10.1109/TR.2018.2882682).
