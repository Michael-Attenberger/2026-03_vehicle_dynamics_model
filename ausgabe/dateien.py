"""Dateinamen, CSV-Datei mit Messwerten und JSON-Datei mit den Einstellungen."""
import re
from datetime import datetime
from pathlib import Path

import numpy as np

from modell.simulation import RAEDER, SP, schlupf_prozent, schwimmwinkel, umdrehungen

ORDNER = Path(__file__).resolve().parent.parent / "ergebnisse"
KURZNAMEN = {"kreis": "Kreisfahrt", "sprung": "Lenksprung", "spurwechsel": "Spurwechsel",
             "bremsen": "Vollbremsung", "kurve": "Kurvenbremsung", "frei": "FreieFahrt"}


def freier_pfad(auftrag, endungen, ordner=None, zusatz="", jetzt=None):
    """Neuer Dateiname ohne Endung. Vorhandene Dateien werden nie überschrieben."""
    ordner = Path(ordner or ORDNER)
    ordner.mkdir(parents=True, exist_ok=True)
    fahrzeug = re.sub(r"[^\w-]+", "-", auftrag.bezeichnung or auftrag.fahrzeug).strip("-") or "Fahrzeug"
    zeit = (jetzt or datetime.now()).strftime("%Y-%m-%d_%H%M")
    name = f"{zeit}_{fahrzeug}_{KURZNAMEN[auftrag.manoever]}{zusatz}"
    nummer = 1
    while True:
        pfad = ordner / (name if nummer == 1 else f"{name}_{nummer}")
        if not any(pfad.with_name(pfad.name + e).exists() for e in endungen):
            return pfad
        nummer += 1


def spalten(daten):
    """Alle Messgrößen mit Überschrift und lesbarer Einheit."""
    d = lambda n: daten[:, SP[n]]
    grad = np.degrees
    liste = [
        ("Zeit [s]", d("t"), 2), ("Position x [m]", d("x"), 4), ("Position y [m]", d("y"), 4),
        ("Geschwindigkeit [km/h]", np.hypot(d("u"), d("v")) * 3.6, 3),
        ("Längsbeschleunigung [m/s²]", d("ax"), 4), ("Querbeschleunigung [m/s²]", d("ay"), 4),
        ("Gierwinkel [Grad]", grad(d("gier")), 4), ("Gierrate [Grad/s]", grad(d("gierrate")), 4),
        ("Schwimmwinkel [Grad]", schwimmwinkel(d("u"), d("v")), 4),
        ("Wankwinkel [Grad]", grad(d("wank")), 4), ("Nickwinkel [Grad]", grad(d("nick")), 4),
        ("Lenkradwinkel [Grad]", grad(d("lenkrad")), 3),
        ("Gas [%]", 100 * d("gas"), 2), ("Bremse [%]", 100 * d("bremse"), 2)]
    for name, spalte, umrechnen, stellen in (
            ("Radlast {} [N]", "last", lambda x: x, 1), ("Längskraft {} [N]", "laengs", lambda x: x, 1),
            ("Seitenkraft {} [N]", "seite", lambda x: x, 1), ("Schlupf {} [%]", "schlupf", schlupf_prozent, 3),
            ("Schräglaufwinkel {} [Grad]", "schraeg", lambda x: grad(np.arctan(x)), 4),
            ("Drehzahl {} [1/min]", "drehzahl", umdrehungen, 2), ("Federweg {} [mm]", "federweg", lambda x: 1e3 * x, 3)):
        liste += [(name.format(r), umrechnen(d(f"{spalte}_{r}")), stellen) for r in RAEDER]
    return liste


def schreibe_csv(pfad, daten):
    """Semikolon, Dezimalkomma und UTF-8 mit Kennung, damit deutsches Excel alles richtig liest."""
    liste = spalten(daten)
    texte = [[f"{x:.{stellen}f}".replace(".", ",") for x in werte] for _, werte, stellen in liste]
    with open(pfad, "x", encoding="utf-8-sig", newline="") as f:
        f.write(";".join(name for name, _, _ in liste) + "\r\n")
        f.writelines(";".join(zeile) + "\r\n" for zeile in zip(*texte))


def speichere_messwerte(lauf, ordner=None, zusatz=""):
    """CSV und JSON nebeneinander. Ergebnis: Pfad der CSV-Datei."""
    pfad = freier_pfad(lauf.auftrag, (".csv", ".json"), ordner, zusatz)
    csv = pfad.with_name(pfad.name + ".csv")
    schreibe_csv(csv, lauf.daten)
    with open(pfad.with_name(pfad.name + ".json"), "x", encoding="utf-8") as f:
        f.write(lauf.auftrag.als_json())
    return csv
