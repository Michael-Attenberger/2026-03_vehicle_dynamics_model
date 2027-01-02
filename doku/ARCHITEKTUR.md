# Softwarearchitektur: Fahrdynamik-Modell

Version 2.6 vom 02.01.2027, **freigegeben und gebaut**. Gehört zu [SPEC.md](../SPEC.md). Klassen und Abläufe stehen in [UML.md](UML.md), Bilder der Oberflächen in [OBERFLAECHEN.md](OBERFLAECHEN.md).

Dieses Dokument richtet sich an alle, die das Programm freigeben, bauen oder später ändern. Die Gliederung folgt der verbreiteten Vorlage arc42.

Beschrieben ist das **fertige Programm 2.6**. Was mit Version 2.6 dazukam, ist mit **(2.6)** gekennzeichnet und steht in [Abschnitt 16](#16-änderungen-in-version-26). Was mit Version 2.5 dazukam, ist mit **(2.5)** gekennzeichnet und steht in [Abschnitt 15](#15-änderungen-in-version-25). Was mit Version 2.4 dazukam, ist mit **(2.4)** gekennzeichnet und steht in [Abschnitt 14](#14-änderungen-in-version-24). Was mit Version 2.3 dazukam, ist mit **(2.3)** gekennzeichnet und steht in [Abschnitt 13](#13-änderungen-in-version-23). Was sich gegenüber der ersten Fassung vom 31.12.2026 geändert hat, zeigt [Abschnitt 12](#12-umbau-des-vorhandenen-programms).

## 1. Ziele

Die Architektur soll vor allem diese sieben Ziele erreichen. Bei einem Konflikt gewinnt das Ziel mit der kleineren Nummer.

| Nr. | Ziel | So wird es erreicht | Anforderung |
|---|---|---|---|
| 1 | **Richtig rechnen** | Der Rechenkern läuft ohne Fenster und wird automatisch geprüft, auch gegen ein zweites Rechenverfahren. | Q1 |
| 2 | **Wiederholbar** | Eine Fahrt ist durch ihren Auftrag vollständig festgelegt. Zufall und Uhrzeit spielen keine Rolle. | Q2 |
| 3 | **Verständlich zeigen** | Alle Bilder, Pfeile und Diagramme lesen dieselben Messwerte zum selben Zeitpunkt. | Q3 |
| 4 | **Flüssig** | Feste Manöver werden vorab berechnet. Ist der Computer zu langsam, sinkt zuerst die Bildqualität. | Q4, Q5 |
| 5 | **Einfach und sicher** | Ein Computer, Standardmodule zuerst, wenige genehmigte Bibliotheken, kein Internet. | Q6, Q7, Q8, Q11 |
| 6 | **Objektorientiert und erweiterbar** | Jeder Fachbegriff ist eine Klasse. Ein neues Manöver oder eine neue Kamera ist eine neue Unterklasse. | Q9 |
| 7 | **Modular** | Jedes Modul hat eine Aufgabe und eine feste Schnittstelle. Die Oberfläche lässt sich austauschen, ohne den Rest zu ändern. | Q10, M21 |

## 2. Vorgaben

- **Sprachen:** nur Python, Qt und R. QML gehört zu Qt. R wird nicht gebraucht, die CSV-Dateien lassen sich aber in R öffnen.
- **Programmierweise:** objektorientiert und modular. Die Regeln OO1 bis OO7 und MO1 bis MO7 stehen in der [SPEC, Abschnitt 6](../SPEC.md#objektorientierte-programmierung).
- **Standardmodule:** Sie haben Vorrang vor eigenem Code (Regeln SM1 bis SM4). Die [SPEC](../SPEC.md#standardmodule) nennt für jede Aufgabe das Modul.
- **Bibliotheken:** PySide6, NumPy und SciPy. Dazu Flet und Dear PyGui, jeweils nur für ihre Variante. Jede weitere braucht eine Genehmigung des Auftraggebers.
- **Oberfläche:** modern, in drei Varianten (M20, M21).
- **Passwörter und Schlüssel** stehen in keiner Datei. Das Programm braucht keine.
- **Betriebssysteme:** Mac mit Apple-Chip, Windows 10 und 11.

## 3. Kontext

Das Programm steht für sich allein. Es spricht nur mit dem Nutzer und mit Dateien auf demselben Computer.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 320}}}%%
flowchart LR
    V["«Akteur»<br/><b>Vorführer</b>"]
    Z["«Akteur»<br/><b>Zuschauer</b>"]
    P["«system»<br/><b>Fahrdynamik-Modell</b>"]
    F[("Fahrzeugdaten<br/>JSON")]
    E[("Ergebnisse<br/>CSV, JSON, PNG, MP4")]
    X["«extern»<br/>Excel, R, PowerPoint"]

    V <-- "Eingaben, Animation,<br/>Diagramme" --> P
    P -- "Animation am Beamer" --> Z
    F <-- "lesen, eigene<br/>Fahrzeuge sichern" --> P
    P <-- "speichern,<br/>Fahrt laden" --> E
    E -. "Nutzer öffnet Dateien" .-> X
```

## 4. Lösungsidee

1. **Rechnen und Zeigen sind getrennt.** Das Modell liefert Messwerte. Die Oberfläche zeigt sie und rechnet nicht selbst.
2. **Ein Auftrag beschreibt die Fahrt.** Er enthält Fahrzeug, Fahrbahn, Manöver und Eingaben. Berechnen, Vergleichen, Speichern und Wiederholen benutzen alle denselben Auftrag.
3. **Eine Welt, viele Kameras.** Es gibt die 3D-Szene nur einmal. Jedes Bild ist eine weitere Kamera in dieser Szene.
4. **Objekte wie in der Wirklichkeit.** Ein Auto hat Räder, ein Rad hat einen Reifen, ein Manöver hat Fahrer und Strecke. Genau so sind die Klassen aufgebaut.
5. **Die Oberfläche ist austauschbar.** Steuerung und Modell wissen nicht, welche Oberfläche läuft. FluentWinUI3, Flet und Dear PyGui sitzen auf derselben Schnittstelle.
6. **3D zeichnet immer Qt.** In FluentWinUI3 direkt im Fenster, für die anderen Varianten und den Export ohne Fenster in einem zweiten Prozess.

## 5. Bausteine

### Komponentendiagramm

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 320}}}%%
flowchart TB
    subgraph Zeigen["Schicht 1: Zeigen, eine Variante wird gewählt"]
        direction LR
        FL["«component»<br/><b>FluentWinUI3</b><br/>QML"]
        FT["«component»<br/><b>Flet</b>"]
        DP["«component»<br/><b>Dear PyGui</b>"]
    end
    SZ["«component»<br/><b>3D-Szene</b><br/>Szene, Bildprozess,<br/>PNG und MP4"]
    subgraph Steuern["Schicht 2: Steuern, ohne Qt"]
        ST["«component»<br/><b>Steuerung</b><br/>Einstellungen, Fahrten,<br/>Wiedergabe, Export, Kameras,<br/>Messgrößen, Tastatur"]
        IF["«interface»<br/>Oberflaeche, Bildquelle,<br/>Aufnahme"]
    end
    subgraph Fachlich["Schicht 3: Fahrten und Dateien"]
        MA["«component»<br/><b>Manöver</b><br/>Auftrag, Lauf, Manöver,<br/>Fahrer, Strecke, Tasten"]
        AU["«component»<br/><b>Ausgabe</b><br/>Dateinamen, CSV, JSON"]
    end
    subgraph Kern["Schicht 4: Rechnen"]
        MO["«component»<br/><b>Rechenkern</b><br/>Fahrzeug, Reifen, Bewegung,<br/>Rechenverfahren"]
    end

    FL -- "takt(), Eingaben" --> ST
    FT -- "takt(), Eingaben" --> ST
    DP -- "takt(), Eingaben" --> ST
    FL -- "3D direkt im Fenster" --> SZ
    FT -. "fertige Bilder" .-> IF
    DP -. "fertige Bilder" .-> IF
    SZ -. "erfüllt Bildquelle<br/>und Aufnahme" .-> IF
    ST --> MA
    ST --> AU
    ST --> MO
    AU --> MA
    MA --> MO
    AU --> MO
```

