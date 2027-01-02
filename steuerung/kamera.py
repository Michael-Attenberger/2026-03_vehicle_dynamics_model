# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Kameras: Jede beantwortet dieselbe Frage. Wo steht sie, wenn das Auto hier ist?"""
from abc import ABC, abstractmethod
from math import atan, atan2, cos, degrees, hypot, radians, sin
from typing import NamedTuple


class Kamerastellung(NamedTuple):
    """Die Kamera schaut in Richtung `drehung` (links positiv) und `neigung` (nach oben positiv)
    auf den Zielpunkt und steht um `abstand` davor. Winkel in Grad, Längen in m."""
    x: float
    y: float
    z: float
    drehung: float
    neigung: float
    rollen: float
    abstand: float
    bildwinkel: float


class Kamerabild(NamedTuple):
    """Ein Bild in der Anzeige."""
    name: str
    stellung: Kamerastellung
    pfeile: bool = True          # Passen Kraftpfeile ins Bild?


class Kamera(ABC):
    """Eine neue Kamera ist eine Unterklasse, die bei der `Anzeige` angemeldet wird."""
    name = ""
    pfeile = True
    LAENGE, HOEHE = 5.2, 2.0     # Bis zu dieser Länge und Höhe in m, also bei jedem Pkw, gelten die Abstände unverändert

    @abstractmethod
    def stellung(self, auto):
        """`Kamerastellung` für die gezeigte Lage des Autos, einen `AutoZustand`."""

    @staticmethod
    def _neben(auto, vor, links=0.0):
        """Punkt auf der Straße, vom Schwerpunkt aus nach vorn und nach links gemessen."""
        g = radians(auto.gier)
        return auto.x + vor * cos(g) - links * sin(g), auto.y + vor * sin(g) + links * cos(g)

    def _mitte(self, auto):
        """Punkt auf der Straße unter der Mitte des Autos."""
        return self._neben(auto, auto.fahrzeug.mitte_vor_schwerpunkt)

    def _weiter(self, auto):
        """Um diesen Faktor steht die Kamera bei größeren Fahrzeugen weiter weg. Bei jedem Pkw ist er 1."""
        laenge, hoehe = auto.bildmass
        return max(1.0, laenge / self.LAENGE, hoehe / self.HOEHE)

    def _hoeher(self, auto):
        """Um diesen Faktor liegt der Zielpunkt bei hohen Fahrzeugen höher."""
        return max(1.0, auto.bildmass[1] / 1.7)


class Verfolgerkamera(Kamera):
    """Hinter und über dem Auto, folgt weich."""
    name = "Verfolger"

    def stellung(self, auto):
        return Kamerastellung(*self._mitte(auto), self._hoeher(auto), auto.gier_weich, -11.0, 0.0,
                              8.8 * self._weiter(auto), 40.0)


