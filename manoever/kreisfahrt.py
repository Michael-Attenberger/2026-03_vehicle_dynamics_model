# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Stationäre Kreisfahrt: immer schneller im Kreis, bis die Haftung oder die Leistung endet."""
from math import sqrt

import numpy as np

from modell.einheiten import G, KMH, zahl_text

from .fahrer import Kreisfahrer, Tempomat
from .manoever import Manoever
from .strecke import Strecke


class Kreisfahrt(Manoever):
    """Immer schneller im Kreis, bis das Auto die Spur nicht mehr halten kann."""
    schluessel, name, kurzname = "kreis", "Stationäre Kreisfahrt", "Kreisfahrt"
    stellgroessen = {"radius": Manoever.RADIUS}
    ABWEICHUNG = 1.5             # so weit darf das Auto vom Kreis abkommen, in m
    LAENGSTENS = 180.0           # in s
    FAST_GEKIPPT = 0.15          # Tragen die inneren Räder zusammen weniger als diesen Anteil, kippt es bald

    def __init__(self, parameter, eingaben=()):
        super().__init__(parameter, eingaben)
        self._fahrer, self._tempomat = Kreisfahrer(self.radius), Tempomat()
        self.strecke = Strecke.kreis(self.radius)
        self._starttempo = 0.0
        self.ay_max = 0.0        # größte Querbeschleunigung in g

    def zuschauerplatz(self):
        return 0.0, self.radius

    def _anfang(self):
        grenze = sqrt(self._fahrzeug.reibwert * self._fahrbahn.kleinster * G * self.radius)
        self._starttempo = min(30 * KMH, 0.6 * grenze)
        return self._gleichmaessig(self._starttempo, self.radius)

    def eingaben(self, sim):
        # Auf glatter Fahrbahn langsamer beschleunigen, sonst verbraucht das Gasgeben die Haftung
        soll = self._starttempo + 0.5 * sqrt(self._fahrbahn.kleinster) * sim.t
        if abs(self._fahrer.abstand(sim)) > self.ABWEICHUNG:
            self.grund = "Grenze"
            return None
        if soll - sim.laengstempo > 2.0 or sim.t > self.LAENGSTENS:
            abgeregelt = sim.laengstempo > self._fahrzeug.hoechsttempo - 1.0
            self.grund = "Durchdrehen" if sim.groesster_schlupf > 0.08 else "Begrenzer" if abgeregelt else "Leistung"
            return None
        return self._fahrer.lenkrad(sim), self._tempomat.gas(sim, soll), 0.0

    def ergebnis(self, aufzeichnung):
        self.ay_max = float(self._geglaettet(aufzeichnung.spalte("ay")).max()) / G
        wer = self._fahrzeug.art.benennung
        text = (f"Höchstens {zahl_text(self.ay_max, 2)} g Querbeschleunigung bei "
                f"{self._hoechsttempo(aufzeichnung):.0f} km/h.")
        return text + {"Grenze": self._eigenlenkverhalten(aufzeichnung, wer),
                       "Leistung": " Schneller geht es mit dieser Motorleistung nicht.",
                       "Begrenzer": " Schneller geht es nicht, weil der Begrenzer abregelt.",
                       "Durchdrehen": self._durchdrehen(aufzeichnung, wer)}.get(self.grund, "")

    def _durchdrehen(self, aufzeichnung, wer):
        lasten = aufzeichnung.je_rad("last")[-20:]
        if lasten[:, ::2].sum() < self.FAST_GEKIPPT * lasten.sum():
            return (f" Dann verliert das innere Antriebsrad seine Last und dreht durch. {self.satzanfang} ist kurz vor dem "
                    f"Kippen.")
        return f" Dann drehen die Antriebsräder durch, und {wer} wird nicht mehr schneller."

    @staticmethod
    def _eigenlenkverhalten(aufzeichnung, wer):
        # Linkes Rad der ersten und der letzten Achse
        vorn, hinten = (np.abs(aufzeichnung.je_rad("schraeg")[-20:, rad]).mean() for rad in (0, -2))
        if vorn > 1.2 * hinten:
            return f" Danach schiebt {wer} über die Vorderräder nach außen (Untersteuern)."
        if hinten > 1.2 * vorn:
            return " Danach drängt das Heck nach außen (Übersteuern)."
        return " Danach rutschen alle Räder gemeinsam nach außen."
