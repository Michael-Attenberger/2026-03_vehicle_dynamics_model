# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Strecken: Gassen und Pylonen, und die Prüfung, ob das Fahrzeug sie berührt."""
from math import cos, pi, sin

import numpy as np


class Strecke:
    """Eine freie Fahrbahn ohne Pylonen. Strecken mit Pylonen sind Unterklassen.

    Die Strecke merkt sich je Pylone, wann das Auto sie zum ersten Mal berührt hat."""
    PYLONEN_RADIUS = 0.14

    def __init__(self, pylonen=(), linien=()):
        self.linien = tuple(tuple(float(x) for x in linie) for linie in linien)      # je Linie x0, y0, x1, y1, …
        self.pylonen = np.array(pylonen, dtype=float).reshape(-1, 2)     # Tabelle (x, y)
        self.beruehrt_um = np.full(len(self.pylonen), np.inf)            # Zeit in s, unendlich = nie

    @classmethod
    def gerade(cls, striche, querlinie=None):
        """Mittellinie aus Strichen, auf Wunsch mit einer Querlinie bei diesem x."""
        linien = [(-40.0 + 12 * i, 0.0, -34.0 + 12 * i, 0.0) for i in range(striche)]
        return cls(linien=linien + ([] if querlinie is None else [(querlinie, -4.0, querlinie, 4.0)]))

    @classmethod
    def kreis(cls, radius):
        """Linkskreis mit Mittelpunkt (0, Radius)."""
        winkel = np.linspace(0, 2 * pi, 361)
        return cls(linien=[np.stack([radius * np.sin(winkel), radius - radius * np.cos(winkel)], 1).ravel()])

    # --- Berührungen ---
    @property
    def anzahl_beruehrt(self):
        return int(np.isfinite(self.beruehrt_um).sum())

    @property
    def text(self):
        n = self.anzahl_beruehrt
        return "keine Pylone berührt" if n == 0 else "1 Pylone berührt" if n == 1 else f"{n} Pylonen berührt"

    def pruefe_jetzt(self, sim):
        """Live: Welche Pylonen berührt das Auto in diesem Augenblick?"""
        if len(self.pylonen):
            treffer = self._trifft(sim.fahrzeug, sim.x, sim.y, sim.gier)[0]
            self.beruehrt_um[treffer & np.isinf(self.beruehrt_um)] = sim.t

    def beruehrungen(self, fahrzeug, aufzeichnung):
        """Wertet eine ganze Fahrt aus. Ergebnis: Zeitpunkt der ersten Berührung je Pylone."""
        if len(self.pylonen):
            t, *lage = (aufzeichnung.spalte(n) for n in ("t", "x", "y", "gier"))
            fein = np.linspace(t[0], t[-1], 3 * (len(t) - 1) + 1) if len(t) > 1 else t
            treffer = self._trifft(fahrzeug, *(np.interp(fein, t, werte) for werte in lage))
            self.beruehrt_um = np.where(treffer.any(axis=0), fein[treffer.argmax(axis=0)], np.inf)
        return self.beruehrt_um

    def _trifft(self, fz, x, y, gier):
        """Welche Pylonen berührt der Umriss des Autos? Ergebnis: Wahrheitstabelle (Zeitpunkt, Pylone)."""
        x, y, gier = (np.atleast_1d(np.asarray(a, dtype=float))[:, None] for a in (x, y, gier))
        dx, dy = self.pylonen[None, :, 0] - x, self.pylonen[None, :, 1] - y
        vor = dx * np.cos(gier) + dy * np.sin(gier) - fz.mitte_vor_schwerpunkt
        quer = dy * np.cos(gier) - dx * np.sin(gier)
        ab = np.hypot(np.maximum(np.abs(vor) - fz.laenge / 2, 0), np.maximum(np.abs(quer) - fz.breite / 2, 0))
        return ab < self.PYLONEN_RADIUS


