# SPEC: Fahrdynamik-Modell eines Pkw mit 3D-Animation

Stand: 31.12.2026

Kennzeichnung im Text:

- **(Annahme)**: nicht abgefragt, sinnvoll festgelegt und jederzeit änderbar
- **(Prototyp)**: vor dem Programmieren mit einem kleinen Testprogramm des Modells nachgerechnet
- **(Umsetzung)**: beim Programmieren gemessen oder festgelegt
- Ohne Kennzeichnung: vom Auftraggeber entschieden oder direkt daraus abgeleitet

## 1. Zweck

Das Programm berechnet, wie sich ein Pkw beim Lenken, Bremsen und Beschleunigen bewegt, und zeigt die Fahrt als 3D-Animation aus verschiedenen Blickwinkeln. Es soll Fahrdynamik verständlich machen, zum Beispiel in Vorträgen, in Schulungen oder beim eigenen Lernen.

Der Zuschauer soll drei Dinge sehen und verstehen:

- **Was das Auto tut:** Spur, Drehung um die Hochachse (Gieren), Neigung zur Seite (Wanken) und nach vorn (Nicken).
- **Warum es das tut:** Kräfte und Lasten an jedem einzelnen Rad.
- **Was sich ändert,** wenn Fahrzeug oder Fahrbahn anders sind.

## 2. Nutzer

- **Hauptnutzer:** eine Person mit technischem Wissen. Sie stellt Fahrzeug und Manöver ein, führt die Animation vor und speichert Bilder und Videos.
- **Zuschauer:** Personen ohne Vorwissen in Fahrdynamik. Sie bedienen das Programm nicht. Beschriftungen müssen für sie ohne Formeln verständlich sein.
- Gearbeitet wird allein am eigenen Computer, ohne Internet.

## 3. Funktionen

### MUSS

| Nr. | Funktion |
|---|---|
| M1 | **Fahrzeugmodell:** Zweispurmodell mit 14 Freiheitsgraden. Es berechnet die Bewegung des Aufbaus und jedes Rad einzeln. |
| M2 | **Fahrzeug wählen:** Kleinwagen, Limousine und SUV mit typischen Werten. |
| M3 | **Fahrzeugdaten ändern:** Regler für Masse, Schwerpunkt, Federn, Dämpfer, Stabilisatoren, Reifen und Antriebsart. Ein Knopf stellt die Ausgangswerte wieder her. |
| M4 | **Fahrbahn wählen:** trocken, nass, Schnee oder Eis. Linke und rechte Seite lassen sich getrennt einstellen (µ-Split). Bei Kreisfahrten ist links innen und rechts außen. |
| M5 | **Stationäre Kreisfahrt:** Das Auto fährt im Kreis und wird langsam schneller, bis es den Kreis nicht mehr halten kann. |
| M6 | **Lenksprung:** Das Auto fährt geradeaus, dann wird plötzlich eingelenkt. |
| M7 | **Doppelter Spurwechsel:** Ausweichen und zurück in die Spur („Elchtest“). Ein berechneter Fahrer lenkt. Das Programm zählt berührte Pylonen. |
| M8 | **Bremsen:** Vollbremsung geradeaus und Bremsen in der Kurve, jeweils mit und ohne ABS. |
| M9 | **Freies Fahren:** Der Nutzer lenkt, beschleunigt und bremst live mit der Tastatur. |
| M10 | **Acht Kameras:** Verfolger, Cockpit, Draufsicht, Seite, Front, Heck, freie Kamera und Streckenrand (siehe Abschnitt 5). |
| M11 | **Ansicht umschalten:** ein großes Bild oder vier Bilder gleichzeitig. In jedem Bild ist die Kamera frei wählbar. |
| M12 | **Kräfte zeigen:** Pfeile an jedem Rad für Radlast, Längskraft und Seitenkraft. Dazu der Schwimmwinkel und die gefahrene Spur. Alles lässt sich einzeln ausblenden. |
| M13 | **Wiedergabe:** Start, Pause, Zeitlupe, Einzelbild und Zeitleiste zum Vor- und Zurückspringen. |
| M14 | **Diagramme:** Wichtige Größen über der Zeit. Eine Linie zeigt den Zeitpunkt, der gerade in der Animation zu sehen ist. |
| M15 | **Zwei Fahrten vergleichen:** Fahrt B erscheint als durchsichtiges Auto und als zweite Linie im Diagramm. Beide Fahrten nutzen dasselbe Manöver. |
| M16 | **Messwerte speichern:** alle berechneten Größen als CSV-Datei. |
| M17 | **Bilder speichern:** Animation und Diagramme als PNG-Datei. |
| M18 | **Video speichern:** Animation als MP4-Datei, in der gewählten Ansicht (1 oder 4 Bilder). |
| M19 | **Hilfe:** Eine kurze Seite erklärt Bedienung, Fachbegriffe und Grenzen des Modells. |

