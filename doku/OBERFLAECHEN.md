# Oberflächen: drei Varianten im Vergleich

Version 2.6 vom 02.01.2027, **freigegeben und gebaut**. Neu sind die [Traktoren](#traktoren). Gehört zu [SPEC.md](../SPEC.md) (M20 und M21) und [ARCHITEKTUR.md](ARCHITEKTUR.md).

Dieses Dokument zeigt die drei fertigen Oberflächen und hilft bei der Wahl.

## Ergebnis

Alle drei Varianten können dasselbe und liefern dieselben Zahlen. **FluentWinUI3 ist der Standard.**

- **FluentWinUI3** zeigt die 3D-Szene direkt, ist am schnellsten und braucht keine zusätzliche Bibliothek.
- **Dear PyGui** ist fast genauso flüssig und braucht nur ein kleines zusätzliches Paket. Es sieht eher nach Werkzeug aus.
- **Flet** sieht ebenfalls modern aus. Bewegte 3D-Bilder sind halb so fein, und es bringt 17 Pakete und ein Zusatzprogramm mit.

| Variante | Startbefehl |
|---|---|
| FluentWinUI3 | `python main.py` |
| Dear PyGui | `python main.py --oberflaeche dearpygui` |
| Flet | `python main.py --oberflaeche flet` |

Wie man die Pakete installiert, steht in der [README](../README.md#installieren).

## Was die Bilder zeigen

Die Bilder sind Fotos der fertigen Programme. Alle zeigen dieselbe Fahrt: doppelter Spurwechsel mit 50 km/h nach 2,35 s. Blau ist die Limousine mit Verbrennungsmotor (Fahrt A), orange die Limousine BEV mit Elektromotor (Fahrt B). Jede Variante gibt es hell und dunkel.

## Variante 1: FluentWinUI3

Der Stil folgt der Gestaltung von Windows 11. Er gehört zu Qt und läuft auf Windows und Mac.

![Variante FluentWinUI3 mit hellem Farbschema](bilder/oberflaeche_fluent_hell.png)

Dieselbe Oberfläche im dunklen Farbschema:

![Variante FluentWinUI3 mit dunklem Farbschema](bilder/oberflaeche_fluent_dunkel.png)

- Die Symbole kommen vom Betriebssystem. Eigene Bilddateien sind nicht nötig.
- Die Kamera wird direkt im Bild gewählt.

## Variante 2: Flet

Flet beschreibt die Oberfläche in Python und zeichnet sie mit Flutter von Google. Das Aussehen folgt Material 3.

![Variante Flet mit hellem Farbschema](bilder/oberflaeche_flet.png)

- Flet kann selbst kein 3D. Die Bilder zeichnet Qt ohne sichtbares Fenster und reicht sie weiter.
- Bewegte Bilder sind halb so fein. Steht das Bild still, wird es nach 0,25 s scharf.
- Die Diagramme sind auf der eingebauten Zeichenfläche gezeichnet. Fertige Diagramme gibt es nur in einem weiteren Zusatzpaket.
- **Nur der allererste Start braucht Internet.** Dann lädt das Programm das Anzeigeprogramm von Flet (59 MB) und vergleicht es mit einer festen Prüfsumme. Danach läuft alles ohne Internet.
- Flet ändert seine Befehle häufig. Die Version ist deshalb fest eingetragen.

## Variante 3: Dear PyGui

Dear PyGui ist für technische Werkzeuge gemacht. Die Grafikkarte zeichnet das ganze Fenster bei jedem Bild neu.

![Variante Dear PyGui mit dunklem Farbschema](bilder/oberflaeche_dearpygui.png)

- Auch hier zeichnet Qt die 3D-Szene und reicht die Bilder weiter, immer in voller Auflösung.
- Diagramme mit Zoom und Ablesen sind schon eingebaut.
- Die Kameras stehen in einer Zeile über den Bildern.
- Das Fenster zum Öffnen von Dateien gehört zu Dear PyGui. Seine Knöpfe sind englisch beschriftet.
- War das Fenster minimiert, zeichnet es manchmal erst weiter, wenn sich die Maus bewegt. Rechnen und Speichern laufen trotzdem durch.

## Vergleich

Gemessen mit den fertigen Programmen auf dem Mac des Auftraggebers mit Apple M1. Gezeigt wurden vier Bilder mit zwei Autos.

| | FluentWinUI3 | Flet | Dear PyGui |
|---|---|---|---|
| 3D-Bilder pro Sekunde | **60** | 42 bis 44, halb so fein | **54 bis 55** |
| dasselbe in voller Auflösung | 60 | 17 ¹ | 54 bis 55 |
| 3D-Bilder pro Sekunde mit zwei Lkw **(2.4)** ² | **60** | 42, halb so fein | **48** |
| 3D-Bilder pro Sekunde mit zwei Traktoren **(2.6)** ³ | **60** | 40 bis 42, halb so fein | **44** |
| Arbeitsspeicher ¹ | rund 0,65 GB | rund 0,7 GB | rund 0,75 GB |
| Neue Pakete | **keine** | 17 | 1 |
| Zusätzlicher Platz | **keiner** | 151 MB Zusatzprogramm und rund 6 MB | rund 8 MB |
| Lizenz der neuen Teile | – | Apache-2.0, MIT, BSD, MPL-2.0, PSF | MIT |
| Ohne Internet | ja | ja, nach dem ersten Start | ja |
| 3D-Szene | direkt im Fenster | als Bilder aus zweitem Prozess | als Bilder aus zweitem Prozess |
| Dateien öffnen | Fenster des Systems | Fenster des Systems | eigenes, einfaches Fenster |
| Hell und dunkel | eingebaut | eingebaut | selbst festgelegt |
| Windows | noch nicht getestet | noch nicht getestet | noch nicht getestet |

¹ gemessen mit Version 2.2, seitdem nicht wiederholt. Die Messwerte ohne Fußnote stammen aus Version 2.3.

² gemessen mit Version 2.4, mit dem Lkw 8x8 und dem Lkw 8x4.

³ gemessen mit Version 2.6, mit dem Raupentraktor Fendt 1100 Vario MT und dem Fendt 1000 Vario, dazu mit Momentanpolachse.

**Zu den Messwerten:** Instrumente und Bordcomputer waren eingeschaltet. Ohne sie ist die Bildrate gleich. Jeder Wert stammt aus 3 bis 5 s Wiedergabe mit sichtbarem Fenster. „Volle Auflösung“ sind bei Flet und Dear PyGui rund 2200 x 700 Bildpunkte für alle vier Bilder zusammen, bei FluentWinUI3 ein Fenster mit 1920 x 1080. Beim Arbeitsspeicher sind alle beteiligten Prozesse zusammengezählt. Die Werte gelten nur für diesen Mac.

**Warum Flet langsamer ist:** Jedes Bild wird vom Programm an das getrennte Anzeigeprogramm geschickt. In voller Auflösung sind das rund 6 MB je Bild.

## Gleich in allen Varianten

- Rechenkern, Manöver, Kameras und Messgrößen sind dieselben. Dieselbe Fahrt ergibt überall dieselben Zahlen, die CSV-Dateien sind Byte für Byte gleich (Prüfung D6).
- CSV, PNG und MP4 entstehen immer auf demselben Weg, ohne das Fenster abzufotografieren.
- Aufteilung, Farben der Fahrten, Tasten und Texte sind gleich.
- Fahrt A ist durchgezogen, Fahrt B gestrichelt.

Wie das technisch geht, zeigen die Diagramme [U16](UML.md#u16-klassen-der-austauschbaren-oberflächen), [U17](UML.md#u17-start-und-wahl-der-oberfläche) und [U18](UML.md#u18-3d-bild-in-flet-und-dear-pygui).

## Instrumente und Bordcomputer

Alle drei Oberflächen zeigen sie gleich, weil sie zur 3D-Szene gehören. Beide Bilder zeigen den Spurwechsel nach 2,6 s, der Fuß ist vom Gas. Das Elektroauto lädt mit 19 kW, der Zeiger steht im grünen Bereich.

**Ein großes Bild:**

![Ein großes 3D-Bild, links unten Tacho und Drehzahlmesser in Blau, rechts unten Tacho und Leistungsanzeige in Orange, darüber je ein Bordcomputer](bilder/instrumente_ein_bild.png)

**Vier Bilder:**

![Vier 3D-Bilder, oben die Instrumente beider Fahrten, unten die Bordcomputer](bilder/instrumente_vier_bilder.png)

- Der Zeiger ist für den schnellen Blick da, die Zahl darunter für den genauen Wert.
- Der Rand zeigt, zu welcher Fahrt das Instrument gehört: Blau ist Fahrt A, Orange ist Fahrt B.
- Der Bordcomputer ist hier eingeschaltet. Beim Start ist er aus.
- Ist ein Bild sehr klein, stehen dort Zahlen statt Zeiger. So bleibt das Auto sichtbar.
- Genaue Regeln für Skalen, Platz und Tasten stehen in der [SPEC, Abschnitt 5](../SPEC.md#instrumente-und-bordcomputer).

## Transporter und Lkw

Auch die zehn Nutzfahrzeuge sehen in allen drei Oberflächen gleich aus. Hier sechs davon beim Bremsen:

![Sechs 3D-Bilder: Kleintransporter, Leicht-Lkw, Lkw 4x2 und 6x2 mit Koffer, Lkw 6x4 und 8x8 mit Kippmulde, an jedem Rad Kraftpfeile](bilder/nutzfahrzeuge.png)

In der Bedienung ändert sich je nach gewähltem Fahrzeug:

| Stelle im Fenster | Pkw | Transporter | Lkw |
|---|---|---|---|
| Fahrzeugdaten | Grenzen für Pkw | eigene Grenzen, zum Beispiel 2200 bis 3500 kg | eigene Grenzen je Fahrzeug |
| Antriebsart | wählbar | wählbar | fehlt, sie steht im Namen |
| Manöver | Startwerte für Pkw | eigene Startwerte | eigene Startwerte, höchstens 90 km/h |
| Liste der Diagramme | ein Eintrag „Radlasten“ | wie Pkw | bei drei und vier Achsen zwei Einträge: Achse 1 und 2, Achse 3 und 4 |
| Tacho | bis 260 km/h | bis 260 km/h | bis 120 km/h |

## Momentanpolachse

Die rote Achse gehört zur 3D-Szene und sieht deshalb in allen drei Oberflächen gleich aus. Jede Oberfläche hat unter „Anzeigen“ den Schalter „Momentanpolachse“, direkt nach „Bordcomputer“. Die Taste M schaltet sie ebenfalls um. Beim Start ist sie aus.

![Vier 3D-Bilder einer Limousine in der Linkskurve. Eine rote Linie läuft knapp über der Straße längs durch das Auto und ragt vorn und hinten heraus](bilder/momentanpolachse_limousine.png)

Genaue Regeln stehen in der [SPEC, Abschnitt 5](../SPEC.md#momentanpolachse-25).

## Traktoren

Die neun Traktoren sehen in allen drei Oberflächen gleich aus. Neue Knöpfe oder Schalter gibt es nicht, nur mehr Einträge in der Fahrzeugliste. Hier fährt der Raupentraktor Fendt 1100 Vario MT als Fahrt A neben dem Fendt 900 Vario als Fahrt B im Kreis:

![Programmfenster mit dem blauen Raupentraktor und dem durchsichtigen, orangefarbenen Radtraktor in vier Ansichten, in beiden Bordcomputern steht „stufenlos“](bilder/traktoren_fenster.png)

Alle neun beim Bremsen:

![Neun 3D-Bilder: acht Radtraktoren und ein Raupentraktor, an jedem Rad Kraftpfeile](bilder/traktoren.png)

Je nach Traktor ändert sich:

| Stelle im Fenster | Radtraktor | Raupentraktor |
|---|---|---|
| Fahrzeugdaten | eigene Grenzen je Fahrzeug, keine Regler für Federn, Dämpfer und Stabilisator hinten | zusätzlich kein Stabilisator vorn |
| Antriebsart | fehlt, immer alle Räder | fehlt |
| Manöver | eigene Startwerte, höchstens 40, 50 oder 60 km/h, ABS beim Start aus | eigene Startwerte, höchstens 40 km/h, ABS beim Start aus |
| Liste der Diagramme | wie Pkw | zwei Einträge: Achse 1 und 2, Achse 3 und 4 |
| Tacho | bis 80 km/h | bis 80 km/h |
| Bordcomputer | „stufenlos“ statt des Gangs | „stufenlos“ statt des Gangs |

## Gestaltungsregeln G1 bis G8

Die Regeln stehen in der [SPEC](../SPEC.md#gestaltung). So sind sie geprüft (D9):

| Regel | Ergebnis |
|---|---|
| G1 Hell und dunkel | Schalter in allen Varianten, auf Fotos verglichen |
| G2 Lesbar | Kontrast für beide Farbschemas nachgerechnet, kleinste Schrift 11 Punkt |
| G3, G4 Karten, ein Hauptknopf | auf Fotos verglichen |
| G5 Symbole mit Text | jeder Knopf hat Text oder Hinweis. Dear PyGui kommt ohne Symbole aus |
| G6 Scharf | volle Auflösung, mit der genannten Ausnahme bei Flet |
| G7 Kleines Fenster | bei 1100 x 700 Punkt ist alles erreichbar. Kleine Abweichung: Im Bild oben links verdeckt die Legende dann ein kleines Stück vom Autodach, mit eingeschalteter Momentanpolachse etwas mehr |
| G8 Gleiche Farben | alle Farben stehen an einer Stelle in `steuerung/gestaltung.py` |

## Noch offen

- Freies Fahren mit der echten Tastatur in Flet und Dear PyGui. Geprüft ist es bisher mit nachgestellten Tastendrücken.
- Windows, in allen drei Varianten.

## Quellen

- [Stil FluentWinUI3 in der Dokumentation von Qt 6.12](https://doc.qt.io/qt-6.12/qtquickcontrols-fluentwinui3.html)
- [RawImage in der Dokumentation von Flet](https://flet.dev/docs/controls/rawimage)
- [Flet-Programme starten](https://flet.dev/docs/getting-started/running-app)
- Pakete und Lizenzen: [flet](https://pypi.org/project/flet/), [dearpygui](https://pypi.org/project/dearpygui/)
