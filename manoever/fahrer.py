"""Berechnete Fahrer: halten Solllinie, Kreis oder Tempo."""
from abc import ABC, abstractmethod
from math import atan, atan2, cos, hypot, sin


class Fahrer(ABC):
    """Lenkt das Auto."""

    @abstractmethod
    def lenkrad(self, sim):
        """Lenkradwinkel in rad für diesen Augenblick."""


class Spurwechselfahrer(Fahrer):
    """Lenkt nach der Krümmung der Solllinie kurz voraus und korrigiert Abstand und Richtung.

    Die Zahlen stammen aus einer Suche mit Limousine und SUV bei 30 bis 60 km/h. Ziel war der größte
    Abstand zu den Pylonen."""
    VORHALT = 0.14               # in s

    def __init__(self, strecke):
        self._strecke = strecke

    def lenkrad(self, sim):
        fz, gier, u, v = sim.fahrzeug, sim.gier, sim.laengstempo, sim.quertempo
        cg, sg = cos(gier), sin(gier)
        vx, vy = u * cg - v * sg, u * sg + v * cg
        u = max(3.0, u)
        frueh = min(2.7, max(1.6, 1.6 + (u - 8.3) / 4.2 * 1.1))
        lage, steigung, _ = self._strecke.solllinie(sim.x, frueh)
        kruemmung = self._strecke.solllinie(sim.x + self.VORHALT * vx, frueh)[2]
        schwaecher = min(1.0, 14 / u)
        winkel = ((fz.radstand + fz.eigenlenkgradient * u * u) * kruemmung
                  + schwaecher * (0.07 * (lage - sim.y) + 0.84 * (atan(steigung) - atan2(vy, max(vx, 0.1)))))
        return winkel * fz.lenkuebersetzung


class Kreisfahrer(Fahrer):
    """Hält einen Linkskreis mit Mittelpunkt (0, Radius)."""
    VORAUSSCHAU = 0.45           # in s

    def __init__(self, radius):
        self._radius = radius

    def lenkrad(self, sim):
        fz, radius, tempo, gier = sim.fahrzeug, self._radius, sim.tempo, sim.gier
        cg, sg = cos(gier), sin(gier)
        x = sim.x + self.VORAUSSCHAU * (sim.laengstempo * cg - sim.quertempo * sg)
        y = sim.y + self.VORAUSSCHAU * (sim.laengstempo * sg + sim.quertempo * cg)
        # So weit läge der vorausberechnete Punkt auch bei perfekter Fahrt außerhalb des Kreises
        erwartet = hypot(radius, self.VORAUSSCHAU * tempo) - radius
        aussen = hypot(x, y - radius) - radius - erwartet
        grund = fz.radstand / radius + fz.eigenlenkgradient * tempo ** 2 / radius
        return (grund + 0.05 * aussen - 0.15 * (sim.gierrate - tempo / radius)) * fz.lenkuebersetzung

    def abstand(self, sim):
        """Abstand vom Kreis in m, positiv = außerhalb."""
        return hypot(sim.x, sim.y - self._radius) - self._radius


class Tempomat:
    """Regelt das Gaspedal auf ein Solltempo."""

    def __init__(self):
        self._summe = None

    def gas(self, sim, soll):
        """Gas von 0 bis 1 für das Solltempo in m/s."""
        grenze, je_ms = sim.groesstes_moment, sim.fahrzeug.masse * sim.fahrzeug.radradius
        if self._summe is None:
            self._summe = sim.gas * grenze
        fehler = soll - sim.laengstempo
        self._summe = max(0.0, min(grenze, self._summe + je_ms * 1.0 * fehler * sim.SCHRITT))
        return max(0.0, min(1.0, (self._summe + 3.0 * je_ms * fehler) / grenze))
