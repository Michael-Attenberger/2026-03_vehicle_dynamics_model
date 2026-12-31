"""Freies Fahren: macht aus gedrückten Tasten Lenkrad, Gas und Bremse."""
from math import radians

from modell.simulation import AUFZEICHNUNG, H, LENKWINKEL_MAX

TAKT = AUFZEICHNUNG * H             # 0,01 s
LENKEN = radians(360)               # Lenkrad in rad/s beim Drücken
ZURUECK = radians(500)              # und beim Loslassen
BREMSE_NORMAL = 0.35                # Anteil der größten Bremskraft beim normalen Bremsen


class Tasten:
    """Merkt sich, welche Tasten gedrückt sind, und liefert alle 0,01 s neue Eingaben."""

    def __init__(self):
        self.gedrueckt = set()
        self.lenkrad = self.gas = 0.0

    def taste(self, name, unten):
        """Namen: links, rechts, gas, bremse, voll"""
        (self.gedrueckt.add if unten else self.gedrueckt.discard)(name)

    def eingaben(self, sim):
        """Lenkrad in rad, Gas und Bremse von 0 bis 1."""
        fz = sim.fz
        # Bei hohem Tempo weniger Lenkwinkel, sonst wäre das Auto mit Tasten nicht zu fahren
        grenze = min(LENKWINKEL_MAX, fz.radstand * 14 / max(1.0, sim.tempo) ** 2 + radians(4)) * fz.lenkuebersetzung
        richtung = ("links" in self.gedrueckt) - ("rechts" in self.gedrueckt)
        if richtung:
            rate = LENKEN if richtung * self.lenkrad >= 0 else LENKEN + ZURUECK
            self.lenkrad += richtung * rate * TAKT
        else:
            weg = ZURUECK * TAKT
            self.lenkrad = 0.0 if abs(self.lenkrad) <= weg else self.lenkrad - weg * (1 if self.lenkrad > 0 else -1)
        self.lenkrad = max(-grenze, min(grenze, self.lenkrad))
        soll = 1.0 if "gas" in self.gedrueckt else 0.0
        self.gas += max(-5 * TAKT, min(2.5 * TAKT, soll - self.gas))
        bremse = 1.0 if "voll" in self.gedrueckt else BREMSE_NORMAL if "bremse" in self.gedrueckt else 0.0
        return self.lenkrad, (0.0 if bremse else self.gas), bremse