### SOLL

| Nr. | Funktion |
|---|---|
| S1 | **Neigung verstärken:** Wanken und Nicken werden 2- oder 3-fach gezeichnet, weil echte Winkel klein sind. Im Bild steht dann deutlich „Neigung 3-fach verstärkt“. Die Berechnung ändert sich nicht. |
| S2 | **Eigene Fahrzeuge speichern:** geänderte Fahrzeugdaten unter einem Namen sichern und wieder laden. |
| S3 | **Freie Fahrt wiederholen:** Die Eingaben einer freien Fahrt werden mit einem anderen Fahrzeug oder einer anderen Fahrbahn noch einmal gefahren. |
| S4 | **Reibungskreis:** Diagramm mit Längs- und Querbeschleunigung. Es zeigt, wie nah das Auto an der Haftgrenze ist. |

### Bewusst nicht

- Keine Verwendung für Gutachten oder zur Unfallrekonstruktion. Die Fahrzeugwerte sind typische Werte und nicht an einem echten Auto gemessen.
- Keine Auswertung mit R. Die CSV-Datei lässt sich aber in R öffnen.
- Keine Kollisionen und keine Schäden. Pylonen werden nur gezählt.
- Kein ESP und keine anderen Assistenzsysteme außer ABS.
- Keine Steigungen, Bodenwellen, Bordsteine und kein Seitenwind. Die Fahrbahn ist eben.
- Kein Rückwärtsfahren, kein Anhänger, keine Schaltvorgänge.
- Keine echten Automarken und keine 3D-Modelle aus dem Internet.
- Kein Lenkrad, kein Gamepad, keine VR-Brille, kein Ton.
- Keine Anmeldung, kein Server, keine Cloud.

## 4. Daten

### Eingang: Fahrzeuge

Alle Werte sind typische Startwerte. **(Annahme, Prototyp)** Sie stehen in einer lesbaren Datei `fahrzeuge.json`.

| Größe | Kleinwagen | Limousine | SUV |
|---|---|---|---|
| Masse gesamt | 1150 kg | 1600 kg | 2100 kg |
| davon je Rad mit Aufhängung | 35 kg | 40 kg | 50 kg |
| Länge x Breite | 4,00 x 1,72 m | 4,70 x 1,83 m | 4,70 x 1,92 m |
| Radstand | 2,50 m | 2,80 m | 2,85 m |
| Schwerpunkt hinter der Vorderachse | 1,00 m | 1,32 m | 1,38 m |
| Schwerpunkthöhe | 0,54 m | 0,55 m | 0,68 m |
| Spurweite | 1,47 m | 1,57 m | 1,63 m |
| Trägheit Wanken / Nicken / Gieren | 400 / 1400 / 1600 kg m² | 600 / 2500 / 2800 kg m² | 900 / 3500 / 3900 kg m² |
| Federrate je Rad, vorn / hinten | 22 / 20 N/mm | 28 / 30 N/mm | 36 / 40 N/mm |
| Dämpfung je Rad, vorn / hinten | 1700 / 1600 Ns/m | 2300 / 2400 Ns/m | 3100 / 3300 Ns/m |
| Stabilisator, vorn / hinten ¹ | 7 / 2 N/mm | 11 / 6 N/mm | 15 / 8 N/mm |
| Wankzentrum, Höhe vorn / hinten | 0,05 / 0,12 m | 0,06 / 0,12 m | 0,07 / 0,13 m |
| Reifenradius | 0,30 m | 0,32 m | 0,36 m |
| Trägheit je Rad | 0,8 kg m² | 1,1 kg m² | 1,7 kg m² |
| Reifenfederrate | 200 N/mm | 220 N/mm | 260 N/mm |
| Schräglaufsteifigkeit je Rad, vorn / hinten | 59,2 / 54,2 kN/rad | 74,7 / 86,9 kN/rad | 87,7 / 107,2 kN/rad |
| Reibwert des Reifens, trocken | 1,00 | 1,00 | 0,95 |
| Lenkübersetzung | 15,5 | 15,5 | 16,0 |
| Antrieb | vorn | hinten | Allrad, 50 : 50 |
| Leistung | 60 kW | 140 kW | 150 kW |

