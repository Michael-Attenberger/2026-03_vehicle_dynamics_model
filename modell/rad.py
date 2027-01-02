# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Rad mit Reifen, Feder und Dämpfer. Es rechnet, merkt sich aber keine Bewegung (Entscheidung E11)."""
from .reifen import Reifen


class Rad:
    """Ein Rad an seinem Platz im Fahrzeug. Zwillingsreifen zählen als ein Rad (Entscheidung E30), eine Auflagestelle
    eines Gummibands auch (E38)."""
    EINFEDERN, AUSFEDERN = 0.7, 1.3              # Dämpferfaktoren
    V_MIN = 1.0                                  # kleinste Bezugsgeschwindigkeit für den Schlupf in m/s
    __slots__ = ("nummer", "achse", "x", "y", "gelenkt", "radius", "last_stand", "reifen", "_feder", "_daempfer",
                 "_reifenfeder", "_reifendaempfer", "_schlupf", "_schraeg", "_einlauf_laengs", "_einlauf_quer",
                 "_v_einlauf")

    def __init__(self, fahrzeug, nummer, plan):
        """Räder zählen Achse für Achse von vorn, links vor rechts. `plan` ist der `Zustandsplan`."""
        achse, art = fahrzeug.achsen[nummer // 2], fahrzeug.art
        self.nummer, self.achse, self.gelenkt = nummer, achse, achse.lenkanteil != 0
        self.x, self.y = fahrzeug.radorte[nummer]
        self.radius, self.last_stand = achse.radius, fahrzeug.radlasten_stand[nummer // 2]
        self.reifen = Reifen(achse.nennlast, achse.schraeg, fahrzeug.reibwert)
        self._feder, self._daempfer, self._reifenfeder = achse.feder, achse.daempfer, achse.reifenfeder
        self._reifendaempfer = achse.reifendaempfer
        self._schlupf, self._schraeg = plan.schlupf + nummer, plan.schraeg + nummer
        self._einlauf_laengs, self._einlauf_quer, self._v_einlauf = art.einlauf_laengs, art.einlauf_quer, art.v_einlauf

    def radlast(self, hub, rate):
        """Kraft auf die Fahrbahn in N, aus der Bewegung des Rads nach oben. Nie negativ: Ein Rad kann abheben."""
        last = self.last_stand - self._reifenfeder * hub - self._reifendaempfer * rate
        return 0.0 if last < 0.0 else last

    def federkraft(self, weg, rate):
        """Kraft von Feder und Dämpfer auf den Aufbau in N. Weg und Rate sind positiv beim Einfedern."""
        return self._feder * weg + self._daempfer * rate * (self.EINFEDERN if rate > 0 else self.AUSFEDERN)

    def geschwindigkeit(self, u, v, gierrate, cos_lenk, sin_lenk):
        """Geschwindigkeit am Boden längs und quer zum Rad in m/s."""
        vx, vy = u - gierrate * self.y, v + gierrate * self.x
        if self.gelenkt:
            return vx * cos_lenk + vy * sin_lenk, vy * cos_lenk - vx * sin_lenk
        return vx, vy

    def schlupfrate(self, zustand, drehzahl, vx, vy):
        """So schnell ändern sich Längsschlupf und Schräglauf. Der Reifen baut Kraft verzögert auf."""
        weite = vx if vx > self.V_MIN else -vx if vx < -self.V_MIN else self.V_MIN
        # Bei Schritttempo folgte der Reifen sonst so langsam, dass sich das Fahrzeug künstlich aufschaukelt
        folgt = weite if weite > self._v_einlauf else self._v_einlauf
        return (((drehzahl * self.radius - vx) / weite - zustand[self._schlupf]) * folgt / self._einlauf_laengs,
                (vy / weite - zustand[self._schraeg]) * folgt / self._einlauf_quer)

    def bodenkraft(self, zustand, last, faktor):
        """Längs- und Seitenkraft zwischen Reifen und Fahrbahn in N, in Radrichtung."""
        return self.reifen.kraft(zustand[self._schlupf], zustand[self._schraeg], last, faktor)
