# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Aufbau des Bewegungszustands und die Werte, die in einen Rechenschritt hineingehen.

Koordinaten nach ISO 8855: x nach vorn, y nach links, z nach oben.
Gieren positiv nach links, Wanken positiv = linke Seite steigt, Nicken positiv = Front sinkt.
Reihenfolge der Räder: Achse für Achse von vorn nach hinten, immer links vor rechts.

Zustand mit 12 Werten für den Aufbau und 5 je Rad. z und Radhub zählen ab der Ruhelage im Stand:
   0 x   1 y   2 z   3 wanken   4 nicken   5 gieren
   6 u   7 v   8 vz  9 wankrate 10 nickrate 11 gierrate      (u, v im Fahrzeug)
Danach je eine Gruppe mit einem Wert für jedes Rad: Radhub, Hubgeschwindigkeit, Raddrehzahl in rad/s,
Längsschlupf und tan(Schräglaufwinkel), die beiden letzten mit Einlaufverhalten. Wo jede Gruppe beginnt,
steht im `Zustandsplan`.
"""
from dataclasses import dataclass
from typing import ClassVar, NamedTuple

X, Y, Z, WANK, NICK, GIER, U, V, VZ, WANKRATE, NICKRATE, GIERRATE = range(12)


@dataclass(frozen=True)
class Zustandsplan:
    """Wo die Werte der Räder im Zustand stehen. Das hängt von der Zahl der Räder ab."""
    AUFBAU: ClassVar = 12        # so viele Werte hat der Aufbau
    raeder: int
    hub: int                     # jeweils die Stelle des ersten Rads
    hubrate: int
    dreh: int
    schlupf: int
    schraeg: int

    @classmethod
    def fuer(cls, raeder):
        """Der Plan für 4, 6 oder 8 Räder."""
        return cls(raeder, *(cls.AUFBAU + gruppe * raeder for gruppe in range(5)))

    @property
    def anzahl(self):
        """Länge des ganzen Zustands."""
        return self.AUFBAU + 5 * self.raeder


class Eingaben(NamedTuple):
    """Was der Fahrer tut: Lenkradwinkel in rad, Gas und Bremse von 0 bis 1."""
    lenkrad: float
    gas: float
    bremse: float


class Stellwerte(NamedTuple):
    """Was während eines Rechenschritts von außen auf das Auto wirkt."""
    lenkwinkel: float           # Räder der ersten Achse, in rad
    antrieb: list               # Antriebsmoment je Rad in Nm
    bremse: list                # Bremsmoment je Rad in Nm, mit dem Vorzeichen der Raddrehung
    fest: list                  # True für jedes blockierte Rad
    faktor: list                # Faktor der Fahrbahn auf den Reibwert je Rad


class Bewegung(NamedTuple):
    """Ergebnis der Bewegungsgleichungen."""
    ableitung: list             # Zeitableitung des Zustands
    ax: float                   # Längs- und Querbeschleunigung in m/s²
    ay: float
    kraefte: list               # (längs, quer, Radlast) je Rad in N


@dataclass(frozen=True)
class Fahrzustand:
    """Lage und Bewegung des Autos am Anfang einer Fahrt, mit passender Lenkung und passendem Antrieb."""
    werte: tuple                # Zustand, siehe oben
    lenkwinkel: float = 0.0     # Räder der ersten Achse, in rad
    moment: float = 0.0         # Antriebsmoment aller Räder in Nm

    def versetzt(self, x=None, gier=None):
        """Gleiche Bewegung an einem anderen Ort oder in anderer Richtung."""
        werte = list(self.werte)
        if x is not None:
            werte[X] = x
        if gier is not None:
            werte[GIER] = gier
        return Fahrzustand(tuple(werte), self.lenkwinkel, self.moment)

    @property
    def laengstempo(self):
        return self.werte[U]

    @property
    def quertempo(self):
        return self.werte[V]

    @property
    def gierrate(self):
        return self.werte[GIERRATE]

    @property
    def wankwinkel(self):
        return self.werte[WANK]