¹ Zusätzliche Radkraft pro Millimeter Unterschied zwischen linker und rechter Einfederung.

### Eingang: Regler

Diese Werte kann der Nutzer ändern. **(Annahme: Grenzen)**

| Regler | Bereich |
|---|---|
| Masse | 800 bis 3000 kg |
| Schwerpunkt längs | 35 bis 65 % des Radstands hinter der Vorderachse |
| Schwerpunkthöhe | 0,40 bis 1,00 m |
| Federn, Dämpfer | 50 bis 200 % des Ausgangswerts, vorn und hinten getrennt |
| Stabilisatoren | 0 bis 300 % des Ausgangswerts, vorn und hinten getrennt |
| Schräglaufsteifigkeit der Reifen | 50 bis 150 % des Ausgangswerts, vorn und hinten getrennt |
| Reibwert der Reifen | 0,7 bis 1,2 |
| Antriebsart | vorn, hinten, Allrad |

Ändert der Nutzer die Masse, passt das Programm die Trägheiten im gleichen Verhältnis an.

### Eingang: Fahrbahn

| Fahrbahn | Faktor auf den Reibwert **(Annahme)** |
|---|---|
| trocken | 1,0 |
| nass | 0,6 |
| Schnee | 0,25 |
| Eis | 0,1 |

### Eingang: Manöver

Die Manöver lehnen sich an bekannte Prüfnormen an. Sie ersetzen keine Prüfung nach Norm.

| Manöver | Vorbild | Startwerte **(Annahme)** | Einstellbar | Ende |
|---|---|---|---|---|
| Stationäre Kreisfahrt | ISO 4138 | Radius 100 m, ab 30 km/h langsam schneller | Radius 30 bis 200 m | Auto ist 1,5 m neben dem Kreis oder wird nicht mehr schneller |
| Lenksprung | ISO 7401 | 80 km/h, Lenkwinkel für 4 m/s² Querbeschleunigung | Tempo, Lenkwinkel | 5 s nach dem Einlenken |
| Doppelter Spurwechsel | ISO 3888-2 | 50 km/h, Fuß vom Gas ab der Einfahrt | Tempo 30 bis 100 km/h | Ende der Strecke oder Stillstand |
| Vollbremsung geradeaus | – | 100 km/h, Lenkrad fest | Tempo, ABS an/aus | Stillstand |
| Bremsen in der Kurve | ISO 7975 | Radius 100 m, 80 km/h, Lenkrad bleibt eingeschlagen | Radius, Tempo, ABS an/aus | Stillstand |
| Freies Fahren | – | Stillstand auf großer Fläche mit Pylonen | – | Nutzer beendet |

Strecke für den doppelten Spurwechsel, `b` ist die Fahrzeugbreite:

| Abschnitt | Länge | Breite der Gasse |
|---|---|---|
| 1 Einfahrt | 12 m | 1,1 · b + 0,25 m |
| 2 Wechsel nach links | 13,5 m | frei |
| 3 Ausweichgasse, 1 m seitlicher Abstand zur Einfahrt | 11 m | b + 1 m |
| 4 Wechsel zurück | 12,5 m | frei |
| 5 Ausfahrt | 12 m | 1,3 · b + 0,25 m, mindestens 3 m |

### Ausgang

- **CSV:** eine Zeile pro 0,01 s. Trennzeichen Semikolon, Dezimalkomma, UTF-8. So öffnet deutsches Excel die Datei direkt, und R liest sie mit `read.csv2`. Die erste Zeile enthält Name und Einheit, zum Beispiel `Gierrate [Grad/s]`.
- **Inhalt der CSV:** Zeit, Position, Geschwindigkeit, Längs- und Querbeschleunigung, Gierwinkel, Gierrate, Schwimmwinkel, Wank- und Nickwinkel, Lenkradwinkel, Gas und Bremse. Dazu für jedes Rad: Radlast, Längskraft, Seitenkraft, Schlupf, Schräglaufwinkel, Drehzahl und Federweg.
- **Einstellungen:** Neben jeder CSV-Datei liegt eine JSON-Datei mit Fahrzeug, Fahrbahn und Manöver. Damit lässt sich die Fahrt später genau wiederholen.
- **PNG:** Animation 1920 x 1080, Diagramme 2000 x 1280 mit weißem Hintergrund.
- **MP4:** 1920 x 1080, 30 Bilder pro Sekunde. Bei Zeitlupe läuft auch das Video langsam.
- **Dateiname:** Datum, Uhrzeit, Fahrzeug und Manöver, zum Beispiel `2026-12-31_1405_Limousine_Spurwechsel.csv`. Vorhandene Dateien werden nie überschrieben.

