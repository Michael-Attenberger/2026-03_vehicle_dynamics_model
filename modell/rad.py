"""Rad mit Reifen, Feder und Dämpfer. Es rechnet, merkt sich aber keine Bewegung (Entscheidung E11)."""
from .reifen import Reifen
from .zustand import SCHLUPF, SCHRAEG


class Rad:
    """Ein Rad an seinem Platz im Auto."""
    EINFEDERN, AUSFEDERN = 0.7, 1.3              # Dämpferfaktoren
    EINLAUF_LAENGS, EINLAUF_QUER = 0.15, 0.50    # Einlauflänge des Reifens in m
    V_MIN = 1.0                                  # kleinste Bezugsgeschwindigkeit für den Schlupf in m/s
    NAMEN = ("VL", "VR", "HL", "HR")
    __slots__ = ("nummer", "x", "y", "gelenkt", "radius", "last_stand", "reifen", "_feder", "_daempfer", "_reifenfeder")

    def __init__(self, fahrzeug, nummer):
        achse = 0 if nummer < 2 else 1
        self.nummer, self.gelenkt = nummer, achse == 0
        self.x = (fahrzeug.sp_laengs, -(fahrzeug.radstand - fahrzeug.sp_laengs))[achse]
        self.y = fahrzeug.spurweite / 2 * (1 if nummer % 2 == 0 else -1)
        self.radius, self.last_stand = fahrzeug.radradius, fahrzeug.radlast_stand[achse]
        self.reifen = Reifen(fahrzeug.nennlast[achse], fahrzeug.schraeg[achse], fahrzeug.reibwert)
        self._feder, self._daempfer = fahrzeug.feder[achse], fahrzeug.daempfer[achse]
        self._reifenfeder = fahrzeug.reifenfeder

    def radlast(self, hub):
        """Kraft auf die Fahrbahn in N. Nie negativ: Ein Rad kann abheben."""
        last = self.last_stand - self._reifenfeder * hub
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
        return (((drehzahl * self.radius - vx) / weite - zustand[SCHLUPF + self.nummer]) * weite / self.EINLAUF_LAENGS,
                (vy / weite - zustand[SCHRAEG + self.nummer]) * weite / self.EINLAUF_QUER)

    def bodenkraft(self, zustand, last, faktor):
        """Längs- und Seitenkraft zwischen Reifen und Fahrbahn in N, in Radrichtung."""
        return self.reifen.kraft(zustand[SCHLUPF + self.nummer], zustand[SCHRAEG + self.nummer], last, faktor)
