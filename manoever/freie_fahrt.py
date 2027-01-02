# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Freies Fahren: Tasten werden zu Lenkrad, Gas und Bremse."""
from math import radians

from modell import Eingaben, Simulation, Startzustand
from modell.einheiten import zahl_text

from .manoever import Manoever
from .strecke import Uebungsplatz


class FreieFahrt(Manoever):
    """Live fährt der Nutzer. Beim Wiederholen kommen die Eingaben aus der gespeicherten Fahrt."""
    schluessel, name, kurzname = "frei", "Freies Fahren", "FreieFahrt"
    hat_abs = live = True

    def _anfang(self):
        self.strecke = Uebungsplatz()
        return Startzustand(self._fahrzeug).stand()

    def eingaben(self, sim):
        i = sim.schritte // sim.JE_ZEILE
        return self._gespeichert[i] if i < len(self._gespeichert) else None

    def ergebnis(self, aufzeichnung):
        return (f"{zahl_text(aufzeichnung.spalte('t')[-1], 1)} s gefahren, höchstens "
                f"{self._hoechsttempo(aufzeichnung):.0f} km/h, {self.strecke.text}.")


class Tasten:
    """Merkt sich, welche Tasten gedrückt sind, und liefert alle 0,01 s neue Eingaben."""
    NAMEN = ("links", "rechts", "gas", "bremse", "voll")
    TAKT = Simulation.SCHRITT * Simulation.JE_ZEILE      # 0,01 s
    LENKEN = radians(360)               # Lenkrad in rad/s beim Drücken
    ZURUECK = radians(500)              # und beim Loslassen
    BREMSE_NORMAL = 0.35                # Anteil der größten Bremskraft beim normalen Bremsen

    def __init__(self):
        self._gedrueckt = set()
        self._lenkrad = self._gas = 0.0

    def taste(self, name, unten):
        """Eine Taste aus NAMEN wird gedrückt oder losgelassen."""
        (self._gedrueckt.add if unten else self._gedrueckt.discard)(name)

    def loslassen(self):
        """Alle Tasten los, zum Beispiel wenn das Fenster nicht mehr vorn ist."""
        self._gedrueckt.clear()

    def neues_auto(self):
        """Lenkrad und Gas auf null. Gehaltene Tasten gelten weiter."""
        self._lenkrad = self._gas = 0.0

    def eingaben(self, sim):
        fz, gedrueckt = sim.fahrzeug, self._gedrueckt
        art = fz.art
        # Bei hohem Tempo weniger Lenkwinkel, sonst wäre das Fahrzeug mit Tasten nicht zu fahren
        grenze = (min(art.lenkwinkel, fz.wirksamer_radstand * art.querbeschleunigung / max(1.0, sim.tempo) ** 2
                      + art.lenkzugabe) * fz.lenkuebersetzung)
        richtung = ("links" in gedrueckt) - ("rechts" in gedrueckt)
        if richtung:
            rate = self.LENKEN if richtung * self._lenkrad >= 0 else self.LENKEN + self.ZURUECK
            self._lenkrad += richtung * rate * self.TAKT
        else:
            weg = self.ZURUECK * self.TAKT
            self._lenkrad = 0.0 if abs(self._lenkrad) <= weg else self._lenkrad - weg * (1 if self._lenkrad > 0 else -1)
        self._lenkrad = max(-grenze, min(grenze, self._lenkrad))
        soll = 1.0 if "gas" in gedrueckt else 0.0
        self._gas += max(-5 * self.TAKT, min(2.5 * self.TAKT, soll - self._gas))
        bremse = 1.0 if "voll" in gedrueckt else self.BREMSE_NORMAL if "bremse" in gedrueckt else 0.0
        return Eingaben(self._lenkrad, 0.0 if bremse else self._gas, bremse)