### Datenschutz

Das Programm verarbeitet keine persönlichen Daten und baut keine Verbindung ins Internet auf. Passwörter oder Schlüssel werden nicht gebraucht und stehen in keiner Datei.

## 5. Oberfläche

Ein Fenster in deutscher Sprache. Links wird eingestellt, rechts wird gezeigt.

```text
+----------------------+-------------------------------------------------+
| FAHRZEUG             |  Ansicht: [1 Bild] [4 Bilder]   [Bild] [Video]  |
| [Limousine       v]  +------------------------+------------------------+
| > Daten ändern       | [Verfolger v]          | [Draufsicht v]         |
|                      |                        |                        |
| FAHRBAHN             |         (3D)           |         (3D)           |
| links  [trocken  v]  |                        |                        |
| rechts [trocken  v]  +------------------------+------------------------+
|                      | [Seite v]              | [Heck v]               |
| MANÖVER              |                        |                        |
| [Spurwechsel     v]  |         (3D)           |         (3D)           |
| Tempo  [50] km/h     |                        |                        |
| ABS    [x]           +------------------------+------------------------+
|                      | |<  >  ||  [------|-----------]  3,42 s   1x    |
| [Fahrt A berechnen]  +------------------------+------------------------+
| [Fahrt B berechnen]  | Querbeschleunigung     | Radlasten              |
|                      |      /\    |           |  ----\  |              |
| ANZEIGEN             |  ___/  \   |   ___     |  -----\_|____          |
| [x] Kräfte           |         \__|__/        |  ____/  |              |
| [x] Spur             +------------------------+------------------------+
| [x] Schwimmwinkel    | Ergebnis A: keine Pylone berührt, max. 0,71 g   |
+----------------------+-------------------------------------------------+
```

### Kameras

| Taste | Kamera | Verhalten | Zeigt besonders gut |
|---|---|---|---|
| 1 | Verfolger | hinter und über dem Auto, folgt weich | Gesamteindruck |
| 2 | Cockpit | fest am Aufbau auf Augenhöhe des Fahrers, neigt sich mit | Fahrgefühl, Horizont kippt |
| 3 | Draufsicht | senkrecht von oben, Norden bleibt oben oder dreht mit dem Auto | Spur, Gieren, Schwimmwinkel, Reifenkräfte |
| 4 | Seite | fährt neben dem Auto mit | Nicken beim Bremsen |
| 5 | Front | fährt vor dem Auto mit | Wanken, Radlasten links und rechts |
| 6 | Heck | fährt hinter dem Auto mit, auf Höhe der Stoßstange | Wanken, Radlasten links und rechts |
| 7 | Freie Kamera | Maus dreht und zoomt um das Auto | Einzelheiten |
| 8 | Streckenrand | steht fest neben der Strecke und schwenkt mit | Geschwindigkeit, Ablauf des Manövers |

Seite, Front und Heck folgen nur Ort und Fahrtrichtung des Autos. Sie neigen sich **nicht** mit, sonst wären Wanken und Nicken unsichtbar.

Beim Start sind vier Bilder zu sehen: Verfolger, Draufsicht, Seite und Heck. Ein Doppelklick auf ein Bild macht es groß, ein weiterer Doppelklick führt zurück.

### Darstellung

- Das Auto besteht aus einfachen, neutralen Körpern: Karosserie, Fenster, vier Räder. Größe und Form passen zu Kleinwagen, Limousine und SUV.
- Die Räder drehen sich, lenken und federn sichtbar ein.
- Die Straße hat ein Raster und Markierungen, damit Bewegung erkennbar ist. Nass, Schnee und Eis sehen unterschiedlich aus und sind beschriftet.
- Kraftpfeile haben überall denselben Maßstab. Eine Legende erklärt Farbe und Länge. Im Cockpit fehlen die Pfeile, weil sie dort die Sicht verdecken. **(Umsetzung)**
- Ein blockiertes oder abhebendes Rad wird farbig markiert und als Text gemeldet.
- Fahrt A und Fahrt B unterscheiden sich in Farbe und Linienart, nicht nur in der Farbe.

