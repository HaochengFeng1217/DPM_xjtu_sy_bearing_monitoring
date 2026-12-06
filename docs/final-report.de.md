# Diagnose und Predictive Maintenance – Zustandsüberwachung von Wälzlagern

**Projektteam:** Haocheng Feng · Sihan Liu · Zhenning Yu
HSBI · Wintersemester 2026/27 · Prof. Dr. Alexander Maier

[English](final-report.md) · **Deutsch** · [中文](final-report.zh-CN.md)

[Abschluss-Notebook](../notebooks/DPM_Final.ipynb) · [Präsentation (20 Folien, PPTX)](../presentation/DPM_XJTU_SY_Presentation.pptx) · [Präsentationsübersicht](presentation.de.md) · [Ergebnisdateien](../results/README.md)

## 1. Zielsetzung

In einem Instandhaltungsszenario wollen wir drei Fragen anhand von Messungen aus realen beschleunigten Lebensdauerversuchen beantworten: Wann weicht das Schwingungsverhalten anhaltend vom angenommenen Normalzustand ab? Wie viel Zeit bleibt bis zur letzten Messung? Welche Merkmale erklären einen Alarm, und wie passen sie zum dokumentierten Schaden?

| Mitglied | Beitrag |
| --- | --- |
| Haocheng Feng | Datenauswahl, Vorbereitung, Merkmalsextraktion, Integration |
| Sihan Liu | RMS-Schwellen, SOM, separate Kalibrierung, Alarmregel, Diagnose |
| Zhenning Yu | RUL-Median-Baseline, RMS-Verlaufsabgleich, Fehleranalyse |

## 2. Vorgehensmodell: CRISP-DM

| Phase | Umsetzung |
| --- | --- |
| Business Understanding | Zustandsänderungen erkennen und Inspektionen bzw. Wartung planen |
| Data Understanding | Fünf reale Lagerläufe, zwei Kanäle, unterschiedliche Laufzeiten, keine zeitpunktbezogenen Gesundheitslabels |
| Data Preparation | Datei- und Zeitachsenprüfung; sechs Merkmale; fünf lagerbezogene Aufteilungen |
| Modeling | RMS, SOM einschließlich Kalibrierung, zwei RUL-Verfahren |
| Evaluation | Alarme, Vorlaufzeit, anfängliche Auffälligkeit, MAE und Diagnosefall |
| Deployment (Konzept) | Alarme zur Priorisierung von Inspektionen; RUL als unsichere Planungshilfe |

Wir iterieren zwischen Modeling und Evaluation: Die ursprüngliche SOM ist auf unbekannten Lagern zu empfindlich; deshalb testen wir explorativ eine separate Kalibrierung. Eine industrielle Inbetriebnahme ist nicht Bestandteil des Projekts.

## 3. Datensatz und Datenvorverarbeitung

XJTU-SY umfasst reale beschleunigte Lebensdauerversuche. Wir verwenden alle fünf Lager unter einer einheitlichen Betriebsbedingung (35 Hz, 12 kN), damit Unterschiede der Drehzahl und Radiallast nicht mit Degradation verwechselt werden. Zwei Beschleunigungskanäle werden mit 25,6 kHz abgetastet. Pro Minute beginnt eine Aufnahme von 32 768 Werten je Kanal (1,28 s). Der Index beginnt bei 0. Die letzte von 123 Aufnahmen liegt bei Minute 122.

| Merkmal | Bedeutung und Berechnung |
| --- | --- |
| RMS | Quadratwurzel des Mittelwerts der quadrierten Rohsignalwerte; Schwingungsintensität |
| Pearson-Kurtosis | Viertes zentrales Moment geteilt durch Varianz²; reagiert auf impulsartige Spitzen |
| Bandleistung 1–5 kHz | Mittelwert entfernen, Hann-Fenster, einseitige FFT mit Fensterenergiekorrektur; explorative Frequenzinformation |

Die drei Merkmale pro Kanal ergeben sechs Eingangsmerkmale. Das feste Frequenzband dient der Exploration, nicht der Identifikation einer bestimmten Schadensfrequenz. Die Rohsignale werden vor der Merkmalsextraktion nicht pro Aufnahme standardisiert.

Die freigegebenen Tabellen enthalten 616 Aufnahmen. Wir prüfen eindeutige und vollständige Messindizes, endliche Merkmale, Endpunkte und die Zahl gültiger Quelldateien. In diesem Lauf werden die vorbereiteten Tabellen geprüft; die ursprünglichen Rohsignale werden nicht neu verarbeitet. [Skript zur Merkmalsextraktion](../scripts/extract_features.py) · [Vorbereitete Tabellen](../data/README.md).

