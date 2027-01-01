# SPEC: Fahrdynamik-Modell eines Pkw mit 3D-Animation

Version 2.2 vom 01.01.2027, **freigegeben am 01.01.2027** (siehe [Abschnitt 9](#9-freigabe)). Das Programm ist gebaut, der Stand der Prüfungen steht in [Abschnitt 7](#stand-der-abnahme).

| Version | Datum | Inhalt |
|---|---|---|
| 1.0 | 31.12.2026 | Erste SPEC, danach an die erste Umsetzung angepasst |
| 2.0 | 01.01.2027 | Qualitätsanforderungen, Softwarearchitektur, UML-Diagramme und Freigabe ergänzt. Die Funktionen sind gleich geblieben. |
| 2.1 | 01.01.2027 | Anforderung „objektorientiert programmieren“ ergänzt (Q9, Regeln OO1 bis OO7, Prüfungen C1 bis C6). Architektur und Diagramme daran angepasst. |
| 2.2 | 01.01.2027 | Modularer Aufbau (Q10, Regeln MO1 bis MO7), Standardmodule bevorzugen (Q11, Regeln SM1 bis SM4), moderne Oberfläche (M20) in drei Varianten (M21), Prüfungen D1 bis D12. Neues Dokument mit Bildern. Nach dem Bau Messwerte und Diagramme an das fertige Programm angepasst, die Anforderungen sind gleich geblieben. |

Dazu gehören:

- [Softwarearchitektur](doku/ARCHITEKTUR.md): Bausteine, Schnittstellen, Entscheidungen, Risiken
- [UML-Diagramme](doku/UML.md): Anwendungsfälle, Klassen, Abläufe, Zustände
- [Oberflächen](doku/OBERFLAECHEN.md): die drei Varianten mit Bildern, Messwerten und Vergleich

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
| M20 | **Moderne Oberfläche:** Das Programm sieht aus wie ein aktuelles Programm, mit hellem und dunklem Farbschema, einheitlichen Symbolen und klarer Gliederung. Die Regeln stehen in [Abschnitt 5](#gestaltung). |
| M21 | **Drei Oberflächen zur Wahl:** FluentWinUI3, Flet und Dear PyGui. Alle drei bieten dieselben Funktionen und benutzen dasselbe Modell. Gewählt wird beim Start. |

### SOLL

| Nr. | Funktion |
|---|---|
| S1 | **Neigung verstärken:** Wanken und Nicken werden 2- oder 3-fach gezeichnet, weil echte Winkel klein sind. Im Bild steht dann deutlich „Neigung 3-fach verstärkt“. Die Berechnung ändert sich nicht. |
| S2 | **Eigene Fahrzeuge speichern:** geänderte Fahrzeugdaten unter einem Namen sichern und wieder laden. |
| S3 | **Freie Fahrt wiederholen:** Die Eingaben einer freien Fahrt werden mit einem anderen Fahrzeug oder einer anderen Fahrbahn noch einmal gefahren. |
| S4 | **Reibungskreis:** Diagramm mit Längs- und Querbeschleunigung. Es zeigt, wie nah das Auto an der Haftgrenze ist. |

### Qualitätsanforderungen

Sie sagen, **wie gut** das Programm arbeiten muss. Die Prüfungen stehen in Abschnitt 7.

| Nr. | Anforderung | Messbar durch | Prüfung |
|---|---|---|---|
| Q1 | **Richtig:** Das Modell stimmt mit Handrechnung und einem zweiten Rechenverfahren überein. | Radlast auf 1 %, Position auf 1 cm genau | B1 bis B12 |
| Q2 | **Wiederholbar:** Gleiche Einstellungen ergeben immer die gleichen Werte. | keine Abweichung | A9, A12 |
| Q3 | **Verständlich und einheitlich:** Alle Bilder und Diagramme zeigen denselben Zeitpunkt. Meldungen nennen Ursache und Abhilfe. | Sichtprüfung, Test mit einem Laien | A4, A7, A15, A17 |
| Q4 | **Flüssig:** Die Animation ruckelt nicht. | 60 Bilder pro Sekunde bei 1 Bild, 30 bei 4 Bildern | A5 |
| Q5 | **Schnell genug für freies Fahren:** Das Modell rechnet deutlich schneller als die echte Zeit. | höchstens 0,25 s für 1 s Fahrt | B13, A10 |
| Q6 | **Ohne Internet:** Alle Funktionen laufen auf dem eigenen Computer. | Prüfung mit gesperrtem Netz | A16 |
| Q7 | **Wenig Abhängigkeiten:** nur genehmigte Bibliotheken, mit fester Version und Prüfsumme. Installiert wird nur, was die gewählte Oberfläche braucht. | Inhalt der drei Anforderungsdateien | D5, D11 |
| Q8 | **Sicherer Umgang mit Dateien:** Nichts wird überschrieben. Geladene Dateien werden vollständig geprüft. | zweites Speichern, fehlerhafte Datei laden | A12, Durchsicht |
| Q9 | **Objektorientiert:** Die Software ist objektorientiert programmiert. Jeder Fachbegriff ist eine Klasse mit eigenen Daten und Methoden. | Regeln OO1 bis OO7 in [Abschnitt 6](#objektorientierte-programmierung) | C1 bis C6 |
| Q10 | **Modular:** Das Programm besteht aus Modulen mit je einer Aufgabe und einer festen Schnittstelle. Module lassen sich einzeln prüfen, austauschen und weglassen. | Regeln MO1 bis MO7 in [Abschnitt 6](#modularer-aufbau) | D1 bis D4, D11 |
| Q11 | **Standardmodule zuerst:** Gibt es für eine Aufgabe ein fertiges Standardmodul, wird es benutzt und nicht nachgebaut. | Regeln SM1 bis SM4 in [Abschnitt 6](#standardmodule) | D5 |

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
- Keine Nutzung im Browser oder auf dem Handy, auch wenn Flet das könnte.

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
| Lenksprung | ISO 7401 | 80 km/h, Lenkwinkel für 4 m/s² Querbeschleunigung | Tempo 30 bis 150 km/h, Lenkradwinkel 5 bis 180 Grad | 5 s nach dem Einlenken |
| Doppelter Spurwechsel | ISO 3888-2 | 50 km/h, Fuß vom Gas ab der Einfahrt | Tempo 30 bis 100 km/h | Ende der Strecke oder Stillstand |
| Vollbremsung geradeaus | – | 100 km/h, Lenkrad fest | Tempo 30 bis 200 km/h, ABS an/aus | Stillstand |
| Bremsen in der Kurve | ISO 7975 | Radius 100 m, 80 km/h, Lenkrad bleibt eingeschlagen | Radius 30 bis 200 m, Tempo 30 bis 150 km/h, ABS an/aus | Stillstand |
| Freies Fahren | – | Stillstand auf großer Fläche mit Pylonen | ABS an/aus | Nutzer beendet, spätestens nach 10 Minuten |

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
- **Gleich in jeder Oberfläche:** CSV, JSON, PNG und MP4 entstehen immer auf demselben Weg. Bilder für Folien sind immer hell, auch bei dunklem Farbschema.
- **Dateiname:** Datum, Uhrzeit, Fahrzeug und Manöver, zum Beispiel `2026-12-31_1405_Limousine_Spurwechsel.csv`. Vorhandene Dateien werden nie überschrieben.

### Datenschutz

Das Programm verarbeitet keine persönlichen Daten und baut keine Verbindung ins Internet auf. Passwörter oder Schlüssel werden nicht gebraucht und stehen in keiner Datei.

## 5. Oberfläche

Ein Fenster in deutscher Sprache. Links wird eingestellt, rechts wird gezeigt. Diese Aufteilung gilt für alle drei Oberflächen.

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

### Drei Varianten

| Variante | Start mit | Art | Rolle |
|---|---|---|---|
| FluentWinUI3 | `python main.py` | Gestaltung von Windows 11, gehört zu Qt | Standard |
| Dear PyGui | `python main.py --oberflaeche dearpygui` | Werkzeug-Oberfläche, sehr schnell | Alternative |
| Flet | `python main.py --oberflaeche flet` | Gestaltung von Google (Material 3) | Alternative |

So sieht die Standard-Variante aus. Alle Bilder, Messwerte und der Vergleich stehen in [OBERFLAECHEN.md](doku/OBERFLAECHEN.md).

![Oberfläche im Stil FluentWinUI3, links Einstellungen in Karten, rechts vier 3D-Bilder, Zeitleiste und zwei Diagramme](doku/bilder/oberflaeche_fluent_hell.png)

Fehlt eine Bibliothek für die gewählte Variante, nennt das Programm den Befehl zum Installieren. Die anderen Varianten laufen weiter.

### Gestaltung

Diese Regeln machen „modern“ prüfbar. Sie gelten für alle drei Varianten. **(Annahme: Zahlenwerte)**

| Nr. | Regel |
|---|---|
| G1 | **Hell und dunkel:** Beim Start gilt die Einstellung des Betriebssystems. Ein Schalter wechselt sofort. |
| G2 | **Lesbar:** Text ist mindestens 11 Punkt groß und hebt sich mit einem Kontrast von 4,5 : 1 ab. |
| G3 | **Gegliedert:** Zusammengehörige Einstellungen stehen in einer Karte mit Überschrift. Abstände sind Vielfache von 4 Punkt. |
| G4 | **Ein Hauptknopf:** Nur „Fahrt A berechnen“ und „Start“ sind in der Akzentfarbe gefüllt. |
| G5 | **Symbole mit Text:** Jeder Knopf hat eine Beschriftung oder einen Hinweis beim Darüberfahren. Die Symbole kommen aus der Variante oder dem Betriebssystem, nicht aus eigenen Dateien. |
| G6 | **Scharf:** Auf hochauflösenden Bildschirmen sind Text und 3D-Bilder in voller Auflösung. Ausnahme: Flet zeigt bewegte 3D-Bilder in halber Auflösung. Steht das Bild still, ist auch dort die volle Auflösung zu sehen. **(Umsetzung)** |
| G7 | **Passt sich an:** Ab 1100 x 700 Punkt ist alles erreichbar, nichts überdeckt sich. |
| G8 | **Gleiche Farben:** Fahrt A, Fahrt B, Räder und Kräfte haben in jeder Variante dieselbe Farbe. |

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

- Python und Qt. Die 3D-Szene und die Oberfläche FluentWinUI3 sind in QML geschrieben, das gehört zu Qt. Flet und Dear PyGui werden in Python programmiert.
- Nötig ist **Python 3.12 oder neuer**, weil die aktuellen Versionen von NumPy und SciPy das verlangen. Auf dem Mac des Auftraggebers läuft das Programm mit Python 3.13 in einer eigenen Umgebung.
- Das Programm läuft in einer eigenen Python-Umgebung (venv) auf Mac mit Apple-Chip und auf Windows 10 und 11. **(Annahme)**

PySide6, NumPy und SciPy hat der Auftraggeber am 31.12.2026 genehmigt. **Flet und Dear PyGui** hat er am 01.01.2027 als Varianten verlangt und mit der Freigabe in Abschnitt 9 samt den genannten Zusatzpaketen genehmigt. Jede weitere Bibliothek braucht eine neue Genehmigung.

| Bibliothek | Wofür | Alternative | Risiko |
|---|---|---|---|
| PySide6 6.12 | Fenster, 3D-Bild (Qt Quick 3D), Diagramme (Qt Graphs), Video (Qt Multimedia) | PyQt6 | gering: offizielles Qt für Python. Lizenz beachten, siehe unten |
| NumPy 2.6 | Messwerte speichern und auswerten | reines Python, langsamer bei großen Datenmengen | gering: sehr weit verbreitet, BSD-Lizenz |
| SciPy 1.18 | Startzustand berechnen, eigenen Rechenweg mit fertigem Löser prüfen | eigene Verfahren, dann aber ohne unabhängige Kontrolle | gering: sehr weit verbreitet, BSD-Lizenz |
| Dear PyGui 2.3.1 | nur Variante Dear PyGui: Fenster und Diagramme | FluentWinUI3 | gering: ein Paket ohne weitere Abhängigkeiten, MIT-Lizenz |
| Flet 1.2.3 mit flet-desktop 1.2.3 | nur Variante Flet: Fenster und Diagramme | FluentWinUI3 | **mittel:** 15 weitere Pakete und ein Zusatzprogramm, siehe unten. Apache-2.0-Lizenz |

**Was Flet mitbringt:** anyio, certifi, h11, httpcore, httpx, idna, markdown-it-py, mdurl, msgpack, oauthlib, pygments, repath, rich, six und typing_extensions. Die Lizenzen sind MIT, BSD, Apache-2.0, MPL-2.0 (certifi) und PSF (typing_extensions). Dazu kommt ein Anzeigeprogramm von GitHub (59 MB, entpackt 151 MB). Flet würde es beim ersten Start **ohne Prüfsumme** laden. Deshalb lädt das Programm die Datei selbst und vergleicht sie mit einer festen Prüfsumme. Stimmt sie nicht, wird die Datei nicht benutzt. **(Umsetzung)**

PySide6 ist in **allen** Varianten nötig. Weder Flet noch Dear PyGui kann die 3D-Szene zeichnen. Das übernimmt Qt ohne sichtbares Fenster.

Die Versionen werden fest eingetragen, mit Prüfsummen: in `requirements.txt` für Rechenkern, 3D-Bild und FluentWinUI3, dazu `requirements-flet.txt` und `requirements-dearpygui.txt`. So wird kein verändertes Paket installiert. Von PySide6 werden nur die Teile `PySide6_Essentials`, `PySide6_Addons` und `shiboken6` installiert. Das Sammelpaket brächte zusätzlich einen ganzen Browser mit, den das Programm nicht braucht. Automatische Tests laufen mit `unittest`, das in Python enthalten ist.

### Objektorientierte Programmierung

Der gesamte Python-Code wird objektorientiert geschrieben. Es gelten diese Regeln:

| Nr. | Regel | Beispiel |
|---|---|---|
| OO1 | **Klassen für Fachbegriffe:** Was im Auto oder beim Fahren einen Namen hat, ist eine Klasse. Daten und die zugehörigen Berechnungen stehen zusammen. | `Reifen` kennt seine Steifigkeit und berechnet seine Kraft |
| OO2 | **Keine losen Funktionen:** Funktionen außerhalb von Klassen gibt es nur zum Starten (`main.py`) und für reine Umrechnungen (`modell/einheiten.py`), zum Beispiel m/s in km/h. | – |
| OO3 | **Eine Aufgabe je Klasse:** Eine Klasse hat höchstens 300 Zeilen **(Annahme)**. Wird sie größer, wird sie aufgeteilt. | `Wiedergabe` und `Export` statt einer großen Steuerung |
| OO4 | **Kapselung:** Innere Werte beginnen mit `_`. Andere Klassen benutzen nur öffentliche Methoden und Eigenschaften. | `simulation.tempo` statt Zugriff auf den Zustand |
| OO5 | **Vererbung für Varianten:** Gibt es mehrere Arten einer Sache, legt eine abstrakte Oberklasse fest, was alle können. Abfragen wie „wenn Manöver gleich …“ entfallen. | `Manoever` mit `Kreisfahrt`, `Lenksprung`, `Spurwechsel` |
| OO6 | **Zusammensetzen vor Vererben:** Besteht eine Sache aus Teilen, hat das Objekt diese Teile. | `Fahrzeugmodell` hat vier `Rad`, jedes `Rad` hat einen `Reifen` |
| OO7 | **Feste Richtung:** Klassen des Modells kennen keine Klassen der Oberfläche. | `modell/`, `manoever/`, `ausgabe/` und `steuerung/` benutzen kein PySide6 |

- In QML ist jeder Baustein eine eigene Datei mit Eigenschaften und Signalen. Fachliche Berechnungen stehen dort nicht.
- Große Zahlentabellen bleiben NumPy-Tabellen. Sie gehören aber immer einem Objekt, zum Beispiel der `Aufzeichnung`.
- Die Klassen und ihre Beziehungen zeigen die [UML-Diagramme](doku/UML.md) U2 bis U5 und U14 bis U16.

### Modularer Aufbau

| Nr. | Regel | Beispiel |
|---|---|---|
| MO1 | **Eine Aufgabe je Modul:** Ein Modul ist ein Ordner. Seine Aufgabe passt in einen Satz. | `ausgabe/` schreibt Messwerte und Einstellungen in Dateien |
| MO2 | **Feste Schnittstelle:** Was andere benutzen dürfen, steht in `__init__.py` unter `__all__`. Alles andere ist intern. | `from modell import Simulation` |
| MO3 | **Nur erlaubte Verbindungen:** Die [Tabelle der erlaubten Importe](doku/ARCHITEKTUR.md#erlaubte-importe) legt fest, wer wen kennt. Kreise gibt es nicht. | `modell/` kennt `manoever/` nicht |
| MO4 | **Austauschbar:** Oberfläche, Bildquelle und Aufnahme sind abstrakte Klassen. Nur `main.py` weiß, welche Ausführung läuft. | `Oberflaeche` mit drei Unterklassen |
| MO5 | **Nur laden, was gebraucht wird:** Die gewählte Oberfläche wird erst beim Start geladen. | Ohne Flet auf dem Computer läuft FluentWinUI3 normal |
| MO6 | **Einzeln prüfbar:** Jedes Modul hat eigene Tests. Sie laufen ohne die Module darüber. | Rechenkern ohne Fenster |
| MO7 | **Weglassbar:** Wird der Ordner einer Oberfläche gelöscht, läuft der Rest ohne Änderung. | `oberflaechen/flet_app/` entfernen |

### Standardmodule

| Nr. | Regel |
|---|---|
| SM1 | **Reihenfolge:** 1. Standardbibliothek von Python, 2. genehmigte Bibliothek, 3. eigener Code mit Begründung, 4. neue Bibliothek nur mit Genehmigung. |
| SM2 | **Nichts nachbauen:** Was ein Standardmodul kann, wird nicht selbst programmiert. |
| SM3 | **Ausnahmen begründen:** Eigener Code für eine allgemeine Aufgabe steht mit Grund in der unteren Tabelle. |
| SM4 | **Vorgaben des Systems nutzen:** Symbole, Schrift und hell/dunkel kommen vom Betriebssystem oder von der Variante. |

| Aufgabe | Standardmodul |
|---|---|
| Abstrakte Klassen, Datenklassen | `abc`, `dataclasses` |
| Startoptionen, Oberfläche laden | `argparse`, `importlib` |
| CSV, JSON, Pfade, Datum | `csv`, `json`, `pathlib`, `datetime` |
| Fehlerprotokoll | `logging` |
| Anzeigeprogramm von Flet laden und prüfen | `urllib.request`, `hashlib`, `tempfile` |
| Schleife in Flet | `asyncio` |
| Takt bei minimiertem Fenster in Dear PyGui | `threading` |
| Zweiter Prozess für das 3D-Bild, Bilder übergeben | `multiprocessing`, `multiprocessing.shared_memory` |
| Tests, Quelltext prüfen | `unittest`, `ast` |
| Zahlentabellen | NumPy |
| Startzustand, Kontrolle des Rechenwegs | SciPy (`optimize.root`, `integrate.solve_ivp`) |
| 3D-Bild, Video | Qt Quick 3D, Qt Multimedia |
| Diagramme | Qt Graphs, in Dear PyGui die eingebauten Diagramme, in Flet die eingebaute Zeichenfläche |

| Ausnahme: eigener Code | Grund |
|---|---|
| Rechenverfahren mit festem Schritt (`RungeKutta4`) | SciPy bietet nur Löser mit wechselnder Schrittweite. Ein fester Schritt braucht immer gleich viel Rechenzeit, das ist beim freien Fahren nötig. |
| Reifen, Fahrwerk, Fahrer | Das ist der fachliche Kern. Ein Standardmodul dafür ist nicht genehmigt. |
| Karosserie und Pylonen als 3D-Formen | keine fremden 3D-Modelle, siehe Abschnitt 3 |
| `Ereignis`, etwa 20 Zeilen | Die Standardbibliothek kennt keine Signale. Die von Qt würden die Steuerung an Qt binden. |
| Laden des Anzeigeprogramms von Flet | Flet prüft keine Prüfsumme. Ausgepackt wird es weiter von Flet selbst. |
| Linien für Diagramme verdichten | Alle Spitzen müssen sichtbar bleiben, einfaches Auslassen von Punkten verliert sie. |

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
- Im Prototyp dauerte 1 s Fahrt auf dem Mac des Auftraggebers (Apple M1) rund 0,04 s Rechenzeit. Freies Fahren in Echtzeit ist damit möglich. **(Prototyp)** Das fertige Modell braucht rund 0,09 s. **(Umsetzung)**
- Die kleinen Formeln pro Rad laufen in reinem Python. NumPy ist erst bei langen Zahlenreihen schneller.
- Die Animation berechnet nichts selbst. Sie zeigt nur die Werte aus dem Modell.

### Aufbau des Programms

```text
main.py                       Start, wählt die Oberfläche
modell/                       Fahrzeug, Reifen, Fahrwerk, Bremse, Rechenverfahren
manoever/                     Manöver, Strecke, Fahrer, freies Fahren
ausgabe/                      Dateinamen, CSV, JSON
steuerung/                    Einstellungen, Fahrten, Wiedergabe, Export, Kameras, Messgrößen
szene/                        3D-Szene, Bildprozess, PNG, MP4 (Qt)
oberflaechen/fluent/          Variante FluentWinUI3 (Qt)
oberflaechen/flet_app/        Variante Flet
oberflaechen/dearpygui_app/   Variante Dear PyGui
daten/fahrzeuge.json          Fahrzeugwerte
daten/hilfe.md                Text der Hilfe
doku/                         Softwarearchitektur, UML-Diagramme, Oberflächen
tests/                        Prüfungen, je Modul ein Ordner
ergebnisse/                   gespeicherte Dateien, bleibt auf dem eigenen Computer
```

Die ersten vier Module laufen ohne Oberfläche und ohne Qt. So lassen sie sich allein prüfen. Bausteine und Schnittstellen beschreibt die [Softwarearchitektur](doku/ARCHITEKTUR.md#5-bausteine).

### Lizenz

Das Repo ist öffentlich und steht unter der MIT-Lizenz. Qt Quick 3D und Qt Graphs gibt es kostenlos nur unter der **GPLv3**. Folgen:

- Der eigene Quelltext kann unter MIT bleiben.
- Wer ein fertiges Programmpaket mit Qt weitergibt, muss dafür die Regeln der GPLv3 einhalten und den Quelltext mitliefern.
- Für Vorträge sowie Bilder und Videos aus dem Programm gilt das nicht.
- Flet (Apache-2.0) und Dear PyGui (MIT) ändern daran nichts, weil auch diese Varianten die 3D-Szene von Qt brauchen.

### Grenzen

- **Typische Werte:** Das Modell zeigt richtiges Verhalten, aber nicht das Verhalten eines bestimmten Autos.
- **Starke Neigung:** Das Modell gilt für kleine Wank- und Nickwinkel. Heben beide Räder einer Seite länger als 50 ms ab oder überschreitet der Wankwinkel 15 Grad, stoppt die Berechnung mit der Meldung „Auto kippt“. Das Umkippen selbst wird nicht berechnet.
- **Sehr langsame Fahrt:** Unter etwa 4 km/h sind Reifenkräfte ungenau. Der Bremsweg endet deshalb bei 0,5 km/h.
- **Eis und Schnee:** Nur der Reibwert ändert sich. Echte Winterreifen verhalten sich anders.
- **Kein ESP:** Moderne Autos bleiben in vielen Situationen stabiler als das Modell. Die Hilfe weist darauf hin.
- **Vier Bilder gleichzeitig** brauchen mehr Grafikleistung. Ist der Computer zu langsam, verringert das Programm zuerst Schatten und Kantenglättung.
- **Video:** Das Speichern läuft Bild für Bild und kann länger dauern als die Fahrt. Ein Video von 6,4 s mit vier Bildern dauert auf dem Mac des Auftraggebers rund 4 s. **(Umsetzung)** Es läuft im Bildprozess und damit auch bei minimiertem Fenster weiter.
- **Flet:** In voller Auflösung zeigt Flet nur 17 Bilder pro Sekunde, in halber Auflösung 42 bis 44. Der allererste Start braucht Internet. **(Umsetzung)**
- **Dear PyGui:** Das Fenster zum Öffnen von Dateien hat englische Knöpfe. War das Hauptfenster minimiert, zeichnet es manchmal erst weiter, wenn sich die Maus bewegt. **(Umsetzung)**

### Offene Punkte

| Nr. | Punkt | Wann klären |
|---|---|---|
| O1 | Maße der Spurwechsel-Strecke mit der gekauften Norm ISO 3888-2:2025 vergleichen. Die Maße in Abschnitt 4 sind noch nicht am Normtext geprüft, weil die Norm kostenpflichtig ist. M7 ist mit diesen Maßen gebaut. Sie stehen gesammelt in `manoever/strecke.py`. | bevor Ergebnisse als „nach ISO 3888-2“ gezeigt werden |
| O2 | Programm auf Windows prüfen (Start, Bild, Video). Bisher lief es nur auf dem Mac. | vor dem ersten Einsatz auf Windows |
| O5 | Freies Fahren in Flet und Dear PyGui mit der echten Tastatur ausprobieren. Geprüft ist es bisher mit nachgestellten Tastendrücken. | vor dem ersten Einsatz dieser Varianten |

Erledigt:

- **O3 (Flet ohne Internet):** Flet läuft vollständig mit gesperrtem Netz, auch 3D-Bilder, CSV und Video. Der frühere Versuch scheiterte an der Art der Sperre. Nur der allererste Start braucht Internet.
- **O4 (Wahl der Varianten):** Alle drei sind gebaut, FluentWinUI3 ist der Standard.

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

Diese Prüfungen laufen in der Standard-Variante. Was in den anderen Varianten zu prüfen ist, steht unter D7 und D8.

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

### Objektorientierter Aufbau

C1, C3 und C4 prüft ein Test, der den Quelltext liest. Dafür reicht Python ohne weitere Bibliothek.

| Nr. | Prüfung | Erwartetes Ergebnis | Gehört zu |
|---|---|---|---|
| C1 | Alle Python-Dateien in allen Modulordnern nach Funktionen außerhalb von Klassen durchsuchen | Nur `main.py` und `modell/einheiten.py` enthalten welche | Q9, OO1, OO2 |
| C2 | Im Test ein neues Manöver und eine neue Kamera als Unterklasse anlegen und benutzen | Beides läuft, ohne dass eine vorhandene Klasse geändert wird | Q9, OO5 |
| C3 | Zugriffe auf innere Werte (`_name`) anderer Objekte suchen | Keine gefunden | Q9, OO4 |
| C4 | Länge aller Klassen messen | Keine Klasse hat mehr als 300 Zeilen | Q9, OO3 |
| C5 | Jedes Manöver mit allen drei Fahrzeugen vor und nach dem Umbau rechnen | Position weicht höchstens 1 mm ab **(Annahme)**, die Ergebnistexte sind gleich | Q1, Q9 |
| C6 | Klassen und Beziehungen mit den UML-Diagrammen vergleichen, dabei OO6 und OO7 prüfen | Code und Diagramme stimmen überein | Q9, OO6, OO7 |

### Module, Standardmodule und Oberflächen

D1 bis D4, D6 und D11 laufen automatisch.

| Nr. | Prüfung | Erwartetes Ergebnis | Gehört zu |
|---|---|---|---|
| D1 | Importe aller Dateien mit `ast` lesen und mit der Tabelle der erlaubten Importe vergleichen | Keine unerlaubte Verbindung, kein Kreis, kein Zugriff auf Internes | Q10, MO2, MO3, OO7 |
| D2 | Tests von `modell/`, `manoever/`, `ausgabe/` und `steuerung/` in einer Umgebung ohne PySide6, Flet und Dear PyGui ausführen | Alle bestehen | Q10, MO6 |
| D3 | In einer Kopie jeweils den Ordner einer Oberfläche löschen | Die beiden anderen starten und rechnen eine Fahrt | Q10, MO5, MO7 |
| D4 | Im Test eine vierte Oberfläche ohne Fenster und eine Bildquelle ohne Grafik einsetzen | Eine Fahrt läuft vollständig durch, ohne Änderung an vorhandenen Klassen | Q10, MO1, MO4 |
| D5 | Code und Anforderungsdateien mit den Tabellen in Abschnitt 6 vergleichen | Keine fremde Bibliothek, kein nachgebautes Standardmodul ohne Begründung | Q7, Q11, SM1 bis SM3 |
| D6 | Dieselbe Fahrt in jeder Oberfläche berechnen und speichern | Die CSV-Dateien sind Byte für Byte gleich | M21, Q2 |
| D7 | In Flet und Dear PyGui jede Funktion M2 bis M19 einmal benutzen | Alles ist vorhanden und arbeitet gleich | M21 |
| D8 | Bildrate in Flet und Dear PyGui auf Apple M1 messen, 4 Bilder, 2 Autos, Fenster 1440 x 900 | Mindestens 30 Bilder pro Sekunde | M21, Q4 |
| D9 | Regeln G1 bis G8 in jeder Variante durchgehen, Kontrast nachrechnen | Alle erfüllt, hell und dunkel | M20, SM4 |
| D10 | Video starten und das Fenster sofort minimieren | Das Video ist vollständig und hat die richtige Länge | M18 |
| D11 | Variante starten, deren Bibliothek fehlt | Meldung mit dem Befehl zum Installieren, kein Absturz | Q7, Q10, MO5 |
| D12 | A16 (Internet aus) in Flet und Dear PyGui wiederholen | Alles funktioniert wie vorher | Q6 |

Das Programm ist abgenommen, wenn alle Prüfungen A bis D erfüllt sind. A18 gehört dazu, weil die SOLL-Funktionen gebaut sind.

### Stand der Abnahme

Stand 01.01.2027, auf dem Mac des Auftraggebers (Apple M1). Der Befehl `python -m tests.alle` führt alle automatischen Prüfungen aus. 87 sind vorhanden, alle sind bestanden.

| Prüfungen | Stand |
|---|---|
| B1 bis B13 | bestanden, automatisch. Rechenzeit rund 0,09 s je Sekunde Fahrt |
| A1, A4, A6 bis A9, A12, A15, A18 | bestanden, automatisch |
| A2, A3 | bestanden, automatisch und auf Bildern angesehen |
| A5 | bestanden: 60 Bilder pro Sekunde, mit einem und mit vier Bildern |
| A10 | zum Teil: Fünf Minuten mit zufälligen Tasten sind automatisch geprüft. Ob sich die Lenkung ohne Verzögerung anfühlt, muss ein Mensch sagen |
| A11 | zum Teil: Der Aufbau der Datei ist geprüft, Excel selbst noch nicht |
| A13, A14 | zum Teil: Länge, Größe und Schärfe sind geprüft, PowerPoint noch nicht |
| A16, D12 | bestanden, alle drei Varianten mit gesperrtem Netz |
| A17 | offen, braucht eine Person ohne Vorwissen |
| C1 bis C4 | bestanden, automatisch |
| C5 | bestanden: 29 Fahrten vor und nach dem Umbau genau gleich |
| C6 | bestanden: alle Klassen, Oberklassen und gezeigten Methoden mit dem Code verglichen |
| D1 bis D6, D10, D11 | bestanden, automatisch. Die Tabellen zu D5 sind zusätzlich durchgesehen |
| D7 | bestanden, automatisch über die Bedienelemente. Echte Tastatur noch offen (O5) |
| D8 | bestanden: Dear PyGui 59, Flet 42 bis 44 Bilder pro Sekunde |
| D9 | bestanden mit einer kleinen Abweichung bei G7, siehe [Oberflächen](doku/OBERFLAECHEN.md#gestaltungsregeln-g1-bis-g8) |
| alles auf Windows | offen (O2) |

## 8. Softwaredokumentation

| Dokument | Diagramme |
|---|---|
| [ARCHITEKTUR.md](doku/ARCHITEKTUR.md) | Kontext, Komponenten, Pakete, Verteilung |
| [UML.md](doku/UML.md) | Anwendungsfälle (U1), Klassen (U2 bis U5, U14 bis U16), Sequenzen (U6 bis U9, U17, U18), Aktivität (U10), Zustände (U11 bis U13) |
| [OBERFLAECHEN.md](doku/OBERFLAECHEN.md) | Bilder der drei Varianten, Messwerte, Vergleich |

Welche Anforderung zu welchem Baustein, Diagramm und Test gehört, steht in der [Zuordnung](doku/ARCHITEKTUR.md#10-zuordnung-anforderung-baustein-diagramm-prüfung).

Regeln für die Pflege:

- Ändert sich eine Funktion, werden zuerst SPEC und Diagramme geändert und freigegeben, dann der Code.
- Nummern wie M7, B11 oder U4 bleiben für immer gleich. Entfällt eine Anforderung, wird ihre Nummer nicht neu vergeben.
- Die Diagramme sind Text in der Schreibweise Mermaid. GitHub und VS Code zeigen sie ohne Zusatzprogramm an.

## 9. Freigabe

**Ohne Freigabe wird kein Programm-Code geschrieben oder geändert.**

| Dokument | Version | Entscheidung | Datum |
|---|---|---|---|
| SPEC.md | 2.2 | freigegeben | 01.01.2027 |
| doku/ARCHITEKTUR.md | 2.2 | freigegeben | 01.01.2027 |
| doku/UML.md | 2.2 | freigegeben | 01.01.2027 |
| doku/OBERFLAECHEN.md | 2.2 | freigegeben | 01.01.2027 |

Dazu gehört die Wahl der Oberflächen:

| Variante | Entscheidung | Stand |
|---|---|---|
| FluentWinUI3 | freigegeben am 01.01.2027, Standard | gebaut |
| Dear PyGui mit 1 neuen Paket | freigegeben am 01.01.2027 | gebaut |
| Flet mit 17 neuen Paketen und Zusatzprogramm | freigegeben am 01.01.2027 | gebaut |

Das Programm vom 31.12.2026 (Commit `994d6ea`) ist umgebaut, nicht neu geschrieben. Alle Funktionen sind geblieben, das Aussehen ist neu. Was sich innen geändert hat, steht in der [Softwarearchitektur, Abschnitt 12](doku/ARCHITEKTUR.md#12-umbau-des-vorhandenen-programms).

Für künftige Änderungen gibt es drei mögliche Entscheidungen:

- **Freigegeben:** Der Bau beginnt. Danach wird das Programm gegen Abschnitt 7 abgenommen.
- **Freigegeben mit Änderungen:** Die Änderungen kommen zuerst in diese Dokumente, danach in den Code.
- **Abgelehnt:** Die Dokumente werden überarbeitet und erneut vorgelegt.