### Bedienung

- **Feste Manöver:** Das Programm berechnet zuerst die ganze Fahrt und spielt sie dann ab. Dadurch sind Zeitlupe, Zurückspringen und Vergleich möglich.
- **Freies Fahren:** Pfeiltasten oder W, A, S, D. Die Leertaste ist die Vollbremsung, R setzt das Auto zurück. Das Lenkrad dreht sich beim Drücken schrittweise und stellt sich beim Loslassen zurück. Esc beendet die Fahrt. Danach lässt sie sich wie ein festes Manöver ansehen und speichern.
- **Wiedergabe:** Die Leertaste schaltet zwischen Start und Pause um. Die Geschwindigkeit reicht von 0,1-fach bis 1-fach. Pfeiltasten springen ein Einzelbild vor oder zurück.
- **Diagramme:** Zwei Diagramme sind sichtbar. In jedem ist die Größe frei wählbar: Geschwindigkeit, Längs- und Querbeschleunigung, Gierrate, Schwimmwinkel, Wank- und Nickwinkel, Lenkradwinkel, Radlasten, Schräglaufwinkel oder Schlupf.
- **Ergebnis in Worten:** Nach jeder Fahrt steht dort ein Satz, zum Beispiel „Bremsweg 42,7 m“ oder „3 Pylonen berührt“.
- **Ungültige Eingaben:** Das Programm sagt, welcher Wert falsch ist und welcher Bereich erlaubt ist.

## 6. Technik und Grenzen

### Programmiersprache und Bibliotheken

- Python und Qt. Die Oberfläche ist in QML geschrieben, das gehört zu Qt.
- Nötig ist **Python 3.12 oder neuer**, weil die aktuellen Versionen von NumPy und SciPy das verlangen. Auf dem Mac des Auftraggebers läuft das Programm mit Python 3.13 in einer eigenen Umgebung.
- Das Programm läuft in einer eigenen Python-Umgebung (venv) auf Mac mit Apple-Chip und auf Windows 10 und 11. **(Annahme)**

Der Auftraggeber hat diese drei Bibliotheken am 31.12.2026 genehmigt. Jede weitere braucht eine neue Genehmigung.

| Bibliothek | Wofür | Alternative | Risiko |
|---|---|---|---|
| PySide6 6.12 | Fenster, 3D-Bild (Qt Quick 3D), Diagramme (Qt Graphs), Video (Qt Multimedia) | PyQt6 | gering: offizielles Qt für Python. Lizenz beachten, siehe unten |
| NumPy 2.6 | Messwerte speichern und auswerten | reines Python, langsamer bei großen Datenmengen | gering: sehr weit verbreitet, BSD-Lizenz |
| SciPy 1.18 | Startzustand berechnen, eigenen Rechenweg mit fertigem Löser prüfen | eigene Verfahren, dann aber ohne unabhängige Kontrolle | gering: sehr weit verbreitet, BSD-Lizenz |

Die Versionen werden in `requirements.txt` fest eingetragen, mit Prüfsummen. So wird kein verändertes Paket installiert. Von PySide6 werden nur die Teile `PySide6_Essentials`, `PySide6_Addons` und `shiboken6` installiert. Das Sammelpaket brächte zusätzlich einen ganzen Browser mit, den das Programm nicht braucht. Automatische Tests laufen mit `unittest`, das in Python enthalten ist.

### Fahrzeugmodell

Koordinaten nach ISO 8855: x nach vorn, y nach links, z nach oben. Positives Gieren dreht nach links, positives Wanken hebt die linke Seite, positives Nicken senkt die Front. Qt Quick 3D nutzt andere Achsen (y nach oben). Die Umrechnung steht an genau einer Stelle im Programm.

| Freiheitsgrade | Anzahl |
|---|---|
| Aufbau: längs, quer, heben, wanken, nicken, gieren | 6 |
| Räder: Bewegung nach oben und unten | 4 |
| Räder: Drehung | 4 |

**Reifen:** Vereinfachte Magic Formula nach Pacejka. Die Gesamtkraft folgt aus Längsschlupf `κ` und Schräglauf `tan α`, damit Bremsen und Lenken sich die Haftung teilen:

