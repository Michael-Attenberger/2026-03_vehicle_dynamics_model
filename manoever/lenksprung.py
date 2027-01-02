# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Lenksprung: bei festem Tempo plötzlich einlenken."""
from math import degrees, inf, radians

import numpy as np

from modell import Startzustand, Stellgroesse
from modell.einheiten import KMH, zahl_text

from .fahrer import Tempomat
from .manoever import Manoever
from .strecke import Strecke


class Lenksprung(Manoever):
    """Geradeaus fahren und das Lenkrad plötzlich drehen."""
    schluessel, name, kurzname = "sprung", "Lenksprung", "Lenksprung"
    stellgroessen = {"tempo": Manoever.tempobereich(30, 150, 80),
                     "lenkrad": Stellgroesse("Lenkradwinkel", "Grad", 5, 180, 1, 0, 25)}
    EINLENKEN, ENDE = 1.0, 6.0   # in s

    def __init__(self, parameter, eingaben=()):
        super().__init__(parameter, eingaben)
        self._tempomat = Tempomat()
        self.strecke = Strecke.gerade(8)
        self.gierrate_ende = 0.0
        self.t90 = self.ueberschwingen = inf

    @classmethod
    def vorschlag(cls, fahrzeug, parameter=None):
        """Lenkradwinkel für die Querbeschleunigung, die zur Fahrzeugart passt, beim Pkw 4 m/s². Trockene Fahrbahn."""
        werte = super().vorschlag(fahrzeug, parameter)
        fahrt = Startzustand(fahrzeug).gleichmaessige_fahrt(
            werte["tempo"] * KMH, querbeschleunigung=fahrzeug.art.lenksprung)
        grenzen = cls.stellgroessen["lenkrad"]
        grad = degrees(fahrt.lenkwinkel * fahrzeug.lenkuebersetzung) if fahrt else grenzen.groesster
        return werte | {"lenkrad": max(grenzen.kleinster, min(grenzen.groesster, round(grad, 1)))}

    def zuschauerplatz(self):
        return 2.2 * self._parameter["tempo"] * KMH, -14.0

    def _anfang(self):
        return self._gleichmaessig(self._parameter["tempo"] * KMH)

    def eingaben(self, sim):
        if sim.t >= self.ENDE:
            return None
        ziel = radians(self._parameter["lenkrad"]) if sim.t >= self.EINLENKEN else 0.0
        return ziel, self._tempomat.gas(sim, self._parameter["tempo"] * KMH), 0.0

    def ergebnis(self, aufzeichnung):
        t, rate = aufzeichnung.spalte("t"), np.degrees(aufzeichnung.spalte("gierrate"))
        lenk = aufzeichnung.spalte("lenkrad")
        self.gierrate_ende = float(rate[-50:].mean())
        if self.gierrate_ende < 0.1:
            return f"{self.satzanfang} folgt der Lenkung nicht."
        t_halb = t[np.argmax(lenk >= 0.5 * lenk[-1])]
        self.t90 = float(t[np.argmax(rate >= 0.9 * self.gierrate_ende)] - t_halb)
        self.ueberschwingen = float(rate.max() / self.gierrate_ende - 1)
        ay = float(aufzeichnung.spalte("ay")[-50:].mean())
        art = self._fahrzeug.art
        return (f"Nach {zahl_text(self.t90, 2)} s dreht {art.benennung} mit 90 % der Endrate von "
                f"{zahl_text(self.gierrate_ende, 1)} Grad/s. {art.fuerwort} schwingt {100 * self.ueberschwingen:.0f} % über. "
                f"Querbeschleunigung am Ende: {zahl_text(ay, 1)} m/s².")