| Lager | Messungen | Endminute | Test-Fold |
| --- | ---: | ---: | --- |
| Bearing1_1 | 123 | 122 | fold_1 |
| Bearing1_2 | 161 | 160 | fold_2 |
| Bearing1_3 | 158 | 157 | fold_3 |
| Bearing1_4 | 122 | 121 | fold_4 |
| Bearing1_5 | 52 | 51 | fold_5 |

![RMS-Verläufe](../figures/final/data_rms.png)

Bearing1_4 zeigt erst zum Ende einen starken Anstieg; Bearing1_5 startet bereits mit relativ hoher Schwingungsintensität. Die Punkte markieren letzte Beobachtungen, keine Alarme.

**Gemeinsames Evaluationsprotokoll:** Leave-One-Bearing-Out, je Fold vier vollständige Trainingslager und ein Testlager. Jedes Lager ist einmal Testlager. Modelltraining und Skalierung nutzen keine Messwerte des Testlagers. Bei der RUL-Vorhersage nutzen wir nur aktuell und zuvor beobachtete Testwerte. Das Testende und die Schadensbefunde dienen ausschließlich zur rückblickenden Bewertung bzw. Diagnose.

## 4. Anomalie-Erkennung

Es gibt keine zeitpunktbezogenen Gesundheitslabels. Die ersten zehn Messungen je Trainingslager sind der angenommene Normalzustand.

- RMS: Schwelle für jeden Kanal separat als Mittelwert + drei Stichprobenstandardabweichungen der Trainingsreferenzen. Überschreitung in mindestens einem Kanal gilt als auffällig.
- SOM: Standardisierung der sechs Merkmale anhand der Trainingsreferenz, 5×5-Neuronen, 1000 Iterationen, Lernrate 0,5, Sigma 1, Seed 42. Der Quantisierungsfehler (QE) ist der euklidische Abstand zur Best Matching Unit. Schwelle: 95. Perzentil der Trainings-QE.
- Kalibrierte SOM: Drei Trainingslager liefern 30 Lernbeobachtungen, das nächste Trainingslager im festen ID-Zyklus liefert zehn getrennte Kalibrierungsbeobachtungen. Schwelle: 95. Perzentil der Kalibrierungs-QE. Das äußere Testlager geht nicht in die Anpassung ein.

**Alarmregel:** Drei zeitlich aufeinanderfolgende Überschreitungen bestätigen einen Alarm bei der dritten Beobachtung. Ein nicht auffälliger Wert oder eine Lücke setzt den Zähler zurück. Vorlaufzeit = Endminute − Alarmminute.

| Lager | RMS [min] | SOM [min] | SOM kalibriert [min] | Endminute |
| --- | ---: | ---: | ---: | ---: |
| Bearing1_1 | 80 | 2 | 15 | 122 |
| Bearing1_2 | 40 | 2 | 12 | 160 |
| Bearing1_3 | 96 | 2 | 42 | 157 |
| Bearing1_4 | — | 2 | — | 121 |
| Bearing1_5 | 2 | 2 | 2 | 51 |

— bedeutet kein bestätigter Alarm.

![Alarmzeiten und anfängliche Auffälligkeiten](../figures/final/anomaly_overview.png)

RMS bestätigt vier Alarme; Bearing1_4 überschreitet die Schwelle erst bei der letzten Beobachtung. Die ursprüngliche SOM markiert alle 616 Testmessungen als auffällig. Sie ist wenig differenzierend: nur 40 Referenzmessungen, 25 Neuronen, möglicherweise zu niedrige QE-Schwelle und Unterschiede der Anfangszustände. Separate Kalibrierung senkt den mittleren Anteil auffälliger Anfangsmessungen von 100 % auf 32 % (RMS: 20 %). Bei drei Lagern alarmiert sie früher als RMS. Bearing1_4 bleibt ohne bestätigten Alarm, Bearing1_5 bleibt von Beginn an auffällig.

Die Kalibrierung wurde nach Sichtung der ursprünglichen Testergebnisse explorativ untersucht. Da sich Referenzdaten, Skalierung, Modell und Schwelle ändern, kann der Effekt nicht allein der Schwelle zugerechnet werden. Die anfängliche Auffälligkeitsrate ist wegen fehlender Gesundheitslabels keine gemessene Fehlalarmrate. Accuracy oder F1 sind hier nicht sinnvoll messbar.

## 5. Predictive Maintenance – RUL

Zielwert ist die Zeit bis zur letzten beobachteten Messung: Endminute minus aktuelle Minute. Wir vergleichen zwei Verfahren an denselben Zeitpunkten.