```text
s = √( (1,3 · B · κ)² + (B · tan α)² )
F = µ · Fz · sin( C · arctan( s − E · (s − arctan s) ) )       C = 1,35   E = −0,5
B = Schräglaufsteifigkeit / (C · µ · Fz)
```

- `F` wirkt gegen die Richtung des Schlupfs und wird im Verhältnis der beiden Anteile auf Längs- und Seitenkraft verteilt.
- Bei höherer Radlast sinkt der Reibwert, und die Schräglaufsteifigkeit wächst immer langsamer. Nur so wirken Stabilisatoren und Schwerpunkthöhe richtig auf das Fahrverhalten.
- Der Reifen baut Kraft verzögert auf (Einlauflänge 0,15 m längs, 0,5 m quer).

**Fahrwerk:** Feder, Dämpfer und Stabilisator an jedem Rad. Der Dämpfer ist beim Ausfedern härter als beim Einfedern (Faktor 1,3 und 0,7). Seitenkräfte wirken über das Wankzentrum auf den Aufbau. Ein Rad kann abheben, die Radlast wird nie negativ.

**Bremse und ABS:** Bremskraft 70 % vorn, 30 % hinten. Das ABS ist ein vereinfachter Schlupfregler für jedes Rad. Unter 4 km/h ist es aus.

**Fahrer:** Beim Spurwechsel lenkt der berechnete Fahrer nach der Krümmung der Solllinie, mit 0,14 s Vorhalt. Dazu korrigiert er Abstand und Richtung. Das Lenkrad dreht sich höchstens mit 600 Grad pro Sekunde. Bei der Kreisfahrt schaut er 0,45 s voraus und hält den Radius. Das Auto wird dabei mit 0,5 · √(Fahrbahnfaktor) m/s² schneller. **(Umsetzung)**

**Weitere Kräfte:** Luftwiderstand (cw · A = 0,65 m²), Rollwiderstand (1,1 %) und Begrenzung durch die Motorleistung. Drehen die Antriebsräder durch, begrenzt das Programm ihre Drehzahl auf 50 km/h oder das 1,5-fache des Fahrzeugtempos. **(Umsetzung)**

### Berechnung

- Eigenes Runge-Kutta-Verfahren 4. Ordnung mit festem Schritt von 1 ms. Dasselbe Modell und derselbe Rechenweg gelten für feste Manöver und freies Fahren.
- Im Prototyp dauerte 1 s Fahrt auf dem Mac des Auftraggebers (Apple M1) rund 0,04 s Rechenzeit. Freies Fahren in Echtzeit ist damit möglich. **(Prototyp)** Das fertige Modell braucht rund 0,08 s. **(Umsetzung)**
- Die kleinen Formeln pro Rad laufen in reinem Python. NumPy ist erst bei langen Zahlenreihen schneller.
- Die Animation berechnet nichts selbst. Sie zeigt nur die Werte aus dem Modell.

### Aufbau des Programms

```text
main.py               Start
modell/               Fahrzeug, Reifen, Fahrwerk, Bremse, Rechenverfahren (ohne Qt)
manoever/             Manöver, Strecke, Fahrer, freies Fahren
oberflaeche/          QML-Dateien: Fenster, 3D-Szene, Kameras, Diagramme
ausgabe/              CSV, PNG, MP4
daten/fahrzeuge.json  Fahrzeugwerte
tests/                Prüfungen von Modell und Oberfläche
ergebnisse/           gespeicherte Dateien, bleibt auf dem eigenen Computer
```

Das Modell läuft ohne Oberfläche. So lässt es sich allein prüfen.

### Lizenz

Das Repo ist öffentlich und steht unter der MIT-Lizenz. Qt Quick 3D und Qt Graphs gibt es kostenlos nur unter der **GPLv3**. Folgen:

- Der eigene Quelltext kann unter MIT bleiben.
- Wer ein fertiges Programmpaket mit Qt weitergibt, muss dafür die Regeln der GPLv3 einhalten und den Quelltext mitliefern.
- Für Vorträge sowie Bilder und Videos aus dem Programm gilt das nicht.

### Grenzen

