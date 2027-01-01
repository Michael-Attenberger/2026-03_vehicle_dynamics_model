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


class Verfolgerkamera(Kamera):
    """Hinter und über dem Auto, folgt weich."""
    name = "Verfolger"

    def stellung(self, auto):
        return Kamerastellung(*self._mitte(auto), 1.0, auto.gier_weich, -11.0, 0.0, 8.8, 40.0)


class Cockpitkamera(Kamera):
    """Auf Augenhöhe des Fahrers, fest am Aufbau. Sie neigt sich mit, deshalb kippt der Horizont."""
    name = "Cockpit"
    pfeile = False               # sie würden die Sicht verdecken
    # Auge vor der Fahrzeugmitte, links der Mitte und über der Straße in m
    AUGEN = {"klein": (0.02, 0.36, 1.20), "limousine": (-0.18, 0.37, 1.18), "suv": (-0.05, 0.40, 1.42)}

    def stellung(self, auto):
        fz, nick, wank = auto.fahrzeug, radians(auto.nick), radians(auto.wank)
        vor, links, hoch = self.AUGEN[fz.form]
        vor += fz.mitte_vor_schwerpunkt
        # Das Auge dreht sich mit dem Aufbau um den Schwerpunkt
        ueber = hoch - fz.sp_hoehe
        x, y = self._neben(auto, vor + ueber * sin(nick), links - ueber * sin(wank))
        z = fz.sp_hoehe + auto.z + ueber - vor * sin(nick) + links * sin(wank)
        return Kamerastellung(x, y, z, auto.gier, -auto.nick - 5.0, auto.wank, 0.0, 62.0)


class Draufsichtkamera(Kamera):
    """Senkrecht von oben. Norden bleibt oben, oder das Bild dreht mit dem Auto."""
    name = "Draufsicht"

    def __init__(self):
        self.dreht_mit = False

    def stellung(self, auto):
        return Kamerastellung(*self._mitte(auto), 0.0, auto.gier if self.dreht_mit else 90.0, -90.0, 0.0, 26.0, 36.0)


class Begleitkamera(Kamera):
    """Fährt neben, vor oder hinter dem Auto mit. Sie neigt sich nicht mit, sonst wären Wanken und Nicken unsichtbar."""

    def __init__(self, name, richtung, hoehe, abstand):
        self.name, self._richtung, self._hoehe, self._abstand = name, richtung, hoehe, abstand

    def stellung(self, auto):
        return Kamerastellung(*self._mitte(auto), self._hoehe, auto.gier + self._richtung, -3.0, 0.0, self._abstand, 24.0)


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
        return Kamerastellung(*self._mitte(auto), 0.6, self._drehung, self._neigung, 0.0, self._abstand, 40.0)


class Streckenrandkamera(Kamera):
    """Steht fest neben der Strecke, schwenkt mit und hält das Auto etwa gleich groß im Bild."""
    name = "Streckenrand"
    HOEHE = 2.2

    def stellung(self, auto):
        x, y = auto.zuschauerplatz
        abstand = max(1.0, hypot(auto.x - x, auto.y - y))
        return Kamerastellung(x, y, self.HOEHE, degrees(atan2(auto.y - y, auto.x - x)),
                              degrees(atan2(0.7 - self.HOEHE, abstand)), 0.0, 0.0,
                              max(3.0, min(50.0, 2 * degrees(atan(4.2 / abstand)))))