class Spurwechselstrecke(Strecke):
    """Doppelter Spurwechsel in Anlehnung an ISO 3888-2: drei Gassen, passend zur Fahrzeugbreite.

    Für Lkw und Traktoren gilt die Norm nicht. Für sie sind alle Längen um den Längenfaktor größer (Entscheidung E31)."""
    GASSEN_X = ((0.0, 12.0), (25.5, 36.5), (49.0, 61.0))     # Anfang und Ende der Gassen in m

    def __init__(self, breite, laengenfaktor=1.0):
        self.laengenfaktor = laengenfaktor
        orte = [(x0 * laengenfaktor, x1 * laengenfaktor) for x0, x1 in self.GASSEN_X]
        self.ende = self.laenge(laengenfaktor)
        ein, mitte, aus = 1.1 * breite + 0.25, breite + 1.0, max(3.0, 1.3 * breite + 0.25)
        self.versatz = ein / 2 + 1.0 + mitte / 2
        # Je Gasse: Anfang, Ende, Mitte, Breite
        self.gassen = [(*ort, lage, weite) for ort, lage, weite in zip(orte, (0.0, self.versatz, 0.0), (ein, mitte, aus))]
        super().__init__([(x, mitte + seite * (weite / 2 + self.PYLONEN_RADIUS))
                          for x0, x1, mitte, weite in self.gassen for x in np.linspace(x0, x1, 5) for seite in (1, -1)],
                         [(x0, mitte + seite * weite / 2, x1, mitte + seite * weite / 2)
                          for x0, x1, mitte, weite in self.gassen for seite in (1, -1)])

    @classmethod
    def laenge(cls, laengenfaktor):
        """Vom Anfang der ersten bis zum Ende der letzten Gasse in m."""
        return cls.GASSEN_X[-1][1] * laengenfaktor

    def solllinie(self, x, frueh=2.7):
        """Ideallinie: seitliche Lage, Steigung und Krümmung.

        Die beiden Bögen beginnen etwas vor dem Ende der Gasse und enden etwas nach dem
        Beginn der nächsten. `frueh` ist dieser Vorlauf an der Einfahrt in m, gemessen auf der kurzen Strecke."""
        f = self.laengenfaktor
        for x0, x1, unten, oben in (((12.0 - frueh) * f, (25.5 + 3.0) * f, 0.0, self.versatz),
                                    ((36.5 - 2.4) * f, (49.0 + 2.0) * f, self.versatz, 0.0)):
            if x < x0:
                return unten, 0.0, 0.0
            if x < x1:
                weite, hub = x1 - x0, oben - unten
                q = (x - x0) / weite
                return (unten + hub * q ** 3 * (10 - 15 * q + 6 * q * q), hub * 30 * q * q * (1 - q) ** 2 / weite,
                        hub * 60 * q * (1 - q) * (1 - 2 * q) / weite ** 2)
        return 0.0, 0.0, 0.0

    def verfehlte_gassen(self, fahrzeug, aufzeichnung):
        """Anzahl der Gassen, aus denen die Fahrzeugmitte herausfährt, und der Gassen, die das Auto nie erreicht."""
        x, y, gier = (aufzeichnung.spalte(n) for n in ("x", "y", "gier"))
        vor = fahrzeug.mitte_vor_schwerpunkt
        mx, my = x + vor * np.cos(gier), y + vor * np.sin(gier)
        verlassen = offen = 0
        for x0, x1, mitte, weite in self.gassen:
            drin = (mx >= x0) & (mx <= x1)
            offen += int(not drin.any())
            verlassen += int((np.abs(my[drin] - mitte) > weite / 2).any())
        return verlassen, offen


class Uebungsplatz(Strecke):
    """Platz zum freien Fahren: eine Slalomreihe und ein Kreis."""

    def __init__(self):
        slalom = [(40.0 + 18 * i, 0.0) for i in range(8)]
        kreis = [(100 + 25 * cos(a), 60 + 25 * sin(a)) for a in np.linspace(0, 2 * pi, 24, endpoint=False)]
        super().__init__(slalom + kreis)
