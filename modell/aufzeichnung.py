# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Aufzeichnung: die Messwerte einer Fahrt, alle 0,01 s eine Zeile."""
from array import array

import numpy as np


class Aufzeichnung:
    """Eine Zahlentabelle mit benannten Spalten. Sie wächst während der Fahrt.

    Was es bei einem Fahrzeug nicht gibt, zum Beispiel einen Gang beim Elektroauto, ist `nan`."""
    NORMAL, BLOCKIERT, ABGEHOBEN = 0, 1, 2       # Werte der Spalten `lage_…`
    JE_FAHRZEUG = ("t", "x", "y", "z", "u", "v", "ax", "ay", "gier", "gierrate", "wank", "nick",
                   "lenkrad", "gas", "bremse", "gier_kamera", "weg",
                   "motordrehzahl", "leistung", "gang", "ladezustand", "verbraucht", "zurueckgewonnen")
    JE_RAD = ("last", "laengs", "seite", "schlupf", "schraeg", "drehzahl", "hub", "federweg", "drehung", "lage")

    def __init__(self, raeder):
        """`raeder` ist die Zahl der Räder."""
        self._raeder = raeder
        self._stelle = {n: i for i, n in enumerate(self.spalten)}
        self._breite = len(self._stelle)
        self._stufen = [i for n, i in self._stelle.items() if n == "gang" or n.startswith("lage_")]    # ganze Zahlen
        self._werte = array("d")
        self._tabelle = None

    @property
    def radnamen(self):
        """VL, VR, HL und HR bei zwei Achsen, sonst Nummer der Achse und Seite: 1L, 1R, 2L …"""
        if self._raeder == 4:
            return "VL", "VR", "HL", "HR"
        return tuple(f"{achse}{seite}" for achse in range(1, self._raeder // 2 + 1) for seite in "LR")

    @property
    def spalten(self):
        """Namen aller Spalten."""
        return self.JE_FAHRZEUG + tuple(f"{n}_{rad}" for n in self.JE_RAD for rad in self.radnamen)

    def __len__(self):
        return len(self._werte) // self._breite

    def anhaengen(self, zeile):
        """Fügt eine Zeile in der Reihenfolge von `spalten` an."""
        self._werte.extend(zeile)

    def tabelle(self, letzte=None):
        """Alle Messwerte (Zeilen = Zeit, Spalten = `spalten`), auf Wunsch nur die letzten Zeilen."""
        breite = self._breite
        if letzte is not None:
            return np.array(self._werte[-letzte * breite:], dtype=float).reshape(-1, breite)
        if self._tabelle is None or len(self._tabelle) != len(self):
            self._tabelle = np.array(self._werte, dtype=float).reshape(-1, breite)
            self._tabelle.flags.writeable = False
        return self._tabelle

    def spalte(self, name):
        """Eine Messgröße über der Zeit."""
        return self.tabelle()[:, self._stelle[name]]

    def je_rad(self, name):
        """Eine Messgröße für alle Räder, als Tabelle mit einer Spalte je Rad."""
        erste = self._stelle[f"{name}_{self.radnamen[0]}"]
        return self.tabelle()[:, erste:erste + self._raeder]

    def ausschnitt(self, letzte):
        """Kopie mit den letzten Zeilen, zum Beispiel für Anzeigen während der freien Fahrt."""
        return self.mit_zeilen(self.tabelle(letzte))

    def zeile_bei(self, zeit, takt=0.01):
        """Messwerte zur Zeit in s, zwischen zwei Zeilen gemittelt. Gang und Radzustand kommen von der näheren Zeile."""
        breite, n = self._breite, len(self)
        ort = min(max(0.0, (zeit - self._werte[0]) / takt), n - 1.0)
        i = min(int(ort), max(0, n - 2))
        a = np.array(self._werte[i * breite:(i + 1) * breite])
        if n == 1:
            return a
        b, anteil = np.array(self._werte[(i + 1) * breite:(i + 2) * breite]), ort - i
        neu = a + (b - a) * anteil
        neu[self._stufen] = (b if anteil > 0.5 else a)[self._stufen]
        return neu

    def mit_zeilen(self, zeilen):
        """Neue Aufzeichnung desselben Fahrzeugs aus fertigen Zeilen."""
        neu = type(self)(self._raeder)
        neu.anhaengen(np.asarray(zeilen, dtype=float).ravel())
        return neu

    def als_woerter(self, zeile):
        """Macht aus einer Zeile ein Wörterbuch. Werte je Rad sind Tupel mit einer Zahl je Rad."""
        zeile, anfang, n = [float(x) for x in zeile], len(self.JE_FAHRZEUG), self._raeder
        return {**dict(zip(self.JE_FAHRZEUG, zeile)),
                **{name: tuple(zeile[anfang + n * i:anfang + n * (i + 1)]) for i, name in enumerate(self.JE_RAD)}}
