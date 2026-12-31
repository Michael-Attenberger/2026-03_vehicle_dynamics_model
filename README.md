# 2026-03_vehicle_dynamics_model
The vehicle dynamics of a passenger car are simulated and animated based on a two-track model.

Das Programm berechnet, wie sich ein Pkw beim Lenken, Bremsen und Beschleunigen bewegt, und zeigt die Fahrt als 3D-Animation aus acht Blickwinkeln. Was es kann und wo seine Grenzen liegen, steht in [SPEC.md](SPEC.md).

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

## Starten

- Mac: `.venv/bin/python main.py`
- Windows: `.venv\Scripts\python main.py`

Die Bedienung erklärt der Knopf „Hilfe“ oben rechts. Gespeicherte Bilder, Videos und Messwerte liegen im Ordner `ergebnisse`.

Messwerte in R öffnen:

```r
fahrt <- read.csv2("ergebnisse/DATEINAME.csv", check.names = FALSE, fileEncoding = "UTF-8-BOM")
```

## Prüfen

```sh
.venv/bin/python -m tests.alle
```

Das dauert etwa eine halbe Minute. Dabei öffnet sich kurz ein Fenster. Es darf nicht minimiert werden.

## Lizenz

Der Quelltext steht unter der [MIT-Lizenz](LICENSE). Qt Quick 3D und Qt Graphs gibt es kostenlos nur unter der GPLv3. Wer ein fertiges Programmpaket mit Qt weitergibt, muss deren Regeln einhalten.
