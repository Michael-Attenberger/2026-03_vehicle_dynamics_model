"""Berechneter Fahrer: hält Tempo, Solllinie oder Kreis."""
from math import atan, atan2, cos, hypot, sin

from modell.bewegung import GIER, GIERRATE, U, V, X, Y
from modell.simulation import H

from .strecke import solllinie

VORAUSSCHAU = 0.45           # Blick voraus bei der Kreisfahrt in s
VORAUS_SPURWECHSEL = 0.14    # Vorhalt beim Spurwechsel in s


class Tempomat:
    """Regelt das Gaspedal auf ein Solltempo."""

    def __init__(self, sim):
        self.summe = sim.gas * sim.groesstes_moment

    def gas(self, sim, soll):
        p = sim.p
        fehler = soll - sim.s[U]
        grenze = sim.groesstes_moment
        self.summe = max(0.0, min(grenze, self.summe + p.m * p.r * 1.0 * fehler * H))
        return max(0.0, min(1.0, (self.summe + 3.0 * p.m * p.r * fehler) / grenze))


def lenken_spurwechsel(sim, versatz):
    """Lenkt nach der Krümmung der Solllinie kurz voraus und korrigiert Abstand und Richtung.

    Die Zahlen stammen aus einer Suche mit Limousine und SUV bei 30 bis 60 km/h. Ziel war der größte
    Abstand zu den Pylonen.
    Ergebnis: Lenkradwinkel in rad."""
    s, fz = sim.s, sim.fz
    cg, sg = cos(s[GIER]), sin(s[GIER])
    vx, vy = s[U] * cg - s[V] * sg, s[U] * sg + s[V] * cg
    u = max(3.0, s[U])
    frueh = min(2.7, max(1.6, 1.6 + (u - 8.3) / 4.2 * 1.1))
    lage, steigung, _ = solllinie(s[X], versatz, frueh)
    kruemmung = solllinie(s[X] + VORAUS_SPURWECHSEL * vx, versatz, frueh)[2]
    schwaecher = min(1.0, 14 / u)
    winkel = ((fz.radstand + fz.eigenlenkgradient * u * u) * kruemmung
              + schwaecher * (0.07 * (lage - s[Y]) + 0.84 * (atan(steigung) - atan2(vy, max(vx, 0.1)))))
    return winkel * fz.lenkuebersetzung


def lenken_kreis(sim, radius):
    """Hält einen Linkskreis mit Mittelpunkt (0, radius)."""
    s, fz = sim.s, sim.fz
    tempo = sim.tempo
    cg, sg = cos(s[GIER]), sin(s[GIER])
    x = s[X] + VORAUSSCHAU * (s[U] * cg - s[V] * sg)
    y = s[Y] + VORAUSSCHAU * (s[U] * sg + s[V] * cg)
    # So weit läge der vorausberechnete Punkt auch bei perfekter Fahrt außerhalb des Kreises
    erwartet = hypot(radius, VORAUSSCHAU * tempo) - radius
    aussen = hypot(x, y - radius) - radius - erwartet
    grund = fz.radstand / radius + fz.eigenlenkgradient * tempo ** 2 / radius
    return (grund + 0.05 * aussen - 0.15 * (s[GIERRATE] - tempo / radius)) * fz.lenkuebersetzung


def abstand_vom_kreis(sim, radius):
    """Positiv = außerhalb des Kreises."""
    return hypot(sim.s[X], sim.s[Y] - radius) - radius
