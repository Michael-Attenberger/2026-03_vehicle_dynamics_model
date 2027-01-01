"""Aufbau des Bewegungszustands und die Werte, die in einen Rechenschritt hineingehen.

Koordinaten nach ISO 8855: x nach vorn, y nach links, z nach oben.
Gieren positiv nach links, Wanken positiv = linke Seite steigt, Nicken positiv = Front sinkt.
Reihenfolge der Räder: vorn links, vorn rechts, hinten links, hinten rechts.

Zustand (32 Werte). z und Radhub zählen ab der Ruhelage im Stand:
   0 x   1 y   2 z   3 wanken   4 nicken   5 gieren
   6 u   7 v   8 vz  9 wankrate 10 nickrate 11 gierrate      (u, v im Fahrzeug)
  12-15 Radhub   16-19 Hubgeschwindigkeit   20-23 Raddrehzahl in rad/s
  24-27 Längsschlupf   28-31 tan(Schräglaufwinkel)           (mit Einlaufverhalten)
"""
from dataclasses import dataclass
from typing import NamedTuple

X, Y, Z, WANK, NICK, GIER, U, V, VZ, WANKRATE, NICKRATE, GIERRATE = range(12)
HUB, HUBRATE, DREH, SCHLUPF, SCHRAEG = 12, 16, 20, 24, 28
ANZAHL = 32


class Eingaben(NamedTuple):
    """Was der Fahrer tut: Lenkradwinkel in rad, Gas und Bremse von 0 bis 1."""
    lenkrad: float
    gas: float
    bremse: float


class Stellwerte(NamedTuple):
    """Was während eines Rechenschritts von außen auf das Auto wirkt."""
    lenkwinkel: float           # Vorderräder, in rad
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
    werte: tuple                # 32 Zahlen, siehe oben
    lenkwinkel: float = 0.0     # Vorderräder, in rad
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
