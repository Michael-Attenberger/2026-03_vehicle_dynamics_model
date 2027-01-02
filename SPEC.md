# SPEC: Fahrdynamik-Modell für Pkw, Transporter, Lkw und Traktoren mit 3D-Animation

Version 2.6 vom 02.01.2027, **freigegeben und gebaut** (siehe [Abschnitt 9](#9-freigabe)). Der Stand der Prüfungen steht in [Abschnitt 7](#stand-der-abnahme).

| Version | Datum | Inhalt |
|---|---|---|
| 1.0 | 31.12.2026 | Erste SPEC, danach an die erste Umsetzung angepasst |
| 2.0 | 01.01.2027 | Qualitätsanforderungen, Softwarearchitektur, UML-Diagramme und Freigabe ergänzt. Die Funktionen sind gleich geblieben. |
| 2.1 | 01.01.2027 | Anforderung „objektorientiert programmieren“ ergänzt (Q9, Regeln OO1 bis OO7, Prüfungen C1 bis C6). Architektur und Diagramme daran angepasst. |
| 2.2 | 01.01.2027 | Modularer Aufbau (Q10, Regeln MO1 bis MO7), Standardmodule bevorzugen (Q11, Regeln SM1 bis SM4), moderne Oberfläche (M20) in drei Varianten (M21), Prüfungen D1 bis D12. Neues Dokument mit Bildern. Nach dem Bau Messwerte und Diagramme an das fertige Programm angepasst, die Anforderungen sind gleich geblieben. |
| 2.3 | 01.01.2027 | Instrumente im Bild: Tacho, Drehzahl oder Leistung (M22), Bordcomputer (M23), Elektroantrieb mit drei neuen Fahrzeugen (M24). Prüfungen B14 bis B19, A19 bis A21, C7 und D13. Neue Diagramme U19 bis U21. Nach dem Bau Bilder, Messwerte und die Regeln für wenig Platz angepasst, die Anforderungen sind gleich geblieben. |
| 2.4 | 02.01.2027 | Zehn Nutzfahrzeuge von 3,5 bis 32 t (M25) mit zwei, drei oder vier Achsen (M26). Korrektur der Lastverlagerung in Kurven, sie betrifft auch alle Pkw ([Abschnitt 6](#korrektur-der-lastverlagerung-24)). Prüfungen B20 bis B28, A22 bis A24, C8 und D14. Neue Diagramme U22 und U23. Nach dem Bau Bild, Messwerte und eine Ausnahme bei der Drehzahl ergänzt, die Anforderungen sind gleich geblieben. |
| 2.5 | 02.01.2027 | Momentanpolachse in der Animation, einblendbar (M27). Der Aufbau wankt im Bild um diese Achse statt um den Schwerpunkt ([Abschnitt 5](#momentanpolachse-25)). Prüfungen A25 bis A27, C9 und D15. Nach dem Bau Bilder, Messwerte und die Lage der Schilder im Bild ergänzt, die Anforderungen sind gleich geblieben. |
| 2.6 | 02.01.2027 | Neun Traktoren Fendt Vario, vom 200 bis zum 1100 MT (M28). Der 1100 Vario MT fährt auf Raupen (M29). Stufenloses Getriebe, verschieden große Räder, Reifen als einzige Federung hinten. Prüfungen B29 bis B36, A28 bis A31, C10 und D16. Neue Diagramme U24 und U25. Nach dem Bau Bilder, Messwerte, der eigene Stand des ABS-Schalters und die Meldungen für die Bänder ergänzt, die Anforderungen sind gleich geblieben. |

Dazu gehören:

- [Softwarearchitektur](doku/ARCHITEKTUR.md): Bausteine, Schnittstellen, Entscheidungen, Risiken
- [UML-Diagramme](doku/UML.md): Anwendungsfälle, Klassen, Abläufe, Zustände
- [Oberflächen](doku/OBERFLAECHEN.md): die drei Varianten mit Bildern, Messwerten und Vergleich

Kennzeichnung im Text:

- **(Annahme)**: nicht abgefragt, sinnvoll festgelegt und jederzeit änderbar
- **(Prototyp)**: vor dem Programmieren mit einem kleinen Testprogramm des Modells nachgerechnet
- **(Umsetzung)**: beim Programmieren gemessen oder festgelegt
- **(2.3)**: neu in Version 2.3
- **(2.4)**: neu in Version 2.4
- **(2.5)**: neu in Version 2.5
- **(2.6)**: neu in Version 2.6
- **(Hersteller)**: aus den veröffentlichten technischen Daten von Fendt, Quellen in [Abschnitt 4](#eingang-traktoren-26)
- Ohne Kennzeichnung: vom Auftraggeber entschieden oder direkt daraus abgeleitet

## 1. Zweck

Das Programm berechnet, wie sich ein Pkw, ein Transporter, ein Lkw **(2.4)** oder ein Traktor **(2.6)** beim Lenken, Bremsen und Beschleunigen bewegt, und zeigt die Fahrt als 3D-Animation aus verschiedenen Blickwinkeln. Es soll Fahrdynamik verständlich machen, zum Beispiel in Vorträgen, in Schulungen oder beim eigenen Lernen.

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
| M1 | **Fahrzeugmodell:** Zweispurmodell mit 14 Freiheitsgraden, bei drei Achsen 18 und bei vier Achsen 22 **(2.4)**, beim Raupentraktor 15 **(2.6)**. Es berechnet die Bewegung des Aufbaus und jedes Rad einzeln. |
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
| M22 | **Instrumente im Bild (2.3):** Ein runder Tacho mit Zeiger zeigt die Geschwindigkeit. Daneben steht ein zweites Rundinstrument: bei Autos mit Verbrennungsmotor die Motordrehzahl, bei Elektroautos die Leistung in kW. Wird Strom zurückgewonnen, steht der Zeiger links von der Null. |
| M23 | **Bordcomputer (2.3):** Eine Tafel mit Zahlen, die sich ein- und ausblenden lässt. Sie zeigt Strecke, Fahrzeit und Durchschnittstempo. Dazu kommen Gang und Leistung oder beim Elektroauto Ladezustand, verbrauchte und zurückgewonnene Energie. |
| M24 | **Elektroantrieb (2.3):** Zu jedem der drei Fahrzeuge gibt es ein Gegenstück mit Batterie und Elektromotor (BEV). Der Motor treibt an und gewinnt beim Gaswegnehmen und Bremsen Strom zurück. |
| M25 | **Nutzfahrzeuge (2.4):** Zehn weitere Fahrzeuge stehen zur Wahl: Kleintransporter bis 3,5 t, Leicht-Lkw bis 7,5 t, Lkw bis 13 t sowie Lkw 4x2, 4x4, 6x2, 6x4, 8x4, 8x6 und 8x8. Alle Manöver, Anzeigen und Speicherfunktionen gelten auch für sie. Die Werte stehen in [Abschnitt 4](#eingang-transporter-und-lkw-24). |
| M26 | **Zwei bis vier Achsen (2.4):** Jede Achse hat eigene Werte. Sie kann gelenkt oder angetrieben sein und Zwillingsreifen tragen. Radlasten, Kräfte, Spuren und Messwerte gibt es für jedes Rad, also für bis zu acht. |
| M27 | **Momentanpolachse (2.5):** Jede Achse des Fahrzeugs hat einen Momentanpol in einer bestimmten Höhe. Eine rote Linie verbindet diese Punkte in Längsrichtung. Sie ragt vorn und hinten je 1 m über das Fahrzeug hinaus und lässt sich ein- und ausblenden. Einzelheiten stehen in [Abschnitt 5](#momentanpolachse-25). |
| M28 | **Traktoren (2.6):** Neun weitere Fahrzeuge stehen zur Wahl, je eines aus den Baureihen Fendt 200, 300, 500, 600, 700, 800, 900 und 1000 Vario sowie 1100 Vario MT. Räder und Spurweiten sind vorn und hinten verschieden groß, das Getriebe ist stufenlos. Alle Manöver, Anzeigen und Speicherfunktionen gelten auch für sie. Die Werte stehen in [Abschnitt 4](#eingang-traktoren-26). |
| M29 | **Raupenlaufwerk (2.6):** Der Fendt 1100 Vario MT fährt auf zwei Gummibändern. Er lenkt, indem ein Band schneller läuft als das andere. Das Modell berechnet je Band vier Stellen, an denen es auf die Straße drückt. In der Animation laufen die Bänder sichtbar um. |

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
| Q1 | **Richtig:** Das Modell stimmt mit Handrechnung und einem zweiten Rechenverfahren überein. | Radlast auf 1 %, Position auf 1 cm genau | B1 bis B12, B20 bis B22, B29, B30 |
| Q2 | **Wiederholbar:** Gleiche Einstellungen ergeben immer die gleichen Werte. | keine Abweichung | A9, A12 |
| Q3 | **Verständlich und einheitlich:** Alle Bilder und Diagramme zeigen denselben Zeitpunkt. Meldungen nennen Ursache und Abhilfe. | Sichtprüfung, Test mit einem Laien | A4, A7, A15, A17 |
| Q4 | **Flüssig:** Die Animation ruckelt nicht. | 60 Bilder pro Sekunde bei 1 Bild, 30 bei 4 Bildern | A5 |
| Q5 | **Schnell genug für freies Fahren:** Das Modell rechnet deutlich schneller als die echte Zeit. | höchstens 0,25 s für 1 s Fahrt | B13, B28, B36, A10 |
| Q6 | **Ohne Internet:** Alle Funktionen laufen auf dem eigenen Computer. | Prüfung mit gesperrtem Netz | A16 |
| Q7 | **Wenig Abhängigkeiten:** nur genehmigte Bibliotheken, mit fester Version und Prüfsumme. Installiert wird nur, was die gewählte Oberfläche braucht. | Inhalt der drei Anforderungsdateien | D5, D11 |
| Q8 | **Sicherer Umgang mit Dateien:** Nichts wird überschrieben. Geladene Dateien werden vollständig geprüft. | zweites Speichern, fehlerhafte Datei laden | A12, Durchsicht |
| Q9 | **Objektorientiert:** Die Software ist objektorientiert programmiert. Jeder Fachbegriff ist eine Klasse mit eigenen Daten und Methoden. | Regeln OO1 bis OO7 in [Abschnitt 6](#objektorientierte-programmierung) | C1 bis C6 |
| Q10 | **Modular:** Das Programm besteht aus Modulen mit je einer Aufgabe und einer festen Schnittstelle. Module lassen sich einzeln prüfen, austauschen und weglassen. | Regeln MO1 bis MO7 in [Abschnitt 6](#modularer-aufbau) | D1 bis D4, D11 |
| Q11 | **Standardmodule zuerst:** Gibt es für eine Aufgabe ein fertiges Standardmodul, wird es benutzt und nicht nachgebaut. | Regeln SM1 bis SM4 in [Abschnitt 6](#standardmodule) | D5 |

### Bewusst nicht

- Keine Verwendung für Gutachten oder zur Unfallrekonstruktion. Die Fahrzeugwerte sind typische Werte und nicht an einem echten Auto gemessen. Das gilt auch für die Traktoren: Nur ein Teil ihrer Werte kommt vom Hersteller. **(2.6)**
- Keine Auswertung mit R. Die CSV-Datei lässt sich aber in R öffnen.
- Keine Kollisionen und keine Schäden. Pylonen werden nur gezählt.
- Kein ESP und keine anderen Assistenzsysteme außer ABS.
- Keine Steigungen, Bodenwellen, Bordsteine und kein Seitenwind. Die Fahrbahn ist eben.
- Kein Rückwärtsfahren, kein Anhänger, kein Sattelzug.
- Keine Liftachse, keine gelenkte Hinterachse, keine Differenzialsperre, keine Motorbremse und kein Retarder. **(2.4)**
- Keine Ladung, die verrutscht oder schwappt, und kein Regler „Beladung“. Masse und Schwerpunkt lassen sich aber einzeln ändern. **(2.4)**
- Keine Elektro-Lkw. Das Modell ließe sie zu, es fehlen nur Fahrzeugwerte. **(2.4)**
- Keine spürbaren Schaltvorgänge. Der Gang bestimmt nur die angezeigte Drehzahl, nicht die Zugkraft. **(2.3)**
- Kein Kraftstoffverbrauch. Dafür wären Messdaten eines Motors nötig. **(2.3)**
- Kein Hybrid, kein Laden an der Säule, keine Temperatur und keine Alterung der Batterie. **(2.3)**
- Keine 3D-Modelle aus dem Internet. Bei Pkw, Transporter und Lkw auch keine echten Marken.
- **Marke bei den Traktoren (2.6):** Auf Wunsch des Auftraggebers stehen Hersteller und Baureihe im Namen. Es bleibt bei Name und technischen Daten: kein Logo, keine Hausfarbe, keine nachgebaute Form. Fendt ist eine Marke von AGCO. Das Programm ist kein Produkt von Fendt oder AGCO und nicht mit ihnen abgestimmt. Dieser Hinweis steht auch in README und Hilfe.
- **Traktoren nur auf der Straße (2.6):** kein Acker und kein weicher Boden, kein Pflug, kein Anhänger, kein Frontlader, kein Ballast, keine Zapfwelle.
- Kein Wenden auf der Stelle und kein Rückwärtsfahren mit dem Raupentraktor. **(2.6)**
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
| Momentanpol (Wankzentrum), Höhe über der Straße vorn / hinten | 0,05 / 0,12 m | 0,06 / 0,12 m | 0,07 / 0,13 m |
| Reifenradius | 0,30 m | 0,32 m | 0,36 m |
| Trägheit je Rad | 0,8 kg m² | 1,1 kg m² | 1,7 kg m² |
| Reifenfederrate | 200 N/mm | 220 N/mm | 260 N/mm |
| Schräglaufsteifigkeit je Rad, vorn / hinten | 59,2 / 54,2 kN/rad | 74,7 / 86,9 kN/rad | 87,7 / 107,2 kN/rad |
| Reibwert des Reifens, trocken | 1,00 | 1,00 | 0,95 |
| Lenkübersetzung | 15,5 | 15,5 | 16,0 |
| Antrieb | vorn | hinten | Allrad, 50 : 50 |
| Leistung | 60 kW | 140 kW | 150 kW |

¹ Zusätzliche Radkraft pro Millimeter Unterschied zwischen linker und rechter Einfederung.

**Getriebe der Verbrenner (2.3).** Die Werte dienen nur dem Drehzahlmesser. **(Annahme, Prototyp)**

| Größe | Kleinwagen | Limousine | SUV |
|---|---|---|---|
| Übersetzung der Gänge | 3,8 / 2,2 / 1,5 / 1,12 / 0,87 / 0,70 | 4,7 / 3,1 / 2,1 / 1,67 / 1,29 / 1,0 / 0,84 / 0,67 | wie Limousine |
| Übersetzung der Achse | 4,1 | 3,1 | 3,4 |
| Leerlauf | 800 1/min | 700 1/min | 700 1/min |
| Höchstdrehzahl, ab hier roter Bereich | 6000 1/min | 6000 1/min | 5800 1/min |

### Eingang: Elektro-Fahrzeuge

Die drei Fahrzeuge stehen zusätzlich in der Auswahlliste. Ein Elektroauto unterscheidet sich nicht nur im Motor: Die Batterie macht es schwerer, senkt den Schwerpunkt und verteilt das Gewicht gleichmäßiger. Deshalb hat jedes eigene Werte. **(Annahme, Prototyp)**

| Größe | Kleinwagen BEV | Limousine BEV | SUV BEV |
|---|---|---|---|
| Masse gesamt | 1480 kg | 1950 kg | 2350 kg |
| davon je Rad mit Aufhängung | 38 kg | 44 kg | 52 kg |
| Schwerpunkt hinter der Vorderachse | 1,12 m | 1,45 m | 1,44 m |
| Schwerpunkthöhe | 0,50 m | 0,48 m | 0,60 m |
| Trägheit Wanken / Nicken / Gieren | 480 / 1750 / 2000 kg m² | 700 / 2950 / 3300 kg m² | 980 / 3850 / 4250 kg m² |
| Federrate je Rad, vorn / hinten | 27 / 27 N/mm | 33 / 38 N/mm | 40 / 46 N/mm |
| Dämpfung je Rad, vorn / hinten | 2100 / 2100 Ns/m | 2700 / 3000 Ns/m | 3400 / 3750 Ns/m |
| Stabilisator, vorn / hinten | 9 / 3 N/mm | 12 / 6 N/mm | 16 / 8 N/mm |
| Trägheit je Rad | 0,9 kg m² | 1,3 kg m² | 1,8 kg m² |
| Reifenfederrate | 220 N/mm | 250 N/mm | 280 N/mm |
| Schräglaufsteifigkeit je Rad, vorn / hinten | 70,5 / 71,5 kN/rad | 84 / 111 kN/rad | 95,5 / 125 kN/rad |
| Antrieb | vorn | hinten | Allrad, 50 : 50 |
| Leistung | 100 kW | 200 kW | 250 kW |
| Größtes Motordrehmoment | 250 Nm | 380 Nm | 520 Nm |
| Übersetzung, nur ein Gang | 9,5 | 9,5 | 10,0 |
| Höchstgeschwindigkeit | 160 km/h | 200 km/h | 180 km/h |
| Batterie, nutzbar | 45 kWh | 75 kWh | 80 kWh |
| Größte Leistung beim Zurückgewinnen | 70 kW | 120 kW | 150 kW |

Alle anderen Werte, zum Beispiel Abmessungen, Reifenradius und Reibwert, sind wie beim Verbrenner.

### Eingang: Transporter und Lkw (2.4)

![Zehn Nutzfahrzeuge im gleichen Maßstab von der Seite. Blaue Räder sind angetrieben, ein orangefarbener Strich kennzeichnet gelenkte Achsen, darunter steht die Achslast](doku/bilder/nutzfahrzeuge_achsen.png)

*Schema aller zehn Fahrzeuge mit Achsen und Achslasten. So sehen sie im Programm aus, hier beim Bremsen mit Kraftpfeilen:*

![Sechs 3D-Bilder: Kleintransporter, Leicht-Lkw, Lkw 4x2 und 6x2 mit Koffer, Lkw 6x4 und 8x8 mit Kippmulde, an jedem Rad ein grüner und ein orangefarbener Pfeil](doku/bilder/nutzfahrzeuge.png)

**Schreibweise:** In der üblichen Radformel steht zuerst die Zahl aller Räder, dann die der angetriebenen. Zwillingsreifen zählen als ein Rad. Zwei Angaben im Auftrag waren umgekehrt geschrieben:

| Im Auftrag | Hier | Grund |
|---|---|---|
| Lkw 2x4 | **Lkw 4x2** | vier Räder, zwei angetrieben |
| Lkw 6x8 | **Lkw 8x6** | Sechs Räder können nicht acht angetriebene haben. Umgekehrt gelesen ist es der 8x6. Der Auftraggeber hat das am 01.01.2027 bestätigt. |

**Gewicht:** Die Fahrzeuge sind **voll beladen**, weil die Klassen nach dem zulässigen Gesamtgewicht heißen. Bei zwei Achsen sind das höchstens 18 t, bei drei 26 t und bei vier 32 t (§ 34 StVZO). Die Achslasten und Achsabstände halten die Grenzen dieses Paragraphen ein.

Alle Werte sind typische Werte und an keinem echten Fahrzeug gemessen. **(Annahme, Prototyp)**

| Fahrzeug | Aufbau | Länge x Breite x Höhe | Abstand der Achsen | Achslasten | Angetriebene Achsen | Schwerpunkthöhe | Leistung |
|---|---|---|---|---|---|---|---|
| Kleintransporter 3,5 t | Kasten | 5,93 x 2,02 x 2,60 m | 3,66 m | 1,5 / 2,0 t | 2 | 0,90 m | 110 kW |
| Leicht-Lkw 7,5 t | Koffer | 7,90 x 2,45 x 3,30 m | 4,20 m | 2,7 / 4,8 t | 2 | 1,25 m | 130 kW |
| Lkw 13 t | Koffer | 8,90 x 2,50 x 3,60 m | 4,80 m | 4,7 / 8,3 t | 2 | 1,45 m | 210 kW |
| Lkw 4x2 18 t | Koffer | 9,60 x 2,55 x 3,90 m | 5,30 m | 6,7 / 11,3 t | 2 | 1,65 m | 240 kW |
| Lkw 4x4 18 t | Kipper | 7,10 x 2,55 x 3,20 m | 3,90 m | 7,0 / 11,0 t | alle | 1,65 m | 240 kW |
| Lkw 6x2 26 t | Koffer | 10,40 x 2,55 x 3,90 m | 4,80 + 1,35 m | 7,0 / 11,5 / 7,5 t | 2 | 1,70 m | 300 kW |
| Lkw 6x4 26 t | Kipper | 8,00 x 2,55 x 3,30 m | 3,90 + 1,35 m | 7,2 / 9,4 / 9,4 t | 2 und 3 | 1,70 m | 310 kW |
| Lkw 8x4 32 t | Kipper | 9,30 x 2,55 x 3,40 m | 1,75 + 3,30 + 1,35 m | 6,5 / 6,5 / 9,5 / 9,5 t | 3 und 4 | 1,75 m | 330 kW |
| Lkw 8x6 32 t | Kipper | 9,30 x 2,55 x 3,50 m | 1,75 + 3,30 + 1,35 m | 6,5 / 6,5 / 9,5 / 9,5 t | 2, 3 und 4 | 1,80 m | 350 kW |
| Lkw 8x8 32 t | Kipper | 9,30 x 2,55 x 3,60 m | 1,75 + 3,30 + 1,35 m | 6,5 / 6,5 / 9,5 / 9,5 t | alle | 1,85 m | 370 kW |

Gelenkt ist die erste Achse, bei vier Achsen auch die zweite mit dem 0,7-fachen Winkel. Die Antriebskraft verteilt sich nach der Achslast.

| Fahrzeug | Trägheit Wanken / Nicken / Gieren in t m² | Feder je Rad, vorn \| hinten in N/mm | Dämpfer je Rad in kNs/m | Stabilisator in N/mm | Schräglaufsteifigkeit je Rad in kN/rad | Reifenradius |
|---|---|---|---|---|---|---|
| Kleintransporter 3,5 t | 1,9 / 9,0 / 9,7 | 55 \| 90 | 3,7 \| 4,6 | 25 \| 14 | 103 \| 147 | 0,34 m, einfach |
| Leicht-Lkw 7,5 t | 5,8 / 33,9 / 36,3 | 80 \| 220 | 6,0 \| 11,0 | 20 \| 80 | 95 \| 193 | 0,37 m, hinten doppelt |
| Lkw 13 t | 10,5 / 74,3 / 78,7 | 140 \| 430 | 10,5 \| 20,1 | 40 \| 150 | 157 \| 318 | 0,41 m, hinten doppelt |
| Lkw 4x2 18 t | 15,2 / 119,7 / 125,8 | 200 \| 580 | 14,8 \| 27,2 | 50 \| 200 | 204 \| 388 | 0,51 m, hinten doppelt |
| Lkw 4x4 18 t | 15,2 / 66,6 / 72,6 | 210 \| 560 | 15,5 \| 26,4 | 50 \| 200 | 213 \| 378 | 0,51 m, hinten doppelt |
| Lkw 6x2 26 t | 21,9 / 200,7 / 211,2 | 210 \| 590 / 360 | 15,5 \| 27,7 / 17,0 | 50 \| 210 / 130 | 213 \| 395 / 258 | 0,51 m, hinten doppelt |
| Lkw 6x4 26 t | 21,9 / 120,4 / 129,8 | 220 \| 470 | 16,0 \| 22,1 | 50 \| 170 | 219 \| 323 | 0,51 m, hinten doppelt |
| Lkw 8x4 32 t | 27,0 / 196,8 / 210,8 | 190 \| 480 | 14,3 \| 22,4 | 50 \| 170 | 198 \| 326 | 0,51 m, hinten doppelt |
| Lkw 8x6 32 t | 27,0 / 197,6 / 210,8 | 190 \| 480 | 14,3 \| 22,4 | 50 \| 170 | 198 \| 326 | 0,51 m, hinten doppelt |
| Lkw 8x8 32 t | 27,0 / 198,3 / 210,8 | 190 \| 480 | 14,3 \| 22,4 | 50 \| 170 | 198 \| 326 | 0,51 m, hinten doppelt |

Bei Zwillingsreifen gelten die Werte für beide Reifen zusammen. Hat der 6x2 zwei Zahlen hinten, gilt die zweite für die nicht angetriebene Nachlaufachse.

| Größe, vorn / hinten | Kleintransporter | Leicht-Lkw 7,5 t | Lkw 13 t | Lkw ab 18 t |
|---|---|---|---|---|
| Masse je Rad mit Achsanteil in kg | 45 / 50 | 130 / 210 | 210 / 380 | 330 / 560 |
| Trägheit je Rad in kg m² | 1,6 / 1,7 | 4,0 / 8,0 | 7,0 / 14,0 | 14,0 / 26,0 |
| Reifenfederrate je Rad in N/mm | 330 / 330 | 550 / 1100 | 720 / 1440 | 1000 / 2000 |
| Spurweite in m | 1,71 / 1,72 | 1,95 / 1,75 | 2,05 / 1,83 | 2,06 / 1,83 |
| Höhe des Momentanpols (Wankzentrum) in m | 0,08 / 0,25 | 0,40 / 0,54 | 0,44 / 0,60 | 0,55 / 0,75 |
| Übersetzung der Gänge | 7 Gänge, 4,9 bis 0,67 | 6 Gänge, 6,7 bis 0,79 | 12 Gänge, 16,7 bis 1,0 | 12 Gänge, 16,7 bis 1,0 |
| Übersetzung der Achse | 3,9 | 3,9 | 3,4 | je Fahrzeug 2,9 bis 3,7 |
| Leerlauf und Höchstdrehzahl in 1/min | 800 und 4200 | 600 und 2200 | 600 und 2200 | 600 und 2200 |

**Was für eine ganze Fahrzeugart gilt (Annahme, Prototyp):**

| Größe | Pkw, wie bisher | Transporter | Lkw |
|---|---|---|---|
| Reibwert des Reifens, trocken | 0,95 bis 1,00 | 0,90 | 0,75 |
| Höchstgeschwindigkeit | keine Grenze beim Verbrenner | 160 km/h | 90 km/h, Begrenzer nach § 57c StVZO |
| Lenkübersetzung, größter Radwinkel | 15,5 bis 16, 35 Grad | 17, 35 Grad | 20, 45 Grad |
| Luftwiderstand cw · A | 0,65 m² | 1,9 m² | 4,5 bis 5,7 m² |
| Rollwiderstand | 1,1 % | 1,1 % | 0,6 % |
| Größte Zugkraft in Vielfachen des Gewichts | 0,5 | 0,45 | 0,35 |
| Bremse: Zeit bis zur vollen Kraft | 0,15 s | 0,2 s | 0,4 s, Druckluft |
| Verteilung der Bremskraft | 70 % vorn, 30 % hinten | nach Achslast beim Bremsen | nach Achslast beim Bremsen |
| Einlauflänge der Reifen, längs / quer | 0,15 / 0,5 m | 0,15 / 0,55 m | 0,25 / 0,8 m |

### Eingang: Traktoren (2.6)

![Neun Traktoren im gleichen Maßstab von der Seite, vom kleinen Fendt 200 Vario bis zum Raupentraktor Fendt 1100 Vario MT. Blaue Räder sind angetrieben, ein orangefarbener Strich kennzeichnet gelenkte Achsen, darunter steht die Last je Achse](doku/bilder/traktoren_achsen.png)

*Schema aller neun Fahrzeuge. Die Form ist absichtlich neutral. So sehen sie im Programm aus, hier beim Bremsen mit Kraftpfeilen:*

![Neun 3D-Bilder: acht Radtraktoren mit großen Hinterrädern und ein Raupentraktor mit umlaufendem Gummiband, an jedem Rad ein grüner und ein orangefarbener Pfeil](doku/bilder/traktoren.png)

*Beim Raupentraktor sind die hinteren Rollen orange: Beim starken Bremsen trägt das hintere Ende der Bänder keine Last.*

**Welches Modell je Baureihe:** Eine Baureihe besteht aus mehreren Modellen, die sich vor allem in der Motorleistung unterscheiden. In der Liste steht jeweils **das stärkste**. Seine Nummer steht in Klammern hinter dem Namen, zum Beispiel „Fendt 900 Vario (942)“. **(Annahme)**

**Gewicht:** Die Traktoren fahren **leer und ohne Ballast**. Fendt nennt dafür zwei verschiedene Werte. Beim 200, 300, 900, 1000 und 1100 MT ist es das Leergewicht mit vollen Tanks und ohne Fahrer. Beim 500, 600, 700 und 800 ist es das Betriebsgewicht mit gängigem Zubehör, auf 5 % genau. Lkw sind dagegen voll beladen. Der Grund: Ein Traktor trägt im Alltag meist keine Ladung auf sich, sondern zieht sie. Der Regler „Masse“ reicht bis zum zulässigen Gesamtgewicht bei Höchstgeschwindigkeit. **(Annahme)**

**Diese Werte kommen vom Hersteller.** Ausnahmen sind gekennzeichnet.

| Fahrzeug | Gewicht ohne Ballast | Zulässig bei Höchsttempo | Länge x Breite x Höhe | Radstand | Spurweite vorn / hinten | Reifen vorn / hinten | Größte Leistung | Höchsttempo |
|---|---|---|---|---|---|---|---|---|
| Fendt 200 Vario (211) | 4280 kg | 7500 kg | 4,12 x 2,19 x 2,62 m | 2,37 m | 1,69 / 1,66 m | 440/65 R24 / 540/65 R34 | 91 kW | 40 km/h |
| Fendt 300 Vario (314) | 5010 kg | 9000 kg | 4,34 x 2,32 x 2,86 m | 2,42 m | 1,82 / 1,80 m | 480/65 R24 / 540/65 R38 | 112 kW | 40 km/h |
| Fendt 500 Vario (516) | 6850 kg | 11750 kg | 4,96 x 2,51 x 2,98 m | 2,56 m | 1,88 / 1,86 m ¹ | 540/65 R28 / 650/65 R38 | 128 kW | 50 km/h |
| Fendt 600 Vario (620) | 7740 kg | 13500 kg | 5,20 x 2,55 x 3,08 m | 2,72 m | 1,90 / 1,88 m ² | 540/65 R30 / 650/65 R42 | 165 kW | 50 km/h |
| Fendt 700 Vario (728) | 9430 kg ³ | 14000 kg | 5,52 x 2,65 x 3,28 m | 2,90 m | 1,98 / 2,00 m ¹ | 540/65 R34 / 650/85 R38 | 223 kW | 60 km/h |
| Fendt 800 Vario (832) | 9900 kg | 16000 kg | 5,65 x 2,75 x 3,33 m ³ | 3,02 m | 2,00 / 2,10 m | 600/65 R34 / 710/75 R42 | 252 kW | 60 km/h |
| Fendt 900 Vario (942) | 11780 kg | 17000 kg | 5,58 x 2,75 x 3,39 m ¹ | 3,15 m | 2,10 / 2,00 m | 650/60 R38 / 750/70 R44 | 305 kW | 60 km/h |
| Fendt 1000 Vario (1052) | 14000 kg | 18000 kg | 6,35 x 2,77 x 3,55 m | 3,30 m | 2,10 / 2,00 m | VF 650/65 R38 / VF 750/75 R46 | 405 kW | 60 km/h |
| Fendt 1100 Vario MT (1167) | 18805 kg | 27000 kg | 6,76 x 2,98 x 3,55 m | 3,00 m ⁴ | 2,29 m | Gummiband, 0,70 m breit | 500 kW | 40 km/h |

- ¹ aus einem Testbericht: beim 516 und 942 von der DLG, beim 728 von profi. Die Länge des 942 stammt vom fast baugleichen Vorgänger.
- ² **(Annahme)**, an den kleineren 516 angelehnt.
- ³ Der Hersteller nennt einen Bereich. Beim 728 reicht er von 9200 bis 9650 kg. Beim 832 reicht die Länge von 5,27 bis 5,66 m.
- ⁴ Abstand vom Leitrad vorn zum Antriebsrad hinten.
- Beim 1167 stammen Länge, Höhe und beide Gewichte aus dem englischen Prospekt von Fendt.

**Diese Werte sind berechnet oder geschätzt. (Annahme, Prototyp)** Der Hersteller veröffentlicht sie nicht. Die Lastverteilung folgt den Messungen in Testberichten: 40 : 60 beim 942, 39 : 61 beim 728 und 516.

| Fahrzeug | Last auf der Achse vorn / hinten | Schwerpunkthöhe | Trägheit Wanken / Nicken / Gieren in t m² | Feder je Vorderrad | Dämpfer je Vorderrad | Stabilisator vorn | Schräglaufsteifigkeit je Rad vorn / hinten | Reifenradius vorn / hinten |
|---|---|---|---|---|---|---|---|---|
| Fendt 200 Vario (211) | 1,7 / 2,6 t | 0,86 m | 1,5 / 4,5 / 4,7 | 65 N/mm | 4,9 kNs/m | 100 N/mm | 65 / 111 kN/rad | 0,57 / 0,75 m |
| Fendt 300 Vario (314) | 2,0 / 3,0 t | 0,91 m | 2,0 / 5,9 / 6,1 | 75 N/mm | 5,7 kNs/m | 120 N/mm | 77 / 130 kN/rad | 0,59 / 0,80 m |
| Fendt 500 Vario (516) | 2,7 / 4,2 t | 0,98 m | 3,1 / 10,5 / 11,0 | 100 N/mm | 7,5 kNs/m | 150 N/mm | 102 / 180 kN/rad | 0,67 / 0,86 m |
| Fendt 600 Vario (620) | 3,0 / 4,7 t | 1,02 m | 3,7 / 13,1 / 13,6 | 115 N/mm | 8,5 kNs/m | 170 N/mm | 115 / 204 kN/rad | 0,70 / 0,91 m |
| Fendt 700 Vario (728) | 3,7 / 5,8 t | 1,10 m | 4,8 / 17,9 / 18,7 | 140 N/mm | 10,5 kNs/m | 210 N/mm | 141 / 248 kN/rad | 0,74 / 0,98 m |
| Fendt 800 Vario (832) | 4,0 / 5,9 t | 1,13 m | 5,5 / 19,8 / 20,6 | 150 N/mm | 11,1 kNs/m | 220 N/mm | 152 / 256 kN/rad | 0,78 / 1,01 m |
| Fendt 900 Vario (942) | 4,7 / 7,1 t | 1,17 m | 6,5 / 22,9 / 23,8 | 175 N/mm | 13,1 kNs/m | 270 N/mm | 180 / 305 kN/rad | 0,82 / 1,03 m |
| Fendt 1000 Vario (1052) | 5,6 / 8,4 t | 1,23 m | 7,8 / 35,3 / 36,7 | 215 N/mm | 15,9 kNs/m | 320 N/mm | 214 / 363 kN/rad | 0,85 / 1,08 m |
| Fendt 1100 Vario MT (1167) | 4,4 / 5,6 / 5,0 / 3,9 t ⁵ | 1,15 m | 12,2 / 53,7 / 55,9 | 200 / 270 N/mm ⁵ | 13,0 / 17,4 kNs/m ⁵ | keiner | 162 / 207 / 207 / 162 kN/rad ⁵ | 0,90 m |

⁵ Leitrad, vordere Laufrollen, hintere Laufrollen, Antriebsrad. Gefedert sind die beiden vorderen Stellen.

| Größe, vorn / hinten | Fendt 200 und 300 | Fendt 500 und 600 | Fendt 700, 800, 900 und 1000 | Fendt 1100 Vario MT |
|---|---|---|---|---|
| Höhe des Momentanpols (Wankzentrum) | 0,58 und 0,60 / 0 m | 0,68 und 0,70 / 0 m | 0,40 / 0 m | 0,45 vorn, gleichmäßig fallend auf 0 m hinten |
| Federrate der Reifen je Rad | 370 und 380 / 430 und 450 N/mm | 400 und 420 / 490 und 520 N/mm | 440 bis 520 / 560 bis 660 N/mm | 1500 N/mm je Stelle |
| Dämpfung der Reifen je Rad | 1,5 / 2,0 kNs/m | 1,5 / 2,0 kNs/m | 1,5 / 2,0 kNs/m | 5,0 kNs/m |
| Masse je Rad mit Achsanteil | 115 und 135 / 245 und 280 kg | 200 und 215 / 395 und 440 kg | 245 bis 395 / 515 bis 730 kg | 300 bis 420 kg je Stelle |
| Trägheit je Rad | 21 und 27 / 78 und 100 kg m² | 52 und 59 / 167 und 208 kg m² | 78 bis 167 / 286 bis 497 kg m² | 150 kg m² je Stelle |
| Nenndrehzahl des Motors (Hersteller) | 2100 1/min | 1900 1/min | 1700 1/min | 1730 1/min |
| Motordrehzahl bei Höchsttempo | 1750 1/min | 1500 und 1400 1/min | 1450 1/min, beim 800 und 1000 vom Hersteller | 1450 1/min |

**Was für alle Traktoren gilt (Annahme, Prototyp):**

| Größe | Radtraktor | Raupentraktor |
|---|---|---|
| Reibwert des Reifens, trocken | 0,80 | 0,80 |
| Antrieb | alle Räder, Verteilung nach Achslast | beide Bänder |
| Größte Zugkraft in Vielfachen des Gewichts | 0,20 | 0,20 |
| Größte Bremskraft in Vielfachen des Gewichts | 0,65 | 0,65 |
| Bremse: Zeit bis zur vollen Kraft | 0,3 s | 0,3 s |
| Rollwiderstand | 1,8 % | 3 % |
| Luftwiderstand cw · A | 3,9 bis 6,7 m² | 7,2 m² |
| Lenkübersetzung, größter Radwinkel | 18, 50 Grad | 18, entspricht 50 Grad |
| Einlauflänge der Reifen, längs / quer | 0,40 / 0,90 m | 0,40 / 0,60 m |
| Leerlauf des Motors | 650 1/min | 650 1/min |

- **Reifen:** Die Universität Hohenheim hat große Traktorreifen auf Asphalt gemessen. Ein Reifen 650/65 R38 hatte bei 20 kN Radlast eine Schräglaufsteifigkeit von 183 kN/rad. Das Modell rechnet für denselben Reifen am Fendt 500 mit 180 kN/rad. Auch Reibwert (0,76 bis 0,90), Einlauflänge (0,62 bis 0,89 m) und Dämpfung (1,1 bis 2,0 kNs/m) liegen im gemessenen Bereich.
- **Bremse:** In Testberichten erreichte der 728 im Mittel 6,4 m/s² und der 516 4,9 m/s². Das Modell benutzt für alle denselben Wert, rund 6,4 m/s².
- **Zugkraft:** Mit dem Wert der Lkw (0,35) wäre ein Traktor in rund 4 s auf 36 km/h. Mit 0,20 sind es rund 6 s. Das entspricht einer sanfteren Einstellung des Getriebes.

**Quellen:**

- Technische Daten von Fendt: [200](https://api.fendt.com/techdata/AT/de/1152980), [300](https://api.fendt.com/techdata/AT/de/1153013), [500](https://api.fendt.com/techdata/AT/de/1520018), [600](https://api.fendt.com/techdata/AT/de/1465241), [700](https://api.fendt.com/techdata/AT/de/1551551), [800](https://api.fendt.com/techdata/AT/de/1519888), [900](https://api.fendt.com/techdata/AT/de/1153774), [1000](https://api.fendt.com/techdata/AT/de/1519937) und [1100 MT](https://api.fendt.com/techdata/AT/de/1152877)
- Prospekt von Fendt zum 1100 MT: [englische Ausgabe, bei einem Händler gespeichert](https://cdn.shopify.com/s/files/1/0271/6280/4339/files/Fendt1100VarioMT_2001_EN_web.pdf)
- Testberichte: [DLG zum 942](https://pruefberichte.dlg.org/filestorage/PowerMix_Datenblatt_FENDT_942_Gen6_DE_V2.pdf), [DLG zum 516](https://pruefberichte.dlg.org/filestorage/0214_Fendt_516_Vario.pdf), [profi zum 728](https://www.profi.de/dl/5/8/5/b/0/7/technische_daten_0224_0.pdf)
- Reifen: [Dissertation der Universität Hohenheim](https://d-nb.info/1027352774/34)

### Eingang: Regler

Diese Werte kann der Nutzer ändern. **(Annahme: Grenzen)** Die Tabelle gilt für Pkw.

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
| Rekuperation beim Gaswegnehmen, nur Elektro **(2.3)** | 0 bis 2,5 m/s², Startwert 0,8 m/s² |

Ändert der Nutzer die Masse, passt das Programm die Trägheiten im gleichen Verhältnis an.

Transporter und Lkw haben eigene Grenzen, alle anderen Regler bleiben gleich. „Vorn“ meint alle gelenkten Achsen, „hinten“ alle übrigen. **(2.4, Annahme)**

| Regler | Transporter | Lkw |
|---|---|---|
| Masse | 2200 bis 3500 kg | vom Leergewicht bis zum Gesamtgewicht, zum Beispiel 8500 bis 18000 kg beim 4x2 |
| Schwerpunkt längs | 35 bis 70 % | 40 bis 75 % |
| Schwerpunkthöhe | 0,60 bis 1,40 m | 0,80 bis 2,50 m |
| Reibwert der Reifen | 0,7 bis 1,2 | 0,5 bis 1,0 |
| Antriebsart | vorn, hinten, Allrad | entfällt, sie steht im Namen |

Auch Traktoren haben eigene Grenzen **(2.6, Annahme)**:

| Regler | Radtraktor | Raupentraktor |
|---|---|---|
| Masse | vom Gewicht ohne Ballast bis zum zulässigen Gesamtgewicht, zum Beispiel 11780 bis 17000 kg beim 942 | 18805 bis 27000 kg |
| Schwerpunkt längs | 40 bis 75 % | 30 bis 70 % |
| Schwerpunkthöhe | 0,60 bis 2,00 m | 0,60 bis 2,00 m |
| Reibwert der Reifen | 0,5 bis 1,0 | 0,5 bis 1,0 |
| Antriebsart | entfällt, immer alle Räder | entfällt |
| Federn, Dämpfer und Stabilisator hinten | entfallen, hinten federn nur die Reifen | entfallen |
| Stabilisator vorn | 0 bis 300 % | entfällt |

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

**Startwerte für Transporter und Lkw (2.4, Annahme, Prototyp).** Jede Fahrzeugart merkt sich ihre eigenen Werte. Wechselt der Nutzer vom Pkw zum Lkw, stehen dort die Werte für Lkw.

| Manöver | Transporter | Lkw |
|---|---|---|
| Stationäre Kreisfahrt | wie Pkw | wie Pkw |
| Lenksprung | 80 km/h, Lenkwinkel für 3 m/s² | 80 km/h, Lenkwinkel für 2 m/s² |
| Doppelter Spurwechsel | 50 km/h | 50 km/h auf der langen Strecke |
| Vollbremsung geradeaus | 100 km/h | 80 km/h |
| Bremsen in der Kurve | 80 km/h | 50 km/h |

- **Tempo:** Der einstellbare Bereich endet bei der Höchstgeschwindigkeit des Fahrzeugs, beim Lkw also bei 90 km/h.
- **Strecke für Lkw:** Die Norm ISO 3888-2 gilt nur bis 3,5 t. Ein 10 m langer Lkw passt nicht durch diese Gassen. Für Lkw sind deshalb alle **Längen 2,5-mal so groß**, die Breiten folgen derselben Regel. Die Strecke ist dann 152,5 m lang. Das ist eine eigene Festlegung und keine Norm.
- **Vorbilder:** Für schwere Nutzfahrzeuge gelten bei der Kreisfahrt ISO 14792 und beim Lenkverhalten ISO 14793. Das Programm lehnt sich nur daran an.

**Startwerte für Traktoren (2.6, Annahme, Prototyp).** Sie gelten für Radtraktoren und Raupentraktor.

| Manöver | Startwerte |
|---|---|
| Stationäre Kreisfahrt | Radius 30 m. Bei 100 m wären auch die schnellsten Traktoren zu langsam für die Haftgrenze |
| Lenksprung | 40 km/h, Lenkwinkel für 2 m/s² |
| Doppelter Spurwechsel | 40 km/h auf der doppelt so langen Strecke |
| Vollbremsung geradeaus | 40 km/h, ABS aus |
| Bremsen in der Kurve | Radius 30 m, 30 km/h, ABS aus |

- **Tempo:** Der einstellbare Bereich endet beim Höchsttempo des Traktors, also bei 40, 50 oder 60 km/h.
- **Strecke für Traktoren:** Alle **Längen sind doppelt so groß**, die Strecke ist 122 m lang. Auf der kurzen Strecke schaffen nur sieben der neun Traktoren 30 km/h ohne Berührung und keiner 40 km/h. Auch das ist eine eigene Festlegung und keine Norm.
- **Tempo halten beim Spurwechsel:** Andere Fahrzeuge rollen ab der Einfahrt ohne Gas. Traktoren halten ihr Tempo. Ohne Gas bliebe der Raupentraktor vor dem Ende der Strecke stehen, weil seine Bänder in der Kurve stark bremsen.
- **ABS:** Laut dem Branchenverband [CEMA](https://cema-agri.org/file/76) ist ABS für Traktoren bis 60 km/h nicht vorgeschrieben. Am Gesetzestext ist das nicht geprüft. Der Schalter bleibt, steht beim Start aber auf „aus“. Das Programm merkt sich den Stand für Traktoren und für alle anderen Fahrzeuge getrennt. Wechselt der Nutzer vom Traktor zum Pkw, ist das ABS also wieder an. **(Umsetzung)**

### Ausgang

- **CSV:** eine Zeile pro 0,01 s. Trennzeichen Semikolon, Dezimalkomma, UTF-8. So öffnet deutsches Excel die Datei direkt, und R liest sie mit `read.csv2`. Die erste Zeile enthält Name und Einheit, zum Beispiel `Gierrate [Grad/s]`.
- **Inhalt der CSV:** Zeit, Position, Geschwindigkeit, Längs- und Querbeschleunigung, Gierwinkel, Gierrate, Schwimmwinkel, Wank- und Nickwinkel, Lenkradwinkel, Gas und Bremse. Dazu für jedes Rad: Radlast, Längskraft, Seitenkraft, Schlupf, Schräglaufwinkel, Drehzahl und Federweg.
- **Neue Spalten (2.3),** immer ganz rechts, damit vorhandene Auswertungen weiter passen: Strecke, Motordrehzahl, Gang, Leistung, Ladezustand, verbrauchte und zurückgewonnene Energie. Was es beim gewählten Fahrzeug nicht gibt, bleibt leer. Die Motordrehzahl steht auch beim Elektroauto in der Datei.
- **Drei und vier Achsen (2.4):** Dateien von Fahrzeugen mit zwei Achsen behalten ihre Spalten VL, VR, HL und HR. Ab drei Achsen heißen die Räder nach Achse und Seite, zum Beispiel `Radlast 3L [N]` für die dritte Achse links. Die Datei hat dann mehr Spalten.
- **Raupentraktor (2.6):** Die vier Stellen je Band heißen von vorn nach hinten 1 bis 4: Leitrad, vordere und hintere Laufrollen, Antriebsrad. `Radlast 4L [N]` ist also die Last unter dem linken Antriebsrad.
- **Stufenloses Getriebe (2.6):** Die Spalte Gang bleibt bei Traktoren leer.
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
| [x] Instrumente      |                                                 |
| [ ] Bordcomputer     |                                                 |
| [ ] Momentanpolachse |                                                 |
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
| G9 | **Instrumente stören nicht (2.3):** Sie stehen unten in den Ecken und lassen die Mitte mit dem Auto frei. Reicht der Platz nicht, erscheinen Zahlen statt Zeiger. |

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

**Große Fahrzeuge (2.4):** Der Abstand der Kameras wächst mit Länge und Höhe des Fahrzeugs, damit auch ein 10 m langer Lkw ganz im Bild ist. Im Cockpit sitzt der Fahrer höher, im Transporter auf 1,8 m und im Lkw auf 2,0 bis 2,5 m. Die Bilder der Pkw bleiben, wie sie sind. Sind zwei Fahrzeuge zu sehen, richtet sich der Abstand nach dem größeren. **(Annahme)**

**Traktoren (2.6):** Im Cockpit sitzt der Fahrer 0,75 m unter dem Kabinendach, also auf 1,9 bis 2,8 m. Alles andere gilt wie für große Fahrzeuge. **(Annahme)**

Beim Start sind vier Bilder zu sehen: Verfolger, Draufsicht, Seite und Heck. Ein Doppelklick auf ein Bild macht es groß, ein weiterer Doppelklick führt zurück.

### Darstellung

- Das Auto besteht aus einfachen, neutralen Körpern: Karosserie, Fenster, vier Räder. Größe und Form passen zu Kleinwagen, Limousine und SUV.
- Die Räder drehen sich, lenken und federn sichtbar ein.
- Die Straße hat ein Raster und Markierungen, damit Bewegung erkennbar ist. Nass, Schnee und Eis sehen unterschiedlich aus und sind beschriftet.
- Kraftpfeile haben überall denselben Maßstab. Eine Legende erklärt Farbe und Länge. Im Cockpit fehlen die Pfeile, weil sie dort die Sicht verdecken. **(Umsetzung)**
- Ein blockiertes oder abhebendes Rad wird farbig markiert und als Text gemeldet.
- Fahrt A und Fahrt B unterscheiden sich in Farbe und Linienart, nicht nur in der Farbe.
- Elektro-Fahrzeuge haben dieselbe Karosserie wie ihr Gegenstück. Der Name steht im Bordcomputer und in der Ergebniszeile. **(2.3)**
- **Transporter und Lkw (2.4):** Es gibt drei neue Formen: Kastenwagen, Lkw mit Koffer und Lkw mit Kippmulde. Der Leicht-Lkw hat ein kleineres Fahrerhaus. Zu sehen sind alle Achsen am richtigen Platz, Zwillingsreifen und alle gelenkten Räder. Auch diese Formen sind neutral und entstehen aus einfachen Körpern.
- **Kraftpfeile bei schweren Fahrzeugen (2.4):** Ein Lkw-Rad trägt etwa zehnmal so viel wie ein Pkw-Rad. 1 m Pfeil steht deshalb beim Pkw weiter für 5 kN, beim Transporter für 10 kN und beim Lkw für 40 kN. Werden zwei Fahrzeuge verglichen, gilt für beide der Maßstab des schwereren. Die Legende nennt ihn. **(Annahme)**
- **Traktoren (2.6):** Es gibt zwei neue Formen. Der **Radtraktor** hat Motorhaube, Kabine, Kotflügel, kleine Vorderräder und große Hinterräder mit Stollen. Der **Raupentraktor** hat je Seite ein Band mit Stollen, das sichtbar umläuft. Darin liegen Leitrad, Laufrollen und Antriebsrad. Farbe und Form sind neutral.
- **Was sich dabei bewegt (2.6):** Vorn federn die Räder sichtbar ein. Hinten sind sie fest am Aufbau und neigen sich mit ihm, dort federn nur die Reifen. Beim Raupentraktor ändern die Bänder ihr Tempo in der Kurve, die Räder lenken nicht.
- **Kraftpfeile (2.6):** Es bleibt bei den drei Maßstäben. 1 m Pfeil steht beim Fendt 200 und 300 für 10 kN, bei den übrigen Traktoren für 40 kN.
- **Blockierte Bänder (2.6):** Blockiert ein Band, sind alle vier Stellen dieser Seite farbig markiert. Im Bild steht dann „Band blockiert: links“. Trägt eine Stelle keine Last, steht dort zum Beispiel „Ohne Last: 4L, 4R“, denn abheben kann ein Band nur als Ganzes. **(Umsetzung)**

### Instrumente und Bordcomputer

Die Instrumente gehören zur Animation. Sie erscheinen deshalb in allen drei Oberflächen gleich und sind auch in PNG und Video zu sehen.

![Vier 3D-Bilder, oben links Tacho und Drehzahlmesser von Fahrt A in Blau, oben rechts Tacho und Leistungsanzeige von Fahrt B in Orange, darunter je ein Bordcomputer](doku/bilder/instrumente_vier_bilder.png)

*Bild aus dem fertigen Programm, Bordcomputer eingeschaltet. Fahrt A ist die Limousine, Fahrt B die Limousine BEV. Sie rollt ohne Gas und lädt gerade mit 19 kW.*

| Instrument | Skala | Zeigt |
|---|---|---|
| Tacho | 0 bis 260 km/h, beim Lkw 0 bis 120 km/h **(2.4)**, beim Traktor 0 bis 80 km/h **(2.6)** | Tempo des Autos, darunter als Zahl |
| Drehzahlmesser, nur Verbrenner | 0 bis 7000 1/min, Transporter bis 5000, Lkw bis 3000 **(2.4)**, Traktor bis 3000 **(2.6)**, roter Bereich ab der Höchstdrehzahl, beim Traktor ab der Nenndrehzahl | Motordrehzahl, darunter als Zahl |
| Leistungsanzeige, nur Elektro | je nach Fahrzeug, zum Beispiel −150 bis 200 kW | rechts von der Null: Antrieb. Links davon, grün: Der Motor lädt die Batterie |

| Bordcomputer | Verbrenner | Elektro |
|---|---|---|
| immer | Strecke, Fahrzeit, Durchschnittstempo | Strecke, Fahrzeit, Durchschnittstempo |
| dazu | Gang, Leistung. Beim Traktor steht „stufenlos“ statt des Gangs **(2.6)** | Ladezustand, verbrauchte und zurückgewonnene Energie |

- **Ein Satz je Fahrt:** Fahrt A hat blaue Ränder, Fahrt B orange. So lassen sich ein Verbrenner und ein Elektroauto direkt vergleichen.
- **Platz bei vier Bildern:** Fahrt A steht in den linken Bildern, Fahrt B in den rechten. Oben sind die Instrumente, unten der Bordcomputer.
- **Platz bei einem Bild:** Fahrt A steht links unten, Fahrt B rechts unten, der Bordcomputer jeweils darüber.
- **Wenig Platz:** Ist ein Bild niedriger als 150 Punkt oder zu schmal für zwei Zeiger neben dem Auto, steht dort nur eine Textzeile mit Tempo und Drehzahl oder Leistung. Bei einem Bild werden die Zeiger kleiner, damit der Bordcomputer darüber passt. Reicht auch das nicht, bleibt der Bordcomputer, und die Zahlen der Instrumente stehen in seiner Überschrift. Fahrt A und B sehen immer gleich aus. **(Umsetzung)**
- **Ein- und ausschalten:** Schalter unter „Anzeigen“ oder die Tasten I (Instrumente) und B (Bordcomputer), auch beim freien Fahren. Beim Start sind die Instrumente an und der Bordcomputer aus. **(Annahme)**
- **Vorhandener Text:** Schwimmwinkel und Fahrbahn stehen im ersten Bild unten neben den Instrumenten. Ist dort kein Platz, stehen sie unter dem Namen der Kamera. **(Umsetzung)** Das Tempo steht dort nur noch, wenn die Instrumente ausgeschaltet sind.

### Momentanpolachse (2.5)

**Was sie zeigt:** In Kurven neigt sich der Aufbau zur Seite. An jeder Achse gibt es dafür einen Punkt, um den sich der Aufbau dort dreht: den Momentanpol. Er heißt auch Wankzentrum und liegt in der Mitte zwischen den Rädern. Verbindet man die Momentanpole aller Achsen, entsteht die Momentanpolachse, auch Wankachse oder Rollachse genannt. Je höher der Schwerpunkt über ihr liegt, desto stärker neigt sich das Fahrzeug.

![Vier 3D-Bilder einer Limousine in der Linkskurve. Eine rote Linie läuft knapp über der Straße längs durch das Auto und ragt vorn und hinten heraus](doku/bilder/momentanpolachse_limousine.png)

*Limousine auf der Kreisbahn bei 98 km/h.*

![Lkw 8x4 von der Seite. Die rote Linie verbindet vier rote Punkte und steigt zwischen der zweiten und dritten Achse an](doku/bilder/momentanpolachse_lkw.png)

*Lkw 8x4. Die vier roten Punkte sind die Momentanpole.*

So wird sie gezeichnet:

- **Höhe:** Sie kommt aus den Fahrzeugdaten in [Abschnitt 4](#4-daten). Mit denselben Werten rechnet das Modell schon immer. Neue Daten sind nicht nötig.
- **Form:** Ein roter Punkt je Achse, dazwischen gerade rote Linien. Bei zwei Achsen ergibt das eine durchgehende Gerade. Bei drei und vier Achsen hat die Linie leichte Knicke, weil die Punkte nicht genau auf einer Geraden liegen.
- **Überstand:** Die Linie endet genau 1 m vor der vordersten und 1 m hinter der hintersten Stelle des gezeichneten Fahrzeugs, Stoßstangen und Leuchten zählen mit. Außerhalb der Achsen läuft sie mit gleicher Neigung weiter. Beim Kleintransporter liegt das vordere Ende dadurch rechnerisch 1 cm unter der Straße, beim Kleinwagen auf Straßenhöhe. **(Umsetzung)**
- **Farbe:** Rot, überall gleich (Regel G8). Die Legende nennt den Namen.
- **Immer ganz zu sehen:** Die Achse liegt über Karosserie und Pfeilen. Ohne diese Regel würden beim Pkw die Pfeile für den Schwimmwinkel das vordere Ende verdecken. **(Prototyp)** Im Cockpit fehlt sie, wie die Kraftpfeile.
- **Lage:** Sie fährt und dreht sich mit dem Fahrzeug, neigt sich aber nicht. Der Aufbau neigt sich um sie.
- **Ein- und ausschalten:** Schalter „Momentanpolachse“ unter „Anzeigen“ oder Taste M, auch beim freien Fahren. Beim Start ist sie aus. **(Annahme)** Sie erscheint auch in PNG und Video.
- **Zwei Fahrten:** Gezeigt wird die Achse von Fahrt A, genau wie die Kraftpfeile. **(Annahme)**
- **Wenig Platz:** In der Legende steht sie in einer eigenen Zeile. So bleibt die Legende schmal und überdeckt keine Bedienelemente, auch nicht bei 1100 x 700 Punkt. Der Bordcomputer kann in kleinen Bildern ein Ende der Achse verdecken. **(Umsetzung)**

**Der Aufbau dreht sich um diese Achse.** Bis Version 2.4 drehte ihn das Bild um den Schwerpunkt. Die rote Achse läge dann sichtbar neben dem Drehpunkt. Beim Lkw rutschte außerdem der Rahmen seitlich von den Rädern. Jetzt passt beides zusammen:

![Limousine oben und Lkw 8x4 unten von hinten, Neigung dreifach verstärkt. Links dreht sich der Aufbau um den Schwerpunkt, rechts um die rote Achse](doku/bilder/drehpunkt.png)

*Links wie in Version 2.4, rechts wie in Version 2.5. Die Neigung ist hier 3-fach verstärkt, damit man den Unterschied sieht.*

- Der Aufbau steht dadurch in Kurven etwas weiter außen: in den Bildern oben 3 cm bei der Limousine und 6 cm beim Lkw, jeweils ohne Verstärkung. **(Umsetzung)**
- Die Kamera im Cockpit macht die Bewegung mit.
- **Nur die Darstellung hat sich geändert.** Rechnung, Ergebnisse, Diagramme und CSV-Dateien sind genau gleich geblieben.

**Traktoren (2.6):** Auch sie haben je Achse einen Momentanpol, und die Linie folgt denselben Regeln. Zwei Dinge sehen anders aus:

- **Sie fällt deutlich nach hinten ab.** Vorn liegt der Momentanpol hoch, bei der Pendelachse in der Höhe des Drehbolzens. Hinten ist die Achse fest mit dem Aufbau verbunden. Dort kann sich der Aufbau nur über die Reifen neigen, der Momentanpol liegt deshalb auf Straßenhöhe.
- **Das hintere Ende liegt rechnerisch unter der Straße,** je nach Traktor 0,3 bis 0,6 m, weil die Linie mit gleicher Neigung 1 m über das Heck hinausläuft. Sie bleibt trotzdem ganz zu sehen, denn sie liegt über allen anderen Teilen des Bildes.

Beim Raupentraktor gibt es vier rote Punkte, einen je Auflagestelle.

### Bedienung

- **Feste Manöver:** Das Programm berechnet zuerst die ganze Fahrt und spielt sie dann ab. Dadurch sind Zeitlupe, Zurückspringen und Vergleich möglich.
- **Freies Fahren:** Pfeiltasten oder W, A, S, D. Die Leertaste ist die Vollbremsung, R setzt das Auto zurück. Das Lenkrad dreht sich beim Drücken schrittweise und stellt sich beim Loslassen zurück. Esc beendet die Fahrt. Danach lässt sie sich wie ein festes Manöver ansehen und speichern.
- **Wiedergabe:** Die Leertaste schaltet zwischen Start und Pause um. Die Geschwindigkeit reicht von 0,1-fach bis 1-fach. Pfeiltasten springen ein Einzelbild vor oder zurück.
- **Diagramme:** Zwei Diagramme sind sichtbar. In jedem ist die Größe frei wählbar: Geschwindigkeit, Längs- und Querbeschleunigung, Gierrate, Schwimmwinkel, Wank- und Nickwinkel, Lenkradwinkel, Radlasten, Schräglaufwinkel, Schlupf, Motordrehzahl oder Leistung **(2.3)**.
- **Ergebnis in Worten:** Nach jeder Fahrt steht dort ein Satz, zum Beispiel „Bremsweg 42,7 m“ oder „3 Pylonen berührt“.
- **Ungültige Eingaben:** Das Programm sagt, welcher Wert falsch ist und welcher Bereich erlaubt ist.

Neu für Transporter und Lkw **(2.4)**:

- **Eine Liste:** Alle Fahrzeuge stehen in derselben Liste, zuerst die Pkw, dann die Elektro-Pkw, der Transporter und die Lkw nach Gewicht.
- **Diagramme je Rad:** Radlasten, Schräglaufwinkel und Schlupf zeigen vier Linien. Bei drei und vier Achsen gibt es dafür zwei Einträge: „Achse 1 und 2“ und „Achse 3 und 4“.
- **Texte:** Meldungen und Ergebnisse nennen das Fahrzeug richtig, zum Beispiel „Der Lkw kippt nach 9,0 s“. Hebt bei der Kreisfahrt das innere Antriebsrad ab, sagt das Ergebnis, dass der Lkw kurz vor dem Kippen ist.
- **Vergleichen:** Jedes Fahrzeug lässt sich mit jedem vergleichen, auch ein Kleinwagen mit einem Lkw. Eine Ausnahme ist der Spurwechsel zwischen Lkw und Pkw oder Transporter. Die Strecken sind verschieden, deshalb lehnt das Programm ab und nennt den Grund.
- **Freies Fahren:** Die Pfeiltasten lenken bei Transporter und Lkw schwächer, damit sie nicht bei jedem Tastendruck kippen.

Neu für Traktoren **(2.6)**:

- **Eine Liste:** Die neun Traktoren stehen nach den Lkw, vom Fendt 200 bis zum 1100 MT. Zusammen sind es 25 Fahrzeuge.
- **Texte:** Meldungen und Ergebnisse sagen „Der Traktor“ oder „Der Raupentraktor“.
- **Diagramme je Rad:** Radtraktoren zeigen vier Linien wie ein Pkw. Der Raupentraktor hat zwei Einträge: „Achse 1 und 2“ und „Achse 3 und 4“. Gemeint sind die vier Stellen je Band.
- **Vergleichen:** Jedes Fahrzeug lässt sich mit jedem vergleichen. Beim Spurwechsel geht das nur bei gleich langer Strecke, also Traktor mit Traktor. Sonst lehnt das Programm ab und nennt beide Längen.
- **Freies Fahren:** Die Tasten erlauben beim Radtraktor bis 4 m/s² Querbeschleunigung, beim Raupentraktor bis 3 m/s².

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
| OO5 | **Vererbung für Varianten:** Gibt es mehrere Arten einer Sache, legt eine abstrakte Oberklasse fest, was alle können. Abfragen wie „wenn Manöver gleich …“ entfallen. | `Manoever` mit `Kreisfahrt`, `Lenksprung`, `Spurwechsel`. Neu in 2.3: `Antrieb` mit `Verbrenner` und `Elektroantrieb`. Kein Fall dafür sind Pkw, Transporter und Lkw: Sie unterscheiden sich nur in Zahlen und sind deshalb drei Objekte der Klasse `Fahrzeugart` **(2.4)** |
| OO6 | **Zusammensetzen vor Vererben:** Besteht eine Sache aus Teilen, hat das Objekt diese Teile. | `Fahrzeugmodell` hat vier `Rad`, jedes `Rad` hat einen `Reifen`. Ab 2.4 hat ein `Fahrzeug` zwei bis vier `Fahrzeugachse`n und je Achse zwei `Rad` |
| OO7 | **Feste Richtung:** Klassen des Modells kennen keine Klassen der Oberfläche. | `modell/`, `manoever/`, `ausgabe/` und `steuerung/` benutzen kein PySide6 |

- In QML ist jeder Baustein eine eigene Datei mit Eigenschaften und Signalen. Fachliche Berechnungen stehen dort nicht.
- Große Zahlentabellen bleiben NumPy-Tabellen. Sie gehören aber immer einem Objekt, zum Beispiel der `Aufzeichnung`.
- Die Klassen und ihre Beziehungen zeigen die [UML-Diagramme](doku/UML.md) U2 bis U5, U14 bis U16, U19, U22 und U23.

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

| Freiheitsgrade | 2 Achsen | 3 Achsen **(2.4)** | 4 Achsen **(2.4)** | Raupentraktor **(2.6)** |
|---|---|---|---|---|
| Aufbau: längs, quer, heben, wanken, nicken, gieren | 6 | 6 | 6 | 6 |
| Räder: Bewegung nach oben und unten | 4 | 6 | 8 | 8 |
| Räder: Drehung | 4 | 6 | 8 | 1, beide Bänder sind gekoppelt |
| **zusammen** | **14** | **18** | **22** | **15** |

**Reifen:** Vereinfachte Magic Formula nach Pacejka. Die Gesamtkraft folgt aus Längsschlupf `κ` und Schräglauf `tan α`, damit Bremsen und Lenken sich die Haftung teilen:

```text
s = √( (1,3 · B · κ)² + (B · tan α)² )
F = µ · Fz · sin( C · arctan( s − E · (s − arctan s) ) )       C = 1,35   E = −0,5
B = Schräglaufsteifigkeit / (C · µ · Fz)
```

- `F` wirkt gegen die Richtung des Schlupfs und wird im Verhältnis der beiden Anteile auf Längs- und Seitenkraft verteilt.
- Bei höherer Radlast sinkt der Reibwert, und die Schräglaufsteifigkeit wächst immer langsamer. Nur so wirken Stabilisatoren und Schwerpunkthöhe richtig auf das Fahrverhalten.
- Der Reifen baut Kraft verzögert auf (Einlauflänge 0,15 m längs, 0,5 m quer).
- **Zwillingsreifen (2.4)** rechnet das Modell als ein Rad mit doppelter Reifenfeder. Die Spurweite gilt für die Mitte des Reifenpaars.
- **Sehr langsame Fahrt (2.4):** Beim Einlaufen rechnet der Reifen mindestens mit 2 m/s, beim Transporter mit 3 und beim Lkw mit 5 m/s. Ohne diese Grenze schaukelt sich ein Fahrzeug bei Schritttempo künstlich auf. Bis Version 2.3 lag sie für alle bei 1 m/s. **(Prototyp)**
- **Traktorreifen (2.6)** federn und dämpfen selbst. Die Radlast hängt deshalb auch davon ab, wie schnell sich der Reifen eindrückt. Bei allen anderen Fahrzeugen ist diese Dämpfung null, dort ändert sich nichts. Vorn und hinten rechnet das Modell mit verschiedenen Reifenradien. Beim Einlaufen gelten mindestens 5 m/s wie beim Lkw.

**Fahrwerk:** Feder, Dämpfer und Stabilisator an jedem Rad. Der Dämpfer ist beim Ausfedern härter als beim Einfedern (Faktor 1,3 und 0,7). Seitenkräfte wirken über das Wankzentrum (den Momentanpol) auf den Aufbau. Ein Rad kann abheben, die Radlast wird nie negativ.

**Bremse und ABS:** Bremskraft 70 % vorn, 30 % hinten. Das ABS ist ein vereinfachter Schlupfregler für jedes Rad. Unter 4 km/h ist es aus. Bei Transporter und Lkw richtet sich die Verteilung nach den Achslasten beim Bremsen mit ABS. Die Druckluftbremse des Lkw braucht 0,4 s bis zur vollen Kraft. **(2.4)**

**Antrieb auf mehrere Achsen (2.4):** Die Kraft des Motors verteilt sich fest nach der Achslast, als wären alle angetriebenen Achsen starr verbunden. Ohne diese Verteilung käme der 8x6 auf Schnee schlechter weg als der 8x4. **(Prototyp)** An jeder Achse wirkt links und rechts gleich viel Kraft, denn Sperren gibt es nicht.

**Begrenzer (2.4):** Beim Transporter und beim Lkw sinkt die Zugkraft auf den letzten 0,5 m/s vor der Höchstgeschwindigkeit auf null.

**Fahrwerk der Traktoren (2.6, Annahme, Prototyp):**

- **Vorn** rechnet das Modell mit Feder, Dämpfer und Stabilisator wie bei jedem Fahrzeug. Eine echte Pendelachse kann frei pendeln. Modelle mit der Stabilitätsregelung von Fendt sperren das Pendeln ab 20 km/h, damit der Traktor auf der Straße ruhig fährt. Das Modell rechnet immer mit gesperrter Achse. Der 942 hat laut DLG vorn eine Einzelradaufhängung. Beim 700, 800 und 1000 ist das angenommen.
- **Hinten** ist die Achse starr. Eine sehr harte Feder (4000 N/mm) und ein starker Dämpfer (40 kNs/m) ersetzen die feste Verbindung. So bleibt der Rechenweg für alle Fahrzeuge derselbe.

**Raupenlaufwerk (2.6, Annahme, Prototyp):** Jedes Band drückt an vier Stellen auf die Straße. An jeder Stelle rechnet das Modell mit derselben Reifenformel wie bei einem Rad.

- **Ein Band, ein Tempo:** Alle vier Stellen einer Seite laufen gleich schnell. Antrieb und Bremse wirken auf beide Bänder gemeinsam.
- **Lenken:** Ein Lenkgetriebe macht ein Band schneller und das andere um genauso viel langsamer. Fahren beide gleich schnell, fährt der Traktor geradeaus. Aus dem Winkel `δ`, den bei anderen Fahrzeugen die Vorderräder hätten, folgt das Verhältnis:

```text
Band links / rechts = (1 − e) / (1 + e)     e = Spurweite / (2 · Abstand Leitrad–Antriebsrad) · tan δ     positiv = Linkskurve
```

- **Reibung in der Kurve:** Die Bänder schieben dabei quer über die Straße. Das bremst den Traktor und dreht ihn zurück. Der Raupentraktor lenkt deshalb wie ein Fahrzeug mit 4,95 m Radstand, obwohl das Band nur auf 3 m aufliegt.

**Stufenloses Getriebe (2.6, Annahme, Prototyp):** Traktoren mit Vario-Getriebe haben keine Gänge. Der Motor dreht so schnell, wie es Gaspedal und Tempo verlangen. Der größere Wert gilt:

```text
Drehzahl aus dem Gaspedal = Leerlauf + Gas · (Nenndrehzahl − Leerlauf)
Drehzahl aus dem Tempo    = Drehzahl bei Höchsttempo · Tempo / Höchsttempo
```

Die Drehzahl folgt mit 0,4 s Verzögerung und steigt nie über die Nenndrehzahl. Auf die Zugkraft hat sie keinen Einfluss, genau wie bei den anderen Verbrennern (Entscheidung E23).

**Verbrenner (2.3):** Zugkraft und Fahrverhalten bleiben genau wie bisher. Neu sind nur Gang und Drehzahl für die Anzeige. Die Drehzahl folgt aus der Drehzahl der Antriebsräder, dem Gang und der Achsübersetzung. Die Automatik schaltet nach diesen Regeln **(Annahme, Prototyp)**:

```text
hochschalten über     2000 1/min + Gas · (Höchstdrehzahl − 2000 1/min)
runterschalten unter  1050 1/min + Gas · 1900 1/min
mindestens 0,3 s zwischen zwei Schaltungen, nie unter der Leerlaufdrehzahl
```

Transporter und Lkw schalten nach derselben Regel mit eigenen Zahlen **(2.4)**: statt 2000, 1050 und 1900 gelten beim Transporter 1700, 1000 und 1200, beim Lkw 1150, 850 und 300 1/min.

**Elektroantrieb (2.3):** Ein Motor mit einem Gang treibt die gewählten Räder an. **(Annahme, Prototyp)**

- **Zugkraft:** Unten begrenzt das Drehmoment, oben die Leistung. Ab der Höchstgeschwindigkeit treibt der Motor nicht mehr an. Die Begrenzung durchdrehender Räder gilt wie beim Verbrenner.
- **Gaspedal:** Ab 10 % Pedalweg treibt der Motor an. Darunter gewinnt er Strom zurück, am stärksten bei losgelassenem Pedal. Steht der Regler auf 0, rollt das Auto frei.
- **Zurückgewinnen ohne Bremse:** Das Auto verzögert mit dem eingestellten Wert zusätzlich zum Fahrwiderstand. Zwischen 15 und 5 km/h geht die Wirkung auf null zurück. Der Motor begrenzt den Schlupf selbst, damit auf Eis kein Rad blockiert.
- **Zurückgewinnen beim Bremsen:** Der Motor übernimmt an den angetriebenen Rädern so viel Bremskraft wie möglich, den Rest die Reibbremse. Die Verteilung 70 : 30 bleibt. Der Bremsweg ändert sich dadurch nicht. Regelt das ABS ein Rad, bremst dort nur die Reibbremse.
- **Batterie:** Zwischen Batterie und Rad gehen in jeder Richtung 10 % verloren. Licht und Steuergeräte brauchen 0,5 kW. Jede Fahrt beginnt mit 80 % Ladung.

**Fahrer:** Beim Spurwechsel lenkt der berechnete Fahrer nach der Krümmung der Solllinie, mit 0,14 s Vorhalt. Dazu korrigiert er Abstand und Richtung. Das Lenkrad dreht sich höchstens mit 600 Grad pro Sekunde. Bei der Kreisfahrt schaut er 0,45 s voraus und hält den Radius. Das Auto wird dabei mit 0,5 · √(Fahrbahnfaktor) m/s² schneller. **(Umsetzung)**

Für jede Fahrzeugart hat der Fahrer beim Spurwechsel eigene Zahlen, auch für Pkw neue, weil sie sich nach der Korrektur anders verhalten. Bei drei und vier Achsen rechnet er mit dem wirksamen Radstand. Das ist der Radstand eines gleich lenkenden Fahrzeugs mit zwei Achsen: 5,67 m beim 6x2, 4,97 m beim 6x4 und 5,99 m bei vier Achsen. **(2.4, Prototyp)**

Traktoren fahren mit den Fahrerzahlen des Transporters, das genügt auf ihrer längeren Strecke. Beim Spurwechsel halten sie ihr Tempo. **(2.6, Prototyp)**

**Weitere Kräfte:** Luftwiderstand (cw · A = 0,65 m²), Rollwiderstand (1,1 %) und Begrenzung durch die Motorleistung. Drehen die Antriebsräder durch, begrenzt das Programm ihre Drehzahl auf 50 km/h oder das 1,5-fache des Fahrzeugtempos. **(Umsetzung)**

### Korrektur der Lastverlagerung (2.4)

**Beim Vorbereiten der Lkw ist ein Rechenfehler aufgefallen.** Er steckte von der ersten Fassung bis Version 2.3 im Programm und ist jetzt behoben. Die Seitenkräfte wirkten über das Wankzentrum auf die Räder, aber mit falschem Vorzeichen. Dadurch verlagerte sich in Kurven zu wenig Last auf die äußeren Räder. Beim Pkw waren es nur 62 bis 71 % der Handrechnung (Masse · Querbeschleunigung · Schwerpunkthöhe), beim beladenen Lkw wären es nur 18 % gewesen. Ein Lkw hätte dann fast nicht kippen können.

Die Prüfung B3 hatte das nicht gefunden. Sie sieht nur nach, ob die Summe stimmt und ob die äußeren Räder mehr tragen. Die neue Prüfung B20 schließt diese Lücke.

Die Korrektur besteht aus zwei Teilen:

1. Das Vorzeichen ist berichtigt.
2. Neigt sich der Aufbau, rückt sein Schwerpunkt nach außen. Dieses Gewicht zählt jetzt mit.

Danach ergeben sich 106 bis 109 % der Handrechnung. Die 6 bis 9 % darüber sind genau der Anteil aus der Neigung. Rechnet man ihn mit, stimmen die Radlasten bei allen 16 Fahrzeugen auf 0,1 %. **(Umsetzung)** So haben sich die Pkw geändert:

| Fahrzeug | Verlagerte Last, Anteil der Handrechnung ohne Neigung: bisher | korrigiert | Wanken je g: bisher | korrigiert | Kreisfahrt, größte Querbeschleunigung: bisher | korrigiert |
|---|---|---|---|---|---|---|
| Kleinwagen | 71 % | 108 % | 5,2 Grad | 5,9 Grad | 0,89 g | 0,84 g |
| Limousine | 68 % | 106 % | 4,3 Grad | 4,9 Grad | 0,91 g | 0,87 g |
| SUV | 71 % | 108 % | 5,1 Grad | 5,9 Grad | 0,84 g | 0,79 g |
| Kleinwagen BEV | 68 % | 107 % | 4,8 Grad | 5,4 Grad | 0,88 g | 0,83 g |
| Limousine BEV | 62 % | 106 % | 3,8 Grad | 4,4 Grad | 0,92 g | 0,89 g |
| SUV BEV | 67 % | 107 % | 4,4 Grad | 5,2 Grad | 0,86 g | 0,82 g |

- **Fast gleich geblieben sind** Bremsweg, Nicken, Lenksprung und Eigenlenkgradient. Alle Grenzen der Prüfungen B1 bis B19 gelten weiter.
- **Anders geworden sind** die genauen Werte jeder Kurvenfahrt. Eine gespeicherte Fahrt lässt sich weiter laden und wiederholen, ergibt dann aber andere Zahlen als früher.
- **Ergebnistext:** Bei der Limousine endet die Kreisfahrt jetzt damit, dass das innere Hinterrad durchdreht.
- **Entscheidung:** Die Korrektur gilt für alle Fahrzeuge. Zwei verschiedene Rechenwege für Pkw und Lkw wären falsch und nicht vergleichbar.

Zwei weitere Werte mussten dazu passen **(Prototyp)**:

- **Kippen:** „Kippt“ meldet das Programm erst, wenn alle Räder einer Seite 200 ms in der Luft sind, nicht schon nach 50 ms. Im Test hob der SUV nach einem Lenkmanöver von Anschlag zu Anschlag bei 76 km/h zwei Räder für 130 ms an und fing sich wieder.
- **Fahrer:** Mit neuen Zahlen kommen alle sechs Pkw beim Spurwechsel von 30 bis 60 km/h ohne Berührung durch. Bei 80 km/h berühren sie 7 bis 11 Pylonen. **(Umsetzung)**

### Berechnung

- Eigenes Runge-Kutta-Verfahren 4. Ordnung mit festem Schritt von 1 ms. Dasselbe Modell und derselbe Rechenweg gelten für feste Manöver und freies Fahren.
- Im Prototyp dauerte 1 s Fahrt auf dem Mac des Auftraggebers (Apple M1) rund 0,04 s Rechenzeit. Freies Fahren in Echtzeit ist damit möglich. **(Prototyp)** Das fertige Modell braucht rund 0,09 s. **(Umsetzung)** Mit drei Achsen sind es rund 0,13 s, mit vier Achsen rund 0,17 s. **(2.4, Umsetzung)** Seit Version 2.6 sind es rund 0,11 s mit zwei, 0,15 s mit drei und 0,19 s mit vier Achsen. Der Raupentraktor braucht 0,21 s. **(2.6, Umsetzung)**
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

Das Repo ist öffentlich und steht seit dem 02.01.2027 unter der **GPL-3.0-only**. Der Grund: Qt Quick 3D und Qt Graphs gibt es kostenlos nur unter der GPLv3, ohne den Zusatz „oder neuer“. Folgen:

- Alle Stände bis zum Commit `f818ff6` bleiben zusätzlich unter der MIT-Lizenz nutzbar, unter der sie veröffentlicht wurden.
- Jede Quelldatei in Python und QML beginnt mit zwei Zeilen, die Urheber und Lizenz nennen (SPDX). Das gilt auch für neue Dateien.
- Fremde Software und ihre Lizenzen stehen in [THIRD_PARTY.md](THIRD_PARTY.md). Kommt eine Bibliothek dazu, muss ihre Lizenz zur GPLv3 passen.
- Wer das Programm weitergibt, auch verändert, muss die Regeln der GPLv3 einhalten und den Quelltext mitliefern.
- Für Vorträge sowie Bilder und Videos aus dem Programm gilt das nicht.
- Flet (Apache-2.0) und Dear PyGui (MIT) ändern daran nichts, weil auch diese Varianten die 3D-Szene von Qt brauchen.

### Grenzen

- **Typische Werte:** Das Modell zeigt richtiges Verhalten, aber nicht das Verhalten eines bestimmten Autos.
- **Starke Neigung:** Das Modell gilt für kleine Wank- und Nickwinkel. Heben alle Räder einer Seite länger als 200 ms ab oder überschreitet der Wankwinkel 15 Grad, stoppt die Berechnung mit einer Meldung wie „Das Auto kippt nach 1,3 s“. Das Umkippen selbst wird nicht berechnet.
- **Sehr langsame Fahrt:** Unter etwa 4 km/h sind Reifenkräfte ungenau. Der Bremsweg endet deshalb bei 0,5 km/h.
- **Eis und Schnee:** Nur der Reibwert ändert sich. Echte Winterreifen verhalten sich anders.
- **Kein ESP:** Moderne Autos bleiben in vielen Situationen stabiler als das Modell. Die Hilfe weist darauf hin.
- **Drehzahl ist berechnet, nicht gemessen (2.3):** Der Motor hat in jedem Gang dieselbe Leistung. Beim Gaswegnehmen bremst ein Verbrenner im Modell nicht, in Wirklichkeit etwas.
- **Elektromotor vereinfacht (2.3):** Der Wirkungsgrad ist immer gleich, und die Drehmasse des Motors fehlt. Verbrauchswerte sind deshalb Richtwerte und kein Vergleich mit WLTP-Angaben.
- **Starke Rekuperation (2.3):** Beim Spurwechsel ist der Fuß vom Gas. Mit dem größten Wert wird ein Elektroauto bei 50 km/h so langsam, dass es das Ende der Strecke nicht erreicht. Mit dem Startwert fährt es durch. **(Prototyp)** Startet die Fahrt langsamer als etwa 40 km/h, reicht auch der Startwert nicht. Das Ergebnis sagt dann: „Das Auto erreicht das Ende der Strecke nicht.“ **(Umsetzung)**
- **Lkw vereinfacht (2.4):** Der Rahmen ist steif, das Fahrerhaus federt nicht für sich, und die Achsen einer Doppelachse gleichen ihre Last nicht aus. Ein echter Lkw verwindet sich und kippt deshalb meist etwas früher.
- **Bremsen auf zwei Fahrbahnen (2.4):** Links trocken und rechts Schnee drehen sich auch Lkw stark, weil das Lenkrad fest bleibt und das vereinfachte ABS jedes Rad einzeln regelt. Aus 60 km/h sind es 16 bis 28 Grad, und der kurze 4x4 kippt dabei. **(Umsetzung)** Echte Lkw regeln die Vorderachse vorsichtiger.
- **Spurwechsel mit Transporter und Lkw (2.4):** Der Transporter kommt bei 40 bis 50 km/h sauber durch, bei 30 km/h streift er eine Pylone, ab 60 km/h kippt er. Lkw kommen auf ihrer langen Strecke bei 30 bis 50 km/h sauber durch. Bei 80 km/h berühren alle mehrere Pylonen, und der 4x4 kippt. **(Umsetzung)**
- **Momentanpole bleiben fest (2.5):** Im Modell hat jeder Momentanpol immer dieselbe Höhe. In Wirklichkeit wandert er beim Einfedern um einige Zentimeter. Einen Regler dafür gibt es nicht.
- **Traktoren vereinfacht (2.6):** Federn, Dämpfer, Trägheiten und Schwerpunkthöhen sind geschätzt, weil Fendt sie nicht veröffentlicht. Die Zahlen gelten deshalb nicht für einen bestimmten Traktor und sagen nichts über seine Sicherheit aus. Pendelausgleich, aktive Federung und automatische Zuschaltung des Allradantriebs fehlen.
- **Traktoren kippen leichter (2.6):** Beim Spurwechsel mit 60 km/h kippen die vier schnellsten Traktoren im Modell. Mit 30 bis 50 km/h fahren alle sauber durch. **(Umsetzung)**
- **Raupentraktor beim Bremsen (2.6):** Bei einer Vollbremsung auf trockener Straße verlagert sich das Gewicht so stark nach vorn, dass das hintere Ende der Bänder rund 1,6 s lang keine Last trägt, für rund 0,4 s sogar die hintere Hälfte. Das folgt aus Schwerpunkthöhe und Länge der Bänder. Gemessene Werte zum Vergleich gibt es nicht. **(Umsetzung)**
- **Bremsen auf zwei Fahrbahnen mit Traktoren (2.6):** Links trocken und rechts Schnee drehen sie sich aus 40 km/h um 25 bis 99 Grad, auch mit ABS. Der Grund ist der kurze Radstand, am stärksten ist es beim kleinsten Traktor. Ohne ABS sind es 82 bis 205 Grad. **(Umsetzung)**
- **Raupentraktor vereinfacht (2.6):** Das Band ist im Modell nicht elastisch und läuft nie von den Rollen. Seine vier Stellen tragen Last, in Wirklichkeit liegt es auf der ganzen Länge auf. Sehr enge Kurven und das Drehen auf der Stelle bildet das Modell nicht nach. Mit ABS wird der Bremsweg auf trockener Straße 0,7 m länger, weil das vereinfachte ABS jede Stelle einzeln regelt. Auf nasser Straße hält der Fahrer den Kreis von 30 m schlecht, der Radius schwankt zwischen 23 und 36 m. Die angezeigte Querbeschleunigung ist dort deshalb mit 0,44 g höher als auf trockener Straße. **(Umsetzung)**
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

Diese Prüfungen laufen automatisch. Wenn nichts anderes steht, gelten trockene Fahrbahn und die Ausgangswerte der drei Verbrenner. Der Prototyp hat B2 bis B11 mit seinen eigenen Reglern erfüllt, Ausnahmen stehen dabei.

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

Neu in Version 2.3, mit dem fertigen Programm gemessen.

| Nr. | Prüfung | Erwartetes Ergebnis | Gehört zu |
|---|---|---|---|
| B14 | B1 bis B11 und B13 mit den drei Elektro-Fahrzeugen wiederholen | Es gelten dieselben Grenzen, aber eigene Zahlen. Radlast vorn / hinten: Kleinwagen 4007 / 3252 N, Limousine 4612 / 4953 N, SUV 5703 / 5824 N. Eigenlenkgradient: 0,68, 0,62 und 0,78 Grad pro g. Neigung der Limousine in der Kurve: 3,5 bis 4,5 Grad pro g | M24 |
| B15 | Aus dem Stand mit Vollgas auf 100 km/h | Kleinwagen BEV 8,4 s, Limousine BEV 6,0 s, SUV BEV 5,4 s, Abweichung höchstens 5 % | M24 |
| B16 | Gas wegnehmen bei 80 km/h, mit 0,8 und 2,5 m/s² Rekuperation, zusätzlich auf Eis | Verzögerung ist Einstellung plus Fahrwiderstand, Abweichung höchstens 10 %. Auf Eis blockiert kein Rad | M24 |
| B17 | Energie nachrechnen: mit halbem Gas auf 100 km/h, danach 10 s mit 100 km/h | Energie am Rad ist Bewegungsenergie plus Verluste, auf 1 % genau. Verbrauch 14,7 / 16,3 / 17,6 kWh je 100 km auf 3 % genau. Der Ladezustand passt zur verbrauchten und zurückgewonnenen Energie | M23, M24 |
| B18 | Gas wegnehmen in der Kurve auf Schnee, 60 km/h, 1,5 m/s² Querbeschleunigung, Rekuperation 2,5 m/s² | Bei der Limousine BEV mit Hinterradantrieb drängt das Heck nach außen, Schwimmwinkel über 5 Grad. Kleinwagen BEV und SUV BEV bleiben unter 2 Grad | M24 |
| B19 | Vollgas, Bremsen und Kreisfahrt mit den drei Verbrennern, Drehzahl nachrechnen | Außerhalb der Schaltvorgänge ist die Drehzahl gleich Raddrehzahl mal Übersetzung, auf 1 % genau. Sie bleibt zwischen Leerlauf und Höchstdrehzahl, die Automatik schaltet nicht hin und her. Ausgenommen ist das Anfahren, solange die Kupplung schleift oder Räder durchdrehen ¹ | M22 |

¹ Die angezeigte Drehzahl ist einen Rechenschritt (1 ms) alt. Drehen die Räder beim Anfahren durch, macht das beim Kleinwagen kurz bis zu 1,05 % aus. Zu sehen ist das nicht. **(Umsetzung)** Für Lkw gibt es zwei weitere Ausnahmen beim Anfahren mit Vollgas: Bis 5 km/h schleift im 1. Gang die Kupplung. Danach durchfährt der Lkw die ersten Gänge schneller, als die Automatik mit 0,3 s Abstand schalten darf. Die Drehzahl steht dabei zusammen höchstens 0,3 s an der Höchstdrehzahl. **(2.4, Umsetzung)**

Neu in Version 2.4, mit dem fertigen Programm geprüft. Alle Fahrzeuge sind voll beladen.

| Nr. | Prüfung | Erwartetes Ergebnis | Gehört zu |
|---|---|---|---|
| B20 | Gleichmäßige Kurvenfahrt mit allen 16 Fahrzeugen, Radlasten links und rechts vergleichen | Das Moment aus den Radlasten ist Masse · Querbeschleunigung · Schwerpunkthöhe plus der Anteil aus der Neigung, auf 1 % genau | M1, M26 |
| B21 | Radlast im Stand mit der Handrechnung vergleichen | Werte in der Tabelle unten, Abweichung höchstens 1 % | M25, M26 |
| B22 | B1, B3, B4, B7, B9, B10, B12 und B19 mit den zehn Nutzfahrzeugen wiederholen, dazu 30 s freies Fahren mit zufälligen Tasten | Im Stand keine Bewegung. Eigenlenkgradient wie in der Tabelle, auf 10 % genau. Der Aufbau neigt sich nach außen. Mit ABS folgt das Fahrzeug der Kurve (50 km/h). Beim Bremsen auf zwei Fahrbahnen dreht es sich zur griffigen Seite (60 km/h). SciPy und eigener Rechenweg weichen höchstens 1 cm ab. Die Drehzahl folgt den angetriebenen Achsen. Kein Lkw kippt beim freien Fahren | M25, M26 |
| B23 | Kreisfahrt, Radius 100 m, bis zur Grenze | Transporter 0,65 bis 0,75 g, Lkw 0,35 bis 0,55 g. Beim Lkw hebt das innere Antriebsrad ab | M5, M25 |
| B24 | Vollbremsung aus 80 km/h, mit und ohne ABS | Mit ABS höchstens 20 % länger als der Idealwert, kein Rad blockiert. Ohne ABS blockieren alle Räder, und der Weg ist länger. Transporter rund 31 m, Lkw rund 38 bis 39 m | M8, M25 |
| B25 | Doppelter Spurwechsel | Transporter bei 40 und 50 km/h, Lkw bei 30, 40 und 50 km/h ohne Berührung. Bei 80 km/h berührt jedes dieser Fahrzeuge Pylonen oder kippt. Alle sechs Pkw kommen von 30 bis 60 km/h sauber durch | M7, M25 |
| B26 | Auf Schnee mit Vollgas von 0 auf 30 km/h | Mehr angetriebene Achsen helfen: 4x4 schneller als 4x2, 6x4 schneller als 6x2, 8x8 schneller als 8x6 und 8x6 schneller als 8x4 | M25, M26 |
| B27 | 90 s Vollgas aus dem Stand | Kein Lkw fährt schneller als 90 km/h, der Transporter nicht schneller als 160 km/h. Lkw brauchen 18 bis 29 s auf 80 km/h | M25 |
| B28 | Rechenzeit mit zwei, drei und vier Achsen auf Apple M1 messen | Höchstens 0,25 s für 1 s Fahrt | M9, M26 |

Zahlen zu B21 und B22, jeweils je Rad:

| Fahrzeug | Radlast im Stand in kN, Achse 1 / 2 / 3 / 4 | Eigenlenkgradient bei 80 km/h |
|---|---|---|
| Kleintransporter 3,5 t | 7,4 / 9,8 | 0,36 Grad pro g |
| Leicht-Lkw 7,5 t | 13,2 / 23,5 | 1,11 Grad pro g |
| Lkw 13 t | 23,0 / 40,7 | 1,16 Grad pro g |
| Lkw 4x2 18 t | 32,9 / 55,4 | 1,10 Grad pro g |
| Lkw 4x4 18 t | 34,3 / 53,9 | 1,13 Grad pro g |
| Lkw 6x2 26 t | 34,3 / 56,4 / 36,8 | 1,10 Grad pro g |
| Lkw 6x4 26 t | 35,3 / 46,1 / 46,1 | 1,12 Grad pro g |
| Lkw 8x4 32 t | 31,9 / 31,9 / 46,6 / 46,6 | 1,17 Grad pro g |
| Lkw 8x6 32 t | 31,9 / 31,9 / 46,6 / 46,6 | 1,15 Grad pro g |
| Lkw 8x8 32 t | 31,9 / 31,9 / 46,6 / 46,6 | 1,13 Grad pro g |

Neu mit Version 2.6. Die Zahlen stammen aus dem Prototyp. Die Traktoren fahren mit ihren Ausgangswerten, also leer.

| Nr. | Prüfung | Erwartetes Ergebnis | Gehört zu |
|---|---|---|---|
| B29 | Radlast im Stand und Eigenlenkgradient aller neun Traktoren | Werte in der Tabelle unten. Radlast auf 1 %, Eigenlenkgradient auf 10 % genau | M28, M29 |
| B30 | B1, B12 und B20 mit den neun Traktoren wiederholen, dazu 30 s freies Fahren mit zufälligen Tasten | Im Stand keine Bewegung. Die Radlasten in der Kurve stimmen auf 1 % mit der Handrechnung überein. SciPy und eigener Rechenweg weichen höchstens 1 cm ab. Kein Traktor kippt beim freien Fahren | M28, M29 |
| B31 | Kreisfahrt, Radius 30 m, bis zur Grenze, trocken und auf Schnee | Fendt 200, 300 und 1100 MT: 0,37 bis 0,42 g, dann begrenzt das Höchsttempo. Alle anderen: 0,55 bis 0,65 g, beim Fendt 500 und 600 begrenzt auch hier das Höchsttempo. Auf Schnee alle unter 0,22 g | M5, M28 |
| B32 | Vollbremsung mit Höchsttempo auf trockener Straße, dazu mit 40 km/h auf Schnee, mit und ohne ABS | Bremsweg rund 12 m aus 40, 18 m aus 50 und 25 m aus 60 km/h, auf 1 m genau. Auf trockener Straße blockiert auch ohne ABS kein Rad und kein Band. Auf Schnee blockieren ohne ABS alle Räder, und der Weg ist länger | M8, M28 |
| B33 | Doppelter Spurwechsel mit 30, 40, 50 und 60 km/h, soweit das Höchsttempo reicht | Bis 50 km/h berührt kein Traktor eine Pylone. Mit 60 km/h berühren 700, 800, 900 und 1000 Pylonen oder kippen | M7, M28 |
| B34 | 60 s Vollgas aus dem Stand, danach Gas weg | Kein Traktor fährt schneller als 40, 50 oder 60 km/h. Nach 6 bis 10 s sind 90 % davon erreicht. Die Drehzahl bleibt zwischen Leerlauf und Nenndrehzahl und folgt der Formel in Abschnitt 6 auf 1 % | M22, M28 |
| B35 | Raupentraktor: Kreisfahrt, Spurwechsel und Vollbremsung, Drehzahl aller acht Stellen vergleichen | Alle vier Stellen einer Seite laufen gleich schnell, auf 0,1 % genau. Das Verhältnis der beiden Bänder passt zum Lenkwinkel. Blockiert eine Stelle, blockiert das ganze Band | M29 |
| B36 | Rechenzeit mit Radtraktor und Raupentraktor auf Apple M1 messen | Höchstens 0,25 s für 1 s Fahrt | M9, M29 |

Zahlen zu B29, Radlast jeweils je Rad oder Auflagestelle:

| Fahrzeug | Radlast im Stand in kN, von vorn nach hinten | Eigenlenkgradient | gemessen bei |
|---|---|---|---|
| Fendt 200 Vario (211) | 8,4 / 12,6 | 1,13 Grad pro g | 38 km/h |
| Fendt 300 Vario (314) | 9,8 / 14,7 | 1,05 Grad pro g | 38 km/h |
| Fendt 500 Vario (516) | 13,1 / 20,5 | 1,10 Grad pro g | 48 km/h |
| Fendt 600 Vario (620) | 14,8 / 23,2 | 1,14 Grad pro g | 48 km/h |
| Fendt 700 Vario (728) | 18,0 / 28,2 | 1,06 Grad pro g | 50 km/h |
| Fendt 800 Vario (832) | 19,4 / 29,1 | 1,04 Grad pro g | 50 km/h |
| Fendt 900 Vario (942) | 23,1 / 34,7 | 1,09 Grad pro g | 50 km/h |
| Fendt 1000 Vario (1052) | 27,5 / 41,2 | 1,10 Grad pro g | 50 km/h |
| Fendt 1100 Vario MT (1167) | 21,4 / 27,2 / 24,4 / 19,2 | 0,41 Grad pro g | 38 km/h |

Bei den Radtraktoren liegt der Eigenlenkgradient um rund 0,25 Grad pro g über der einfachen Handformel. Das kommt vom hohen Rollwiderstand der Reifen: Rechnet man ohne ihn, stimmen Modell und Formel auf 0,03 Grad pro g überein. **(Prototyp)**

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
| A19 | **(2.3)** Limousine und Limousine BEV mit demselben Manöver berechnen und Zeiger an drei Zeitpunkten mit der CSV-Datei vergleichen | Tempo, Drehzahl und Leistung stimmen auf einen halben Teilstrich. Beim Laden steht der Zeiger links von der Null | M22, M24 |
| A20 | **(2.3)** Instrumente und Bordcomputer mit Schalter und Taste ein- und ausblenden, beim Abspielen und beim freien Fahren | Beides reagiert sofort, die Fahrt läuft weiter. Die Zahlen passen zur CSV-Datei | M23 |
| A21 | **(2.3)** 1 und 4 Bilder, ein und zwei Autos, großes Fenster und 1100 x 700 ansehen. PNG und Video speichern | Nichts überdeckt sich, das Auto bleibt sichtbar, alle Zahlen sind lesbar. PNG und Video zeigen dieselben Instrumente. A5 gilt weiter | M17, M18, M22, M23, G9 |
| A22 | **(2.4)** Jedes der zehn Nutzfahrzeuge mit allen acht Kameras ansehen, auch neben einem Kleinwagen | Das ganze Fahrzeug ist im Bild. Achsen, Zwillingsreifen und gelenkte Räder stimmen mit Abschnitt 4 überein. Kein Kraftpfeil ragt aus dem Bild, die Legende nennt den Maßstab | M10, M12, M25, M26 |
| A23 | **(2.4)** Fahrten mit drei und vier Achsen: Diagramme mit der CSV-Datei vergleichen, Datei aus der JSON-Datei wiederholen | Alle Räder sind auswählbar und stimmen überein. Dateien von Fahrzeugen mit zwei Achsen haben dieselben Spalten wie in Version 2.3 | M14, M16, M26 |
| A24 | **(2.4)** In jeder Oberfläche zwischen Pkw, Transporter und Lkw wechseln, Werte ändern, zwei Fahrzeuge vergleichen | Regler und Startwerte passen zur Fahrzeugart. Zu hohe Tempi werden mit Bereich abgelehnt. Spurwechsel von Lkw und Pkw wird mit Grund abgelehnt. Texte nennen das richtige Fahrzeug | M3, M15, M21, M25 |
| A25 | **(2.5)** Momentanpolachse bei allen 16 Fahrzeugen mit Abschnitt 4 vergleichen | Die Linie geht durch den Momentanpol jeder Achse, auf 1 mm genau. Sie endet genau 1,00 m vor und 1,00 m hinter dem Fahrzeug. Sie ist rot und steht in der Legende | M27, G8 |
| A26 | **(2.5)** Momentanpolachse mit Schalter und Taste M ein- und ausblenden, mit 1 und 4 Bildern, großem Fenster und 1100 x 700, beim Abspielen und beim freien Fahren. PNG und Video speichern | Sie reagiert sofort, beide Enden sind in der Seitenansicht im Bild, und kein Pfeil verdeckt sie. Die Legende überdeckt keine Bedienelemente. Im Cockpit fehlt die Achse. PNG und Video zeigen dasselbe | M17, M18, M27 |
| A27 | **(2.5)** Kreisfahrt mit allen 16 Fahrzeugen: Verschiebung des Aufbaus gegenüber der Momentanpolachse nachrechnen, dazu von hinten ansehen, auch 3-fach verstärkt | Unter dem Schwerpunkt bleibt der Aufbau auf Höhe der Achse auf 1 mm genau in der Mitte, an den einzelnen Achsen auf 2 cm. Der Horizont im Cockpit kippt weiter wie in A3 | M10, M27, S1 |
| A28 | **(2.6)** Jeden der neun Traktoren mit allen acht Kameras ansehen, auch neben einem Kleinwagen und einem Lkw | Das ganze Fahrzeug ist im Bild. Radgrößen, Spurweiten und Höhe stimmen mit Abschnitt 4 überein. Die Bänder des Raupentraktors laufen um, in der Kurve außen schneller als innen | M10, M12, M28, M29 |
| A29 | **(2.6)** Instrumente, Bordcomputer und Diagramme der Traktoren mit der CSV-Datei vergleichen, Fahrt aus der JSON-Datei wiederholen | Alles stimmt überein. Im Bordcomputer steht „stufenlos“, in der Datei ist die Spalte Gang leer. Dateien aller bisherigen Fahrzeuge haben dieselben Spalten wie in Version 2.5 | M14, M16, M22, M23 |
| A30 | **(2.6)** In jeder Oberfläche zwischen Pkw, Lkw, Traktor und Raupentraktor wechseln, Werte ändern, zwei Fahrzeuge vergleichen | Regler und Startwerte passen zum Fahrzeug, entfallende Regler sind nicht zu sehen. Der Spurwechsel mit verschieden langen Strecken wird mit Grund abgelehnt. Texte nennen das richtige Fahrzeug | M3, M15, M21, M28 |
| A31 | **(2.6)** A25 bis A27 mit den neun Traktoren wiederholen | Es gelten dieselben Grenzen. Auch das hintere Ende der roten Linie ist ganz zu sehen | M27, M28 |

### Objektorientierter Aufbau

C1, C3 und C4 prüft ein Test, der den Quelltext liest. Dafür reicht Python ohne weitere Bibliothek.

| Nr. | Prüfung | Erwartetes Ergebnis | Gehört zu |
|---|---|---|---|
| C1 | Alle Python-Dateien in allen Modulordnern nach Funktionen außerhalb von Klassen durchsuchen | Nur `main.py` und `modell/einheiten.py` enthalten welche | Q9, OO1, OO2 |
| C2 | Im Test ein neues Manöver und eine neue Kamera als Unterklasse anlegen und benutzen | Beides läuft, ohne dass eine vorhandene Klasse geändert wird | Q9, OO5 |
| C3 | Zugriffe auf innere Werte (`_name`) anderer Objekte suchen | Keine gefunden | Q9, OO4 |
| C4 | Länge aller Klassen messen | Keine Klasse hat mehr als 300 Zeilen | Q9, OO3 |
| C5 | Jedes Manöver mit den drei Verbrennern vor und nach dem Umbau rechnen | Position weicht höchstens 1 mm ab **(Annahme)**, die Ergebnistexte sind gleich | Q1, Q9 |
| C6 | Klassen und Beziehungen mit den UML-Diagrammen vergleichen, dabei OO6 und OO7 prüfen | Code und Diagramme stimmen überein | Q9, OO6, OO7 |
| C7 | **(2.3)** Die 29 gespeicherten Referenzfahrten nach dem Einbau von Version 2.3 wiederholen | Alle Fahrten der Verbrenner sind genau gleich geblieben | Q1, M22 |
| C8 | **(2.4)** In zwei Schritten bauen. Zuerst den Umbau auf beliebig viele Achsen ohne Korrektur prüfen, danach die Korrektur einschalten | Nach dem ersten Schritt sind 29 Fahrten der Verbrenner und 18 der Elektro-Fahrzeuge genau gleich. Nach dem zweiten Schritt gelten B1 bis B20, und die neuen Werte werden als Referenz gespeichert. Inzwischen sind 65 Fahrten gespeichert, 18 davon mit Nutzfahrzeugen | Q1, M1, M26 |
| C9 | **(2.5)** Die 65 gespeicherten Referenzfahrten nach dem Einbau wiederholen | Alle Fahrten sind genau gleich geblieben | Q1, M27 |
| C10 | **(2.6)** In zwei Schritten bauen. Zuerst Radgröße je Achse, Reifendämpfung und Raupenlaufwerk einbauen und die 65 Referenzfahrten wiederholen, danach die Traktoren ergänzen | Nach beiden Schritten sind alle 65 Fahrten genau gleich geblieben. Danach kommen 18 Fahrten mit Traktoren als neue Referenz dazu | Q1, M28, M29 |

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
| D7 | In Flet und Dear PyGui jede Funktion M2 bis M19, M22 bis M24 und M27 **(2.5)** einmal benutzen, dazu M28 und M29 **(2.6)** | Alles ist vorhanden und arbeitet gleich | M21 |
| D8 | Bildrate in Flet und Dear PyGui auf Apple M1 messen, 4 Bilder, 2 Autos, Fenster 1440 x 900 | Mindestens 30 Bilder pro Sekunde | M21, Q4 |
| D9 | Regeln G1 bis G8 in jeder Variante durchgehen, Kontrast nachrechnen | Alle erfüllt, hell und dunkel | M20, SM4 |
| D10 | Video starten und das Fenster sofort minimieren | Das Video ist vollständig und hat die richtige Länge | M18 |
| D11 | Variante starten, deren Bibliothek fehlt | Meldung mit dem Befehl zum Installieren, kein Absturz | Q7, Q10, MO5 |
| D12 | A16 (Internet aus) in Flet und Dear PyGui wiederholen | Alles funktioniert wie vorher | Q6 |
| D13 | **(2.3)** Bildrate mit eingeschalteten Instrumenten und Bordcomputer messen, wie A5 und D8 | Die Grenzen von A5 und D8 gelten weiter. In Flet sind die Zahlen auch im bewegten Bild lesbar | M21, M22, Q4 |
| D14 | **(2.4)** Bildrate mit zwei Lkw mit vier Achsen messen, wie A5 und D8, mit Kraftpfeilen und Instrumenten | Die Grenzen von A5 und D8 gelten weiter | M21, M26, Q4 |
| D15 | **(2.5)** Schalter und Taste M in allen drei Oberflächen benutzen. Bildrate mit eingeschalteter Achse messen, wie D14 | Alle drei arbeiten gleich. Die Grenzen von A5 und D8 gelten weiter | M21, M27, Q4 |
| D16 | **(2.6)** Bildrate mit Fendt 1100 Vario MT und Fendt 1000 Vario messen, wie D14 | Die Grenzen von A5 und D8 gelten weiter | M21, M29, Q4 |

Das Programm ist abgenommen, wenn alle Prüfungen A bis D erfüllt sind. A18 gehört dazu, weil die SOLL-Funktionen gebaut sind.

### Stand der Abnahme

Stand 02.01.2027 für Version 2.6, auf dem Mac des Auftraggebers (Apple M1). Der Befehl `python -m tests.alle` führt alle automatischen Prüfungen aus. Alle 209 sind bestanden, 184 ohne Fenster und 25 mit Fenster.

| Prüfungen | Stand |
|---|---|
| B1 bis B13 | bestanden, automatisch, auch nach der Korrektur der Lastverlagerung. Rechenzeit rund 0,1 s je Sekunde Fahrt |
| A1, A4, A6 bis A9, A12, A15, A18 | bestanden, automatisch |
| A2, A3 | bestanden, automatisch und auf Bildern angesehen |
| A5 | bestanden: 60 Bilder pro Sekunde, mit einem und mit vier Bildern. Mit Pkw gemessen in Version 2.3, mit Lkw in Version 2.4 (D14) |
| A10 | zum Teil: Fünf Minuten mit zufälligen Tasten sind automatisch geprüft. Ob sich die Lenkung ohne Verzögerung anfühlt, muss ein Mensch sagen |
| A11 | zum Teil: Der Aufbau der Datei ist geprüft, Excel selbst noch nicht |
| A13, A14 | zum Teil: Länge, Größe und Schärfe sind geprüft, PowerPoint noch nicht |
| A16, D12 | bestanden mit Version 2.3, alle drei Varianten mit gesperrtem Netz. Die Versionen danach benutzen keine weitere Bibliothek |
| A17 | offen, braucht eine Person ohne Vorwissen |
| A19, A20 | bestanden, automatisch. Die Anzeige stimmt zu allen geprüften Zeitpunkten mit der CSV-Datei überein |
| A21 | bestanden, automatisch und auf Bildern angesehen, auch bei 1100 x 700 Punkt |
| A22 | bestanden, automatisch und auf Bildern aller zehn Fahrzeuge aus allen acht Kameras angesehen |
| A23 | bestanden, automatisch |
| A24 | bestanden, automatisch in allen drei Varianten. Regler, Listen und Diagramme sind in jeder Variante auf Bildern angesehen |
| A25 | bestanden, automatisch mit allen 25 Fahrzeugen. Gemessen ist der Überstand an den gezeichneten 3D-Teilen, auf 1 mm genau |
| A26 | bestanden, automatisch und auf Bildern angesehen, auch in PNG und Video. In 128 Fällen mit 1 und 4 Bildern, großem Fenster und 1100 x 700 überdeckt sich nichts |
| A27 | bestanden, automatisch mit allen 25 Fahrzeugen |
| A28 | bestanden, automatisch und auf Bildern aller neun Traktoren aus allen acht Kameras angesehen, auch neben Kleinwagen, Lkw 4x2 und Lkw 8x8. Das Band steht unten auf der Straße still und läuft in der Kurve außen schneller |
| A29 | bestanden, automatisch |
| A30 | bestanden, automatisch in allen drei Varianten |
| A31 | bestanden, automatisch mit allen neun Traktoren |
| B14 | bestanden, automatisch, alle Manöver mit den drei Elektro-Fahrzeugen |
| B15 | bestanden: 8,4 / 6,0 / 5,4 s |
| B16 | bestanden: größte Abweichung 8 %. Auf Eis blockiert kein Rad |
| B17 | bestanden: Energie auf 0,1 % genau, Verbrauch 14,7 / 16,3 / 17,6 kWh je 100 km |
| B18 | bestanden: Kleinwagen BEV 0,1, Limousine BEV 11,1, SUV BEV 0,4 Grad |
| B19 | bestanden, mit den Ausnahmen beim Anfahren aus Fußnote 1 |
| B20, B21 | bestanden: Radlasten aller 16 Fahrzeuge in der Kurve auf 0,1 % genau, im Stand auf 1 % genau |
| B22 | bestanden. Eigener Rechenweg und SciPy weichen 0,3 bis 1,4 mm ab |
| B23 | bestanden: Transporter 0,70 g, Lkw 0,39 bis 0,52 g |
| B24 | bestanden: Transporter 30,5 m, Lkw 38,0 bis 38,9 m, ohne ABS überall rund 2 bis 3 m mehr |
| B25 | bestanden, alle 16 Fahrzeuge |
| B26 | bestanden: 4x2 8,3 s und 4x4 6,1 s, 6x2 12,5 s und 6x4 7,3 s, 8x4 8,9 s, 8x6 7,1 s und 8x8 6,1 s |
| B27 | bestanden: 80 km/h nach 18 bis 29 s, kein Lkw schneller als 89,5 km/h |
| B28 | bestanden: 0,11 s mit zwei, 0,15 s mit drei und 0,19 s mit vier Achsen |
| B29 | bestanden, alle neun Traktoren |
| B30 | bestanden, automatisch mit allen neun Traktoren |
| B31 | bestanden: Fendt 200 und 300 0,39 g, 1100 MT 0,40 g, alle anderen 0,58 bis 0,61 g. Auf Schnee 0,18 bis 0,19 g |
| B32 | bestanden: 11,8 bis 12,2 m aus 40, 17,9 m aus 50 und 25,2 bis 25,5 m aus 60 km/h. Auf Schnee aus 40 km/h 32,0 bis 32,7 m mit und 35,8 bis 36,5 m ohne ABS |
| B33 | bestanden: bis 50 km/h keine Berührung, mit 60 km/h kippen 700, 800, 900 und 1000 |
| B34 | bestanden: 90 % des Höchsttempos nach 6,2 bis 9,7 s, kein Traktor schneller als 39,8, 49,7 oder 59,7 km/h |
| B35 | bestanden, automatisch |
| B36 | bestanden: Radtraktor 0,11 s, Raupentraktor 0,21 s. Gemessen ohne andere Last, neben fünf anderen Prüfungen waren es beim Raupentraktor einmal 0,26 s |
| C1 bis C4 | bestanden, automatisch |
| C5 | bestanden mit Version 2.2: 29 Fahrten vor und nach dem Umbau genau gleich |
| C6 | bestanden: alle Klassen, Oberklassen und gezeigten Methoden mit dem Code verglichen |
| C7 | bestanden mit Version 2.3: 29 Fahrten vorher und nachher genau gleich |
| C8 | bestanden: 47 Fahrten nach dem Umbau genau gleich, nach der Korrektur neu gespeichert, dazu 18 Fahrten mit Nutzfahrzeugen |
| C9 | bestanden: alle 65 Fahrten genau gleich, jede Zahl bis auf die letzte Stelle |
| C10 | bestanden: nach beiden Schritten alle 65 Fahrten genau gleich, jede Zahl bis auf die letzte Stelle. Dazu sind 18 Fahrten mit Traktoren neu gespeichert |
| D1 bis D6, D10, D11 | bestanden, automatisch. Die Tabellen zu D5 sind zusätzlich durchgesehen |
| D7 | bestanden, automatisch über die Bedienelemente. Echte Tastatur noch offen (O5) |
| D8, D13 | bestanden mit Version 2.3, mit eingeschalteten Instrumenten und Bordcomputer: Dear PyGui 54 bis 55, Flet 42 bis 44 Bilder pro Sekunde. Im bewegten Bild von Flet sind alle Zahlen lesbar |
| D9 | bestanden mit einer kleinen Abweichung bei G7, siehe [Oberflächen](doku/OBERFLAECHEN.md#gestaltungsregeln-g1-bis-g8) |
| D14 | bestanden, mit Lkw 8x8 und Lkw 8x4, Instrumenten und Bordcomputer: FluentWinUI3 60 Bilder pro Sekunde mit einem und mit vier Bildern, Dear PyGui 48 und Flet 42 mit vier Bildern |
| D15 | bestanden, mit Lkw 8x8 und Lkw 8x4 wie D14, dazu die Momentanpolachse: FluentWinUI3 60 Bilder pro Sekunde mit einem und mit vier Bildern, Dear PyGui 48 und Flet 41 mit vier Bildern |
| D16 | bestanden, mit Fendt 1100 Vario MT und Fendt 1000 Vario, Instrumenten, Bordcomputer und Momentanpolachse: FluentWinUI3 60 Bilder pro Sekunde mit einem und mit vier Bildern, Dear PyGui 44 und Flet 40 bis 42 mit vier Bildern |
| alles auf Windows | offen (O2) |

## 8. Softwaredokumentation

| Dokument | Diagramme |
|---|---|
| [ARCHITEKTUR.md](doku/ARCHITEKTUR.md) | Kontext, Komponenten, Pakete, Verteilung |
| [UML.md](doku/UML.md) | Anwendungsfälle (U1), Klassen (U2 bis U5, U14 bis U16, U19, U22, U24 **(2.6)**), Objekte (U23), Sequenzen (U6 bis U9, U17, U18, U21), Aktivität (U10, U25 **(2.6)**), Zustände (U11 bis U13, U20) |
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
| alle vier Dokumente | 2.6 | freigegeben und gebaut | 02.01.2027 |
| alle vier Dokumente | 2.5 | freigegeben und gebaut | 02.01.2027 |
| alle vier Dokumente | 2.4 | freigegeben am 01.01.2027, gebaut | 02.01.2027 |
| alle vier Dokumente | 2.3 | freigegeben und gebaut | 01.01.2027 |
| alle vier Dokumente | 2.2 | freigegeben und gebaut | 01.01.2027 |

Version 2.6 brauchte **keine neue Bibliothek**. Mit der Freigabe gelten diese zehn Festlegungen:

| Festlegung | Grund | Andere Möglichkeit |
|---|---|---|
| Hersteller und Baureihe stehen im Namen, aber ohne Logo, Hausfarbe und nachgebaute Form | So ist es bestellt. Das Repo ist öffentlich, und die Marke gehört AGCO | neutrale Namen wie „Traktor 300 kW“ |
| Je Baureihe ein Fahrzeug, das stärkste Modell | Neun Einträge bleiben übersichtlich | ein mittleres Modell je Baureihe, oder alle Modelle einzeln |
| Die Traktoren fahren leer und ohne Ballast | Ein Traktor trägt meist keine Ladung auf sich. Für die fünf Größen 200, 300, 900, 1000 und 1100 MT nennt Fendt das Leergewicht, für die übrigen ein Betriebsgewicht mit gängigem Zubehör | mit zulässigem Gesamtgewicht, wie die Lkw |
| Der 1100 Vario MT bekommt ein eigenes Raupenlaufwerk mit vier Auflagestellen je Band | Ein Rad je Ecke würde falsch lenken und bremsen | vereinfacht mit vier großen Rädern |
| Nur feste Straßen, kein Acker | Weicher Boden braucht ein ganz anderes Reifenmodell | eigene spätere Version |
| Die Hinterachse federt nur über die Reifen, die Vorderachse rechnet mit gesperrtem Pendeln | So sind Traktoren gebaut, und so fahren sie auf der Straße | frei pendelnde Vorderachse. Damit kippt ein Traktor leichter |
| Das Getriebe ist stufenlos, im Bordcomputer steht „stufenlos“ | Vario-Getriebe haben keine Gänge | eine gedachte Zahl für den Gang |
| ABS ist beim Start aus | Für Traktoren bis 60 km/h ist es laut Branchenverband nicht vorgeschrieben | ABS an, wie bei allen anderen Fahrzeugen |
| Der Spurwechsel ist doppelt so lang wie beim Pkw, und Traktoren halten dabei ihr Tempo | Auf der kurzen Strecke kommt mit 40 km/h keiner durch, und ohne Gas bliebe der Raupentraktor stehen | Spurwechsel für Traktoren sperren |
| Die Momentanpolachse läuft hinter der Hinterachse mit gleicher Neigung weiter, rechnerisch unter die Straße | Es gilt dieselbe Regel wie bei allen Fahrzeugen | ab der Hinterachse waagerecht auf Straßenhöhe |

Version 2.5 brauchte **keine neue Bibliothek**. Mit der Freigabe gelten diese fünf Festlegungen:

| Festlegung | Grund | Andere Möglichkeit |
|---|---|---|
| Bei drei und vier Achsen verbindet die Linie jeden Momentanpol, mit leichten Knicken | So ist es verlangt, und jeder Punkt stimmt genau | eine einzige Gerade. Sie ginge bis zu 4 cm an den Punkten vorbei |
| Der Aufbau dreht sich im Bild um die Momentanpolachse statt um den Schwerpunkt | Sonst passen rote Achse und Bewegung nicht zusammen | Drehung um den Schwerpunkt behalten |
| Die Achse liegt über Karosserie und Pfeilen, im Cockpit fehlt sie | Nur so ist der Überstand von 1 m immer zu sehen | Karosserie und Pfeile dürfen sie verdecken |
| Beim Start ist sie aus, Taste M schaltet sie um | wie beim Bordcomputer, das Bild bleibt übersichtlich | beim Start an |
| Nur Fahrt A zeigt ihre Achse | wie bei den Kraftpfeilen, zwei rote Linien wären schwer zu unterscheiden | Achsen beider Fahrten |

Version 2.4 brauchte **keine neue Bibliothek**. Mit der Freigabe gelten diese sechs Festlegungen, der 8x6 ist dabei ausdrücklich bestätigt:

| Festlegung | Grund | Andere Möglichkeit |
|---|---|---|
| „Lkw 2x4“ ist der 4x2, „Lkw 6x8“ ist der 8x6 | übliche Schreibweise, beide Angaben waren gleich vertauscht | „6x8“ als 6x6 mit 26 t |
| Die Lastverlagerung ist für alle Fahrzeuge korrigiert, auch für Pkw | Der frühere Wert war falsch | nur bei Transporter und Lkw. Dann wären die Pkw falsch geblieben |
| Alle Nutzfahrzeuge sind voll beladen | Die Klassen heißen nach dem Gesamtgewicht, und beladen sind sie am anspruchsvollsten | zusätzlich leere Fahrzeuge in der Liste |
| Die Antriebsformel eines Lkw ist fest | Sie steht im Namen und hängt an Achsen und Gewicht | Regler für die angetriebenen Achsen |
| Lkw fahren den Spurwechsel auf einer 2,5-mal so langen Strecke | Für Lkw gibt es keine passende Norm, die Pkw-Strecke ist zu kurz | Spurwechsel für Lkw sperren |
| Kippen gilt, wenn alle Räder einer Seite 200 ms in der Luft sind | Bei 50 ms gibt es nach der Korrektur Fehlalarme | 50 ms beibehalten |

Zu Version 2.3 gehörten diese vier Festlegungen. Auch sie brauchte keine neue Bibliothek.

| Festlegung | Grund | Andere Möglichkeit |
|---|---|---|
| Elektroautos sind drei eigene Fahrzeuge in der Liste | Batterie, Gewicht und Schwerpunkt ändern sich mit | Umschalter „Verbrenner oder Elektro“ bei gleichem Gewicht, das wäre unrealistisch |
| Der Gang bestimmt nur die angezeigte Drehzahl | Alle bisherigen Ergebnisse bleiben gleich | Getriebe mit Zugkraft je Gang. Kreisfahrt und freies Fahren ergäben dann andere Werte |
| Rekuperation startet mit 0,8 m/s² und ist einstellbar | entspricht einer schwachen Stufe, der Spurwechsel bleibt fahrbar | stärkerer Startwert |
| Instrumente beim Start an, Bordcomputer aus | Das Bild bleibt übersichtlich | beides an oder beides aus |

Zu Version 2.2 gehörte die Wahl der Oberflächen:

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
