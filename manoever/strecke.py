"""Strecke: Gassen und Pylonen, und die Prüfung, ob das Auto sie berührt."""
from math import cos, pi, sin

import numpy as np

PYLONEN_RADIUS = 0.14
# Doppelter Spurwechsel in Anlehnung an ISO 3888-2: Anfang und Ende der drei Gassen in m
GASSEN_X = ((0.0, 12.0), (25.5, 36.5), (49.0, 61.0))
STRECKENENDE = 61.0


def gassen(breite):
    """Gassen als (Anfang, Ende, Mitte, Breite). `breite` ist die Fahrzeugbreite."""
    ein, mitte, aus = 1.1 * breite + 0.25, breite + 1.0, max(3.0, 1.3 * breite + 0.25)
    versatz = ein / 2 + 1.0 + mitte / 2
    return [(*GASSEN_X[0], 0.0, ein), (*GASSEN_X[1], versatz, mitte), (*GASSEN_X[2], 0.0, aus)]


def pylonen_spurwechsel(breite):
    """Je Gasse fünf Pylonen auf jeder Seite, als Tabelle (x, y)."""
    punkte = []
    for x0, x1, mitte, weite in gassen(breite):
        for x in np.linspace(x0, x1, 5):
            for seite in (1, -1):
                punkte.append((x, mitte + seite * (weite / 2 + PYLONEN_RADIUS)))
    return np.array(punkte)


def pylonen_frei():
    """Übungsplatz: eine Slalomreihe und ein Kreis."""
    slalom = [(40.0 + 18 * i, 0.0) for i in range(8)]
    kreis = [(100 + 25 * cos(a), 60 + 25 * sin(a)) for a in np.linspace(0, 2 * pi, 24, endpoint=False)]
    return np.array(slalom + kreis)


def mitte_hinter_schwerpunkt(fz):
    """Abstand der Fahrzeugmitte vom Schwerpunkt, positiv nach vorn."""
    return fz.sp_laengs - fz.radstand / 2


def beruehrt(fz, x, y, gier, pylonen):
    """Welche Pylonen berührt der Umriss des Autos? x, y, gier dürfen Zeitreihen sein.

    Ergebnis: Wahrheitstabelle (Zeitpunkt, Pylone)."""
    x, y, gier = (np.atleast_1d(np.asarray(a, dtype=float))[:, None] for a in (x, y, gier))
    dx, dy = pylonen[None, :, 0] - x, pylonen[None, :, 1] - y
    vor = dx * np.cos(gier) + dy * np.sin(gier) - mitte_hinter_schwerpunkt(fz)
    quer = dy * np.cos(gier) - dx * np.sin(gier)
    ab = np.hypot(np.maximum(np.abs(vor) - fz.laenge / 2, 0), np.maximum(np.abs(quer) - fz.breite / 2, 0))
    return ab < PYLONEN_RADIUS


def zeit_der_beruehrung(fz, t, x, y, gier, pylonen):
    """Zeitpunkt der ersten Berührung je Pylone, unendlich = nie berührt."""
    if len(pylonen) == 0:
        return np.zeros(0)
    fein = np.linspace(t[0], t[-1], 3 * (len(t) - 1) + 1) if len(t) > 1 else t
    treffer = beruehrt(fz, np.interp(fein, t, x), np.interp(fein, t, y), np.interp(fein, t, gier), pylonen)
    return np.where(treffer.any(axis=0), fein[treffer.argmax(axis=0)], np.inf)


def gassen_verfehlt(fz, x, y, gier):
    """Zählt Gassen, in denen die Fahrzeugmitte außerhalb der Gasse liegt oder die nie erreicht werden."""
    versatz = mitte_hinter_schwerpunkt(fz)
    mx, my = x + versatz * np.cos(gier), y + versatz * np.sin(gier)
    fehler = 0
    for x0, x1, mitte, weite in gassen(fz.breite):
        drin = (mx >= x0) & (mx <= x1)
        fehler += int(not drin.any() or bool((np.abs(my[drin] - mitte) > weite / 2).any()))
    return fehler


def solllinie(x, versatz, frueh=2.7):
    """Ideallinie beim doppelten Spurwechsel: seitliche Lage, Steigung und Krümmung.

    Die beiden Bögen beginnen etwas vor dem Ende der Gasse und enden etwas nach dem
    Beginn der nächsten. `frueh` ist dieser Vorlauf an der Einfahrt in m."""
    for x0, x1, unten, oben in ((12.0 - frueh, 25.5 + 3.0, 0.0, versatz), (36.5 - 2.4, 49.0 + 2.0, versatz, 0.0)):
        if x < x0:
            return unten, 0.0, 0.0
        if x < x1:
            weite, hub = x1 - x0, oben - unten
            q = (x - x0) / weite
            return (unten + hub * q ** 3 * (10 - 15 * q + 6 * q * q), hub * 30 * q * q * (1 - q) ** 2 / weite,
                    hub * 60 * q * (1 - q) * (1 - 2 * q) / weite ** 2)
    return 0.0, 0.0, 0.0