- **Typische Werte:** Das Modell zeigt richtiges Verhalten, aber nicht das Verhalten eines bestimmten Autos.
- **Starke Neigung:** Das Modell gilt für kleine Wank- und Nickwinkel. Heben beide Räder einer Seite länger als 50 ms ab oder überschreitet der Wankwinkel 15 Grad, stoppt die Berechnung mit der Meldung „Auto kippt“. Das Umkippen selbst wird nicht berechnet.
- **Sehr langsame Fahrt:** Unter etwa 4 km/h sind Reifenkräfte ungenau. Der Bremsweg endet deshalb bei 0,5 km/h.
- **Eis und Schnee:** Nur der Reibwert ändert sich. Echte Winterreifen verhalten sich anders.
- **Kein ESP:** Moderne Autos bleiben in vielen Situationen stabiler als das Modell. Die Hilfe weist darauf hin.
- **Vier Bilder gleichzeitig** brauchen mehr Grafikleistung. Ist der Computer zu langsam, verringert das Programm zuerst Schatten und Kantenglättung.
- **Video:** Das Speichern läuft Bild für Bild und kann länger dauern als die Fahrt. Ist das Fenster minimiert, pausiert es.

### Offene Punkte

| Nr. | Punkt | Wann klären |
|---|---|---|
| O1 | Maße der Spurwechsel-Strecke mit der gekauften Norm ISO 3888-2:2025 vergleichen. Die Maße in Abschnitt 4 sind noch nicht am Normtext geprüft, weil die Norm kostenpflichtig ist. M7 ist mit diesen Maßen gebaut. Sie stehen gesammelt in `manoever/strecke.py`. | bevor Ergebnisse als „nach ISO 3888-2“ gezeigt werden |
| O2 | Programm auf Windows prüfen (Start, Bild, Video). Bisher lief es nur auf dem Mac. | vor dem ersten Einsatz auf Windows |

Erledigt: Python 3.13 ist in einer eigenen Umgebung eingerichtet. Die Bildrate auf dem Mac liegt bei 60 Bildern pro Sekunde, mit einem und mit vier Bildern.

## 7. Abnahmekriterien

### Modell

Diese Prüfungen laufen automatisch. Wenn nichts anderes steht, gelten trockene Fahrbahn und die Ausgangswerte der drei Fahrzeuge. Der Prototyp hat B2 bis B11 mit seinen eigenen Reglern erfüllt, Ausnahmen stehen dabei.

| Nr. | Prüfung | Erwartetes Ergebnis | Gehört zu |
|---|---|---|---|
| B1 | Auto steht 10 s auf ebener Fahrbahn | Keine Bewegung: unter 1 mm und unter 0,01 Grad | M1 |
| B2 | Radlast im Stand mit der Handrechnung vergleichen | Vorn / hinten je Rad: Kleinwagen 3384 / 2256 N, Limousine 4148 / 3700 N, SUV 5313 / 4988 N, Abweichung höchstens 1 % | M1, M2 |
| B3 | Radlasten in gleichmäßiger Kurvenfahrt addieren | Summe gleich Gewichtskraft, Abweichung höchstens 1 %. Kurvenäußere Räder tragen mehr | M1 |
| B4 | Eigenlenkgradient bei 80 km/h und höchstens 1 m/s² Querbeschleunigung | Kleinwagen 0,89, Limousine 0,74, SUV 0,81 Grad pro g (untersteuernd), Abweichung höchstens 10 % | M1, M5 |
| B5 | Kreisfahrt, Radius 100 m, bis zur Grenze | Größte Querbeschleunigung zwischen 0,75 und 0,95 g | M5 |
| B6 | Lenksprung bei 80 km/h auf 4 m/s² | Gierrate erreicht in höchstens 0,4 s 90 % des Endwerts, schwingt höchstens 20 % über und bleibt dann ruhig | M6 |
| B7 | Linkskurve fahren, dann geradeaus voll bremsen | In der Linkskurve neigt sich der Aufbau nach rechts, die Limousine um 4 bis 5 Grad pro g. Beim Bremsen senkt sich die Front um 2 bis 4 Grad | M1, M8 |
| B8 | Vollbremsung aus 100 km/h, mit und ohne ABS | Mit ABS höchstens 15 % länger als der Idealwert v² / (2 · µ · g). Ohne ABS blockieren die Räder, und der Weg ist länger | M8 |
| B9 | Bremsen in der Kurve, mit und ohne ABS | Mit ABS folgt das Auto weiter der Kurve. Ohne ABS rutscht es geradeaus weiter | M8 |
| B10 | Vollbremsung aus 80 km/h, links trocken, rechts Schnee, Lenkrad fest | Das Auto dreht sich nach links, zur griffigen Seite | M4, M8 |
| B11 | Doppelter Spurwechsel mit 50 und mit 80 km/h | Bei 50 km/h berührt kein Fahrzeug eine Pylone. Bei 80 km/h berührt jedes Fahrzeug Pylonen, und das Programm meldet die Anzahl (im Prototyp nur Berührung geprüft, nicht gezählt) | M7 |
| B12 | 3 s Slalom bei 80 km/h mit dem eigenen Rechenweg und mit SciPy berechnen | Position weicht höchstens 1 cm ab | M1 |
| B13 | Rechenzeit auf Apple M1 messen | Höchstens 0,25 s für 1 s Fahrt | M1, M9 |