- **Median-Baseline:** Median der Endminuten der vier Trainingslager minus aktuelle Minute, auf mindestens null begrenzt.
- **RMS-Verlaufsabgleich:** Fünf aufeinanderfolgende RMS-Paare, also zehn Werte. Kanäle mit der Populationsstandardabweichung der historischen Trainingsdaten skalieren. Je Trainingslager das ähnlichste historische Fenster per euklidischer Distanz suchen; Median der vier zugehörigen historischen Restzeiten.

Fünf Messungen erfassen einen kurzen Verlauf; die Fensterlänge ist eine feste methodische Annahme. Beide Methoden werden ab Index 4 an 596 gemeinsamen Vorhersagezeitpunkten bewertet. Der MAE ist der mittlere absolute Fehler in Minuten; der Gesamt-MAE gewichtet die fünf lagerbezogenen MAE gleich.

| Lager | Vorhersagen | Baseline-MAE [min] | Verlauf-MAE [min] |
| --- | ---: | ---: | ---: |
| Bearing1_1 | 119 | 17,00 | 19,94 |
| Bearing1_2 | 157 | 33,66 | 54,25 |
| Bearing1_3 | 154 | 31,29 | 11,74 |
| Bearing1_4 | 118 | 18,50 | 62,12 |
| Bearing1_5 | 48 | 88,50 | 16,58 |
| **Fünf Lager gleich gewichtet** | **596** | **37,79** | **32,93** |
| **596 Prognosezeitpunkte gleich gewichtet** | **596** | **31,14** | **34,94** |

![MAE pro Testlager und insgesamt](../figures/final/rul_mae.png)

![RUL-Verläufe](../figures/final/rul_trajectories.png)

Der lagergewichtete MAE sinkt um ca. 12,9 %, aber der Verlaufsabgleich ist nur bei zwei von fünf Lagern besser. Werden alle Prognosezeitpunkte gleich gewichtet, ist dagegen die Median-Baseline besser (31,14 gegenüber 34,94 min). Bearing1_5 zeigt die größte Verbesserung, hat jedoch nur 48 der 596 Prognosezeitpunkte. Die Rangfolge hängt somit von der Gewichtung ab. Die Median-Baseline überschätzt die kurze Laufzeit von Bearing1_5; bei Bearing1_4 wächst der Fehler auf 62,12 min. Ähnliche RMS-Verläufe bedeuten nicht zwingend dieselbe Restzeit. Bei Bearing1_4 beträgt die Matching-Prognose selbst an der letzten Messung noch 47,5 Minuten. Die reale Endminute ist dem Modell bei der Prognose unbekannt; wir erzwingen daher keine Null am Testende.

### Retrospektive Fehleranalyse nach Phasen

Wir teilen die Testläufe im Nachhinein anhand von einem und zwei Dritteln der Endminute in Anfang, Mitte und Ende. Die Phasen werden nicht zur Modellierung verwendet; je Phase mitteln wir zunächst pro Lager, dann gleichgewichtet über alle fünf Lager.

| Phase | Median-MAE [min] | Verlauf-MAE [min] |
| --- | ---: | ---: |
| Anfang | 39,60 | 34,18 |
| Mitte | 39,60 | 37,25 |
| Ende | 34,34 | 27,38 |

Der mittlere Verlaufsfehler ist hier in der mittleren Phase am höchsten. Das beschreibt unsere fünf Versuche und ist keine allgemeine Aussage über Wälzlager.

## 6. Diagnose und integrierte Fallstudie – Bearing1_2

Bearing1_2 ist in fold_2 Testlager. Die letzte Beobachtung liegt bei Minute 160; der dokumentierte nachträgliche Befund ist ein Außenringschaden. Die kalibrierte SOM bestätigt den Alarm in Minute 12, RMS in Minute 40. Die vertikalen RMS-Werte überschreiten in Minute 38–40 die Trainingsschwelle.

Zur Erklärung des SOM-Alarms zerlegen wir den quadrierten standardisierten Abstand zur BMU in die Quadrate der sechs Merkmalsabweichungen. Wir summieren über die drei alarmrelevanten Beobachtungen (10–12) und teilen durch die Summe aller Beiträge. Vertikale Kurtosis trägt 78,34 %, horizontale 13,53 % bei; zusammen ca. 91,87 %.

![Alarmzeitpunkte und Merkmalsbeiträge](../figures/final/diagnosis.png)

