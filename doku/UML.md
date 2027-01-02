# UML-Diagramme: Fahrdynamik-Modell

Version 2.6 vom 02.01.2027, **freigegeben und gebaut**. Gehört zu [SPEC.md](../SPEC.md) und [ARCHITEKTUR.md](ARCHITEKTUR.md).

## Lesehilfe

- **Anzeigen:** GitHub zeigt die Diagramme direkt an, VS Code in der Markdown-Vorschau. Ein Zusatzprogramm ist nicht nötig.
- **Bearbeiten:** Die Diagramme sind Text in der Schreibweise Mermaid. Es gibt keine Bilddateien, die veralten können.
- **Stand:** Die Diagramme zeigen das fertige Programm 2.6 und sind mit dem Code verglichen (Prüfung C6). Was sich seit Version 2.5 geändert hat, steht in der Liste [Neu in Version 2.6](#neu-in-version-26).
- **Auswahl:** Jede Klasse kommt vor. Bei Werten und Methoden ist nur gezeigt, was für das Verständnis wichtig ist.
- **«abstract»** steht für eine Oberklasse, von der es keine eigenen Objekte gibt. Methoden in Schrägschrift muss jede Unterklasse selbst ausfüllen.
- **Schrägstrich vor einem Namen**, zum Beispiel `/tempo`: Der Wert wird berechnet und nicht gespeichert.
- **Abweichung von UML:** Für Anwendungsfälle, Komponenten und Verteilung hat Mermaid keine ausgereifte eigene Form. Sie sind als Kästen mit den UML-Bezeichnungen gezeichnet.

| Nr. | Diagramm | Beantwortet die Frage |
|---|---|---|
| [U1](#u1-anwendungsfälle) | Anwendungsfälle | Was kann der Nutzer tun? |
| [U2](#u2-klassen-des-rechenkerns) | Klassen: Rechenkern | Woraus besteht das Fahrzeugmodell? |
| [U3](#u3-klassen-der-manöver) | Klassen: Manöver | Wie wird aus Einstellungen eine Fahrt? |
| [U4](#u4-klassen-von-steuerung-und-ausgabe) | Klassen: Steuerung und Ausgabe | Wer verbindet Modell und Bildschirm? |
| [U5](#u5-bausteine-der-3d-szene) | Klassen: 3D-Szene | Wie entstehen acht Blickwinkel? |
| [U6](#u6-fahrt-berechnen-und-abspielen) | Sequenz: Berechnen und Abspielen | Was passiert nach „Fahrt A berechnen“? |
| [U7](#u7-freies-fahren) | Sequenz: Freies Fahren | Wie kommen Tasten live ins Modell? |
| [U8](#u8-video-speichern) | Sequenz: Video speichern | Warum passt die Länge genau zur Fahrt? |
| [U9](#u9-fahrt-speichern-und-genau-wiederholen) | Sequenz: Speichern und Wiederholen | Wie lässt sich eine Fahrt genau wiederholen? |
| [U10](#u10-ein-rechenschritt) | Aktivität: Rechenschritt | Was wird in jeder Millisekunde gerechnet? |
| [U11](#u11-zustände-des-programms) | Zustand: Programm | Was geht wann, was ist gesperrt? |
| [U12](#u12-zustände-einer-fahrt) | Zustand: Fahrt | Wodurch endet eine Fahrt? |
| [U13](#u13-zustände-eines-rades) | Zustand: Rad | Wann wird eine Felge farbig? |
| [U14](#u14-klassen-der-kameras-und-diagramme) | Klassen: Kameras und Diagramme | Wie kommt eine neue Ansicht dazu? |
| [U15](#u15-klassen-von-fahrer-und-strecke) | Klassen: Fahrer und Strecke | Wer lenkt, und wo stehen die Pylonen? |
| [U16](#u16-klassen-der-austauschbaren-oberflächen) | Klassen: Oberflächen | Wie lässt sich die Oberfläche austauschen? |
| [U17](#u17-start-und-wahl-der-oberfläche) | Sequenz: Start | Wie wird die gewünschte Oberfläche geladen? |
| [U18](#u18-3d-bild-in-flet-und-dear-pygui) | Sequenz: 3D-Bild | Wie kommt die 3D-Szene in ein fremdes Fenster? |
| [U19](#u19-klassen-des-antriebs) | Klassen: Antrieb | Was unterscheidet Verbrenner und Elektroauto? |
| [U20](#u20-zustände-des-elektroantriebs) | Zustand: Elektroantrieb | Wann wird Strom verbraucht, wann zurückgewonnen? |
| [U21](#u21-vom-motor-zum-zeiger) | Sequenz: Instrumente | Wie kommt ein Wert vom Motor auf den Tacho? |
| [U22](#u22-klassen-des-fahrzeugs-mit-zwei-bis-vier-achsen) | Klassen: Fahrzeug und Achsen | Wie passen Pkw und Lkw in dasselbe Modell? |
| [U23](#u23-objekte-des-lkw-8x4) | Objekte: Lkw 8x4 | Wie sieht ein bestimmter Lkw im Programm aus? |
| [U24](#u24-klassen-der-traktoren) **(2.6)** | Klassen: Traktoren | Was ist an Traktor und Raupentraktor anders? |
| [U25](#u25-raupenlaufwerk-in-einem-rechenschritt) **(2.6)** | Aktivität: Raupenlaufwerk | Wie lenkt ein Fahrzeug ohne gelenkte Räder? |

Kontext, Komponenten, Pakete und Verteilung stehen in [ARCHITEKTUR.md](ARCHITEKTUR.md).

### Neu in Version 2.6

| Diagramm | Neu oder geändert |
|---|---|
| U2 | `Rad` rechnet die Radlast auch aus der Dämpfung des Reifens |
| U4 | `Autolage` mit dem Weg der beiden Bänder |
| U5 | `Traktorform` als weitere `Fahrzeugform`, `Stollennetz` mit `Raupenband` und `Stollenreifen` |
| U10 | Ein Band bremst und blockiert als Ganzes |
| U19 | `Getriebe` als Oberklasse von `Stufengetriebe` und `Variogetriebe`, dazu `Variodaten` |
| U22 | 25 Fahrzeuge und fünf Fahrzeugarten, `Fahrzeugachse` mit Reifenradius und Dämpfung |
| U24, U25 | neu: Klassen der Traktoren und Ablauf im Raupenlaufwerk |

### Neu in Version 2.5

| Diagramm | Neu oder geändert |
|---|---|
| U1 | Fall F12 mit Momentanpolachse und Taste M |
| U4 | `Anzeige` und `Bildzustand` mit dem Schalter `momentanpolachse`, `Farben` mit der roten Farbe |
| U5 | QML-Baustein `Momentanpolachse`, `Ansicht` mit dritter Ebene, `Fahrzeugform` nennt ihre Enden |
| U22 | Klasse `Momentanpolachse`, `Fahrzeug` liefert sie |

### Neu in Version 2.4

| Diagramm | Neu oder geändert |
|---|---|
| U2 | vier bis acht Räder, 32 bis 52 Zahlen im Zustand, `Fahrzeug` mit Höchstgeschwindigkeit und wirksamem Radstand |
| U4 | `Buehne` mit Maßstab der Pfeile, `Instrumentenwerte` mit Skala des Tachos, `Fahrten` mit der Liste der Messgrößen |
| U5 | `Fahrzeugform` als Oberklasse von `Karosserie` und `Nutzfahrzeug` |
| U10 | Bremskraft nach Achslast, Kippen ab 200 ms |
| U14 | `Radgroesse` für je zwei Achsen |
| U15 | Fahrer und Strecke richten sich nach der `Fahrzeugart` |
| U19 | `Verbrennerdaten` mit Schaltdrehzahlen, `Verbrenner` mit Begrenzer |
| U22, U23 | ganz neu |

### Neu in Version 2.3

| Diagramm | Neu oder geändert |
|---|---|
| U1 | Fall F12 |
| U2 | `Antrieb` ist jetzt abstrakt, `Fahrzeug` bekommt `Antriebsdaten` |
| U4 | `Anzeige` und `Bildzustand` mit zwei Schaltern, dazu `Instrumentenwerte`, `Zeigerskala` und `Tafel` mit zwei Unterklassen |
| U5 | QML-Bausteine `Instrumente`, `Rundinstrument` und `Bordcomputer` |
| U10 | Schritt „Antrieb“ erweitert, Schritt „Gang, Drehzahl, Energie“ neu |
| U19, U20, U21 | ganz neu |

## U1 Anwendungsfälle

Der Vorführer bedient das Programm. Der Zuschauer sieht nur zu.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 320}}}%%
flowchart LR
    V["«Akteur»<br/><b>Vorführer</b>"]
    Z["«Akteur»<br/><b>Zuschauer</b>"]

    subgraph System["Fahrdynamik-Modell"]
        direction LR
        F1(["F1 Fahrzeug, Fahrbahn<br/>und Manöver einstellen"])
        F2(["F2 Fahrt berechnen"])
        F3(["F3 Zwei Fahrten vergleichen"])
        F4(["F4 Frei fahren"])
        F5(["F5 Fahrt ansehen"])
        F6(["F6 Ergebnisse speichern"])
        F7(["F7 Gespeicherte Fahrt laden"])
        F8(["F8 Hilfe lesen"])
        F9(["F9 Eigenes Fahrzeug sichern"])
        F10(["F10 Freie Fahrt wiederholen"])
        F11(["F11 Oberfläche und<br/>Farbschema wählen"])
        F12(["F12 Instrumente, Bordcomputer und<br/>Momentanpolachse ein- und ausblenden"])
    end

    V --- F1
    V --- F2
    V --- F3
    V --- F4
    V --- F5
    V --- F6
    V --- F7
    V --- F8
    V --- F11
    F5 --- Z

    F9 -. "«extend»" .-> F1
    F12 -. "«extend»" .-> F5
    F12 -. "«extend»" .-> F4
    F3 -. "«include»" .-> F2
    F7 -. "«include»" .-> F2
    F10 -. "«include»" .-> F2
    F10 -. "«extend»" .-> F4
```

| Fall | Auslöser | Ergebnis | Wenn etwas nicht geht | SPEC |
|---|---|---|---|---|
| F1 | Auswahl, Regler oder Zahl links | neue Einstellung gilt für die nächste Fahrt | Meldung nennt den erlaubten Bereich, der alte Wert bleibt | M2, M3, M4, M24 |
| F2 | „Fahrt A berechnen“ | Fahrt wird berechnet und abgespielt | Meldung, zum Beispiel „Das Tempo ist für diese Kurve zu hoch“ | M1, M5 bis M8 |
| F3 | „Fahrt B berechnen“ | zweites, durchsichtiges Auto und gestrichelte Linien | Meldung, wenn Fahrt A fehlt oder ein anderes Manöver hat | M15 |
| F4 | Manöver „Freies Fahren“ starten | Auto folgt den Tasten, danach normale Fahrt | Kippt das Auto, endet die Fahrt mit einer Meldung | M9 |
| F5 | Kamera, Zeitleiste, Diagramm | gleicher Zeitpunkt in allen Bildern und Diagrammen | – | M10 bis M14, S1, S4 |
| F6 | „Bild“, „Diagramme“, „Video“, „Messwerte“ | neue Datei im Ordner `ergebnisse` | Meldung, wenn der Ordner nicht erreichbar ist | M16 bis M18 |
| F7 | „Fahrt laden“ | gleiche Fahrt mit gleichen Werten | Meldung, wenn die Datei keine gültige Fahrt enthält | M16 |
| F8 | „Hilfe“ | Bedienung, Fachbegriffe, Grenzen | – | M19 |
| F9 | Name eingeben, „Sichern“ | Fahrzeug erscheint in der Auswahl | Meldung, wenn der Name fehlt oder vergeben ist | S2 |
| F10 | „Als Fahrt B wiederholen“ | gleiche Lenk- und Pedaleingaben mit anderem Fahrzeug oder anderer Fahrbahn | wie F3 | S3 |
| F11 | Startbefehl mit `--oberflaeche`, Schalter „Dunkel“ | gewählte Variante, hell oder dunkel | Fehlt eine Bibliothek, nennt die Meldung den Befehl zum Installieren | M20, M21 |
| F12 | Schalter „Instrumente“, „Bordcomputer“ oder „Momentanpolachse“ **(2.5)**, Taste I, B oder M | Anzeige im Bild erscheint oder verschwindet sofort | – | M22, M23, M27 |

## U2 Klassen des Rechenkerns

Der Ordner `modell/` rechnet und weiß nichts von Fenstern. Das Auto ist im Programm so aufgebaut wie in Wirklichkeit: Es hat zwei bis vier Achsen mit je zwei Rädern, jedes Rad hat einen Reifen, dazu kommen Lenkung, Antrieb und Bremse.

### Simulation und ihre Teile

```mermaid
classDiagram
    direction LR

    class Simulation {
        +gekippt : bool
        +/t : float
        +/tempo : float
        -_zustand : 32, 42 oder 52 Zahlen
        +schritt(eingaben)
        +gas_fuer(moment) float
    }
    class Eingaben {
        <<unveränderlich>>
        +lenkrad : float
        +gas : float
        +bremse : float
    }
    class Lenkung {
        +nachfuehren(ziel) float
    }
    class Antrieb {
        <<abstract>>
        +/stand : Antriebsstand
        +momente(gas, raeder, tempo) je Rad
        siehe U19
    }
    class Bremse {
        +treten(pedal)
        +momente(raeder, tempo) je Rad
    }
    class Fahrbahn {
        +links : str
        +rechts : str
        +faktor(x, y) float
    }
    class RungeKutta4 {
        +schritt(modell, zustand, stellwerte) Bewegung
    }
    class Fahrzeugmodell {
        +ableitungen(zustand, stellwerte) Bewegung
    }
    class Stellwerte {
        <<unveränderlich>>
        +lenkwinkel : float
        +antrieb, bremse, fest, faktor : je Rad
    }
    class Aufzeichnung {
        +anhaengen(zeile)
        +spalte(name) Reihe
        +je_rad(name) 4, 6 oder 8 Reihen
        +tabelle(letzte) Tabelle
    }

    Simulation *-- "1" Lenkung
    Simulation *-- "1" Antrieb
    Simulation *-- "1" Bremse
    Simulation --> "1" Fahrbahn
    Simulation *-- "1" RungeKutta4
    Simulation *-- "1" Fahrzeugmodell
    Simulation *-- "1" Aufzeichnung
    Simulation ..> Eingaben : bekommt je Schritt
    RungeKutta4 ..> Stellwerte : gelten für den Schritt
```

Welcher Antrieb eingebaut wird, entscheidet das Fahrzeug. `Simulation` benutzt beide Arten gleich, siehe [U19](#u19-klassen-des-antriebs).

### Auto, Räder und Reifen

```mermaid
classDiagram
    direction TB

    class RungeKutta4
    class Fahrzeugmodell
    class Bremse
    class Fahrzeug
    class Startzustand {
        +stand() Fahrzustand
        +gleichmaessige_fahrt(tempo, radius) Fahrzustand
    }
    class Fahrzustand {
        <<unveränderlich>>
        +werte : 32, 42 oder 52 Zahlen
        +lenkwinkel, moment : float
    }
    class Bewegung {
        <<unveränderlich>>
        +ableitung : 32, 42 oder 52 Zahlen
        +ax, ay : float
        +kraefte : je Rad
    }
    class Rad {
        +x, y : float
        +gelenkt : bool
        +radlast(hub, rate) float
        +federkraft(weg, rate) float
        +bodenkraft(zustand, last, faktor) fx, fy
    }
    class Reifen {
        +kraft(schlupf, schraeglauf, last, faktor) fx, fy
        +bester_schlupf(last, faktor) float
    }
    class AbsRegler {
        +begrenze(moment, lage) float
    }
    class Radlage {
        <<unveränderlich>>
        +drehzahl, schlupf, last : float
    }

    RungeKutta4 ..> Fahrzeugmodell : wertet aus
    Startzustand ..> Fahrzeugmodell : sucht Gleichgewicht
    Startzustand ..> Fahrzustand : liefert
    Fahrzeugmodell ..> Bewegung : liefert
    Fahrzeugmodell *-- "4, 6 oder 8" Rad
    Fahrzeugmodell --> "1" Fahrzeug
    Rad *-- "1" Reifen
    Bremse *-- "0..1" AbsRegler
    AbsRegler ..> Radlage : liest
    AbsRegler ..> Reifen : fragt besten Schlupf
```

### Fahrzeugdaten

Fahrzeugdaten sind eigene Objekte. Ein geändertes Fahrzeug ist ein neues Objekt, das Original bleibt erhalten. Deshalb stellt „Ausgangswerte“ immer den alten Zustand her.

```mermaid
classDiagram
    direction LR

    class Fahrzeug {
        <<unveränderlich>>
        +name : str
        +masse : float
        +hoechsttempo : float
        +/radlasten_stand : je Achse
        +/wirksamer_radstand : float
        +/eigenlenkgradient : float
        +mit_reglern(werte) Fahrzeug
    }
    class Fahrzeugkatalog {
        +namen() list
        +hole(name) Fahrzeug
        +eigene() dict
        +sichere(name, basis, regler)
    }
    class EigenesFahrzeug {
        <<unveränderlich>>
        +basis : str
        +regler : dict
    }
    class Stellgroesse {
        <<unveränderlich>>
        +name, einheit : str
        +kleinster, groesster : float
        +pruefe(wert) Meldung
    }
    class Auswahl {
        <<unveränderlich>>
        +name : str
        +moeglich : tuple
        +pruefe(wert) Meldung
    }
    class Antriebsdaten {
        <<abstract>>
        siehe U19
    }

    Fahrzeug *-- "1" Antriebsdaten
    Fahrzeugkatalog o-- "25" Fahrzeug
    Fahrzeugkatalog o-- "*" EigenesFahrzeug
    Fahrzeug ..> Stellgroesse : prüft Zahlen
    Fahrzeug ..> Auswahl : prüft Antriebsart
```

Achsen und Fahrzeugart eines Fahrzeugs zeigt [U22](#u22-klassen-des-fahrzeugs-mit-zwei-bis-vier-achsen).

### Zustand

`Simulation` speichert die Bewegung bei zwei Achsen als 32 Zahlen, bei drei als 42 und bei vier als 52. Daraus ergeben sich die 14, 18 oder 22 Freiheitsgrade der SPEC. Welche Zahl wo steht, weiß der `Zustandsplan` ([U22](#u22-klassen-des-fahrzeugs-mit-zwei-bis-vier-achsen)). Das Rechenverfahren braucht alle Zahlen zusammen, deshalb liegen sie an einer Stelle und nicht verteilt auf die Räder.

| Teil | 2 Achsen | 3 Achsen | 4 Achsen | Inhalt |
|---|---|---|---|---|
| Aufbau | 12 | 12 | 12 | 6 Lagen (x, y, z, Wanken, Nicken, Gieren) und ihre 6 Geschwindigkeiten |
| Räder, auf und ab | 8 | 12 | 16 | Lage und Geschwindigkeit je Rad |
| Räder, Drehung | 4 | 6 | 8 | Drehzahl je Rad |
| Reifen | 8 | 12 | 16 | Längsschlupf und Schräglauf je Rad, damit sich die Kraft verzögert aufbaut |
| **zusammen** | **32** | **42** | **52** | |

## U3 Klassen der Manöver

Ein `Auftrag` enthält alles, was eine Fahrt festlegt. Ein `Lauf` rechnet diesen Auftrag. Was dabei zu tun ist, weiß das `Manoever`. Gleicher Auftrag ergibt immer gleiche Werte.

```mermaid
classDiagram
    direction TB

    class Auftrag {
        +fahrzeug : str
        +regler : dict
        +links, rechts : str
        +manoever : str
        +parameter : dict
        +abs_an : bool
        +eingaben : list~Eingaben~
        +pruefen()
        +als_json() str
        +aus_json(text)$ Auftrag
    }
    class Lauf {
        +fertig : bool
        +grund : str
        +ergebnis : str
        +/aufzeichnung : Aufzeichnung
        +weiter(schritte)
        +block(eingaben)
        +beenden()
    }
    class Simulation {
        <<aus modell>>
        +schritt(eingaben)
    }
    class Eingaben {
        <<aus modell>>
        Lenkrad, Gas, Bremse
    }
    class Tasten {
        +taste(name, unten)
        +eingaben(sim) Eingaben
    }
    class Manoeverkatalog {
        +anmelden(art)
        +arten() list
        +hole(schluessel) Klasse
    }
    class Manoever {
        <<abstract>>
        +name : str
        +stellgroessen : list~Stellgroesse~
        +hat_abs : bool
        +start(fahrzeug, fahrbahn) Fahrzustand
        +eingaben(sim)* Eingaben
        +ergebnis(aufzeichnung)* str
    }
    class Bremsmanoever {
        <<abstract>>
        +ergebnis(aufzeichnung) str
    }
    class Kreisfahrt
    class Lenksprung
    class Spurwechsel
    class FreieFahrt
    class Vollbremsung
    class Kurvenbremsung

    Lauf --> "1" Auftrag : rechnet
    Lauf *-- "1" Simulation
    Lauf *-- "1" Manoever
    Auftrag ..> Manoeverkatalog : sucht Klasse
    Manoeverkatalog o-- "*" Manoever : kennt alle Arten
    Manoever ..> Eingaben : liefert je Schritt
    Tasten ..> Eingaben : liefert live
    Manoever <|-- Kreisfahrt
    Manoever <|-- Lenksprung
    Manoever <|-- Spurwechsel
    Manoever <|-- FreieFahrt
    Manoever <|-- Bremsmanoever
    Bremsmanoever <|-- Vollbremsung
    Bremsmanoever <|-- Kurvenbremsung
```

- `Lauf` ruft bei jedem Manöver dieselben drei Methoden auf und muss nicht wissen, welches es ist.
- Ein neues Manöver braucht nur eine neue Unterklasse. Mit `Manoeverkatalog.anmelden` erscheint es in der Auswahl. Vorhandene Klassen bleiben unverändert.
- Liefert `eingaben()` nichts mehr, ist die Fahrt zu Ende.

## U4 Klassen von Steuerung und Ausgabe

Jede Oberfläche kennt nur das Objekt `Steuerung`. Dahinter stehen sieben Objekte mit je einer Aufgabe. **Keine dieser Klassen benutzt Qt.** Deshalb passen sie zu jeder Oberfläche.

### Steuerung und ihre sieben Teile

```mermaid
classDiagram
    direction LR

    class Steuerung {
        +meldung : str
        +geaendert : Ereignis
        +/beschaeftigt : bool
        +/braucht_takt : bool
        +takt(dt) Bildzustand
        +hauptknopf()
        +berechne(welche)
        +lade(pfad)
        +umschalten()
        +setzeZeit(t)
        +einzelbild(richtung)
        +melden(text, fehler)
        +aufraeumen()
    }
    class Ereignis {
        +verbinden(empfaenger)
        +trennen(empfaenger)
        +ausloesen(wort)
    }
    class Einstellungen {
        +setzeFahrzeug(name)
        +setzeRegler(schluessel, text) bool
        +setzeFahrbahn(seite, art)
        +setzeManoever(nummer)
        +auftrag() Auftrag
    }
    class Fahrten {
        +rechnet : bool
        +/messgroessen : Name und Text
        +berechne(welche)
        +weiterrechnen()
        +entferneB()
        +lade(pfad)
        +text(welche) Fahrttext
        +diagramm(groesse) Diagrammdaten
    }
    class Wiedergabe {
        +zeit, tempo : float
        +spielt : bool
        +umschalten()
        +setzeZeit(t)
        +einzelbild(richtung)
        +bild(dt) Bildzustand
    }
    class LiveFahrt {
        +laeuft : bool
        +starten(auftrag)
        +neu()
        +taste(name, unten)
        +loslassen()
        +bild(dt) Bildzustand
        +beenden()
    }
    class Anzeige {
        +vier : bool
        +kraefte, spur, schwimmwinkel : bool
        +instrumente, bordcomputer : bool
        +momentanpolachse : bool
        +verstaerkung : 1, 2 oder 3
        +waehleKamera(bild, nummer)
        +umschalten(bild)
        +bilder(auto) 1 oder 4
    }
    class Tastatur {
        +taste(name, unten) bool
    }
    class Export {
        +laeuft : bool
        +anteil : float
        +messwerteSpeichern()
        +bildSpeichern(was)
        +videoStarten()
        +weiter()
        +abbrechen()
    }

    Steuerung *-- "1" Einstellungen
    Steuerung *-- "1" Fahrten
    Steuerung *-- "1" Wiedergabe
    Steuerung *-- "1" LiveFahrt
    Steuerung *-- "1" Export
    Steuerung *-- "1" Anzeige
    Steuerung *-- "1" Tastatur
    Steuerung *-- Ereignis : meldet Änderungen
```

- **Ein Takt für alles:** Die Oberfläche ruft bei jedem Bild nur `steuerung.takt(dt)` auf. Die Steuerung rechnet weiter, spielt ab oder exportiert, je nach Zustand. In den Abläufen U6 bis U8 ist dieser Zwischenschritt zur besseren Übersicht weggelassen.
- **Ereignis statt Qt-Signal:** Wer sich mit `verbinden` anmeldet, erfährt von jeder Änderung. Ein Wort sagt, was neu ist, zum Beispiel „zeit“ oder „fahrt“.
- **Gesperrt an einer Stelle:** `Steuerung` prüft, ob gerade gerechnet, gefahren oder gespeichert wird. Deshalb ist in allen Oberflächen dasselbe gesperrt.

### Womit die Teile arbeiten

```mermaid
classDiagram
    direction LR

    class Einstellungen
    class Fahrten
    class Wiedergabe
    class LiveFahrt
    class Export
    class Lauf {
        <<aus manoever>>
    }
    class Tasten {
        <<aus manoever>>
    }
    class Anzeige
    class AutoZustand {
        +lage : Autolage
        +bildmass : Länge und Höhe
        +setzeLauf(lauf)
        +zeigen(zeit)
    }
    class Bildzustand {
        <<unveränderlich>>
        siehe unten
    }
    class Ergebnisordner {
        +freier_pfad(auftrag, endungen) Pfad
        +schreibe_auftrag(pfad, auftrag)
        +oeffnen()
    }
    class CsvSchreiber {
        +schreiben(pfad, aufzeichnung)
    }
    class Aufnahme {
        <<abstract>>
        +bild_png(pfad, zustand)*
        +diagramme_png(pfad, blatt)*
        +video_beginnen(pfad, bildrate)*
        +video_bild(zustand)*
        +video_abschliessen()*
        +video_abbrechen()*
        +stand()* Aufnahmestand
    }
    class Aufnahmestand {
        <<unveränderlich>>
        +ausstehend : int
        +fehler : str
    }

    Fahrten ..> Einstellungen : holt Auftrag
    Fahrten o-- "0..2" Lauf : A und B
    LiveFahrt --> "0..1" Lauf : fährt
    LiveFahrt *-- "1" Tasten
    Wiedergabe *-- "2" AutoZustand : A und B
    AutoZustand --> "0..1" Lauf : liest Messwerte
    Export ..> Wiedergabe : stellt Zeit ein
    Export *-- "1" Ergebnisordner
    Export *-- "1" CsvSchreiber
    Wiedergabe --> "1" Anzeige : holt Kamerabilder
    Wiedergabe ..> Bildzustand : erzeugt
    Export --> "1" Aufnahme : Bilder und Video
    Aufnahme ..> Aufnahmestand : liefert
```

`Aufnahme` ist nur eine Schnittstelle. Die Ausführung mit Qt heißt `Bildprozess` und steht in [U16](#u16-klassen-der-austauschbaren-oberflächen).

### Daten für ein Bild

Ein `Bildzustand` enthält alles für einen Augenblick der Animation. Er besteht nur aus Daten und passt deshalb in einen anderen Prozess.

```mermaid
classDiagram
    direction LR

    class Bildzustand {
        <<unveränderlich>>
        +zeit : float
        +umgefallen : je Pylone
        +kraefte, schwimmwinkel, spur : bool
        +instrumente, bordcomputer : bool
        +momentanpolachse : bool
        +verstaerkung : int
    }
    class Instrumentenwerte {
        <<unveränderlich>>
        +tempo, zweiter : float
        +tacho, skala : Zeigerskala
        +text, zusatz, titel : str
        +zeilen : Name und Wert als Text
    }
    class Zeigerskala {
        <<unveränderlich>>
        +einheit : str
        +von, bis, strich, teiler : float
        +rot_ab, gruen_bis : float
    }
    class Tafel {
        <<abstract>>
        +fuer(fahrzeug, titel)$ Tafel
        +werte(zeile) Instrumentenwerte
    }
    class Verbrennertafel {
        Drehzahl, Gang, Leistung
    }
    class Elektrotafel {
        Leistung, Ladezustand, Energie
    }
    class Autolage {
        <<unveränderlich>>
        +werte : Lage, Winkel, Tempo
        +raeder : je Rad Ort, Drehung, Kräfte
        +baender : Weg links und rechts
    }
    class Kamerabild {
        <<unveränderlich>>
        +name : str
        +stellung : Kamerastellung
        +pfeile : bool
    }
    class Buehne {
        <<unveränderlich>>
        +links, rechts : str
        +linien, pylonen : tuple
        +fahrzeuge : 1 oder 2
        +radnamen : von Fahrt A
        +/kraft_je_meter : N je m Pfeil
    }
    class Spurdaten {
        <<unveränderlich>>
        +orte, richtung, rutscht : Tabelle
    }
    class Fahrttext {
        <<unveränderlich>>
        +kurz, ergebnis, manoever : str
    }
    class Gestaltung {
        +farben(dunkel) Farben
        +hilfetext() str
        Texte, Tasten, Schriftgrößen
    }
    class Farben {
        <<unveränderlich>>
        +fahrt_a, fahrt_b, akzent : str
        +momentanpolachse : rot
        +raeder : 4 Farben, je Diagramm
    }

    Bildzustand *-- "1..2" Autolage
    Autolage *-- "1" Instrumentenwerte
    Instrumentenwerte --> "2" Zeigerskala : Tacho und zweites Instrument
    Tafel <|-- Verbrennertafel
    Tafel <|-- Elektrotafel
    Tafel ..> Instrumentenwerte : erzeugt
    Bildzustand *-- "1 oder 4" Kamerabild
    Bildzustand --> "1" Buehne
    Bildzustand --> "1..2" Spurdaten
    Gestaltung *-- "2" Farben : hell und dunkel
```

- `Buehne` und `Spurdaten` sind groß und ändern sich selten. Der `Bildprozess` überträgt sie nur, wenn sie neu sind.
- `Tafel` weiß, was ein Verbrenner und was ein Elektroauto anzeigt. `Tafel.fuer` liefert `AutoZustand` für jede Fahrt die passende Unterklasse. Die Skala des Tachos folgt aus der Höchstgeschwindigkeit des Fahrzeugs: bis 120 km/h beim Lkw, sonst bis 260 km/h.
- `kraft_je_meter` richtet sich nach dem schwersten Rad im Stand. Gewählt wird der kleinste Wert aus 5, 10 und 40 kN je Meter, bei dem dieser Pfeil höchstens 1,5 m lang ist. Maßgeblich sind die Ausgangswerte, damit ein Regler den Maßstab nicht ändert.
- `Fahrttext` ist die Zeile unter den Diagrammen. `Gestaltung` liefert allen Oberflächen dieselben Farben, Texte und Tasten.

## U5 Bausteine der 3D-Szene

Das Modul `szene/` enthält alles, was mit Qt Quick 3D gezeichnet wird. Die QML-Dateien zeigen nur an. FluentWinUI3 bindet sie direkt ins Fenster ein. Für Flet, Dear PyGui und den Export benutzt sie der `Zeichner` ohne Fenster. Er gehört zum `Bildarbeiter`, dem Programm im zweiten Prozess. Alle Kamerabilder blicken in **eine gemeinsame** 3D-Welt. Deshalb zeigen sie immer denselben Zeitpunkt.

```mermaid
classDiagram
    direction TB

    class Bildarbeiter {
        <<Python, zweiter Prozess>>
        +laufen()
    }
    class Zeichner {
        <<Python, ohne Fenster>>
        +groesse(breite, hoehe, teiler)
        +zeichnen() Bildpunkte
    }
    class SzenenBruecke {
        <<Python, QObject>>
        +setzen(zustand)
        +setzeGuete(guete)
        Werte für QML
    }
    class AutoBruecke {
        <<Python, QObject>>
        +setzeLage(lage)
    }
    class DiagrammBruecke {
        <<Python, QObject>>
        +setzeZeit(zeit)
        +ablesen(groesse)
    }
    class Bildflaeche {
        <<QML>>
        +teiler : Bildpunkte je Punkt
    }
    class Diagrammblatt {
        <<QML>>
        +titel : str
        +groessen : list
    }
    class Bildwand {
        <<QML>>
        +vier : bool
        +bedienung : Knöpfe im Bild
    }
    class Ansicht {
        <<QML>>
        +bild : 0 bis 3
        +legende : bool
    }
    class Instrumente {
        <<QML>>
        +werte : Instrumentenwerte
        +farbe : Farbe der Fahrt
        +nurText : bool
    }
    class Rundinstrument {
        <<QML>>
        +von, bis, wert : real
        +rotAb, gruenBis : real
    }
    class Bordcomputer {
        <<QML>>
        +werte : Instrumentenwerte
        +farbe : Farbe der Fahrt
        +nurText, mitZahlen : bool
    }
    class KameraRig {
        <<QML>>
        +stellung : Ziel, Winkel, Abstand
    }
    class Szene {
        <<QML, 3D>>
        Straße und Markierungen
        Pylonen
        Reifenspuren
    }
    class Auto {
        <<QML, 3D>>
        +zustand : AutoBruecke
        +durchsichtig : bool
        +verstaerkung : 1, 2 oder 3
    }
    class Kraefte {
        <<QML, 3D>>
        Pfeile und Schwimmwinkel
    }
    class Momentanpolachse {
        <<QML, 3D>>
        rote Linie, ein Punkt je Achse
    }
    class Pfeil {
        <<QML, 3D>>
        +laenge : real
    }
    class Diagramm {
        <<QML>>
        +groesse : str
    }
    class Netz {
        <<Python, QObject>>
        +setzen(punkte, normalen, dreiecke)
    }
    class Fahrzeugform {
        <<abstract>>
        +fuer(fahrzeug)$ Unterklasse
        +leuchten(fahrzeug)*
        +lenkrad(fahrzeug)*
        +enden(fahrzeug) vorn und hinten
        +teil : Blech, Glas, Aufbau …
    }
    class Karosserie {
        Kleinwagen, Limousine, SUV
    }
    class Nutzfahrzeug {
        Kastenwagen, Koffer, Kippmulde
    }
    class Traktorform {
        Radtraktor, Raupentraktor
    }
    class Stollennetz {
        baut schräge Stollen
    }
    class Raupenband {
        Band, Umlauf um die Rollen
        +weg : float
    }
    class Stollenreifen {
        +radius, breite : float
    }
    class Boden
    class Linien
    class Spur {
        +laden(daten, farbe)
        +bis(zeile)
    }
    class Belag {
        <<Python, Bildpunkte>>
        +art : trocken, nass, Schnee, Eis
    }

    Bildarbeiter *-- "1..2" Zeichner
    Bildarbeiter *-- "1" SzenenBruecke
    Zeichner *-- "0..1" Bildflaeche : Anzeige, PNG, Video
    Zeichner *-- "0..1" Diagrammblatt : Diagramm-PNG
    Diagrammblatt *-- "1..2" Diagramm
    Diagramm ..> DiagrammBruecke : liest Linien
    Bildflaeche *-- "1" Bildwand
    Bildflaeche *-- "1" Szene
    Bildflaeche *-- "1" Kraefte
    Bildwand *-- "4" Ansicht
    Bildwand *-- "2" Instrumente : Fahrt A und B
    Bildwand *-- "2" Bordcomputer : Fahrt A und B
    Instrumente *-- "2" Rundinstrument : Tacho und Drehzahl oder Leistung
    Instrumente ..> AutoBruecke : liest Werte
    Bordcomputer ..> AutoBruecke : liest Werte
    SzenenBruecke *-- "2" AutoBruecke : A und B
    Szene ..> SzenenBruecke : liest Werte
    Auto ..> AutoBruecke : liest Lage
    Ansicht *-- "3" KameraRig : eine je Ebene
    Ansicht ..> Szene : zeigt
    Ansicht ..> Kraefte : zeigt darüber
    Ansicht *-- "1" Momentanpolachse : ganz oben
    Momentanpolachse ..> AutoBruecke : liest Punkte
    Szene *-- "2" Auto : A und B
    Kraefte *-- Pfeil
    Netz <|-- Fahrzeugform
    Fahrzeugform <|-- Karosserie
    Fahrzeugform <|-- Nutzfahrzeug
    Fahrzeugform <|-- Traktorform
    Netz <|-- Stollennetz
    Stollennetz <|-- Raupenband
    Stollennetz <|-- Stollenreifen
    Netz <|-- Boden
    Netz <|-- Linien
    Netz <|-- Spur
    Auto ..> Karosserie
    Auto ..> Nutzfahrzeug
    Auto ..> Traktorform
    Auto ..> Raupenband
    Auto ..> Stollenreifen
    Szene ..> Boden
    Szene ..> Linien
    Szene ..> Spur
    Szene ..> Belag
```

- Die Kraftpfeile liegen in einer eigenen Ebene über dem Auto. So verdeckt die Karosserie sie nicht.
- Die `Momentanpolachse` liegt in einer weiteren Ebene darüber. So verdecken die Pfeile sie nicht. `Auto` dreht den Aufbau um diese Achse. **(2.5)**
- `Auto` zeichnet so viele Räder, wie in der `Autolage` stehen. Bei Zwillingsreifen sind es zwei Reifen nebeneinander, die sich gemeinsam drehen.
- `Karosserie` und `Nutzfahrzeug` bauen nur die Formen, die in ihrer Tabelle stehen, und bleiben sonst leer. `Auto` fragt deshalb nicht, welches Fahrzeug gerade fährt. **(2.4)**
- `Traktorform` baut Motorhaube, Kabine und Kotflügel. `Raupenband` zeichnet ein Band, das sich um den gefahrenen Weg weiterdreht, `Stollenreifen` einen Ackerreifen. Bei allen anderen Fahrzeugen bleiben sie leer. **(2.6)**
- Instrumente und Bordcomputer gehören zur `Bildwand`. Deshalb sind sie in allen drei Oberflächen, in PNG und Video gleich. Die `Bildwand` entscheidet auch, ob der Platz für Zeiger reicht.
- Beim Speichern zeichnet der `Zeichner` immer 1920 x 1080 Bildpunkte, egal wie groß das Fenster ist.
- `SzenenBruecke` und `DiagrammBruecke` sind die einzigen Stellen, an denen Werte der Steuerung in Qt-Eigenschaften übersetzt werden. FluentWinUI3 benutzt dieselben beiden Klassen.
- Im Fenster von FluentWinUI3 übernimmt `Main.qml` die Rolle von `Bildflaeche`.

## U6 Fahrt berechnen und abspielen

Feste Manöver werden zuerst ganz berechnet. Erst danach startet die Animation.

```mermaid
sequenceDiagram
    actor N as Vorführer
    participant O as Oberfläche
    participant W as Wiedergabe
    participant F as Fahrten
    participant E as Einstellungen
    participant L as Lauf
    participant M as Manoever
    participant X as Simulation

    N->>O: „Fahrt A berechnen“
    O->>F: berechne("A")
    F->>E: auftrag()
    E-->>F: Auftrag
    F->>L: neuer Lauf(auftrag)
    L->>M: start(fahrzeug, fahrbahn)

    alt Auftrag nicht möglich
        L-->>F: ValueError mit Meldung
        F-->>O: Meldung
        O-->>N: zeigt Grund und erlaubten Bereich
    else Auftrag in Ordnung
        M-->>L: Fahrzustand am Start
        L->>X: neue Simulation(fahrzeug, fahrbahn, start)
        loop jedes Bildschirmbild, bis die Fahrt fertig ist
            O->>F: weiterrechnen()
            F->>L: weiter(20), bis 0,02 s Rechenzeit vorbei sind
            loop 20 Schritte zu 1 ms
                L->>M: eingaben(sim)
                M-->>L: Lenkrad, Gas, Bremse
                L->>X: schritt(eingaben)
            end
            F-->>O: Meldung „… wird berechnet“
        end
        F->>W: zeigeFahrten(a, b)
        loop jedes Bildschirmbild
            O->>W: bild(dt)
            W-->>O: Bildzustand mit Lage, Rädern, Kameras
            O-->>N: 3D-Bilder und Zeitlinie
        end
    end
```

Die Berechnung läuft in kurzen Stücken von höchstens 0,02 s Rechenzeit. Dazwischen kann das Fenster neu zeichnen und bleibt bedienbar.

## U7 Freies Fahren

Hier laufen Rechnen und Zeigen gleichzeitig. `Lauf` und `Simulation` sind dieselben Klassen wie bei festen Manövern. Nur die Eingaben kommen von den Tasten. Was eine Taste bedeutet, weiß die Klasse `Tastatur` der Steuerung. Die Oberfläche meldet nur den Namen der Taste.

```mermaid
sequenceDiagram
    actor N as Vorführer
    participant O as Oberfläche
    participant V as LiveFahrt
    participant T as Tasten
    participant L as Lauf
    participant X as Simulation

    N->>O: Freie Fahrt starten
    O->>V: starten(auftrag)
    V->>L: neuer Lauf(auftrag), Auto steht

    loop jedes Bildschirmbild, bis Esc oder 600 s
        opt Taste gedrückt oder losgelassen
            N->>O: Tastendruck
            O->>V: taste(name, unten)
            V->>T: taste(name, unten)
        end
        O->>V: bild(dt)
        loop je 0,01 s vergangener Zeit
            V->>T: eingaben(sim)
            T-->>V: Lenkrad, Gas, Bremse
            V->>L: block(eingaben)
            L->>L: Eingaben merken
            loop 10 Schritte zu 1 ms
                L->>X: schritt(eingaben)
            end
        end
        V-->>O: Bildzustand
        O-->>N: Bild
    end

    N->>O: Esc
    O->>V: beenden()
    V->>L: beenden()
    L-->>V: Messwerte und Ergebnis
    V-->>O: Fahrt ansehen, speichern, wiederholen
```

## U8 Video speichern

Die Zeit im Video folgt aus der Bildnummer und nicht aus der Uhr. Deshalb passt die Länge auch dann, wenn das Speichern länger dauert als die Fahrt. Gezeichnet wird ohne Fenster. Der Ablauf ist in allen drei Oberflächen gleich und läuft auch bei minimiertem Fenster.

```mermaid
sequenceDiagram
    actor N as Vorführer
    participant O as Oberfläche
    participant E as Export
    participant W as Wiedergabe
    participant B as Bildprozess
    participant Z as Zeichner
    participant V as VideoSchreiber

    Note over Z,V: im zweiten Prozess
    N->>O: „Video“
    O->>E: videoStarten()
    E->>E: freien Dateinamen holen
    E->>B: video_beginnen(pfad, bildrate)
    B->>V: neuer VideoSchreiber(pfad)

    loop für jedes Bild, 30 je Sekunde
        O->>E: weiter()
        E->>B: stand()
        B-->>E: wie viele Bilder noch offen sind
        E->>W: setzeZeit(Bildnummer / 30 · Tempo)
        W-->>E: Bildzustand
        E->>B: video_bild(zustand)
        B->>Z: als_bild()
        Z-->>B: Bild in 1920 x 1080
        B->>V: bild(bild)
        E-->>O: Fortschritt in Prozent
    end

    alt alle Bilder geschrieben
        E->>B: video_abschliessen()
        B->>V: abschliessen()
        E-->>O: „Video gespeichert“
    else Abbruch oder Fehler
        E->>B: video_abbrechen()
        B->>V: abbrechen(), unfertige Datei löschen
        E-->>O: Grund anzeigen
    end
```

Bei minimiertem Fenster liefert das Betriebssystem keine Bildschirmbilder. Damit der Export trotzdem weiterläuft, kommt der Takt dann von woanders:

| Oberfläche | Takt beim Rechnen und Speichern |
|---|---|
| FluentWinUI3 | Zeitgeber von Qt, alle 4 ms |
| Dear PyGui | `Nebentakt`, sobald das Zeichnen länger als 0,2 s blockiert |
| Flet | die eigene Schleife, sie hängt nicht am Fenster |

Höchstens vier Bilder sind gleichzeitig unterwegs. So entsteht kein Stau, und der Export lässt sich jederzeit abbrechen.

## U9 Fahrt speichern und genau wiederholen

Gespeichert werden die Messwerte **und** der Auftrag. Beim Laden wird neu gerechnet.

```mermaid
sequenceDiagram
    actor N as Vorführer
    participant E as Export
    participant R as Ergebnisordner
    participant C as CsvSchreiber
    participant F as Fahrten
    participant A as Auftrag
    participant L as Lauf

    Note over N,L: Speichern
    N->>E: „Messwerte“
    E->>R: freier_pfad(auftrag, endungen)
    R-->>E: neuer Dateiname
    E->>C: schreiben(pfad, aufzeichnung)
    E->>R: schreibe_auftrag(pfad, auftrag)
    R->>A: als_json()
    A-->>R: Einstellungen und Eingaben
    R->>R: JSON neben die CSV-Datei schreiben
    E-->>N: „Gespeichert: …“

    Note over N,L: Wiederholen
    N->>F: „Fahrt laden“, JSON-Datei wählen
    F->>A: aus_json(text)
    A->>A: jeden Wert prüfen
    alt Datei ungültig
        A-->>F: ValueError mit Meldung
        F-->>N: „Diese Datei enthält keine gespeicherte Fahrt.“
    else Datei gültig
        F->>L: neuer Lauf(auftrag)
        L-->>F: gleiche Messwerte wie beim ersten Mal
        F-->>N: Animation
    end
```

## U10 Ein Rechenschritt

Diese Schritte laufen in `Simulation.schritt()` ab, 1000-mal je Sekunde Fahrt. Vor jedem Schritt steht die Klasse, die ihn ausführt.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 320}}}%%
flowchart LR
    Start((" ")) --> P1
    subgraph P1["1 Eingaben umsetzen"]
        direction TB
        Lenk["<b>Lenkung:</b> Lenkrad nachführen,<br/>höchstens 600 Grad pro Sekunde"] --> Reib["<b>Fahrbahn:</b> Reibwert<br/>an jedem Rad bestimmen"]
        Reib --> Antrieb["<b>Antrieb:</b> Moment verteilen,<br/>Leistung begrenzen. Beim Elektroauto<br/>ohne Gas: bremsen und laden"]
        Antrieb --> Brems["<b>Bremse:</b> Moment verteilen,<br/>beim Pkw 70 zu 30, sonst nach Achslast"]
        Brems --> Abs{"ABS an und<br/>über 4 km/h?"}
        Abs -- ja --> Regel["<b>AbsRegler:</b> Moment je Rad begrenzen,<br/>damit es nicht blockiert"]
        Abs -- nein --> Stand
        Regel --> Stand["<b>Antrieb:</b> Gang und Drehzahl oder<br/>Leistung und Energie nachführen"]
    end
    subgraph P2["2 Bewegung rechnen"]
        direction TB
        Rk["<b>RungeKutta4:</b> 4-mal die<br/>Bewegungsgleichungen auswerten"] --> Null["<b>Simulation:</b> Rad, das beim Bremsen<br/>durch null dreht, auf Stillstand setzen"]
        Null --> Kipp{"<b>Simulation:</b><br/>Kippt das Auto?"}
        Kipp -- ja --> Gekippt["„gekippt“ merken"]
    end
    subgraph P3["3 Aufzeichnen"]
        direction TB
        Zehn{"10. Schritt?"} -- ja --> Zeile["<b>Aufzeichnung:</b> Messwerte<br/>merken (alle 0,01 s)"]
    end
    P1 --> P2
    P2 --> P3
    P3 --> Ende(((" ")))
```

- Fehlt ein Pfeil mit „nein“, geht es direkt mit dem nächsten Teil weiter.
- **Raupentraktor (2.6):** Die `Bremse` hält ein Band nur als Ganzes an. Was innerhalb von „Bewegung rechnen“ dazukommt, zeigt [U25](#u25-raupenlaufwerk-in-einem-rechenschritt).
- „Kippt das Auto?“ heißt: Alle Räder einer Seite sind länger als 200 ms in der Luft (in Version 2.3 noch 50 ms), oder der Wankwinkel ist über 15 Grad.

**Eine Auswertung der Bewegungsgleichungen** übernimmt `Fahrzeugmodell`. Es fragt jedes `Rad` in dieser Reihenfolge ab: Einfederung, Radlast, Geschwindigkeit am Boden, Schlupf und Schräglauf, Reifenkraft. Danach werden alle Kräfte und Momente am Aufbau addiert. Die Formeln stehen in [SPEC.md, Abschnitt 6](../SPEC.md#6-technik-und-grenzen).

## U11 Zustände des Programms

```mermaid
stateDiagram-v2
    direction TB
    [*] --> Rechnet : Programmstart, Beispielfahrt

    Rechnet --> Spielt : Fahrt fertig
    Spielt --> Pause : Leertaste, Einzelbild oder Ende der Fahrt
    Pause --> Spielt : Leertaste
    Pause --> Rechnet : Fahrt berechnen oder laden
    Spielt --> Rechnet : Fahrt berechnen oder laden

    Pause --> FreiesFahren : freie Fahrt starten
    FreiesFahren --> FreiesFahren : R setzt das Auto zurück
    FreiesFahren --> Pause : Esc, Auto kippt oder 600 s

    Pause --> Videoexport : Video
    Videoexport --> Pause : fertig, abgebrochen oder Fehler
    Pause --> Bildexport : Bild oder Diagramme
    Bildexport --> Pause : gespeichert oder Fehler

    state "Freies Fahren" as FreiesFahren
```

- Startet der Nutzer einen Export oder eine freie Fahrt während des Abspielens, hält das Programm vorher an.
- Ist ein Auftrag nicht möglich, bleibt das Programm im bisherigen Zustand und zeigt eine Meldung.
- Während Berechnung, freier Fahrt und Videoexport sind Speichern, Laden und neue Berechnungen gesperrt.

## U12 Zustände einer Fahrt

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Geprueft : Lauf(auftrag)
    Geprueft --> Rechnet : weiter() oder block()
    Rechnet --> Rechnet : nächster Schritt
    Rechnet --> Fertig : Ende erreicht
    Fertig --> [*]

    state "Geprüft, Startzustand gefunden" as Geprueft
    state "Fertig, Messwerte und Ergebnis liegen vor" as Fertig
```

| Manöver | Endet, wenn |
|---|---|
| Stationäre Kreisfahrt | das Auto 1,5 m neben dem Kreis ist oder nicht mehr schneller wird, spätestens nach 180 s |
| Lenksprung | 5 s seit dem Einlenken vergangen sind |
| Doppelter Spurwechsel | das Heck 5 m hinter der Strecke ist oder das Auto steht, spätestens nach 15 s |
| Vollbremsung, Bremsen in der Kurve | das Auto langsamer als 0,5 km/h ist, spätestens nach 120 s |
| Freies Fahren | der Nutzer Esc drückt, spätestens nach 600 s |
| alle | das Auto kippt |

## U13 Zustände eines Rades

Der Zustand wird alle 0,01 s aufgezeichnet und steuert Felgenfarbe und Warntext.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Normal
    Normal --> Blockiert : Rad dreht unter 10 % des Tempos
    Blockiert --> Normal : Rad dreht wieder
    Normal --> Abgehoben : Radlast 0
    Abgehoben --> Normal : Radlast über 0
    Blockiert --> Abgehoben : Radlast 0
    Abgehoben --> Blockiert : Radlast über 0, Rad steht

    Blockiert : Blockiert, rote Felge
    Abgehoben : Abgehoben, orange Felge
```

Unter etwa 4 km/h wird „blockiert“ nicht gemeldet, weil das Rad dort ohnehin fast steht.

## U14 Klassen der Kameras und Diagramme

Jede Kamera beantwortet dieselbe Frage: Wo steht sie, wenn das Auto hier ist? Jede Messgröße kann dasselbe: Linien und einen Wert mit Einheit liefern.

```mermaid
classDiagram
    direction TB

    class Kamera {
        <<abstract>>
        +name : str
        +pfeile : bool
        +stellung(auto)* Kamerastellung
    }
    class Kamerastellung {
        <<unveränderlich>>
        +x, y, z : float
        +drehung, neigung, rollen : float
        +abstand : float
        +bildwinkel : float
    }
    class Verfolgerkamera
    class Cockpitkamera {
        neigt sich mit
    }
    class Draufsichtkamera {
        +dreht_mit : bool
    }
    class Begleitkamera {
        -_richtung : float
        neigt sich nicht mit
    }
    class FreieKamera {
        +drehen(dx, dy)
        +zoomen(stufen)
    }
    class Streckenrandkamera {
        steht am Zuschauerplatz
    }
    class Anzeige {
        +anmelden(kamera) int
        +bilder(auto) 1 oder 4
    }
    class Kamerabild {
        <<unveränderlich>>
        Name, Stellung, Pfeile
    }

    Anzeige o-- "*" Kamera : kennt alle
    Anzeige ..> Kamerabild : erzeugt
    Kamera ..> Kamerastellung : liefert
    Kamera <|-- Verfolgerkamera
    Kamera <|-- Cockpitkamera
    Kamera <|-- Draufsichtkamera
    Kamera <|-- Begleitkamera
    Kamera <|-- FreieKamera
    Kamera <|-- Streckenrandkamera

    note for Begleitkamera "3 Objekte: Seite, Front und Heck"
```

```mermaid
classDiagram
    direction TB

    class Messgroesse {
        <<abstract>>
        +name, einheit : str
        +ab_achsen : int
        +titel(achsen) str
        +linien(aufzeichnung)* list
        +wert_text(aufzeichnung) tuple
        +diagramm(aufzeichnungen) Diagrammdaten
        +ablesen(zeilen) Ablesung
    }
    class Einzelgroesse {
        1 Linie, zum Beispiel Gierrate
    }
    class Radgroesse {
        Achse 1 und 2 oder 3 und 4
        2 oder 4 Linien, zum Beispiel Radlasten
    }
    class Schraeglauf {
        rechnet in Grad um
    }
    class Reibungskreis {
        längs über quer
    }
    class Achse {
        <<unveränderlich>>
        +von, bis, schritt : float
        +striche() Werte und Texte
    }
    class Diagrammdaten {
        <<unveränderlich>>
        +name, titel, einheit : str
        +kurven : je Fahrt 1, 2 oder 4 Linien
        +radnamen : je Linie
        +kreis, mit_b : bool
    }
    class Ablesung {
        <<unveränderlich>>
        +texte, punkte : je Fahrt
    }
    class Diagrammblatt {
        <<unveränderlich>>
        +titel : str
        +zeit : float
    }

    Messgroesse <|-- Einzelgroesse
    Messgroesse <|-- Radgroesse
    Radgroesse <|-- Schraeglauf
    Messgroesse <|-- Reibungskreis
    Messgroesse ..> Diagrammdaten : erzeugt
    Messgroesse ..> Ablesung : erzeugt
    Diagrammdaten *-- "2" Achse : runde Grenzen
    Diagrammblatt o-- "1..2" Diagrammdaten
    Diagrammblatt o-- "1..2" Ablesung
```

Motordrehzahl und Leistung **(2.3)** sind zwei weitere Objekte von `Einzelgroesse`, eine neue Klasse war dafür nicht nötig.

Auch die Räder der dritten und vierten Achse **(2.4)** brauchen keine neue Klasse. Für sie gibt es weitere Objekte von `Radgroesse` und `Schraeglauf`. Sie erscheinen in der Liste nur, wenn eine der gezeigten Fahrten so viele Achsen hat.

Eine neue Kamera ist eine Unterklasse von `Kamera`. Mit `Anzeige.anmelden` erscheint sie in jeder Oberfläche. Das `Diagrammblatt` fasst die gezeigten Diagramme für die PNG-Datei zusammen.

## U15 Klassen von Fahrer und Strecke

Ein Manöver setzt sich aus Fahrer, Tempomat und Strecke zusammen. So lassen sich diese Teile einzeln prüfen und austauschen.

```mermaid
classDiagram
    direction TB

    class Manoever {
        <<abstract>>
    }
    class Fahrer {
        <<abstract>>
        +lenkrad(sim)* float
    }
    class Spurwechselfahrer {
        Vorhalt und Stärke je Fahrzeugart
    }
    class Kreisfahrer {
        +VORAUSSCHAU : 0,45 s
        +abstand(sim) float
    }
    class Tempomat {
        +gas(sim, soll) float
    }
    class Strecke {
        +pylonen : Tabelle
        +beruehrungen(fahrzeug, aufzeichnung) Zeiten
    }
    class Spurwechselstrecke {
        +gassen : list
        +laengenfaktor : 1 oder 2,5
        +solllinie(x) Lage, Steigung, Krümmung
    }
    class Fahrzeugart {
        siehe U22
    }
    class Uebungsplatz {
        Slalom und Kreis
    }

    Manoever *-- "0..1" Fahrer
    Manoever *-- "0..1" Tempomat
    Manoever *-- "1" Strecke
    Fahrer <|-- Spurwechselfahrer
    Fahrer <|-- Kreisfahrer
    Strecke <|-- Spurwechselstrecke
    Strecke <|-- Uebungsplatz
    Spurwechselfahrer --> "1" Spurwechselstrecke : folgt der Solllinie
    Spurwechselfahrer ..> Fahrzeugart : liest seine Zahlen
    Spurwechselstrecke ..> Fahrzeugart : liest den Faktor
```

`Strecke` selbst steht für eine freie Fahrbahn ohne Pylonen. Sie gilt für Kreisfahrt, Lenksprung und Bremsen.

## U16 Klassen der austauschbaren Oberflächen

Drei abstrakte Klassen in `steuerung/` legen fest, was eine Oberfläche, eine Bildquelle und eine Aufnahme können müssen. Die Steuerung kennt nur diese Schnittstellen. Wer sie ausfüllt, entscheidet `main.py`.

```mermaid
classDiagram
    direction TB

    class Oberflaeche {
        <<abstract>>
        +name : str
        +starten()*
        +beenden()*
    }
    class Bildquelle {
        <<abstract>>
        +groesse(breite, hoehe, teiler)*
        +zeigen(zustand)*
        +neuestes()* Bild
        +beenden()*
    }
    class Bild {
        <<unveränderlich>>
        +nummer, breite, hoehe : int
        +punkte : Bildpunkte
    }
    class Aufnahme {
        <<abstract>>
        siehe U4
    }
    class Steuerung
    class FluentOberflaeche {
        QML, 3D direkt im Fenster
    }
    class FluentBruecke {
        <<QObject>>
        +bild(dt)
        Steuerung für QML
    }
    class FletOberflaeche {
        zeigt Bilder der Bildquelle
    }
    class DearPyGuiOberflaeche {
        zeigt Bilder der Bildquelle
    }
    class Oberflaechenkatalog {
        +namen() list
        +fehlende_pakete(name) list
        +installation(name) Befehl
        +lade(name) Klasse
    }
    class Eintrag {
        <<unveränderlich>>
        +modul, klasse : str
        +pakete : tuple
        +anforderungen : str
    }

    Oberflaechenkatalog *-- "3" Eintrag
    Bildquelle ..> Bild : liefert
    Oberflaechenkatalog ..> Oberflaeche : lädt genau eine
    Oberflaeche <|-- FluentOberflaeche
    Oberflaeche <|-- FletOberflaeche
    Oberflaeche <|-- DearPyGuiOberflaeche
    Oberflaeche --> "1" Steuerung : bedient
    FluentOberflaeche *-- "1" FluentBruecke
    FletOberflaeche --> "1" Bildquelle
    DearPyGuiOberflaeche --> "1" Bildquelle
    Steuerung --> "1" Aufnahme : für Export
```

Im Modul `szene/` erfüllt eine Klasse beide Aufgaben rund ums Bild:

```mermaid
classDiagram
    direction LR

    class Bildquelle {
        <<abstract>>
    }
    class Aufnahme {
        <<abstract>>
    }
    class Bildprozess {
        <<im Hauptprogramm>>
        startet erst, wenn er gebraucht wird
        -_leitung : Pipe
    }
    class Bildarbeiter {
        <<im zweiten Prozess>>
        +starte(leitung, speichername)
        +laufen()
    }
    class Bildspeicher {
        +ablegen(breite, hoehe, punkte)
        +neuestes() Bild
        3 Plätze, damit nie ein halbes Bild zu sehen ist
    }
    class Zeichner {
        <<im zweiten Prozess>>
        +groesse(breite, hoehe, teiler)
        +zeichnen() Bildpunkte
        +als_bild() Bild
    }
    class VideoSchreiber {
        <<im zweiten Prozess>>
        +bild(bild)
        +abschliessen()
        +abbrechen()
    }

    Bildquelle <|-- Bildprozess
    Aufnahme <|-- Bildprozess
    Bildprozess --> "0..1" Bildarbeiter : startet, schickt Zustände
    Bildprozess *-- "1" Bildspeicher : liest
    Bildarbeiter --> "1" Bildspeicher : schreibt
    Bildarbeiter *-- "1..2" Zeichner
    Bildarbeiter *-- "0..1" VideoSchreiber
```

### Bausteine der Fenster

Bei FluentWinUI3 ist jeder Teil des Fensters eine QML-Datei. Flet und Dear PyGui bauen ihr Fenster in Python. Beide Ordner sind gleich gegliedert, die Klassen heißen gleich und haben dieselbe Aufgabe.

```mermaid
classDiagram
    direction LR

    class FletOberflaeche
    class DearPyGuiOberflaeche
    class Einstellungsspalte {
        Fahrzeug, Fahrbahn, Manöver, Anzeigen
        +auffrischen(worte)
    }
    class Werkzeugleiste {
        Speichern, Laden, Hilfe, Kameras
        +auffrischen(worte)
    }
    class Bildflaeche {
        +zeigen(zustand)
        +auffrischen(worte)
    }
    class Zeitleiste {
        +auffrischen(worte)
    }
    class Diagramm {
        +setzeGroesse(breite, hoehe)
        +fuellen()
        +auffrischen(worte)
    }
    class Ergebnis {
        Texte und Meldungen
        +auffrischen(worte)
    }
    class Dialoge {
        +laden()
        +ordner()
        +hilfe()
    }
    class Tasten {
        übersetzt Tastennamen
    }
    class Thema {
        +setze(dunkel)
        +/farben : Farben
    }
    class Bausteine {
        +karte(titel)
        +knopf(text, tun)
        +sperren(gesperrt)
    }
    class Zahlenfeld {
        +setze(wert, gesperrt)
    }
    class Anzeigeprogramm {
        <<nur Flet>>
        +bereitstellen()
        +laden(ziel)
    }
    class Nebentakt {
        <<nur Dear PyGui>>
        +zeichnen()
    }

    FletOberflaeche *-- Einstellungsspalte
    FletOberflaeche *-- Werkzeugleiste
    FletOberflaeche *-- Bildflaeche
    FletOberflaeche *-- Zeitleiste
    FletOberflaeche *-- "2" Diagramm
    FletOberflaeche *-- Ergebnis
    FletOberflaeche *-- Tasten
    FletOberflaeche ..> Anzeigeprogramm : vor dem Start
    DearPyGuiOberflaeche *-- Einstellungsspalte
    DearPyGuiOberflaeche *-- Werkzeugleiste
    DearPyGuiOberflaeche *-- Bildflaeche
    DearPyGuiOberflaeche *-- Zeitleiste
    DearPyGuiOberflaeche *-- "2" Diagramm
    DearPyGuiOberflaeche *-- Ergebnis
    DearPyGuiOberflaeche *-- Tasten
    DearPyGuiOberflaeche *-- Nebentakt
    Werkzeugleiste ..> Dialoge : öffnet
    Einstellungsspalte *-- "*" Zahlenfeld
    Einstellungsspalte ..> Bausteine
    Bausteine ..> Thema
```

Im Code gibt es jede Klasse in beiden Ordnern einmal, ohne gemeinsame Oberklasse. Die Bibliotheken sind zu verschieden, und so lässt sich jeder Ordner löschen (Regel MO7). `auffrischen(worte)` bekommt die Wörter des Ereignisses und ändert nur, was betroffen ist. Diese `Tasten` melden Tastennamen, `manoever/` hat eine eigene Klasse `Tasten` für Lenkrad und Pedale ([U3](#u3-klassen-der-manöver)).

**Neue Oberfläche hinzufügen:** einen Ordner mit einer Unterklasse von `Oberflaeche` anlegen und eine Zeile im `Oberflaechenkatalog` ergänzen. Sonst ändert sich nichts.

## U17 Start und Wahl der Oberfläche

Geladen wird nur die gewählte Variante. Deshalb stört es nicht, wenn Flet oder Dear PyGui auf dem Computer fehlen.

```mermaid
sequenceDiagram
    actor N as Vorführer
    participant M as main.py
    participant K as Oberflaechenkatalog
    participant O as Oberflaeche
    participant S as Steuerung
    participant B as Bildprozess

    N->>M: Startbefehl, zum Beispiel --oberflaeche flet
    M->>K: fehlende_pakete("flet")
    K-->>M: Liste, im Normalfall leer
    alt Paket fehlt
        M-->>N: Befehl zum Installieren, Ende
    else alles vorhanden
        M->>K: lade("flet")
        K->>K: Ordner mit importlib laden
        K-->>M: Klasse der Oberfläche
        M->>B: neuer Bildprozess, noch nicht gestartet
        M->>S: neue Steuerung(aufnahme)
        M->>O: neue Oberfläche(steuerung, bildquelle)
        M->>S: berechne("A")
        M->>O: starten()
        O-->>N: Fenster mit Beispielfahrt
        loop jedes Bildschirmbild
            O->>S: takt(dt)
        end
        N->>O: Fenster schließen
        O-->>M: beendet
        M->>S: aufraeumen()
        M->>B: beenden()
    end
```

**Nur Flet:** Beim allerersten Start holt `Anzeigeprogramm.bereitstellen()` das Anzeigeprogramm von GitHub und vergleicht es mit einer festen Prüfsumme. Stimmt sie nicht, bricht das Programm ab. Danach läuft Flet ohne Internet.

## U18 3D-Bild in Flet und Dear PyGui

Flet und Dear PyGui können keine 3D-Szene zeichnen. Qt übernimmt das in einem zweiten Prozess. Die Bilder wandern über gemeinsamen Speicher, das ist ein Speicherbereich, den beide Prozesse lesen können.

```mermaid
sequenceDiagram
    participant O as Oberfläche
    participant S as Steuerung
    participant B as Bildprozess
    participant P as Bildspeicher
    participant A as Bildarbeiter
    participant Z as Zeichner

    O->>B: groesse(breite, hoehe, teiler)
    B->>A: zweiten Prozess starten

    loop jedes Bildschirmbild
        O->>S: takt(dt)
        S-->>O: Bildzustand
        O->>B: zeigen(zustand)
        opt höchstens 2 Zustände sind unterwegs
            B-)A: Zustand über die Leitung
        end
        O->>B: neuestes()
        B->>P: neuestes()
        P-->>O: letztes fertiges Bild
        O->>O: Bild im Fenster zeigen
    end

    loop im zweiten Prozess
        A->>A: neuesten Zustand nehmen, ältere verwerfen
        A->>Z: zeichnen()
        Z-->>A: Bildpunkte
        A->>P: ablegen(breite, hoehe, punkte)
    end
```

- **Zwei Prozesse statt Threads:** Auf dem Mac brauchen Qt und Dear PyGui beide den Hauptthread. Das geht nur getrennt. Flet benutzt denselben Weg, damit es nur eine Lösung gibt.
- **Ruckelt nicht bei Last:** Ist das Zeichnen zu langsam, lässt es Bilder aus. Bedienung und Berechnung laufen weiter.
- **Verzögerung:** Das gezeigte Bild ist rund zwei Bildschirmbilder alt, also etwa 0,03 s. **(Umsetzung)**
- **Auflösung:** Dear PyGui bekommt immer die volle Auflösung. Flet bekommt bewegte Bilder halb so fein. Steht das Bild 0,25 s lang still, kommt es in voller Auflösung.
- **Verstecktes Fenster:** Ist das Fenster minimiert, nimmt Flet keine Bilder mehr an. Sobald es wieder zu sehen ist, laufen sie weiter.

## U19 Klassen des Antriebs

Neu in Version 2.3. Vorher gab es nur eine Klasse `Antrieb`. Jetzt ist sie die Oberklasse von zwei Arten. Die `Antriebsdaten` gehören zum Fahrzeug und bauen den passenden Antrieb. So muss niemand abfragen, ob es ein Elektroauto ist.

```mermaid
classDiagram
    direction TB

    class Fahrzeug {
        <<unveränderlich>>
        +antrieb : vorn, hinten oder allrad
        +antriebsdaten : Antriebsdaten
    }
    class Antriebsdaten {
        <<abstract>>
        +REGLER : nur bei diesem Antrieb
        +/reglerwerte : dict
        +aus_json(eintrag)$ Antriebsdaten
        +baue(fahrzeug, schritt)* Antrieb
        +mit_reglern(werte) Antriebsdaten
    }
    class Verbrennerdaten {
        <<unveränderlich>>
        +gaenge : tuple
        +achse : float
        +leerlauf, hoechstdrehzahl : float
        +schaltwerte : 4 Zahlen
    }
    class Elektrodaten {
        <<unveränderlich>>
        +drehmoment, uebersetzung : float
        +hoechsttempo : float
        +kapazitaet : float
        +ladeleistung, rekuperation : float
    }
    class Antrieb {
        <<abstract>>
        +/stand : Antriebsstand
        +groesstes_moment(drehzahlen, tempo) float
        +momente(gas, raeder, tempo) je Rad
        -_zugkraft(umfang)* float
        +moment_fuer(gas, groesstes)* float
        +gas_fuer(moment, groesstes)* float
        +beginnen(gas, raeder)*
        +nachfuehren(gas, raeder, bremse)*
    }
    class Verbrenner {
        Zugkraft wie in Version 2.2
        ab 2.4 mit Begrenzer
    }
    class Elektroantrieb {
        +WIRKUNGSGRAD : 0,9
        +PEDAL_NULL : 10 %
    }
    class Variodaten {
        <<unveränderlich>>
        +leerlauf, nenndrehzahl : float
        +bei_hoechsttempo : float
    }
    class Getriebe {
        <<abstract>>
        +/gang : int oder keiner
        +drehzahl : float
        +waehlen(raddrehzahl, gas)*
        +nachfuehren(raddrehzahl, gas)*
    }
    class Stufengetriebe {
        schaltet, bis 2.5 Getriebe genannt
    }
    class Variogetriebe {
        +TRAEGHEIT : 0,4 s
        stufenlos, ohne Gang
    }
    class Batterie {
        +/ladezustand : float
        +verbraucht : float
        +zurueckgewonnen : float
        +belasten(leistung, dauer)
    }
    class AbsRegler {
        +begrenze(moment, lage) float
    }
    class Antriebsstand {
        <<unveränderlich>>
        +motordrehzahl : float
        +gang : int
        +leistung : float
        +ladezustand : float
        +verbraucht, zurueckgewonnen : float
    }
    class Simulation

    Fahrzeug *-- "1" Antriebsdaten
    Antriebsdaten <|-- Verbrennerdaten
    Antriebsdaten <|-- Variodaten
    Antriebsdaten <|-- Elektrodaten
    Antriebsdaten ..> Antrieb : baut
    Simulation *-- "1" Antrieb
    Antrieb <|-- Verbrenner
    Antrieb <|-- Elektroantrieb
    Antrieb ..> Antriebsstand : liefert
    Verbrenner *-- "1" Getriebe
    Getriebe <|-- Stufengetriebe
    Getriebe <|-- Variogetriebe
    Elektroantrieb *-- "1" Batterie
    Elektroantrieb ..> AbsRegler : begrenzt Schlupf beim Laden
```

- `gas_fuer` beantwortet die Frage „Welche Pedalstellung ergibt dieses Moment?“. `Simulation` und `Tempomat` brauchen sie, weil beim Elektroauto ein Teil des Pedalwegs zum Laden dient.
- `beginnen` stellt die Anzeige am Anfang der Fahrt ein, zum Beispiel den passenden Gang bei 100 km/h. Dabei vergeht keine Zeit.
- Die Oberklasse verteilt das Moment auf die Räder und begrenzt durchdrehende Räder. Seit Version 2.4 liest sie dafür den Antriebsanteil jeder Achse. Jede Unterklasse ergänzt nur, wie stark ihr Motor zieht.
- `Getriebe` ändert die Zugkraft nicht. Deshalb bleiben alle bisherigen Fahrten gleich (Prüfung C7).
- **Stufenlos (2.6):** Traktoren benutzen denselben `Verbrenner` wie Pkw und Lkw, nur mit `Variogetriebe`. Es hat keinen Gang. Der Bordcomputer zeigt dann „stufenlos“.
- **Neuer Antrieb:** Ein Hybrid wäre eine weitere Unterklasse von `Antrieb` mit eigenen `Antriebsdaten`. Vorhandene Klassen bleiben unverändert.

## U20 Zustände des Elektroantriebs

Neu in Version 2.3. Der Zustand folgt in jedem Rechenschritt aus Gaspedal, Bremse und Tempo.

```mermaid
stateDiagram-v2
    direction TB
    [*] --> Rollt : Auto steht

    Rollt --> Antreiben : Gas über 10 %
    Antreiben --> Laden : Gas unter 10 %
    Laden --> Antreiben : Gas über 10 %
    Laden --> Rollt : Tempo unter 5 km/h
    Laden --> Gemischt : Bremse getreten
    Gemischt --> Laden : Bremse gelöst
    Gemischt --> NurReibbremse : ABS regelt oder Tempo unter 5 km/h
    NurReibbremse --> Gemischt : ABS regelt nicht mehr
    NurReibbremse --> Rollt : Auto steht

    Antreiben : Antreiben, Zeiger rechts von der Null
    Laden : Laden, Motor bremst allein, Zeiger links von der Null
    Gemischt : Laden beim Bremsen, Motor und Reibbremse zusammen
    NurReibbremse : Nur Reibbremse, Zeiger auf null
    Rollt : Rollt oder steht, Zeiger auf null
```

- Steht der Regler „Rekuperation“ auf 0, entfällt „Laden“ ohne Bremse. Das Auto rollt dann frei.
- Das ABS regelt jedes Rad einzeln. „Nur Reibbremse“ gilt deshalb auch nur für das geregelte Rad.
- Zwischen 15 und 5 km/h geht die Wirkung langsam zurück, damit es keinen Ruck gibt.

## U21 Vom Motor zum Zeiger

Neu in Version 2.3. Die Werte werden beim Rechnen aufgezeichnet und beim Zeigen nur abgelesen. Deshalb stimmen Zeiger, Diagramm und CSV-Datei immer überein, auch in Zeitlupe und beim Zurückspringen.

```mermaid
sequenceDiagram
    participant X as Simulation
    participant A as Antrieb
    participant Z as Aufzeichnung
    participant W as AutoZustand
    participant T as Tafel
    participant B as SzenenBruecke
    participant Q as Instrumente

    Note over X,Z: beim Rechnen, jede Millisekunde
    X->>A: momente(gas, raeder, tempo)
    A-->>X: Antriebsmoment je Rad
    X->>A: nachfuehren(gas, raeder, bremse)
    A->>A: Gang und Drehzahl oder Leistung und Batterie
    opt jeder 10. Schritt
        X->>A: stand
        A-->>X: Antriebsstand
        X->>Z: anhaengen(zeile)
    end

    Note over W,Q: beim Zeigen, jedes Bildschirmbild
    W->>Z: zeile_bei(zeit)
    Z-->>W: Messwerte zu diesem Zeitpunkt
    W->>T: werte(zeile)
    T-->>W: Instrumentenwerte
    W-->>B: Bildzustand mit Autolage
    B->>Q: Werte für QML
    Q->>Q: Zeiger drehen, Zahlen schreiben
```

`Antrieb` und `Tafel` stehen hier für die passende Unterklasse. In Flet und Dear PyGui liegen `SzenenBruecke` und `Instrumente` im zweiten Prozess ([U18](#u18-3d-bild-in-flet-und-dear-pygui)).

## U22 Klassen des Fahrzeugs mit zwei bis vier Achsen

Neu in Version 2.4. Vorher hatte ein `Fahrzeug` Wertepaare für „vorn“ und „hinten“. Jetzt hat es eine Liste von Achsen. So rechnet ein einziges Modell vom Kleinwagen bis zum Lkw 8x8.

```mermaid
classDiagram
    direction LR

    class Fahrzeugkatalog {
        +namen() list
        +hole(name) Fahrzeug
    }
    class Fahrzeug {
        <<unveränderlich>>
        +name, form : str
        +masse, sp_laengs, sp_hoehe : float
        +massebereich : kleinste, größte
        +hoechsttempo : float
        +/radorte : x und y je Rad
        +/radlasten_stand : je Achse
        +/bremsanteile : je Achse
        +/stellgroessen : Regler und Grenzen
        +/wirksamer_radstand : float
        +/eigenlenkgradient : float
        +/momentanpolachse : Momentanpolachse
        +mit_reglern(werte) Fahrzeug
    }
    class Momentanpolachse {
        <<unveränderlich>>
        +UEBERSTAND : 1 m
        +punkte : Ort und Höhe je Achse
        +aus(achsen)$ Momentanpolachse
        +hoehe(ort) float
        +linie(front, heck) Punkte mit Enden
    }
    class Fahrzeugachse {
        <<unveränderlich>>
        +ort, spurweite, wankzentrum : float
        +feder, daempfer, stabi : float
        +reifenfeder, schraeg, nennlast : float
        +masse_rad, j_rad : float
        +radius, reifendaempfer : float
        +lenkanteil : 0 bis 1
        +antriebsanteil : 0 bis 1
        +lastanteil : in der Achsgruppe
        +/vorn : bool
        +zwilling : bool
    }
    class Fahrzeugart {
        <<unveränderlich>>
        +name, benennung : str
        +bremskraft, bremsaufbau, zugkraft : float
        +bremse_vorn : fest oder nach Achslast
        +einlauf_laengs, einlauf_quer : float
        +lenkwinkel, rollwiderstand : float
        +streckenfaktor : float
        +fahrer : Zahlen für den Spurwechsel
        +grenzen : je Regler
        +startwerte : je Manöver
        +antrieb_waehlbar : bool
        +ohne_regler : entfallende Regler
        +haelt_tempo, raupe : bool
        +/satzanfang, fuerwort : Der Lkw, Er
    }
    class Antriebsdaten {
        <<abstract>>
        siehe U19
    }
    class Fahrzeugmodell {
        +ableitungen(zustand, stellwerte) Bewegung
    }
    class Zustandsplan {
        <<unveränderlich>>
        +raeder : 4, 6 oder 8
        +/anzahl : 12 + 5 je Rad
        +hub, hubrate, dreh : erste Stelle
        +schlupf, schraeg : erste Stelle
    }
    class Rad {
        +nummer : int
        +x, y : float
    }
    class Aufzeichnung {
        +/radnamen : VL, VR oder 1L, 1R
    }

    Fahrzeugkatalog o-- "25" Fahrzeug
    Fahrzeug *-- "2..4" Fahrzeugachse
    Fahrzeug ..> Momentanpolachse : erzeugt
    Momentanpolachse ..> Fahrzeugachse : liest wankzentrum
    Fahrzeug --> "1" Fahrzeugart
    Fahrzeug *-- "1" Antriebsdaten
    Fahrzeugmodell --> "1" Fahrzeug
    Fahrzeugmodell *-- "1" Zustandsplan
    Fahrzeugmodell *-- "4, 6 oder 8" Rad
    Rad --> "1" Fahrzeugachse : zwei Räder je Achse
    Aufzeichnung ..> Zustandsplan : Zahl der Räder

    note for Fahrzeugart "5 Objekte: Pkw, Transporter, Lkw, Traktor und Raupentraktor"
```

- **Name:** Die Klasse heißt `Fahrzeugachse`, weil `Achse` im Programm schon die Achse eines Diagramms ist ([U14](#u14-klassen-der-kameras-und-diagramme)).
- **Momentanpolachse (2.5):** `punkte` sind Ort und `wankzentrum` jeder Achse. `linie` verlängert sie vorn und hinten mit gleicher Neigung. Dieselbe Höhe benutzen `Auto` und `Cockpitkamera` als Drehpunkt des Aufbaus.
- **Keine Unterklassen für Lkw:** Pkw, Transporter und Lkw rechnen gleich und unterscheiden sich nur in Zahlen. Deshalb sind sie drei Objekte einer Klasse (Entscheidung E28 in der [Architektur](ARCHITEKTUR.md#9-entscheidungen)).
- **Regler:** „Federn vorn“ ändert alle Achsen mit `vorn`, „Federn hinten“ alle übrigen. Dabei entstehen neue Achsen und ein neues Fahrzeug, das Original bleibt erhalten.
- **Bremskraft:** `bremsanteile` ist beim Pkw fest 70 zu 30. Bei Transporter und Lkw folgt sie aus den Achslasten beim Bremsen.
- **Wirksamer Radstand:** Bei zwei Achsen ist er der Radstand. Bei drei und vier Achsen folgt er aus Ort und Schräglaufsteifigkeit aller Achsen.
- **Neues Fahrzeug:** Ein 6x6 wäre ein weiterer Eintrag in `fahrzeuge.json`. Keine Klasse ändert sich.
- **Traktoren (2.6):** Was für sie dazukommt, zeigt [U24](#u24-klassen-der-traktoren).

## U23 Objekte des Lkw 8x4

Neu in Version 2.4. Das Diagramm zeigt keine Klassen, sondern die Objekte eines bestimmten Fahrzeugs mit ihren Werten. Die Räder gehören zum Rechenmodell dieses Lkw.

```mermaid
classDiagram
    direction TB

    class lkw["lkw : Fahrzeug"] {
        name = Lkw 8x4 32 t
        masse = 32000 kg
        hoechsttempo = 90 km/h
        wirksamer_radstand = 5,99 m
    }
    class art["art : Fahrzeugart"] {
        name = Lkw
        bremsaufbau = 0,4 s
        streckenfaktor = 2,5
    }
    class motor["motor : Verbrennerdaten"] {
        gaenge = 12
        hoechstdrehzahl = 2200 1/min
    }
    class a1["achse1 : Fahrzeugachse"] {
        ort = 0 m
        lenkanteil = 1
        antriebsanteil = 0
        zwilling = nein
    }
    class a2["achse2 : Fahrzeugachse"] {
        ort = 1,75 m
        lenkanteil = 0,7
        antriebsanteil = 0
        zwilling = nein
    }
    class a3["achse3 : Fahrzeugachse"] {
        ort = 5,05 m
        lenkanteil = 0
        antriebsanteil = 0,5
        zwilling = ja
    }
    class a4["achse4 : Fahrzeugachse"] {
        ort = 6,40 m
        lenkanteil = 0
        antriebsanteil = 0,5
        zwilling = ja
    }
    class r1["1L, 1R : Rad"] {
        Radlast 31,9 kN
    }
    class r2["2L, 2R : Rad"] {
        Radlast 31,9 kN
    }
    class r3["3L, 3R : Rad"] {
        Radlast 46,6 kN
    }
    class r4["4L, 4R : Rad"] {
        Radlast 46,6 kN
    }

    lkw --> art
    lkw *-- motor
    lkw *-- a1
    lkw *-- a2
    lkw *-- a3
    lkw *-- a4
    a1 <-- r1
    a2 <-- r2
    a3 <-- r3
    a4 <-- r4
```

- `ort` zählt ab der ersten Achse nach hinten.
- Beim **8x6** hätte zusätzlich `achse2` einen Antriebsanteil, beim **8x8** alle vier Achsen.
- Die Radlast gilt im Stand für ein Rad, bei Zwillingsreifen für das Reifenpaar.

## U24 Klassen der Traktoren

Das Diagramm zeigt nur, was für Traktoren dazukommt oder anders ist. Der Rest steht in [U19](#u19-klassen-des-antriebs) und [U22](#u22-klassen-des-fahrzeugs-mit-zwei-bis-vier-achsen).

```mermaid
classDiagram
    direction LR

    class Fahrzeug {
        <<unveränderlich>>
        +massebereich : leer bis zulässig
        +/wirksamer_radstand : float
    }
    class Fahrzeugart {
        <<unveränderlich>>
        +raupe : bool
        +haelt_tempo : bool
        +mit_abs : bool
        +ohne_regler : tuple
        +streckenfaktor : 2
    }
    class Fahrzeugachse {
        <<unveränderlich>>
        +radius : float
        +reifendaempfer : float
        +reifenbreite : nur für das Bild
        +vorn : bool
    }
    class Fahrzeugmodell {
        +ableitungen(zustand, stellwerte) Bewegung
    }
    class Raupenlaufwerk {
        +verhaeltnis(lenkwinkel) je Auflagestelle
        +koppeln(ableitung, zustand, lenkwinkel, fest)
    }
    class Rad {
        +radlast(hub, rate) float
    }
    class Bremse {
        bremst und blockiert ein Band als Ganzes
    }
    class Variodaten {
        <<unveränderlich>>
    }
    class Spurwechsel {
        +hindernis(a, b)$ str
    }
    class Traktorform
    class Raupenband
    class Stollenreifen

    Fahrzeug --> "1" Fahrzeugart
    Fahrzeug *-- "2 oder 4" Fahrzeugachse
    Fahrzeug *-- "1" Variodaten
    Fahrzeugmodell --> "1" Fahrzeug
    Fahrzeugmodell *-- "0..1" Raupenlaufwerk : nur mit Raupen
    Fahrzeugmodell *-- "4 oder 8" Rad
    Rad --> "1" Fahrzeugachse
    Raupenlaufwerk ..> Rad : koppelt die Drehzahlen
    Bremse ..> Fahrzeugart : fragt raupe
    Spurwechsel ..> Fahrzeugart : Strecke und Tempo halten
    Traktorform ..> Fahrzeug : liest Maße
    Raupenband ..> Fahrzeugachse : liest Ort und Breite
    Stollenreifen ..> Fahrzeugachse : Radius und Breite
```

- **Radtraktor:** zwei Achsen wie ein Pkw, aber mit verschiedenem `radius`. Kein `Raupenlaufwerk`.
- **Raupentraktor:** vier `Fahrzeugachse`n ohne Lenkanteil. Jede steht für eine Auflagestelle auf beiden Seiten: Leitrad, vordere Laufrollen, hintere Laufrollen, Antriebsrad.
- **Warum „0..1“:** Alle Fahrzeuge ohne Raupen haben kein `Raupenlaufwerk`. Für sie läuft genau die gleiche Rechnung wie in Version 2.5 (Prüfung C10).
- **Entfallende Regler:** `ohne_regler` nennt zum Beispiel „Federn hinten“. Die Oberflächen fragen nur die Liste der Regler ab und brauchen keine Sonderfälle.

## U25 Raupenlaufwerk in einem Rechenschritt

Diese Schritte kommen beim Raupentraktor in jeder Auswertung der Bewegungsgleichungen dazu, also innerhalb von „Bewegung rechnen“ in [U10](#u10-ein-rechenschritt).

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 320}}}%%
flowchart TB
    Start((" ")) --> Lenk["<b>Raupenlaufwerk:</b> Der Lenkwinkel sagt,<br/>um wie viel ein Band schneller<br/>und das andere langsamer läuft"]
    Lenk --> Last["<b>Rad:</b> Radlast an allen<br/>acht Auflagestellen"]
    Last --> Schlupf["<b>Rad:</b> Schlupf und Schräglauf,<br/>daraus die Kraft an jeder Stelle"]
    Schlupf --> Fest{"Stehen die Bänder,<br/>und hält die Bremse?"}
    Fest -- ja --> Steht["<b>Raupenlaufwerk:</b> Alle acht<br/>Stellen drehen sich nicht"]
    Fest -- nein --> Summe["<b>Raupenlaufwerk:</b> Antrieb, Bremse und<br/>Reibung aller Stellen zusammenzählen"]
    Summe --> Gleich["<b>Raupenlaufwerk:</b> eine gemeinsame<br/>Beschleunigung, im Verhältnis<br/>der beiden Bänder verteilt"]
    Steht --> Aufbau["<b>Fahrzeugmodell:</b> Kräfte und Momente<br/>am Aufbau addieren"]
    Gleich --> Aufbau
    Aufbau --> Ende(((" ")))
```

- **Kein Rad lenkt.** Der Traktor dreht sich, weil das äußere Band schneller läuft und ihn herumschiebt.
- Beide Bänder hängen über das Lenkgetriebe zusammen. Deshalb genügt eine einzige Zahl für die Drehung aller acht Stellen.
