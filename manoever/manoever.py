# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Gemeinsame Oberklassen aller Manöver."""
from abc import ABC, abstractmethod
from dataclasses import replace
from math import sqrt

import numpy as np

from modell import Startzustand, Stellgroesse
from modell.einheiten import G, KMH, zahl_text

from .strecke import Strecke


class Manoever(ABC):
    """Regelt Start, Ablauf und Ende einer Fahrt. Für jede Fahrt entsteht ein neues Objekt.

    Ein neues Manöver ist eine Unterklasse, die im `Manoeverkatalog` angemeldet wird."""
    schluessel = ""              # so heißt das Manöver in gespeicherten Dateien
    name = ""                    # so heißt es in der Oberfläche
    kurzname = ""                # so heißt es in Dateinamen
    stellgroessen = {}           # Schlüssel -> Stellgroesse
    hat_abs = False              # Wird gebremst, sodass das ABS eine Rolle spielt?
    live = False                 # Lenkt der Nutzer selbst?

    STILLSTAND = 0.5 * KMH
    RADIUS = Stellgroesse("Radius", "m", 30, 200, 5)

    def __init__(self, parameter, eingaben=()):
        self._parameter = parameter
        self._gespeichert = eingaben
        self._fahrzeug = self._fahrbahn = None
        self.strecke = Strecke()
        self.grund = ""          # warum die Fahrt zu Ende ist

    @staticmethod
    def tempobereich(kleinstes, groesstes, startwert):
        return Stellgroesse("Tempo", "km/h", kleinstes, groesstes, 5, 0, startwert)

    @classmethod
    def groessen_fuer(cls, fahrzeug):
        """Schlüssel -> Stellgroesse für dieses Fahrzeug. Schneller als seine Höchstgeschwindigkeit geht es nicht."""
        hoechstens = fahrzeug.hoechsttempo / KMH
        return {k: replace(g, groesster=round(min(g.groesster, hoechstens))) if k == "tempo" else g
                for k, g in cls.stellgroessen.items()}

    @classmethod
    def startwerte(cls, fahrzeug):
        """Womit man bei dieser Fahrzeugart anfängt."""
        return {k: float(g.startwert) for k, g in cls.stellgroessen.items()} | fahrzeug.art.startwerte.get(cls.schluessel, {})

    @classmethod
    def vorschlag(cls, fahrzeug, parameter=None):
        """Sinnvolle Werte für dieses Fahrzeug. Vorhandene Werte bleiben, wo es geht."""
        return cls.startwerte(fahrzeug) | dict(parameter or {})

    @classmethod
    def hindernis(cls, a, b):
        """Warum sich diese beiden Fahrzeuge bei diesem Manöver nicht vergleichen lassen. Leer = es geht."""
        return ""

    @property
    def satzanfang(self):
        """„Das Auto“ oder „Der Lkw“."""
        return self._fahrzeug.art.satzanfang

    @property
    def radius(self):
        """Radius der Solllinie in m, 0 = gerade."""
        return self._parameter.get("radius", 0.0)

    def start(self, fahrzeug, fahrbahn):
        """Merkt sich Fahrzeug und Fahrbahn und liefert den Fahrzustand am Anfang."""
        self._fahrzeug, self._fahrbahn = fahrzeug, fahrbahn
        return self._anfang()

    def zuschauerplatz(self):
        """Fester Platz (x, y) neben der Strecke für die Kamera am Streckenrand."""
        return 60.0, -22.0

    @abstractmethod
    def _anfang(self):
        """Fahrzustand am Anfang der Fahrt."""

    @abstractmethod
    def eingaben(self, sim):
        """Was der Fahrer in diesem Augenblick tut. None beendet die Fahrt."""

    @abstractmethod
    def ergebnis(self, aufzeichnung):
        """Das Ergebnis in Worten."""

    # --- Hilfen für die Unterklassen ---
    def _gleichmaessig(self, tempo, radius=None):
        """Gleichmäßige Fahrt mit `tempo` in m/s. Ist das zu schnell, nennt die Meldung das höchste Tempo."""
        start = Startzustand(self._fahrzeug, self._fahrbahn.kleinster)
        zustand = start.gleichmaessige_fahrt(tempo, radius)
        if zustand is None:
            hoechstens = int(sqrt(self._fahrzeug.reibwert * self._fahrbahn.kleinster * G * (radius or 100)) * 3.6)
            while hoechstens > 5 and start.gleichmaessige_fahrt(hoechstens * KMH, radius) is None:
                hoechstens -= 1
            raise ValueError(f"Das Tempo ist für diese Kurve zu hoch. Bei Radius {radius:.0f} m und Fahrbahn "
                             f"„{self._fahrbahn.text}“ sind höchstens {hoechstens} km/h möglich.")
        return zustand

    @staticmethod
    def _geglaettet(werte, zeilen=20):
        """Gleitender Mittelwert über 0,2 s."""
        return werte if len(werte) < zeilen else np.convolve(werte, np.ones(zeilen) / zeilen, mode="valid")

    @staticmethod
    def _hoechsttempo(aufzeichnung):
        """Höchstes Tempo der Fahrt in km/h."""
        return float(np.hypot(aufzeichnung.spalte("u"), aufzeichnung.spalte("v")).max()) * 3.6


class Bremsmanoever(Manoever):
    """Eine Sekunde gleichmäßig fahren, dann voll bremsen bis zum Stillstand."""
    hat_abs = True
    BREMSBEGINN = 1.0            # in s
    LAENGSTENS = 120.0

    def __init__(self, parameter, eingaben=()):
        super().__init__(parameter, eingaben)
        self.bremspunkt = None   # Zeile der Aufzeichnung, ab der gebremst wird
        self.bremsweg = self.bremszeit = 0.0

    def _bis_zum_halt(self, anteil):
        """Weg in m bis zu diesem Anteil des Bremswegs, geschätzt mit der Handformel v² / (2 · µ · g)."""
        v = self._parameter["tempo"] * KMH
        return v * self.BREMSBEGINN + anteil * v ** 2 / (2 * G * self._fahrbahn.kleinster)

    def _bremsen(self, sim, lenkrad):
        """Gas bis zum Bremspunkt, danach volle Bremse."""
        if sim.t < self.BREMSBEGINN:
            return lenkrad, sim.gas, 0.0
        if self.bremspunkt is None:
            self.bremspunkt = len(sim.aufzeichnung) - 1
        if sim.tempo < self.STILLSTAND or sim.t > self.LAENGSTENS:
            return None
        return lenkrad, 0.0, 1.0

    def ergebnis(self, aufzeichnung):
        x, y, t = (aufzeichnung.spalte(n)[self.bremspunkt or 0:] for n in ("x", "y", "t"))
        self.bremsweg = float(np.hypot(np.diff(x), np.diff(y)).sum())
        self.bremszeit = float(t[-1] - t[0])
        return f"Bremsweg {zahl_text(self.bremsweg, 1)} m in {zahl_text(self.bremszeit, 1)} s."