### Animation und Bedienung

| Nr. | Prüfung | Erwartetes Ergebnis | Gehört zu |
|---|---|---|---|
| A1 | Tasten 1 bis 8 während der Fahrt drücken | Jede Kamera zeigt das Auto wie in Abschnitt 5 beschrieben | M10 |
| A2 | Vollbremsung in der Seitenansicht, Kreisfahrt in der Heckansicht ansehen | Nicken und Wanken sind sichtbar, die Fahrbahn bleibt waagerecht | M10 |
| A3 | Kreisfahrt im Cockpit ansehen | Der Horizont kippt mit | M10 |
| A4 | Zwischen 1 und 4 Bildern umschalten und in jedem Bild die Kamera wechseln | Alle Bilder zeigen denselben Zeitpunkt, die Fahrt läuft weiter | M11 |
| A5 | Bildrate auf Apple M1 bei 1920 x 1080 messen | Mindestens 60 Bilder pro Sekunde bei 1 Bild, mindestens 30 bei 4 Bildern | M11 |
| A6 | Kraftpfeile an einem Zeitpunkt mit der CSV-Datei vergleichen | Richtung und Länge stimmen, die Legende passt | M12, M16 |
| A7 | Pause, Zeitlupe, Einzelbild und Zeitleiste benutzen | Animation und Linie im Diagramm zeigen immer denselben Zeitpunkt | M13, M14 |
| A8 | Fahrt A trocken und Fahrt B nass berechnen, Vollbremsung | Beide Autos und beide Linien sind sichtbar und unterscheidbar. Fahrt B hat den längeren Bremsweg | M4, M15 |
| A9 | Schwerpunkthöhe des SUV erhöhen und Spurwechsel wiederholen | Wankwinkel wird größer. „Ausgangswerte“ stellt das alte Ergebnis genau wieder her | M3 |
| A10 | 5 Minuten frei fahren, mit Vollbremsung und Drift | Kein Absturz, keine Sprünge, Lenkung reagiert ohne spürbare Verzögerung | M9 |
| A11 | CSV-Datei in deutschem Excel öffnen | Spalten, Umlaute und Kommazahlen stimmen ohne Nacharbeit | M16 |
| A12 | Fahrt mit der gespeicherten JSON-Datei wiederholen | Gleiche Werte wie in der ersten CSV-Datei | M16 |
| A13 | Video mit 4 Bildern speichern und in PowerPoint auf Mac und Windows abspielen | Video läuft flüssig, die Länge stimmt mit der Fahrt auf 0,1 s überein | M18 |
| A14 | Bild und Diagramm als PNG speichern und in eine Folie einfügen | Schrift und Linien sind scharf und lesbar | M17 |
| A15 | Für die Masse 100 kg eingeben | Das Programm lehnt ab und nennt den erlaubten Bereich | M3 |
| A16 | Internet ausschalten und alle Funktionen nutzen | Alles funktioniert wie vorher | Datenschutz |
| A17 | Eine Person ohne Vorwissen sieht den Spurwechsel mit Kraftpfeilen | Sie kann danach sagen, welche Räder am meisten tragen und warum das Auto rutscht | M12, M19 |
| A18 | Neigung 3-fach verstärken, eigenes Fahrzeug speichern, freie Fahrt wiederholen, Reibungskreis öffnen | Alles arbeitet wie beschrieben. Der Hinweis auf die Verstärkung steht im Bild | S1 bis S4 |

Das Programm ist abgenommen, wenn alle Prüfungen außer A18 erfüllt sind. A18 gilt, sobald die SOLL-Funktionen gebaut sind.
