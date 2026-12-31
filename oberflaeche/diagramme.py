"""Daten für die Diagramme: Auswahl der Größen, Verdichten der Linien, runde Achsen."""
from math import ceil, floor, log10

import numpy as np

from modell.fahrzeug import G, zahl_text
from modell.simulation import RAEDER, SP, schlupf_prozent, schwimmwinkel

RADNAMEN = ("vorn links", "vorn rechts", "hinten links", "hinten rechts")
_grad = np.degrees
_eins = lambda f: (lambda d: [f(d)])
_vier = lambda name, f: (lambda d: [f(d[:, SP[f"{name}_{r}"]]) for r in RAEDER])
# Name -> (Einheit, Nachkommastellen, Funktion mit 1 oder 4 Linien)
GROESSEN = {
    "Geschwindigkeit": ("km/h", 1, _eins(lambda d: 3.6 * np.hypot(d[:, SP["u"]], d[:, SP["v"]]))),
    "Längsbeschleunigung": ("m/s²", 1, _eins(lambda d: d[:, SP["ax"]])),
    "Querbeschleunigung": ("m/s²", 1, _eins(lambda d: d[:, SP["ay"]])),
    "Gierrate": ("Grad/s", 1, _eins(lambda d: _grad(d[:, SP["gierrate"]]))),
    "Schwimmwinkel": ("Grad", 1, _eins(lambda d: schwimmwinkel(d[:, SP["u"]], d[:, SP["v"]]))),
    "Wankwinkel": ("Grad", 1, _eins(lambda d: _grad(d[:, SP["wank"]]))),
    "Nickwinkel": ("Grad", 1, _eins(lambda d: _grad(d[:, SP["nick"]]))),
    "Lenkradwinkel": ("Grad", 0, _eins(lambda d: _grad(d[:, SP["lenkrad"]]))),
    "Radlasten": ("N", 0, _vier("last", lambda x: x)),
    "Schräglaufwinkel": ("Grad", 1, _vier("schraeg", lambda x: _grad(np.arctan(x)))),
    "Schlupf": ("%", 1, _vier("schlupf", schlupf_prozent)),
    "Reibungskreis": ("g", 2, None),        # längs über quer
}


def verdichten(x, y, punkte=700):
    """Weniger Punkte, aber jede Spitze bleibt: je Abschnitt der kleinste und der größte Wert."""
    n = len(x)
    if n <= punkte:
        return x, y
    k = ceil(n / (punkte // 2))
    voll = n // k * k
    block = y[:voll].reshape(-1, k)
    start = np.arange(0, voll, k)
    i = np.unique(np.concatenate([start + block.argmin(1), start + block.argmax(1), [0, n - 1]]))
    return x[i], y[i]


def achse(klein, gross, teile=4):
    """Runde Grenzen und Schrittweite."""
    if gross - klein < 1e-6:
        mitte = max(1.0, abs(gross))
        klein, gross = klein - mitte / 2, gross + mitte / 2
    roh = (gross - klein) / teile
    zehner = 10 ** floor(log10(roh))
    schritt = next(f * zehner for f in (1, 2, 2.5, 5, 10) if f * zehner >= roh * 0.999)
    return floor(klein / schritt + 1e-9) * schritt, ceil(gross / schritt - 1e-9) * schritt, schritt


def linien(name, daten):
    """Liste von (x, y) je Linie."""
    if name == "Reibungskreis":
        return [(daten[:, SP["ay"]] / G, daten[:, SP["ax"]] / G)]
    return [(daten[:, 0], y) for y in GROESSEN[name][2](daten)]


def wert_text(name, zeile):
    """Wert(e) zu einem Zeitpunkt als Text."""
    einheit, stellen, _ = GROESSEN[name]
    d = zeile[None]
    if name == "Reibungskreis":
        gesamt = float(np.hypot(d[0, SP["ax"]], d[0, SP["ay"]])) / G
        return [f"{zahl_text(gesamt, 2)} g"]
    return [f"{zahl_text(round(float(y[0]), stellen) + 0.0, stellen)} {einheit}" for _, y in linien(name, d)]
