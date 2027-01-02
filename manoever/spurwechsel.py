# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Doppelter Spurwechsel: ausweichen und zurück in die Spur („Elchtest“)."""
import numpy as np

from modell.einheiten import G, KMH, zahl_text

from .fahrer import Spurwechselfahrer, Tempomat
from .manoever import Manoever
from .strecke import Spurwechselstrecke


class Spurwechsel(Manoever):
    """Durch drei Gassen aus Pylonen ausweichen und zurückkehren."""
    schluessel, name, kurzname = "spurwechsel", "Doppelter Spurwechsel", "Spurwechsel"
    stellgroessen = {"tempo": Manoever.tempobereich(30, 100, 50)}
    ANLAUF = 15.0                # so weit vor der ersten Gasse beginnt die Fahrt, in m auf der kurzen Strecke
    LAENGSTENS = 40.0            # in s

    def __init__(self, parameter, eingaben=()):
        super().__init__(parameter, eingaben)
        self._tempomat, self._fahrer = Tempomat(), None
        self.verfehlt = 0        # Anzahl der verfehlten Gassen
        self._ausgerollt = False

    @classmethod
    def hindernis(cls, a, b):
        if a.art.streckenfaktor == b.art.streckenfaktor:
            return ""
        laengen = (f"{Spurwechselstrecke.laenge(fz.art.streckenfaktor):g} m für „{fz.name}“".replace(".", ",", 1)
                   for fz in (a, b))
        return (f"Die Strecken beim Spurwechsel sind verschieden lang: {' und '.join(laengen)}. Deshalb lassen sich die "
                "beiden hier nicht vergleichen.")

    def zuschauerplatz(self):
        faktor = self._fahrzeug.art.streckenfaktor
        return 31.0 * faktor, -13.0 * faktor

    def _anfang(self):
        faktor = self._fahrzeug.art.streckenfaktor
        self.strecke = Spurwechselstrecke(self._fahrzeug.breite, faktor)
        self._fahrer = Spurwechselfahrer(self.strecke)
        return self._gleichmaessig(self._parameter["tempo"] * KMH).versetzt(x=-self.ANLAUF * faktor)

    def eingaben(self, sim):
        fz = self._fahrzeug
        vorn = sim.x + fz.mitte_vor_schwerpunkt + fz.laenge / 2
        self._ausgerollt = sim.tempo < self.STILLSTAND or sim.t > self.LAENGSTENS
        if self._ausgerollt or vorn - fz.laenge > self.strecke.ende + 5:
            return None
        gas = self._tempomat.gas(sim, self._parameter["tempo"] * KMH) if vorn < 0 or fz.art.haelt_tempo else 0.0
        return self._fahrer.lenkrad(sim), gas, 0.0

    def ergebnis(self, aufzeichnung):
        verlassen, offen = self.strecke.verfehlte_gassen(self._fahrzeug, aufzeichnung)
        self.verfehlt = verlassen + offen
        ay = float(np.abs(aufzeichnung.spalte("ay")).max()) / G
        text = f"{self.strecke.text}, höchstens {zahl_text(ay, 2)} g Querbeschleunigung."
        if verlassen or offen and not self._ausgerollt:
            text += f" {self.satzanfang} verlässt {self.verfehlt} von 3 Gassen."
        if self._ausgerollt:
            text += f" {self.satzanfang} erreicht das Ende der Strecke nicht."
        return text[0].upper() + text[1:]