Um Minute 12 ändern sich die absoluten Kurtosis-Werte nur geringfügig. Der frühe SOM-Alarm kann auch Lagerunterschiede erfassen. Um Minute 40 steigt insbesondere die vertikale RMS an; gegen Versuchsende steigen RMS und Bandleistung deutlich. Der Außenringschaden ist mit wiederkehrenden Stoßimpulsen beim Überrollen der Schadstelle vereinbar. Die Merkmalsbeiträge erklären aber nur die Modellabweichung, keine Ursache oder Schadenswahrscheinlichkeit. Für eine eindeutigere Diagnose wären Rohsignale und eine Hüllkurvenspektralanalyse mit charakteristischen Fehlerfrequenzen (z. B. BPFO) erforderlich.

Wir verbinden die bestätigten Alarme mit den damaligen RUL-Prognosen. Die tatsächliche Restzeit wird erst rückblickend aus der Endminute bestimmt.

| Ereignis | Minute | Tatsächliche RUL | Median-Baseline | Verlaufsabgleich |
| --- | ---: | ---: | ---: | ---: |
| Kalibrierte SOM | 12 | 148 | 109,5 | 65,5 |
| RMS | 40 | 120 | 81,5 | 45 |
| Letzte Messung | 160 | 0 | 0 | 0 |

Alle Zeitangaben in Minuten.

![RUL an den Alarmzeitpunkten](../figures/final/case_rul.png)

An beiden Alarmzeitpunkten unterschätzen beide RUL-Verfahren die beobachtete Restzeit. Ein früher Alarm ist daher kein Beleg für eine genaue Restzeitprognose oder einen gesicherten Schadensbeginn. Im Wartungskontext wäre eine fachliche Inspektion sinnvoll.

## 7. Herausforderungen, Limitationen und Fazit

Die drei Beiträge nutzen dieselben Lageraufteilungen und lassen sich zu einem zusammenhängenden Fall verbinden. Die einfache RMS-Baseline ist interpretierbar, SOM nutzt zusätzliche Schwingungsmerkmale, und der RUL-Verlaufsabgleich senkt den mittleren Fehler bei gleicher Gewichtung der fünf Testlager. Die Analyse der schlechten Ergebnisse ist genauso wichtig: überempfindliche SOM, fehlender bestätigter Alarm bei Bearing1_4 sowie stark unterschiedliche RUL-Fehler.

- Nur fünf Lager und eine Betriebsbedingung; keine gesicherte Übertragbarkeit auf andere Lasten oder Drehzahlen.
- Kein unabhängiger Nachweis der anfänglichen Gesundheit oder des Schadensbeginns, daher keine echte Fehlalarmrate.
- Explorative SOM-Kalibrierung, abhängig von einem einzigen Kalibrierungslager pro Fold; unabhängige Daten nötig.
- RUL ist an die letzte Beobachtung gebunden; keine abgesicherten Prognoseintervalle und kein Beleg allgemein besserer Vorhersagen.
- Aggregierte Schwingungsmerkmale erlauben keine eindeutige Lokalisierung des Schadens.

**Fazit:** Kontinuierliche Zustandsüberwachung, RUL als unsichere Planungshilfe und eine fachliche Diagnose ergänzen einander. Für einen Einsatz im Betrieb sollten die Methoden zunächst im Schattenbetrieb an unabhängigen Daten geprüft werden. Die Ergebnisse allein rechtfertigen keine automatische Abschaltentscheidung.

## 8. Reproduzierbarkeit und Quellen

Das [Abschluss-Notebook](../notebooks/DPM_Final.ipynb) enthält alle verwendeten Modellfunktionen und eine eingebettete Kopie der vier vorbereiteten Tabellen. Es lässt sich auch ohne privaten Repository-Zugang nach Installation der Abhängigkeiten ausführen. Die Ergebnisse und Grafiken werden zusätzlich über [project_report.py](../scripts/project_report.py) aus den vorbereiteten Dateien berechnet. [Alle CSV-Dateien](../results/README.md), [Abhängigkeiten](../requirements.txt), [Regressionstests](../tests/test_project_models.py).

Quellen: [XJTU-SY Bearing Datasets – Versuchsbedingungen und Schadensbefunde](https://biaowang.tech/xjtu-sy-bearing-datasets/); Wang et al. (2020), *A Hybrid Prognostics Approach for Estimating Remaining Useful Life of Rolling Element Bearings*, IEEE Transactions on Reliability, 69(1), 401–412, [DOI](https://doi.org/10.1109/TR.2018.2882682). Kurs: Prof. Dr. Alexander Maier, DPM-Aufgabenstellung und Kapitel 1 (CRISP-DM), HSBI, WS 26/27.