| Modul | Ordner | Aufgabe | Bietet an | Qt |
|---|---|---|---|---|
| Rechenkern | `modell/` | bewegt das Auto in Schritten von 1 ms | `Simulation`, `Fahrzeugkatalog`, `Fahrbahn`, `Startzustand`, `Aufzeichnung`, `Eingaben` | nein |
| Manöver | `manoever/` | regelt Start, Ablauf und Ende einer Fahrt | `Auftrag`, `Lauf`, `Manoever`, `Manoeverkatalog`, `Tasten` | nein |
| Ausgabe | `ausgabe/` | schreibt Messwerte und Einstellungen, überschreibt nie | `Ergebnisordner`, `CsvSchreiber` | nein |
| Steuerung | `steuerung/` | verbindet Eingaben, Fahrten, Wiedergabe und Export | `Steuerung`, `Bildzustand`, `Ereignis`, `Gestaltung` und die drei Schnittstellen `Oberflaeche`, `Bildquelle`, `Aufnahme` | nein |
| 3D-Szene | `szene/` | zeichnet Autos, Strecke, Kräfte, Instrumente **(2.3)** und Diagramm-PNG, schreibt Videos | `Bildprozess`, `SzenenBruecke`, `DiagrammBruecke`, QML-Bausteine `Bildwand` und `Diagramm` | ja |
| FluentWinUI3 | `oberflaechen/fluent/` | Fenster im Stil von Windows 11 | `FluentOberflaeche` | ja |
| Flet | `oberflaechen/flet_app/` | Fenster mit Flet | `FletOberflaeche` | nein |
| Dear PyGui | `oberflaechen/dearpygui_app/` | Fenster mit Dear PyGui | `DearPyGuiOberflaeche` | nein |

### Paketdiagramm

Ein Pfeil bedeutet „benutzt“. Pfeile zeigen nur nach unten. So gibt es keine Kreise, und jedes Modul lässt sich ohne die Module darüber prüfen.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 320}}}%%
flowchart TB
    main["«package»<br/>main.py"]
    fl["«package»<br/>oberflaechen/fluent"]
    ft["«package»<br/>oberflaechen/flet_app"]
    dp["«package»<br/>oberflaechen/dearpygui_app"]
    sz["«package»<br/>szene"]
    st["«package»<br/>steuerung"]
    au["«package»<br/>ausgabe"]
    ma["«package»<br/>manoever"]
    mo["«package»<br/>modell"]
    py["«library»<br/>PySide6"]
    lf["«library»<br/>Flet"]
    ld["«library»<br/>Dear PyGui"]

    main -. "lädt eine davon" .-> fl
    main -.-> ft
    main -.-> dp
    main --> sz
    fl --> sz
    fl --> st
    ft --> st
    dp --> st
    sz --> st
    st --> ma
    st --> au
    st --> mo
    ma --> mo
    au --> ma
    au --> mo

    fl --> py
    sz --> py
    ft --> lf
    dp --> ld
```

Zur besseren Übersicht fehlen NumPy (in fast allen Modulen), SciPy (nur in `modell/` und den Tests), die Tests und der direkte Weg von `main.py` zu `steuerung`.

### Erlaubte Importe

Diese Tabelle prüft D1 automatisch. Was nicht darin steht, ist verboten. Die Standardbibliothek von Python ist überall erlaubt.

| Modul | darf aus dem Programm benutzen | darf an Bibliotheken benutzen |
|---|---|---|
| `modell/` | – | NumPy, SciPy |
| `manoever/` | `modell` | NumPy |
| `ausgabe/` | `modell`, `manoever` | NumPy |
| `steuerung/` | `modell`, `manoever`, `ausgabe` | NumPy |
| `szene/` | `steuerung` | PySide6, NumPy |
| `oberflaechen/fluent/` | `steuerung`, `szene` | PySide6 |
| `oberflaechen/flet_app/` | `steuerung` | Flet (`flet`, `flet_desktop`) |
| `oberflaechen/dearpygui_app/` | `steuerung` | Dear PyGui, NumPy |
| `oberflaechen/katalog.py` | `steuerung`, lädt die Varianten nur über ihren Namen | – |
| `main.py` | `steuerung`, `szene`, `oberflaechen` | – |

### Klassen je Baustein

| Baustein | Oberklassen («abstract») | Weitere Klassen | Diagramm |
|---|---|---|---|
| Rechenkern | – | `Simulation`, `Fahrzeugmodell`, `RungeKutta4`, `Rad`, `Reifen`, `Lenkung`, `Antrieb`, `Bremse`, `AbsRegler`, `Startzustand`, `Aufzeichnung`, `Fahrbahn`, `Fahrzeug`, `Fahrzeugkatalog`, `EigenesFahrzeug`, `Stellgroesse`, `Auswahl`. Nur Daten: `Eingaben`, `Stellwerte`, `Fahrzustand`, `Bewegung`, `Radlage`. **(2.3):** `Antrieb` und `Antriebsdaten` werden Oberklassen, dazu `Verbrenner`, `Elektroantrieb`, `Getriebe`, `Batterie`, `Verbrennerdaten`, `Elektrodaten`, `Antriebsstand`. **(2.4):** `Fahrzeugachse`, `Fahrzeugart`, `Zustandsplan`. **(2.6):** `Raupenlaufwerk`, `Variodaten`, und `Getriebe` wird Oberklasse von `Stufengetriebe` und `Variogetriebe` | [U2](UML.md#u2-klassen-des-rechenkerns), [U19](UML.md#u19-klassen-des-antriebs), [U22](UML.md#u22-klassen-des-fahrzeugs-mit-zwei-bis-vier-achsen), [U24](UML.md#u24-klassen-der-traktoren) |
| Manöver | `Manoever`, `Bremsmanoever`, `Fahrer` | `Auftrag`, `Lauf`, `Manoeverkatalog`, `Tasten`, `Tempomat`, `Strecke` und die Unterklassen | [U3](UML.md#u3-klassen-der-manöver), [U15](UML.md#u15-klassen-von-fahrer-und-strecke) |
| Ausgabe | – | `Ergebnisordner`, `CsvSchreiber` | [U4](UML.md#u4-klassen-von-steuerung-und-ausgabe) |
| Steuerung | `Oberflaeche`, `Bildquelle`, `Aufnahme`, `Kamera`, `Messgroesse` | `Steuerung`, `Einstellungen`, `Fahrten`, `Wiedergabe`, `LiveFahrt`, `Export`, `Anzeige`, `Tastatur`, `AutoZustand`, `Ereignis`, `Gestaltung` und die Unterklassen von Kamera und Messgröße. Nur Daten: `Bildzustand`, `Autolage`, `Buehne`, `Spurdaten`, `Kamerabild`, `Kamerastellung`, `Diagrammdaten`, `Diagrammblatt`, `Ablesung`, `Achse`, `Fahrttext`, `Farben`, `Bild`, `Aufnahmestand`. **(2.3):** `Tafel` als Oberklasse von `Verbrennertafel` und `Elektrotafel`, dazu `Instrumentenwerte` und `Zeigerskala` | [U4](UML.md#u4-klassen-von-steuerung-und-ausgabe), [U14](UML.md#u14-klassen-der-kameras-und-diagramme), [U16](UML.md#u16-klassen-der-austauschbaren-oberflächen) |
| 3D-Szene | – | `Bildprozess`, `Bildarbeiter`, `Zeichner`, `Bildspeicher`, `SzenenBruecke`, `AutoBruecke`, `DiagrammBruecke`, `VideoSchreiber`, `Belag`, `Netz` und Unterklassen, dazu eine QML-Datei je Baustein. **(2.3):** `Instrumente.qml`, `Rundinstrument.qml`, `Bordcomputer.qml`. **(2.4):** `Fahrzeugform` als Oberklasse von `Karosserie` und `Nutzfahrzeug`. **(2.5):** `Momentanpolachse.qml`. **(2.6):** `Traktorform` und `Raupenband` | [U5](UML.md#u5-bausteine-der-3d-szene), [U16](UML.md#u16-klassen-der-austauschbaren-oberflächen) |
| Oberflächen | – | `Oberflaechenkatalog`, `Eintrag`, `FluentOberflaeche`, `FluentBruecke`, `FletOberflaeche`, `DearPyGuiOberflaeche`. In Flet und Dear PyGui je eine Klasse pro Teil des Fensters, dazu `Anzeigeprogramm` (Flet) und `Nebentakt` (Dear PyGui) | [U16](UML.md#u16-klassen-der-austauschbaren-oberflächen) |

### Verwendete Muster

| Muster | Wo | Nutzen |
|---|---|---|
| Strategie | `Manoever`, `Fahrer`, `Kamera`, `Messgroesse`, neu `Antrieb` und `Tafel` **(2.3)** | Varianten sind austauschbar. Der Aufrufer muss nicht wissen, welche er benutzt. |
| Zusammensetzen statt vererben | `Simulation`, `Rad`, Manöver mit Fahrer und Strecke | Teile lassen sich einzeln prüfen |
| Fassade | `Steuerung` | Jede Oberfläche kennt nur ein Objekt |
| Beobachter | `Ereignis` | Die Steuerung muss die Oberfläche nicht kennen |
| Adapter | die drei Oberflächen, `FluentBruecke`, `SzenenBruecke` | Fremde Bibliotheken bleiben hinter einer eigenen Klasse |
| Fabrik | `Oberflaechenkatalog`, `Fahrzeugkatalog`, `Manoeverkatalog` | Der Name genügt, um das passende Objekt zu bekommen |
| Erzeuger und Verbraucher | `Bildarbeiter`, `Bildspeicher` | Zeichnen und Anzeigen warten nicht aufeinander |

## 6. Abläufe

| Ablauf | Diagramm |
|---|---|
| Fahrt berechnen und abspielen | [U6](UML.md#u6-fahrt-berechnen-und-abspielen) |
| Freies Fahren | [U7](UML.md#u7-freies-fahren) |
| Video speichern | [U8](UML.md#u8-video-speichern) |
| Fahrt speichern und wiederholen | [U9](UML.md#u9-fahrt-speichern-und-genau-wiederholen) |
| Ein Rechenschritt | [U10](UML.md#u10-ein-rechenschritt) |
| Zustände des Programms | [U11](UML.md#u11-zustände-des-programms) |
| Start und Wahl der Oberfläche | [U17](UML.md#u17-start-und-wahl-der-oberfläche) |
| 3D-Bild in Flet und Dear PyGui | [U18](UML.md#u18-3d-bild-in-flet-und-dear-pygui) |
| Elektroantrieb **(2.3)** | [U20](UML.md#u20-zustände-des-elektroantriebs) |
| Vom Motor zum Zeiger **(2.3)** | [U21](UML.md#u21-vom-motor-zum-zeiger) |

**Zeitbudget beim freien Fahren:** Bei 60 Bildern pro Sekunde bleiben 16,7 ms je Bild. Das Modell braucht auf einem Apple M1 rund 0,09 s Rechenzeit je Sekunde Fahrt, also etwa 1,5 ms je Bild. Der Rest bleibt für das Zeichnen. Ein Lkw mit vier Achsen braucht rund 0,17 s, also etwa 2,9 ms je Bild **(2.4)**.

## 7. Verteilung

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 320}}}%%
flowchart TB
    subgraph Geraet["«device» Mac mit Apple-Chip oder Windows-PC"]
        subgraph Umgebung["«execution environment» Python 3.12 oder neuer, Ordner .venv"]
            PROG["«process»<br/><b>Hauptprozess</b><br/>Rechnen, Steuern, Fenster"]
            BILD["«process»<br/><b>Bildprozess</b><br/>3D ohne Fenster, Video<br/>nur bei Bedarf"]
            LIB["«artifact»<br/>PySide6 6.12, NumPy 2.6, SciPy 1.18<br/>wahlweise Flet 1.2 oder Dear PyGui 2.3"]
        end
        FK["«process»<br/>Anzeigeprogramm von Flet<br/>nur bei Variante Flet"]
        GPU["«device»<br/>Grafikkarte"]
        subgraph Platte["«device» Festplatte, Programmordner"]
            D1[("daten/fahrzeuge.json<br/>nur lesen")]
            D2[("daten/eigene_fahrzeuge.json")]
            D3[("ergebnisse/")]
        end
    end
    PYPI["«extern»<br/>pypi.org"]
    GH["«extern»<br/>github.com"]

    PROG -- "Zustände" --> BILD
    BILD -. "Bilder über<br/>gemeinsamen Speicher" .-> PROG
    PROG --> LIB
    BILD --> LIB
    LIB -- "3D-Bild" --> GPU
    PROG -- "nur Flet" --> FK
    PROG -- "liest" --> D1
    PROG -- "liest und schreibt" --> D2
    PROG -- "CSV, JSON" --> D3
    BILD -- "PNG, MP4" --> D3
    PYPI -. "nur bei der Installation,<br/>mit Prüfsummen" .-> LIB
    GH -. "einmal, mit<br/>fester Prüfsumme" .-> FK
```