class Cockpitkamera(Kamera):
    """Auf Augenhöhe des Fahrers, fest am Aufbau. Sie neigt sich mit, deshalb kippt der Horizont."""
    name = "Cockpit"
    pfeile = False               # sie würden die Sicht verdecken
    # Auge hinter der Front, links der Mitte und über der Straße in m
    AUGEN = {"klein": (1.98, 0.36, 1.20), "limousine": (2.53, 0.37, 1.18), "suv": (2.40, 0.40, 1.42),
             "kastenwagen": (2.00, 0.45, 1.80), "leichtkoffer": (1.10, 0.60, 2.00),
             "koffer": (1.18, 0.65, 2.45), "kipper": (1.18, 0.65, 2.45)}
    # Traktoren sind verschieden groß. Ihr Fahrer sitzt in der Mitte, so weit vor der letzten Achse und unter dem Dach
    KABINEN = {"traktor": 0.25, "raupe": 0.45}
    UNTER_DACH = 0.75

    @classmethod
    def auge(cls, fz):
        """Ort des Auges: hinter der Front, links der Mitte und über der Straße in m."""
        if fz.form in cls.KABINEN:
            front = fz.mitte - fz.laenge / 2
            return fz.radstand - cls.KABINEN[fz.form] - front, 0.0, fz.hoehe - cls.UNTER_DACH
        return cls.AUGEN[fz.form]

    def stellung(self, auto):
        fz, nick, wank = auto.fahrzeug, radians(auto.nick), radians(auto.wank)
        hinten, links, hoch = self.auge(fz)
        vor = fz.mitte_vor_schwerpunkt + fz.laenge / 2 - hinten
        # Das Auge neigt sich mit dem Aufbau: seitlich um die Momentanpolachse, nach vorn und hinten um den Schwerpunkt
        ueber = hoch - fz.sp_hoehe
        x, y = self._neben(auto, vor + ueber * sin(nick), links - (hoch - fz.momentanpolachse.hoehe(fz.sp_laengs)) * sin(wank))
        z = fz.sp_hoehe + auto.z + ueber - vor * sin(nick) + links * sin(wank)
        return Kamerastellung(x, y, z, auto.gier, -auto.nick - 5.0, auto.wank, 0.0, 62.0)


class Draufsichtkamera(Kamera):
    """Senkrecht von oben. Norden bleibt oben, oder das Bild dreht mit dem Auto."""
    name = "Draufsicht"

    def __init__(self):
        self.dreht_mit = False

    def stellung(self, auto):
        return Kamerastellung(*self._mitte(auto), 0.0, auto.gier if self.dreht_mit else 90.0, -90.0, 0.0,
                              26.0 * max(1.0, auto.bildmass[0] / self.LAENGE), 36.0)


class Begleitkamera(Kamera):
    """Fährt neben, vor oder hinter dem Auto mit. Sie neigt sich nicht mit, sonst wären Wanken und Nicken unsichtbar."""

    def __init__(self, name, richtung, hoehe, abstand):
        self.name, self._richtung, self._hoehe, self._abstand = name, richtung, hoehe, abstand

    def stellung(self, auto):
        return Kamerastellung(*self._mitte(auto), self._hoehe * self._hoeher(auto), auto.gier + self._richtung, -3.0, 0.0,
                              self._abstand * self._weiter(auto), 24.0)


class FreieKamera(Kamera):
    """Die Maus dreht und zoomt um das Auto."""
    name = "Freie Kamera"

    def __init__(self):
        self._drehung, self._neigung, self._abstand = 35.0, -18.0, 9.0

    def drehen(self, dx, dy):
        """Bewegung der Maus in Punkten."""
        self._drehung -= dx * 0.4
        self._neigung = max(-89.0, min(-1.0, self._neigung - dy * 0.3))

    def zoomen(self, stufen):
        """Drehung des Mausrads, positiv = näher heran."""
        self._abstand = max(3.5, min(80.0, self._abstand * 0.89 ** stufen))

    def stellung(self, auto):
        return Kamerastellung(*self._mitte(auto), 0.6 * self._hoeher(auto), self._drehung, self._neigung, 0.0,
                              self._abstand * self._weiter(auto), 40.0)


class Streckenrandkamera(Kamera):
    """Steht fest neben der Strecke, schwenkt mit und hält das Auto etwa gleich groß im Bild."""
    name = "Streckenrand"
    AUGE = 2.2                   # Höhe des Zuschauers in m

    def stellung(self, auto):
        x, y = auto.zuschauerplatz
        abstand = max(1.0, hypot(auto.x - x, auto.y - y))
        return Kamerastellung(x, y, self.AUGE, degrees(atan2(auto.y - y, auto.x - x)),
                              degrees(atan2(0.7 * self._hoeher(auto) - self.AUGE, abstand)), 0.0, 0.0,
                              max(3.0, min(50.0, 2 * degrees(atan(4.2 * self._weiter(auto) / abstand)))))
