# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Reifenspuren auf der Straße."""
import numpy as np
from PySide6.QtQml import QmlElement

from .netz import Netz

QML_IMPORT_NAME = "Fahrformen"
QML_IMPORT_MAJOR_VERSION = 1


@QmlElement
class Spur(Netz):
    """Spur aller Räder bis zur aktuellen Zeit. Rutschende Räder zeichnen dunkler und breiter."""
    DUNKEL = (0.03, 0.03, 0.04, 0.95)

    def __init__(self, eltern=None):
        super().__init__(eltern)
        self._dreiecke = np.zeros((0, 3), np.uint32)
        self._je, self._gezeigt = 1, -1
        self._je_schritt = 0         # Dreiecke je Stützstelle

    def laden(self, daten, farbe):
        """Bereitet die ganze Spur vor. `daten` sind `Spurdaten` oder None, `farbe` ist (rot, grün, blau, deckend)."""
        self._gezeigt = -1
        n = 0 if daten is None else len(daten.orte)
        if n < 2:
            self._dreiecke = np.zeros((0, 3), np.uint32)
            self.setzen([], [], [])
            return
        raeder = daten.orte.shape[1]
        self._je, self._je_schritt = daten.JE, 2 * raeder
        halb = daten.breite / 2 * (1 + daten.rutscht)
        quer = np.stack([-np.sin(daten.richtung), np.cos(daten.richtung)], 1)[:, None] * halb[..., None]
        punkte = np.empty((n, raeder, 2, 3))                        # Zeit, Rad, Seite, xyz
        punkte[:, :, 0, :2], punkte[:, :, 1, :2] = daten.orte + quer, daten.orte - quer
        punkte[..., 2] = 0.015 + 0.001 * np.arange(raeder)[None, :, None]
        hell = np.array(farbe)
        farben = np.repeat((hell + (np.array(self.DUNKEL) - hell) * daten.rutscht[..., None])[:, :, None], 2, axis=2)
        weiter = 2 * raeder                                         # Punkte von einer Stützstelle zur nächsten
        k = np.arange(n - 1)[:, None] * weiter + np.arange(raeder)[None] * 2      # Zeit, Rad
        # Beide Drehrichtungen sind sichtbar, weil das Material keine Rückseite ausblendet
        self._dreiecke = np.stack([k, k + 1, k + weiter, k + 1, k + weiter + 1, k + weiter], 2).reshape(-1, 3).astype(np.uint32)
        self.setzen(punkte, np.tile([0.0, 0, 1], (weiter * n, 1)), self._dreiecke, farben=farben)
        self._gezeigt = n - 1

    def bis(self, zeile):
        """Zeigt die Spur bis zur Zeile der Aufzeichnung. None = ganz."""
        if zeile is None or not len(self._dreiecke):
            return
        k = int(zeile) // self._je
        if k != self._gezeigt:
            self._gezeigt = k
            self.setzeDreiecke(self._dreiecke[:max(1, k * self._je_schritt)])
            self.update()
