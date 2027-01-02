# 2026-03_vehicle_dynamics_model
The vehicle dynamics of passenger cars, vans, trucks and tractors are simulated and animated based on a two-track model.

Das Programm berechnet, wie sich ein Pkw, ein Transporter, ein Lkw oder ein Traktor beim Lenken, Bremsen und Beschleunigen bewegt, und zeigt die Fahrt als 3D-Animation aus acht Blickwinkeln. Zur Wahl stehen 25 Fahrzeuge: drei Autos mit Verbrennungsmotor, drei Elektroautos, ein Kleintransporter, neun Lkw mit zwei bis vier Achsen und neun Traktoren, einer davon auf Gummibändern. Tacho, Drehzahl- oder Leistungsanzeige und ein Bordcomputer sind im Bild zu sehen. Eine rote Linie zeigt auf Wunsch die Momentanpolachse, um die sich der Aufbau in der Kurve neigt. Was es kann und wo seine Grenzen liegen, steht in [SPEC.md](SPEC.md). Den Aufbau beschreiben die [Softwarearchitektur](doku/ARCHITEKTUR.md) und die [UML-Diagramme](doku/UML.md).

![Das Programm mit vier Ansichten, Instrumenten, Zeitleiste und zwei Diagrammen](doku/bilder/oberflaeche_fluent_hell.png)

Sechs der zehn Nutzfahrzeuge beim Bremsen, die Pfeile zeigen die Kräfte an jedem Rad:

![Kleintransporter, Lkw mit Koffer und Lkw mit Kippmulde mit Kraftpfeilen an den Rädern](doku/bilder/nutzfahrzeuge.png)

Die neun Traktoren beim Bremsen, vom Fendt 200 Vario bis zum Raupentraktor Fendt 1100 Vario MT:

![Acht Radtraktoren und ein Raupentraktor mit Kraftpfeilen an den Rädern](doku/bilder/traktoren.png)

**Hinweis zur Marke:** Fendt ist eine Marke des Herstellers AGCO. Dieses Projekt ist privat, gehört nicht zu Fendt oder AGCO und wird von ihnen nicht unterstützt. Die Namen dienen nur dazu, die Traktoren zu unterscheiden. Maße, Leergewicht, Leistung und Höchsttempo stammen aus veröffentlichten technischen Daten, alles andere ist geschätzt. Mit dem Modell lässt sich deshalb nicht beurteilen, wie ein echter Traktor fährt.

## Installieren

Nötig ist Python 3.12 oder neuer. Im Ordner des Programms einmal ausführen:

Mac:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install --require-hashes -r requirements.txt
```

Windows (noch nicht getestet):

```bat
py -m venv .venv
.venv\Scripts\python -m pip install --require-hashes -r requirements.txt
```

Das genügt für die Standard-Oberfläche. Für die beiden anderen kommt je eine Datei dazu. Auf Windows steht wieder `.venv\Scripts\python` am Anfang.

```sh
.venv/bin/python -m pip install --require-hashes -r requirements-dearpygui.txt
.venv/bin/python -m pip install --require-hashes -r requirements-flet.txt
```

## Starten

- Mac: `.venv/bin/python main.py`
- Windows: `.venv\Scripts\python main.py`

Das Programm gibt es mit drei Oberflächen. Alle können dasselbe, [Bilder und Vergleich](doku/OBERFLAECHEN.md) helfen bei der Wahl.

| Oberfläche | Zusatz zum Startbefehl |
|---|---|
| FluentWinUI3, Stil von Windows 11 | keiner |
| Dear PyGui, Stil eines Werkzeugs | `--oberflaeche dearpygui` |
| Flet, Stil Material 3 | `--oberflaeche flet` |

Beim ersten Start mit Flet lädt das Programm einmal 59 MB von GitHub und prüft sie. Sonst braucht es kein Internet.

Die Bedienung erklärt der Knopf „Hilfe“ oben im Fenster. Gespeicherte Bilder, Videos und Messwerte liegen im Ordner `ergebnisse`. Dort steht auch `protokoll.log` mit technischen Fehlern.

Messwerte in R öffnen:

```r
fahrt <- read.csv2("ergebnisse/DATEINAME.csv", check.names = FALSE, fileEncoding = "UTF-8-BOM")
```

## Prüfen

```sh
.venv/bin/python -m tests.alle
```

Das dauert rund fünf Minuten. Dabei öffnen sich mehrmals kurz Fenster. Sie dürfen nicht minimiert werden. Für Oberflächen, die nicht installiert sind, werden die Prüfungen übersprungen.

## License

This project is licensed under the GNU General Public License v3.0 (GPL-3.0-only) – see the [LICENSE](LICENSE) file for details.

The 3D and 2D chart views build on Qt Quick 3D and Qt Graphs, which are available only under GPLv3 (or a commercial Qt license) in their open-source variant. The combined work is therefore distributed under GPLv3. Qt Core and other Qt modules used here are under LGPLv3; see [THIRD_PARTY.md](THIRD_PARTY.md).

Commits up to `f818ff6` (version 2.4) were published under the MIT License and remain available under it.
