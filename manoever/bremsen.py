# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Bremsmanöver: geradeaus und in der Kurve."""
from math import cos, degrees, hypot, sin

import numpy as np

from modell.einheiten import KMH, zahl_text

from .manoever import Bremsmanoever, Manoever
from .strecke import Strecke


class Vollbremsung(Bremsmanoever):
    """Mit festem Lenkrad geradeaus bremsen."""
    schluessel, name, kurzname = "bremsen", "Vollbremsung geradeaus", "Vollbremsung"
    stellgroessen = {"tempo": Manoever.tempobereich(30, 200, 100)}

    def __init__(self, parameter, eingaben=()):
        super().__init__(parameter, eingaben)
        self.strecke = Strecke.gerade(60, querlinie=parameter["tempo"] * KMH * self.BREMSBEGINN)
        self.drehung = 0.0       # so weit dreht sich das Fahrzeug, in Grad, positiv nach links

    def zuschauerplatz(self):
        return self._bis_zum_halt(0.7), -12.0

    def _anfang(self):
        return self._gleichmaessig(self._parameter["tempo"] * KMH)

    def eingaben(self, sim):
        return self._bremsen(sim, 0.0)

    def ergebnis(self, aufzeichnung):
        text = super().ergebnis(aufzeichnung)
        self.drehung = degrees(float(aufzeichnung.spalte("gier")[-1]))
        betrag, seite = abs(self.drehung), "links" if self.drehung > 0 else "rechts"
        if betrag > 360:
            text += f" {self.satzanfang} dreht sich dabei {zahl_text(betrag / 360, 1)}-mal nach {seite} um sich selbst."
        elif betrag > 5:
            text += f" {self.satzanfang} dreht sich dabei um {betrag:.0f} Grad nach {seite}."
        return text


class Kurvenbremsung(Bremsmanoever):
    """In einer Linkskurve mit festem Lenkrad bremsen."""
    schluessel, name, kurzname = "kurve", "Bremsen in der Kurve", "Kurvenbremsung"
    stellgroessen = {"radius": Manoever.RADIUS, "tempo": Manoever.tempobereich(30, 150, 80)}

    def __init__(self, parameter, eingaben=()):
        super().__init__(parameter, eingaben)
        self.strecke = Strecke.kreis(self.radius)
        self.nach_aussen = 0.0   # Abstand vom Kreis am Ende in m, positiv = außerhalb

    def zuschauerplatz(self):
        winkel, aussen = self._bis_zum_halt(0.6) / self.radius, self.radius + 13
        return aussen * sin(winkel), self.radius - aussen * cos(winkel)

    def _anfang(self):
        zustand = self._gleichmaessig(self._parameter["tempo"] * KMH, self.radius)
        # Die Bahn des Schwerpunkts soll am Start den Kreis berühren
        return zustand.versetzt(gier=-np.arctan2(zustand.quertempo, zustand.laengstempo))

    def eingaben(self, sim):
        return self._bremsen(sim, sim.lenkrad)

    def ergebnis(self, aufzeichnung):
        text = super().ergebnis(aufzeichnung)
        x, y = aufzeichnung.spalte("x")[-1], aufzeichnung.spalte("y")[-1]
        self.nach_aussen = hypot(x, y - self.radius) - self.radius
        wo = "außerhalb" if self.nach_aussen > 0 else "innerhalb"
        return text + f" {self.satzanfang} steht {zahl_text(abs(self.nach_aussen), 1)} m {wo} des Kreises."