Alles läuft auf einem Computer. Der Bildprozess startet in Flet und Dear PyGui sofort, in FluentWinUI3 erst beim ersten Export. Es gibt keinen Server und keine Datenbank. `eigene_fahrzeuge.json` und `ergebnisse/` werden nicht zu GitHub hochgeladen.

## 8. Regeln für alle Bausteine

- **Achsen:** Überall gilt ISO 8855 (x nach vorn, y nach links, z nach oben). Nur die Wurzelknoten der 3D-Szene drehen in die Achsen von Qt.
- **Einheiten:** Innen gelten Meter, Sekunde, Kilogramm, Newton und Radiant. Umgerechnet in km/h, Grad und Prozent wird erst bei Anzeige und Ausgabe.
- **Räder:** Die Reihenfolge ist immer vorn links, vorn rechts, hinten links, hinten rechts. Allgemein gilt: Achse für Achse von vorn nach hinten, immer links vor rechts. Das passt zu zwei, drei und vier Achsen. **(2.4)**
- **Auflagestellen sind Räder (2.6):** Das Band des Raupentraktors drückt an vier Stellen auf die Straße. Für Rechenkern, Steuerung und Ausgabe ist jede Stelle ein Rad auf einer von vier Achsen. Nur `Raupenlaufwerk` und `Raupenband` wissen, dass ein Band darüberläuft.
- **Nirgends eine feste Vier (2.4):** Wie viele Räder ein Fahrzeug hat, sagt nur das `Fahrzeug`. Steuerung, 3D-Szene und Ausgabe zählen nicht selbst.
- **Zeit:** Die Fahrt kennt nur ihre eigene Zeit. Die Uhr des Computers bestimmt nur, wann ein Bild gezeigt wird.
- **Ein Takt:** Die Oberfläche ruft bei jedem Bild `steuerung.takt(dt)` auf. Beim Rechnen und Speichern läuft der Takt auch bei minimiertem Fenster weiter ([U8](UML.md#u8-video-speichern)). Lange Berechnungen werden in Stücke geteilt. Es gibt nur einen einzigen zusätzlichen Thread, den `Nebentakt` in Dear PyGui. Eine Sperre sorgt dafür, dass er nie gleichzeitig mit dem Hauptprogramm arbeitet.
- **Nur Daten wandern zwischen Prozessen:** Der Bildprozess bekommt unveränderliche `Bildzustand`-Objekte und gibt Bilder zurück. Er rechnet keine Fahrt.
- **Gestaltung an einer Stelle:** Farben für Fahrten, Räder und Kräfte sowie Texte und Tasten stehen in `steuerung/gestaltung.py`. Alle Varianten lesen sie dort. Der Hilfetext liegt als Markdown-Datei in `daten/`.
- **Protokoll:** Technische Fehler schreibt das Programm mit `logging` in die Datei `ergebnisse/protokoll.log` auf dem eigenen Computer. Persönliche Daten stehen dort nicht.
- **Fehler:** Das Modell meldet unmögliche Werte als `ValueError` mit einem fertigen deutschen Satz. Die Steuerung zeigt ihn an. Das Programm läuft weiter.
- **Dateien:** Vorhandene Ergebnisse werden nie überschrieben. Geladene Dateien gelten als unsicher: Größe, Aufbau und jeder Wert werden geprüft, es wird nichts daraus ausgeführt.
- **Langsamer Computer:** Zuerst fallen die Schatten weg, dann die Kantenglättung. Die Berechnung bleibt gleich.

## 9. Entscheidungen

| Nr. | Entscheidung | Grund | Verworfen | Folge |
|---|---|---|---|---|
| E1 | Rechenkern ohne Qt | lässt sich ohne Fenster prüfen | Modell und Anzeige gemischt | etwas mehr Umrechnung in der Steuerung |
| E2 | Runge-Kutta 4. Ordnung, fester Schritt 1 ms, reines Python | gleiche Werte bei jeder Wiederholung, auch live nutzbar | Löser mit wechselnder Schrittweite aus SciPy. Er dient nur zur Kontrolle im Test. | rund 0,09 s Rechenzeit je Sekunde Fahrt |
| E3 | Feste Manöver erst berechnen, dann abspielen | Zeitlupe, Zurückspringen und Vergleich werden möglich | Rechnen während der Anzeige | kurze Wartezeit vor dem Abspielen |
| E4 | Beim Laden neu rechnen, nicht nur Messwerte laden | kleine Datei, auch mit anderem Fahrzeug wiederholbar | Messwerte aus der CSV-Datei zurücklesen | Ändert sich das Modell, ändern sich auch alte Fahrten. Die alte CSV-Datei bleibt als Vergleich. |
| E5 | Eine 3D-Welt für alle Kameras | alle Bilder zeigen sicher denselben Zeitpunkt, weniger Speicher | eine eigene Szene je Bild | Was eine Kamera nicht zeigen soll, braucht eine eigene Ebene (Kraftpfeile). |
| E6 | Nur ein Objekt `Steuerung` zwischen Oberfläche und Programm, dahinter sieben Teilobjekte | klare Grenze, und jede Klasse hat nur eine Aufgabe | eine große Klasse für alles, wie in der ersten Fassung (676 Zeilen) | Eine Oberfläche schreibt zum Beispiel `steuerung.wiedergabe.zeit` |
| E7 | Kein Hintergrund-Thread für das Rechnen | keine Fehler durch gleichzeitigen Zugriff. Reines Python würde durch Threads nicht schneller. | Rechnen im Hintergrund-Thread | Berechnung muss in Stücken laufen |
| E8 | Von PySide6 nur die nötigen Teile | kein eingebauter Browser, weniger Speicher und Angriffsfläche | Sammelpaket PySide6 | drei Einträge statt einem in `requirements.txt` |
| E9 | Dateien statt Datenbank | wenige Daten, für Menschen lesbar, öffnet in Excel und R | SQLite | keine Suche über viele Fahrten |
| E10 | Manöver, Fahrer, Kameras und Messgrößen als Unterklassen | Erweitern, ohne vorhandene Klassen zu ändern | Funktionen und Tabellen, die nach dem Namen des Manövers unterscheiden | mehr, aber kleinere Klassen |
| E11 | Räder und Reifen sind Objekte, der Bewegungszustand bleibt eine gemeinsame Zahlenreihe in `Simulation` | Das Rechenverfahren braucht alle Werte gleichzeitig | Jedes Rad speichert seinen Zustand selbst. Das wäre langsamer und fehleranfälliger. | `Rad` rechnet, merkt sich aber keine Bewegung |
| E12 | Steuerung ohne Qt | Nur so passt sie zu Flet und Dear PyGui | Steuerung mit Qt-Signalen wie bisher, Brücke in jeder Variante | eigene kleine Klasse `Ereignis`, eine Brücke für QML |
| E13 | Qt zeichnet die 3D-Szene für alle Varianten | eine Szene, überall gleiches Bild | 3D für jede Oberfläche neu bauen. Flet hat kein 3D, Dear PyGui nur einfache Zeichenbefehle. | PySide6 ist immer nötig |
| E14 | Bilder in einem zweiten Prozess zeichnen und über gemeinsamen Speicher übergeben | 59 Bilder pro Sekunde kommen in voller Auflösung an. Qt und Dear PyGui stören sich nicht. | Bilder als Datei oder über eine Netzwerkverbindung | rund 0,5 GB Arbeitsspeicher für den zweiten Prozess |
| E15 | Export immer über den Bildprozess | gleiche Dateien in allen Varianten, läuft auch bei minimiertem Fenster | Fenster abfotografieren wie in der ersten Fassung. Dear PyGui kann das auf dem Mac nicht. | auch FluentWinUI3 startet beim Export den zweiten Prozess |
| E16 | FluentWinUI3 zeichnet 3D direkt im Fenster | schnellster Weg, freie Kamera reagiert sofort | auch hier den Bildprozess benutzen | zwei Wege für die Anzeige, aber dieselben QML-Dateien |
| E17 | FluentWinUI3 als Standard | modern, keine neue Bibliothek, beste Bildrate | Flet oder Dear PyGui als Standard, siehe [Vergleich](OBERFLAECHEN.md#vergleich) | Die Prüfungen A laufen in dieser Variante |
| E18 | Oberfläche erst beim Start mit `importlib` laden | fehlende Bibliotheken stören nur die eigene Variante | alle Varianten fest einbinden | fehlende Pakete fallen erst beim Start auf, deshalb die klare Meldung (D11) |
| E19 | In Dear PyGui übernimmt ein Thread den Takt, solange das Fenster minimiert ist | Dear PyGui kehrt aus dem Zeichnen nicht zurück, der Export stünde still | Export bei minimiertem Fenster anhalten. Das widerspricht D10. | eine Sperre und eine eigene Klasse `Nebentakt` |
| E20 | Flet zeigt bewegte 3D-Bilder halb so fein, stehende in voller Auflösung | In voller Auflösung wären es nur 17 Bilder pro Sekunde | immer volle oder immer halbe Auflösung | Beim Anhalten wird das Bild nach 0,25 s scharf |
| E21 | Das Anzeigeprogramm von Flet selbst laden und prüfen | Flet vergleicht keine Prüfsumme | Flet laden lassen | Bei einer neuen Version von Flet sind auch die Prüfsummen in `anzeigeprogramm.py` zu ändern |
| E22 | **(2.3)** Elektroautos sind eigene Fahrzeuge in `fahrzeuge.json` | Gewicht, Schwerpunkt, Federn und Reifen gehören zum Antrieb dazu. Auswahl, Vergleich, Speichern und eigene Fahrzeuge funktionieren ohne neue Bedienung | Umschalter „Verbrenner oder Elektro“ für jedes Fahrzeug | sechs statt drei Einträge in der Liste |
| E23 | **(2.3)** Das Getriebe berechnet nur Gang und Drehzahl, nicht die Zugkraft | Alle 29 Referenzfahrten bleiben gleich, alte Dateien ergeben dieselben Werte | Motorkennlinie und Zugkraft je Gang | Die Drehzahl ist eine Anzeige, kein Motormodell. Die SPEC nennt das als Grenze |
| E24 | **(2.3)** Instrumente einmal in QML in der `Bildwand` zeichnen | gleich in allen Oberflächen, automatisch in PNG und Video | je Oberfläche eigene Instrumente bauen, also dreimal | In Flet sind sie im bewegten Bild halb so fein wie das übrige 3D-Bild |
| E25 | **(2.3)** Rekuperation beim Bremsen ändert die Bremskraft je Rad nicht, nur die Aufteilung zwischen Motor und Reibbremse | Bremsweg und ABS bleiben vergleichbar, so arbeiten auch echte Autos | Motor bremst zusätzlich zur Reibbremse | Beim Hinterradantrieb wird weniger Energie zurückgewonnen, weil hinten nur 30 % gebremst wird |
| E26 | **(2.3)** Werte für Instrumente beim Rechnen aufzeichnen | Zeitlupe und Zurückspringen zeigen exakt dieselben Zahlen wie die CSV-Datei | Gang und Energie erst beim Abspielen berechnen | sieben Zahlen mehr je Zeile |
| E27 | **(2.4)** Ein `Fahrzeug` hat eine Liste von `Fahrzeugachse`n statt fester Werte für vorn und hinten | Zwei, drei und vier Achsen laufen durch denselben Rechenkern | eigener Rechenkern für Lkw | Alle Stellen mit genau vier Rädern ändern sich. Der Umbau wird zuerst ohne neue Physik geprüft (C8) |
| E28 | **(2.4)** Pkw, Transporter und Lkw sind drei Objekte der Klasse `Fahrzeugart`, keine Unterklassen von `Fahrzeug` | Sie unterscheiden sich nur in Zahlen und Namen, nicht im Verhalten | drei Unterklassen ohne eigene Methoden | Eine neue Art, zum Beispiel ein Bus, ist ein neues Objekt |
| E29 | **(2.4)** Die Lastverlagerung wird für alle Fahrzeuge korrigiert | Der frühere Rechenweg war falsch, siehe [SPEC](../SPEC.md#korrektur-der-lastverlagerung-24) | nur für Lkw korrigieren | Kurvenfahrten ergeben andere Zahlen als in Version 2.3. Die Referenzfahrten sind neu gespeichert |
| E30 | **(2.4)** Zwillingsreifen sind im Modell ein Rad | halb so viele Räder zu rechnen, kaum ein Unterschied im Ergebnis | jeden Reifen einzeln rechnen | Die 3D-Szene zeichnet trotzdem beide Reifen |
| E31 | **(2.4)** Lkw fahren den Spurwechsel auf einer eigenen, 2,5-mal so langen Strecke | Für schwere Lkw gibt es keine passende Norm | Pkw-Strecke für alle, oder Spurwechsel sperren | Lkw und Pkw lassen sich beim Spurwechsel nicht vergleichen |
| E32 | **(2.4)** Maßstab der Kraftpfeile und Skala des Tachos folgen aus den Fahrzeugdaten | Pfeile eines Lkw wären sonst über 10 m lang. Es braucht keine Abfrage nach der Fahrzeugart. | fester Maßstab, oder Regler für den Nutzer | Die Legende muss den Maßstab nennen |
| E33 | **(2.4)** Ab drei Achsen heißen die Räder 1L, 1R, 2L und so weiter, bei zwei Achsen bleiben VL, VR, HL, HR | Alte Auswertungen der CSV-Dateien funktionieren weiter | überall neue Namen | zwei Schreibweisen, beide stehen in der Hilfe |
| E34 | **(2.5)** Die Momentanpolachse berechnet der Rechenkern, die 3D-Szene zeichnet sie nur | Die Höhen gehören zum Fahrzeug, und die Achse lässt sich ohne Fenster prüfen (A25, A27) | Punkte in QML ausrechnen | neue kleine Klasse `Momentanpolachse` in `modell/` |
| E35 | **(2.5)** Die Achse bekommt eine eigene Ebene über den Kraftpfeilen | Beim Pkw liegt sie so tief wie die Pfeile für den Schwimmwinkel. In derselben Ebene verdecken sie ihr vorderes Ende | Pfeile verschieben, solange die Achse zu sehen ist | Ein drittes `View3D` je Bild, nur solange die Achse eingeschaltet ist. Im Prototyp kostete das 2 ms je Bild. Die Bildraten bleiben in den Grenzen (D15) |
| E36 | **(2.5)** Der Aufbau dreht sich im Bild um die Momentanpolachse, der Rechenkern bleibt unverändert | Rote Achse und sichtbare Bewegung passen zusammen, der Lkw-Rahmen bleibt über den Rädern | weiter um den Schwerpunkt drehen | `Auto.qml` und die Cockpitkamera verschieben den Aufbau seitlich. Alle 65 Referenzfahrten bleiben gleich (C9) |
| E37 | **(2.6)** Radtraktor und Raupentraktor sind zwei weitere Objekte der Klasse `Fahrzeugart`, wie schon Pkw, Transporter und Lkw (E28) | Sie unterscheiden sich von den anderen nur in Zahlen, Namen und entfallenden Reglern | eigene Unterklassen von `Fahrzeug` | `Fahrzeugart` bekommt drei Angaben dazu: Laufwerk, Tempo halten, entfallende Regler |
| E38 | **(2.6)** Das Gummiband wird an vier Auflagestellen gerechnet, jede mit der vorhandenen Reifenformel | Radlasten, Pfeile, Diagramme und CSV-Datei funktionieren ohne Sonderfall | eigenes Modell für das Band, oder nur ein Rad je Ecke. Das erste hätte keine Messwerte, das zweite würde falsch lenken | In Diagrammen steht „Achse 1 und 2“, gemeint sind Stellen des Bandes |
| E39 | **(2.6)** Eine eigene Klasse `Raupenlaufwerk` koppelt die Drehzahlen beider Bänder. Das `Fahrzeugmodell` hat sie nur beim Raupentraktor | Das Lenkgetriebe lässt sich allein prüfen (B35). Für alle anderen Fahrzeuge ändert sich keine Rechnung | ein Motor je Band mit eigener Regelung | Die Drehung aller acht Stellen ist ein einziger Freiheitsgrad |
| E40 | **(2.6)** `Getriebe` wird Oberklasse von `Stufengetriebe` und `Variogetriebe` | `Verbrenner` muss nicht fragen, welches Getriebe er hat | Abfrage im vorhandenen `Getriebe` | Das bisherige `Getriebe` heißt dann `Stufengetriebe`, sein Verhalten bleibt gleich |
| E41 | **(2.6)** Die starre Hinterachse ist eine sehr harte Feder | Das Rechenverfahren bleibt für alle Fahrzeuge gleich. Mit 1 ms Schritt ist es stabil und weicht höchstens 0,7 mm von SciPy ab **(Prototyp)** | eigene Gleichungen ohne Federweg hinten | Hinten bleibt ein Federweg von wenigen Millimetern |
| E42 | **(2.6)** Der Herstellername steht nur in `fahrzeuge.json`, in Texten und in der Dokumentation. Kein Programmteil fragt ihn ab | Er lässt sich jederzeit ändern oder entfernen | Name als Schlüssel im Programm | Gespeicherte Fahrten nennen den Namen. Nach einer Umbenennung finden sie ihr Fahrzeug nicht mehr |

## 10. Zuordnung: Anforderung, Baustein, Diagramm, Prüfung

| Anforderung | Klassen | Diagramm | Prüfung |
|---|---|---|---|
| M1 Fahrzeugmodell | `Simulation`, `Fahrzeugmodell`, `Rad`, `Reifen`, `RungeKutta4` | U2, U10, U22 | B1 bis B4, B7, B12, B13, B20 |
| M2, M3 Fahrzeug wählen und ändern | `Fahrzeugkatalog`, `Fahrzeug`, `Stellgroesse`, `Auswahl` | U1, U2 | B2, A9, A15 |
| M4 Fahrbahn | `Fahrbahn` | U2 | B10, A8 |
| M5 Kreisfahrt | `Kreisfahrt`, `Kreisfahrer`, `Tempomat` | U3, U12, U15 | B4, B5 |
| M6 Lenksprung | `Lenksprung`, `Tempomat` | U3, U12 | B6 |
| M7 Doppelter Spurwechsel | `Spurwechsel`, `Spurwechselfahrer`, `Spurwechselstrecke` | U3, U12, U15 | B11 |
| M8 Bremsen | `Vollbremsung`, `Kurvenbremsung`, `Bremse`, `AbsRegler` | U2, U3, U10, U12 | B7 bis B10 |
| M9 Freies Fahren | `FreieFahrt`, `LiveFahrt`, `Tastatur`, `Tasten`, `Uebungsplatz` | U7, U15 | B13, A10 |
| M10 Acht Kameras | `Anzeige`, `Kamera` und Unterklassen, `KameraRig.qml` | U5, U14 | A1 bis A3 |
| M11 Ein oder vier Bilder | `Anzeige`, `Bildwand.qml`, `Ansicht.qml` | U5 | A4, A5 |
| M12 Kräfte zeigen | `AutoZustand`, `Bildzustand`, `Kraefte.qml`, `Pfeil.qml` | U4, U5, U13 | A6, A17 |
| M13 Wiedergabe | `Wiedergabe` | U4, U6, U11 | A7 |
| M14 Diagramme | `Messgroesse` und Unterklassen, `DiagrammBruecke`, `Diagramm.qml`, `Diagramm` in Flet und Dear PyGui | U5, U14 | A7 |
| M15 Zwei Fahrten vergleichen | `Fahrten`, `AutoZustand`, `Szene.qml` | U4, U5 | A8 |
| M16 Messwerte speichern | `Export`, `Ergebnisordner`, `CsvSchreiber`, `Auftrag` | U4, U9 | A6, A11, A12 |
| M17 Bilder speichern | `Export`, `Aufnahme`, `Bildprozess` | U4, U11, U16 | A14 |
| M18 Video speichern | `Export`, `Bildprozess`, `VideoSchreiber` | U4, U8, U16 | A13, D10 |
| M19 Hilfe | `Gestaltung`, Hilfetext in `daten/hilfe.md`, jede Oberfläche | U1 | A17 |
| M20 Moderne Oberfläche | `Oberflaeche` und Unterklassen, `Gestaltung`, `Farben` | U1, U16 | D9 |
| M21 Drei Oberflächen | `Oberflaechenkatalog`, `Oberflaeche`, `Bildquelle` | U1, U16, U17, U18 | D6 bis D8 |
| M22 Instrumente **(2.3)** | `Getriebe`, `Tafel` und Unterklassen, `Instrumente.qml`, `Rundinstrument.qml` | U1, U4, U5, U19, U21 | B19, A19, A21, C7, D13 |
| M23 Bordcomputer **(2.3)** | `Batterie`, `Tafel`, `Anzeige`, `Tastatur`, `Bordcomputer.qml` | U1, U4, U5, U21 | B17, A20, A21 |
| M24 Elektroantrieb **(2.3)** | `Antrieb`, `Elektroantrieb`, `Elektrodaten`, `Batterie` | U2, U10, U19, U20 | B14 bis B18, A19 |
| M25 Nutzfahrzeuge **(2.4)** | `Fahrzeugart`, `Fahrzeugkatalog`, `Spurwechselstrecke`, `Fahrzeugform`, `Nutzfahrzeug`, `Auto.qml` | U5, U15, U22, U23 | B21 bis B27, A22, A24 |
| M26 Zwei bis vier Achsen **(2.4)** | `Fahrzeugachse`, `Zustandsplan`, `Fahrzeugmodell`, `Aufzeichnung`, `Radgroesse`, `CsvSchreiber` | U2, U14, U22, U23 | B20 bis B22, B26, B28, A22, A23, C8, D14 |
| M27 Momentanpolachse **(2.5)** | `Momentanpolachse` (Rechenkern und QML), `Fahrzeug`, `Anzeige`, `Tastatur`, `Ansicht.qml`, `Auto.qml`, `Cockpitkamera` | U1, U4, U5, U14, U22 | A25 bis A27, C9, D15 |
| M28 Traktoren **(2.6)** | `Fahrzeugart`, `Fahrzeugachse`, `Rad`, `Variogetriebe`, `Variodaten`, `Spurwechsel`, `Traktorform`, `Instrumentenwerte` | U5, U19, U22, U24 | B29 bis B34, A28 bis A31, C10 |
| M29 Raupenlaufwerk **(2.6)** | `Raupenlaufwerk`, `Fahrzeugmodell`, `Bremse`, `Raupenband`, `Auto.qml` | U5, U24, U25 | B29, B30, B35, B36, A28, D16 |
| S1 Neigung verstärken | `Auto.qml`, `Ansicht.qml` | U5 | A18 |
| S2 Eigene Fahrzeuge | `Fahrzeugkatalog` | U1, U2 | A18 |
| S3 Freie Fahrt wiederholen | `FreieFahrt`, `Auftrag` | U3, U9 | A18 |
| S4 Reibungskreis | `Reibungskreis`, `Diagramm.qml` | U14 | A18 |
| Q6 Ohne Internet | alle | Verteilung | A16, D12 |
| Q7 Wenig Abhängigkeiten | `Oberflaechenkatalog` | Verteilung, U17 | D5, D11 |
| Q9 Objektorientiert | alle Python-Klassen | U2 bis U5, U14 bis U16, U19, U22 bis U24 | C1 bis C6 |
| Q10 Modular | alle Module | Komponenten, Pakete, U16, U17 | D1 bis D4, D11 |
| Q11 Standardmodule zuerst | alle Module | – | D5 |

## 11. Risiken und offene Stellen

| Nr. | Risiko | Folge | Maßnahme |
|---|---|---|---|
| R1 | Maße des Spurwechsels sind nicht mit dem Normtext verglichen (O1 in der SPEC) | Ergebnisse gelten nicht „nach ISO 3888-2“ | Norm beschaffen, Maße in `manoever/strecke.py` prüfen |
| R2 | Windows ist noch nicht getestet (O2 in der SPEC) | Start, 3D-Bild oder Video könnten dort anders laufen | vor dem ersten Einsatz dort alle Prüfungen ausführen |
| R3 | Qt Quick 3D und Qt Graphs stehen unter der GPLv3. Das gilt für alle drei Varianten. | Pflichten bei Weitergabe eines fertigen Programmpakets | Das ganze Projekt steht seit dem 02.01.2027 unter der GPL-3.0-only. Was bei einer Weitergabe nötig ist, steht in [THIRD_PARTY.md](../THIRD_PARTY.md) |
| R4 | Beim Umbau können sich Rechenfehler einschleichen | Das Auto fährt anders als vorher | **Erledigt:** 29 Referenzfahrten ergeben vor und nach dem Umbau genau dieselben Werte und Texte (C5) |
| R5 | In der ersten Fassung pausierte der Videoexport, wenn das Fenster minimiert war | Video dauert länger | **Erledigt** mit E15 und E19, in allen drei Varianten geprüft (D10) |
| R6 | Fahrzeugwerte sind typische Werte und nicht gemessen | Zahlen gelten für kein bestimmtes Auto | Hinweis in der Hilfe, keine Verwendung für Gutachten |
| R7 | Viele kleine Objekte könnten die Berechnung bremsen | Freies Fahren ruckelt | **Erledigt:** 0,09 s Rechenzeit je Sekunde Fahrt, erlaubt sind 0,25 s (B13) |
| R8 | Flet lädt beim ersten Start ein Programm von GitHub und prüft keine Prüfsumme | Eine veränderte Datei würde nicht auffallen, und ohne Internet geht der erste Start nicht | **Erledigt** mit E21: Eine veränderte Datei wird erkannt und nicht benutzt. Der erste Start braucht weiterhin Internet. |
| R9 | Es war nicht geklärt, ob Flet ohne Internet läuft (O3 in der SPEC) | Q6 wäre in dieser Variante nicht erfüllt | **Erledigt:** Flet läuft mit gesperrtem Netz. Nur der allererste Start braucht Internet. |
| R10 | Flet ändert seine Befehle häufig | Nach einem Update läuft die Variante nicht mehr | Version fest eintragen, Updates nur mit Prüfung D7 |
| R11 | Das Senden der Zustände an den Bildprozess könnte bremsen | Bildrate oder Verzögerung könnten schlechter sein | **Erledigt:** 59 Bilder pro Sekunde in voller Auflösung, das Bild ist rund zwei Bilder alt |
| R12 | Drei Oberflächen bedeuten dreifache Pflege | Eine Variante bleibt hinter den anderen zurück | so viel wie möglich in `steuerung/`, D7 bei jeder Änderung, Varianten lassen sich weglassen (MO7) |
| R13 | Freies Fahren ist in Flet und Dear PyGui nur mit nachgestellten Tastendrücken geprüft, nicht mit der echten Tastatur | Lenkung könnte verzögert reagieren | von Hand ausprobieren (O5 in der SPEC) |
| R14 | Dear PyGui zeichnet nach dem Minimieren manchmal erst weiter, wenn sich die Maus bewegt | Das Bild steht kurz still | keine Abhilfe im Programm möglich. Rechnen und Speichern laufen weiter (E19). |
| R15 | **(2.3)** Die Werte der Elektro-Fahrzeuge und Getriebe sind typische Annahmen | Verbrauch und Drehzahl gelten für kein bestimmtes Auto | Hinweis in der Hilfe, alle Werte stehen lesbar in `fahrzeuge.json` |
| R16 | **(2.3)** Zeiger und Zahlen müssen in jedem Bild neu gezeichnet werden | Die Bildrate könnte sinken | Gemessen (D13): Mit und ohne Instrumente ist die Bildrate gleich, kein Zwischenspeicher nötig |
| R17 | **(2.3)** Instrumente verdecken einen Teil des Bildes | Auto oder Strecke sind schlechter zu sehen | Platz in den Ecken, abschaltbar, Prüfung A21 |
| R18 | **(2.4)** Die Korrektur der Lastverlagerung ändert alle Kurvenfahrten, auch die der Pkw | Zahlen aus früheren Vorträgen passen nicht mehr genau zum Programm | Die SPEC zeigt bisherige und neue Werte nebeneinander. Alte CSV-Dateien bleiben unverändert |
| R19 | **(2.4)** Der Umbau auf beliebig viele Achsen berührt fast den ganzen Rechenkern | Neue Fehler könnten sich einschleichen | **Erledigt** mit zwei getrennten Schritten (C8): Nach dem ersten sind alle 47 Fahrten genau gleich geblieben |
| R20 | **(2.4)** Werte der Nutzfahrzeuge sind typische Annahmen | Zahlen gelten für keinen bestimmten Lkw | Hinweis in der Hilfe, alle Werte stehen lesbar in `fahrzeuge.json` |
| R21 | **(2.4)** Acht Räder je Fahrzeug bedeuten mehr Rechenzeit und mehr zu zeichnen | Freies Fahren oder Animation könnten ruckeln | Gemessen: 0,17 s je Sekunde Fahrt, erlaubt sind 0,25 s (B28). Zwei Lkw laufen in FluentWinUI3 mit 60, in Dear PyGui mit 48 und in Flet mit 42 Bildern pro Sekunde, erlaubt sind 30 (D14) |
| R22 | **(2.4)** Prüfung B3 hat den Fehler bei der Lastverlagerung nicht gefunden | Weitere Fehler dieser Art sind denkbar | B20 rechnet das ganze Moment nach. Für neue Kräfte gehört künftig immer ein Vergleich mit der Handrechnung dazu |
| R23 | **(2.5)** Der neue Drehpunkt verschiebt den Aufbau im Bild, in Kurven um einige Zentimeter | Neue Bilder sehen etwas anders aus als die aus früheren Vorträgen | Gilt nur für das Aussehen. C9 prüft, dass alle Zahlen gleich bleiben |
| R24 | **(2.6)** Federn, Trägheiten und Schwerpunkthöhen der Traktoren sind geschätzt, der Name klingt aber nach echten Messwerten | Zuschauer könnten die Zahlen für Angaben des Herstellers halten | Die SPEC trennt Herstellerwerte und Schätzungen. Hinweis in README und Hilfe, keine Verwendung für Gutachten |
| R25 | **(2.6)** Fendt ist eine Marke von AGCO, und das Repo ist öffentlich | Der Inhaber könnte die Nennung beanstanden | nur Name und technische Daten, kein Logo, keine nachgebaute Form, deutlicher Hinweis. Der Name steht an wenigen Stellen und ist schnell ersetzt (E42). Eine rechtliche Prüfung ersetzt das nicht |
| R26 | **(2.6)** Für das Raupenlaufwerk gibt es keine Messwerte zum Vergleich | Lenkverhalten und Bremsweg könnten vom echten Traktor abweichen | Die Rechnung ist gegen Handformel und SciPy geprüft (B30, B35). Die SPEC nennt die Vereinfachungen |
| R27 | **(2.6)** Umlaufende Bänder mit Stollen sind mehr zu zeichnen als Räder | Die Bildrate könnte sinken | Messung mit zwei Traktoren (D16): Die Grenzen sind eingehalten, weniger Stollen sind nicht nötig |

## 12. Umbau des vorhandenen Programms

Der Umbau auf Version 2.2 ist seit dem 01.01.2027 fertig. Alle Funktionen der ersten Fassung sind erhalten geblieben. Neu sind der innere Aufbau und das Aussehen.

| Teil | Erste Fassung vom 31.12.2026 | Jetzt |
|---|---|---|
| Fahrzeug, Fahrbahn, Auftrag, Tempomat, Tasten | schon Klassen | geblieben, `Fahrzeug` wendet jetzt auch die Regler an |
| Fahrzeugdateien, Regler und Grenzen | 9 Funktionen und zwei Tabellen | `Fahrzeugkatalog`, `Stellgroesse` |
| Bewegung, Rechenverfahren, Reifen, Startzustand | 8 Funktionen und eine Klasse für Zahlenwerte | `Fahrzeugmodell`, `RungeKutta4`, `Rad`, `Reifen`, `Startzustand` |
| Simulation | eine Klasse, die auch lenkt, antreibt, bremst und aufzeichnet | `Simulation` mit `Lenkung`, `Antrieb`, `Bremse`, `AbsRegler`, `Aufzeichnung` |
| Umrechnungen für die Anzeige | 4 Funktionen in zwei Dateien | eine Datei `modell/einheiten.py` |
| Manöver | `Lauf` enthält alle sechs Manöver, dazu eine Funktion | `Lauf` und je Manöver eine Unterklasse von `Manoever` |
| Fahrer und Strecke | 11 Funktionen | `Fahrer`, `Strecke` mit Unterklassen |
| CSV und Dateinamen | 4 Funktionen, CSV von Hand geschrieben | `Ergebnisordner`, `CsvSchreiber` mit dem Standardmodul `csv` |
| Kameras | 2 Funktionen für alle acht | `Kamera` mit Unterklassen |
| Diagramme | 4 Funktionen und eine Tabelle | `Messgroesse` mit Unterklassen, `Achse` |
| Steuerung | eine Klasse mit 676 Zeilen und Qt-Signalen | `Steuerung` mit sieben Teilobjekten, ohne Qt, in einem eigenen Modul |
| Bilder und Video | aus dem Fenster aufgenommen | `Bildprozess` ohne Fenster |
| 3D-Formen | Klassen mit 8 Hilfsfunktionen | Methoden von `Netz` und seinen Unterklassen |
| 3D-Szene in QML | im Ordner der Oberfläche | eigenes Modul `szene/` |
| Fenster in QML | eine Datei mit 459 Zeilen, Qt-Stil Basic mit eigenen Farben | Variante FluentWinUI3, aufgeteilt in mehrere Dateien |
| Flet, Dear PyGui | nicht vorhanden | zwei neue Varianten |
| `requirements.txt` | eine Datei | dazu je eine Datei für Flet und Dear PyGui |

Dabei ist ein Fehler aufgefallen, den es nur beim Zeichnen ohne Fenster gab: Qt zeichnete die 3D-Szene mit zu wenigen Bildpunkten und vergrößerte sie danach. Die Bilder in Flet und Dear PyGui sowie PNG und Video waren dadurch unscharf. Der Fehler ist behoben, und ein Test prüft die Schärfe.

Welche Prüfungen bestanden sind und welche noch offen sind, steht in der [SPEC, Abschnitt 7](../SPEC.md#stand-der-abnahme).

## 13. Änderungen in Version 2.3

Die Modulgrenzen und die [Tabelle der erlaubten Importe](#erlaubte-importe) sind geblieben, wie sie waren. Neue Bibliotheken waren nicht nötig.

| Modul | Datei | Änderung |
|---|---|---|
| Rechenkern | `modell/antrieb.py` | Oberklasse `Antrieb` und `Antriebsdaten`, `Verbrenner` mit der bisherigen Zugkraft |
| | `modell/elektroantrieb.py` | neu: `Elektroantrieb`, `Batterie` |
| | `modell/getriebe.py` | neu: `Getriebe` |
| | `modell/fahrzeug.py`, `modell/katalog.py` | Antriebsdaten lesen, Regler für die Rekuperation nur bei Elektroautos |
| | `modell/bremse.py` | Der `AbsRegler` berücksichtigt, was der Motor schon bremst |
| | `modell/simulation.py`, `modell/aufzeichnung.py` | Antrieb nachführen, sieben neue Spalten |
| Manöver | `manoever/fahrer.py` | `Tempomat` fragt den Antrieb nach der Pedalstellung |
| | `manoever/spurwechsel.py`, `manoever/strecke.py` | Ergebnis nennt, wenn das Auto vor dem Ende der Strecke ausrollt |
| Ausgabe | `ausgabe/csv_schreiber.py` | neue Spalten ganz rechts |
| Steuerung | `steuerung/instrumente.py` | neu: `Tafel`, `Instrumentenwerte`, `Zeigerskala` |
| | `steuerung/anzeige.py`, `steuerung/tastatur.py` | zwei Schalter, Tasten I und B |
| | `steuerung/messgroesse.py` | Motordrehzahl und Leistung als Diagramm |
| | `steuerung/autozustand.py`, `steuerung/bildzustand.py` | Instrumentenwerte gehören zur Lage eines Autos |
| 3D-Szene | `szene/qml/Fahrszene/` | neu: `Instrumente.qml`, `Rundinstrument.qml`, `Bordcomputer.qml`. Die `Bildwand` verteilt den Platz |
| Oberflächen | je eine Datei für die Einstellungen | zwei Schalter und der Regler für die Rekuperation, nur sichtbar bei Elektroautos |
| Daten | `daten/fahrzeuge.json`, `daten/hilfe.md` | drei neue Fahrzeuge, Getriebewerte, neue Begriffe in der Hilfe |

**Alte Dateien bleiben gültig:** Gespeicherte Fahrten und eigene Fahrzeuge aus Version 2.2 lassen sich weiter laden und ergeben dieselben Werte. Umgekehrt kennt Version 2.2 die neuen Fahrzeuge nicht und lehnt solche Dateien mit einer Meldung ab.

## 14. Änderungen in Version 2.4

Die Modulgrenzen und die [Tabelle der erlaubten Importe](#erlaubte-importe) sind geblieben, wie sie waren. Neue Bibliotheken waren nicht nötig.

Gebaut wurde in dieser Reihenfolge:

1. **Umbau:** Der Rechenkern arbeitet mit einer Liste von Achsen. Alle 47 Vergleichsfahrten sind dabei genau gleich geblieben.
2. **Korrektur:** Lastverlagerung, Kippregel, Reifen bei Schritttempo und Fahrer. Danach wurden neue Referenzfahrten gespeichert.
3. **Fahrzeuge:** zehn neue Einträge mit ihren Regeln für Tempo, Regler und Strecke.
4. **Anzeige:** 3D-Formen, Kameras, Pfeile, Instrumente, Diagramme und die drei Oberflächen.

| Modul | Datei | Änderung |
|---|---|---|
| Rechenkern | `modell/achse.py` | neu: `Fahrzeugachse` mit Ort, Federung, Reifen, Anteil an Lenkung und Antrieb |
| | `modell/fahrzeugart.py` | neu: `Fahrzeugart` mit drei Objekten für Pkw, Transporter und Lkw |
| | `modell/zustand.py` | neu: `Zustandsplan` sagt, welche Zahl im Zustand wozu gehört |
| | `modell/fahrzeug.py` | Achsen statt „vorn“ und „hinten“, Verteilung der Bremskraft, Höchstgeschwindigkeit, Reglergrenzen je Fahrzeugart |
| | `modell/bewegung.py` | Schleife über alle Achsen, **Korrektur der Lastverlagerung** |
| | `modell/rad.py`, `modell/lenkung.py`, `modell/bremse.py` | Anteile der Achse, mehrere gelenkte Achsen, Mindesttempo beim Einlaufen des Reifens, Druckluftbremse |
| | `modell/antrieb.py`, `modell/getriebe.py` | Antrieb nach Achslast, Begrenzer, Schaltdrehzahlen je Fahrzeug |
| | `modell/startzustand.py` | Gleichgewicht mit 15, 19 oder 23 Unbekannten statt immer 15 |
| | `modell/simulation.py`, `modell/aufzeichnung.py` | Kippen ab 200 ms, Spalten für jedes Rad |
| Manöver | `manoever/fahrer.py`, `manoever/strecke.py` | Zahlen des Fahrers und Länge der Strecke kommen aus der `Fahrzeugart` |
| | `manoever/kreisfahrt.py`, `manoever/lauf.py`, die übrigen Manöver | erste und letzte Achse auswerten, Texte mit „der Lkw“ oder „der Transporter“, Tempo bis zur Höchstgeschwindigkeit |
| Ausgabe | `ausgabe/csv_schreiber.py` | Spaltennamen 1L, 1R und so weiter ab drei Achsen |
| Steuerung | `steuerung/einstellungen.py`, `steuerung/fahrten.py` | Startwerte je Fahrzeugart merken, Vergleich beim Spurwechsel prüfen |
| | `steuerung/messgroesse.py` | `Radgroesse` für Achse 1 und 2 oder Achse 3 und 4 |
| | `steuerung/kamera.py`, `steuerung/instrumente.py` | Abstand nach Fahrzeuggröße, Skala des Tachos |
| | `steuerung/autozustand.py`, `steuerung/bildzustand.py`, `steuerung/wiedergabe.py` | beliebig viele Räder, Maßstab der Pfeile, Größe des größeren Fahrzeugs |
| 3D-Szene | `szene/fahrzeugform.py` | neu: `Fahrzeugform`, die Oberklasse von `Karosserie` und `Nutzfahrzeug` |
| | `szene/nutzfahrzeug.py` | neu: `Nutzfahrzeug` mit Kastenwagen, Koffer und Kippmulde |
| | `szene/karosserie.py`, `szene/netz.py` | `Karosserie` nur noch für Pkw, `Netz` kann auch ebene Flächen und Kästen |
| | `szene/spur.py`, `szene/szenenbruecke.py`, `szene/diagrammbruecke.py`, `Auto.qml`, `Kraefte.qml`, `Instrumente.qml`, `Bordcomputer.qml` | beliebig viele Räder, Zwillingsreifen, Maßstab und Skala aus den Daten, Platz für lange Namen |
| Oberflächen | Flet und Dear PyGui: `diagramm.py`, `einstellungen.py`. FluentWinUI3: `bruecke.py`, `Main.qml`, `Einstellungen.qml`, `Fahrzeugdaten.qml` | Listen und Regler richten sich nach dem gewählten Fahrzeug |
| Daten | `daten/fahrzeuge.json`, `daten/hilfe.md` | zehn neue Fahrzeuge, neue Begriffe in der Hilfe |

**Alte Dateien bleiben lesbar:** Gespeicherte Fahrten und eigene Fahrzeuge aus Version 2.2 und 2.3 lassen sich laden. Kurvenfahrten ergeben wegen der Korrektur andere Werte als damals.

## 15. Änderungen in Version 2.5

Die Modulgrenzen und die [Tabelle der erlaubten Importe](#erlaubte-importe) sind geblieben, wie sie waren. Neue Bibliotheken waren nicht nötig. `fahrzeuge.json` ist gleich geblieben, die Höhen standen dort schon.

| Modul | Datei | Änderung |
|---|---|---|
| Rechenkern | `modell/momentanpol.py` | neu: `Momentanpolachse` mit Punkten, Höhe an jeder Stelle und Linie mit 1 m Überstand |
| | `modell/fahrzeug.py` | `Fahrzeug` liefert seine `momentanpolachse` |
| Steuerung | `steuerung/anzeige.py`, `steuerung/tastatur.py`, `steuerung/bildzustand.py`, `steuerung/wiedergabe.py` | ein Schalter, Taste M |
| | `steuerung/gestaltung.py` | rote Farbe für alle Oberflächen |
| | `steuerung/kamera.py` | Die `Cockpitkamera` dreht sich mit dem Aufbau um die neue Achse |
| 3D-Szene | `szene/qml/Fahrszene/Momentanpolachse.qml` | neu: rote Linie und ein Punkt je Achse |
| | `Ansicht.qml`, `Auto.qml`, `Stil.qml`, `szene/szenenbruecke.py` | eigene Ebene und Zeile in der Legende, neuer Drehpunkt, Farbe, Werte für QML |
| | `szene/fahrzeugform.py` | Die `Fahrzeugform` nennt die vorderste und hinterste sichtbare Stelle. Von dort zählt 1 m Überstand |
| | `Ansicht.qml`, `Bildwand.qml` | Die Schilder „Neigung 3-fach verstärkt“ und „Räder blockiert“ weichen Legende und Instrumenten aus. Bis Version 2.4 verdeckte die Legende sie in kleinen Bildern zum Teil |
| Oberflächen | je eine Datei für die Einstellungen, dazu `bruecke.py` und `Main.qml` bei FluentWinUI3 und `tasten.py` bei Dear PyGui | ein Schalter, Taste M |
| Daten | `daten/hilfe.md` | Begriff und Taste M |

**Alte Dateien bleiben gültig:** Gespeicherte Fahrten und eigene Fahrzeuge lassen sich weiter laden und ergeben dieselben Werte.

## 16. Änderungen in Version 2.6

Die Modulgrenzen und die [Tabelle der erlaubten Importe](#erlaubte-importe) sind geblieben, wie sie waren. Neue Bibliotheken waren nicht nötig.

Gebaut wurde in dieser Reihenfolge:

1. **Umbau:** Radgröße je Achse, Dämpfung der Reifen, Oberklasse für Getriebe, Raupenlaufwerk. Alle 65 Referenzfahrten sind dabei genau gleich geblieben (C10).
2. **Fahrzeuge:** neun neue Einträge mit ihren Regeln für Tempo, Regler und Strecke.
3. **Anzeige:** zwei 3D-Formen, umlaufendes Band, Skala des Tachos, Bordcomputer, drei Oberflächen.

| Modul | Datei | Änderung |
|---|---|---|
| Rechenkern | `modell/raupe.py` | neu: `Raupenlaufwerk` mit Lenkgetriebe und gemeinsamer Drehzahl je Band |
| | `modell/achse.py` | `Fahrzeugachse` hat jetzt Reifenradius, Dämpfung des Reifens, Breite für das Bild und die Angabe, ob sie zu „vorn“ gehört |
| | `modell/rad.py` | Radlast mit Dämpfung des Reifens |
| | `modell/bewegung.py` | `Fahrzeugmodell` benutzt das `Raupenlaufwerk`, wenn das Fahrzeug eines hat |
| | `modell/bremse.py`, `modell/antrieb.py`, `modell/startzustand.py` | Momente nach dem Radius jeder Achse. Ein Band blockiert nur als Ganzes |
| | `modell/getriebe.py` | `Getriebe` als Oberklasse, dazu `Stufengetriebe` und `Variogetriebe` |
| | `modell/fahrzeugart.py`, `modell/fahrzeug.py` | zwei neue Arten, vier neue Angaben je Art (`raupe`, `haelt_tempo`, `mit_abs`, `ohne_regler`), zulässiges Gesamtgewicht, wirksamer Radstand der Raupe |
| Manöver | `manoever/spurwechsel.py`, `manoever/strecke.py` | Tempo halten. Der Hinweis auf verschieden lange Strecken nennt beide Längen |
| Steuerung | `steuerung/instrumente.py` | Tacho bis 80 km/h, „stufenlos“ statt des Gangs |
| | `steuerung/kamera.py` | Augenhöhe in der Kabine |
| | `steuerung/einstellungen.py` | ABS beim Start aus, eigener Stand des Schalters für Traktoren |
| | `steuerung/autozustand.py`, `steuerung/bildzustand.py` | Weg jedes Bandes, Breite der Reifenspur je Achse |
| 3D-Szene | `szene/traktorform.py` | neu: `Traktorform`, eine `Fahrzeugform` für Radtraktor und Raupentraktor |
| | `szene/raupenband.py` | neu: `Stollennetz` mit den Unterklassen `Raupenband` und `Stollenreifen` |
| | `Auto.qml`, `Ansicht.qml`, `szene/szenenbruecke.py`, `szene/bildarbeiter.py` | verschieden große Räder, Hinterräder fest am Aufbau, umlaufende Bänder, eigene Meldungen für die Bänder |
| Oberflächen | keine | Regler, Startwerte und der Schalter für das ABS kommen aus der Steuerung. In den drei Oberflächen war deshalb nichts zu ändern |
| Daten | `daten/fahrzeuge.json`, `daten/hilfe.md`, `README.md` | neun neue Fahrzeuge, neue Begriffe, Hinweis zur Marke |
| Prüfungen | `tests/alle.py` | Die Messung der Rechenzeit läuft jetzt allein am Schluss. Neben fünf anderen Prüfungen war sie zu ungenau |

**Alte Dateien bleiben gültig:** Gespeicherte Fahrten und eigene Fahrzeuge aus früheren Versionen ergeben dieselben Werte. Version 2.5 kennt die Traktoren nicht und lehnt solche Dateien mit einer Meldung ab.
