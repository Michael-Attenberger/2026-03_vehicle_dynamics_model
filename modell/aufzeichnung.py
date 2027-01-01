"""Aufzeichnung: die Messwerte einer Fahrt, alle 0,01 s eine Zeile."""
from array import array

import numpy as np

from .rad import Rad


class Aufzeichnung:
    """Eine Zahlentabelle mit benannten Spalten. Sie wächst während der Fahrt.

    Was es bei einem Fahrzeug nicht gibt, zum Beispiel einen Gang beim Elektroauto, ist `nan`."""
    NORMAL, BLOCKIERT, ABGEHOBEN = 0, 1, 2       # Werte der Spalten `lage_…`
    JE_FAHRZEUG = ("t", "x", "y", "z", "u", "v", "ax", "ay", "gier", "gierrate", "wank", "nick",
                   "lenkrad", "gas", "bremse", "gier_kamera", "weg",
                   "motordrehzahl", "leistung", "gang", "ladezustand", "verbraucht", "zurueckgewonnen")
    JE_RAD = ("last", "laengs", "seite", "schlupf", "schraeg", "drehzahl", "hub", "federweg", "drehung", "lage")
    SPALTEN = JE_FAHRZEUG + tuple(f"{n}_{r}" for n in JE_RAD for r in Rad.NAMEN)
    _STELLE = {n: i for i, n in enumerate(SPALTEN)}
    _STUFEN = [i for n, i in _STELLE.items() if n == "gang" or n.startswith("lage_")]    # nur ganze Zahlen

    def __init__(self):
        self._werte = array("d")
        self._tabelle = None

    def __len__(self):
        return len(self._werte) // len(self.SPALTEN)

    def anhaengen(self, zeile):
        """Fügt eine Zeile in der Reihenfolge von SPALTEN an."""
        self._werte.extend(zeile)

    def tabelle(self, letzte=None):
        """Alle Messwerte (Zeilen = Zeit, Spalten = SPALTEN), auf Wunsch nur die letzten Zeilen."""
        breite = len(self.SPALTEN)
        if letzte is not None:
            return np.array(self._werte[-letzte * breite:], dtype=float).reshape(-1, breite)
        if self._tabelle is None or len(self._tabelle) != len(self):
            self._tabelle = np.array(self._werte, dtype=float).reshape(-1, breite)
            self._tabelle.flags.writeable = False
        return self._tabelle

    def spalte(self, name):
        """Eine Messgröße über der Zeit."""
        return self.tabelle()[:, self._STELLE[name]]

    def je_rad(self, name):
        """Eine Messgröße für alle vier Räder, als Tabelle mit vier Spalten."""
        erste = self._STELLE[f"{name}_{Rad.NAMEN[0]}"]
        return self.tabelle()[:, erste:erste + 4]

    def ausschnitt(self, letzte):
        """Kopie mit den letzten Zeilen, zum Beispiel für Anzeigen während der freien Fahrt."""
        return self.aus_zeilen(self.tabelle(letzte))

    def zeile_bei(self, zeit, takt=0.01):
        """Messwerte zur Zeit in s, zwischen zwei Zeilen gemittelt. Gang und Radzustand kommen von der näheren Zeile."""
        breite, n = len(self.SPALTEN), len(self)
        ort = min(max(0.0, (zeit - self._werte[0]) / takt), n - 1.0)
        i = min(int(ort), max(0, n - 2))
        a = np.array(self._werte[i * breite:(i + 1) * breite])
        if n == 1:
            return a
        b, anteil = np.array(self._werte[(i + 1) * breite:(i + 2) * breite]), ort - i
        neu = a + (b - a) * anteil
        neu[self._STUFEN] = (b if anteil > 0.5 else a)[self._STUFEN]
        return neu

    @classmethod
    def aus_zeilen(cls, zeilen):
        """Aufzeichnung aus fertigen Zeilen."""
        neu = cls()
        neu.anhaengen(np.asarray(zeilen, dtype=float).ravel())
        return neu

    @classmethod
    def als_woerter(cls, zeile):
        """Macht aus einer Zeile ein Wörterbuch. Werte je Rad sind Tupel mit vier Zahlen."""
        zeile = [float(x) for x in zeile]
        anfang = len(cls.JE_FAHRZEUG)
        return {**dict(zip(cls.JE_FAHRZEUG, zeile)),
                **{n: tuple(zeile[anfang + 4 * i:anfang + 4 * i + 4]) for i, n in enumerate(cls.JE_RAD)}}
