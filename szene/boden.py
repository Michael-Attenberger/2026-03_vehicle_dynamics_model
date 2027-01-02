# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Straße: Fläche, Belag und Markierungen."""
import numpy as np
from PySide6.QtCore import Property, QByteArray, QSize, Signal
from PySide6.QtQml import QmlElement
from PySide6.QtQuick3D import QQuick3DTextureData

from .netz import Netz

QML_IMPORT_NAME = "Fahrformen"
QML_IMPORT_MAJOR_VERSION = 1


@QmlElement
class Boden(Netz):
    """Hälfte einer geraden Strecke oder Innen- und Außenseite eines Kreises."""
    WEIT = 1500.0                # in m
    geaendert = Signal()

    def __init__(self, eltern=None):
        super().__init__(eltern)
        self._links, self._radius = True, 0.0
        self._bauen()

    def _bauen(self):
        w, r = self.WEIT, self._radius
        if r <= 0:
            y0, y1 = (0, w) if self._links else (-w, 0)
            x, y = np.meshgrid(np.linspace(-w, w, 31), np.linspace(y0, y1, 16), indexing="ij")
        else:
            a = np.linspace(0, 2 * np.pi, 361)
            ab = np.array([0.0, r / 2, r]) if self._links else np.array([r, r + 50, r + 200, w])
            x, y = np.outer(np.sin(a), ab), r - np.outer(np.cos(a), ab)
        punkte = np.stack([x, y, np.zeros_like(x)], 2)
        dreiecke = self._gitterdreiecke(*punkte.shape[:2])
        punkte = punkte.reshape(-1, 3)
        normalen = np.tile([0.0, 0, 1], (len(punkte), 1))
        self.setzen(punkte, normalen, self._richten(punkte, normalen, dreiecke), uv=punkte[:, :2] / 10)

    def _hole_links(self):
        return self._links

    def _setze_links(self, wert):
        self._links = wert
        self._bauen()

    def _hole_radius(self):
        return self._radius

    def _setze_radius(self, wert):
        if wert != self._radius:
            self._radius = wert
            self._bauen()

    links = Property(bool, _hole_links, _setze_links, notify=geaendert)
    radius = Property(float, _hole_radius, _setze_radius, notify=geaendert)


@QmlElement
class Linien(Netz):
    """Straßenmarkierungen. `linien` ist eine Liste von Listen [x0, y0, x1, y1, ...]."""
    BREITE = 0.12                # in m
    geaendert = Signal()

    def __init__(self, eltern=None):
        super().__init__(eltern)
        self._linien = []

    def _hole(self):
        return self._linien

    def _setze(self, linien):
        self._linien = linien or []
        netze = [self._band(np.array(linie, float).reshape(-1, 2), self.BREITE) for linie in self._linien]
        self.setzen(*(self._zusammen(*netze) if netze else ([], [], [])))

    linien = Property("QVariantList", _hole, _setze, notify=geaendert)


@QmlElement
class Belag(QQuick3DTextureData):
    """Bild für 10 x 10 m Fahrbahn mit Raster, berechnet aus Zufallszahlen."""
    PUNKTE = 1024
    FARBEN = {"trocken": (112, 114, 118), "nass": (62, 68, 78), "Schnee": (186, 191, 199), "Eis": (118, 158, 182)}
    KOERNUNG = {"trocken": (7, 5), "nass": (4, 7), "Schnee": (3, 6), "Eis": (1.5, 12)}       # fein, grob
    geaendert = Signal()

    def __init__(self, eltern=None):
        super().__init__(eltern)
        self._art = ""

    def _hole(self):
        return self._art

    def _setze(self, art):
        if art == self._art or art not in self.FARBEN:
            return
        self._art = art
        n = self.PUNKTE
        rgba = np.full((n, n, 4), 255, np.uint8)
        rgba[..., :3] = np.clip(self._malen(art, n), 0, 255)
        self.setSize(QSize(n, n))
        self.setFormat(QQuick3DTextureData.Format.RGBA8)
        self.setHasTransparency(False)
        self.setTextureData(QByteArray(rgba.tobytes()))
        self.geaendert.emit()

    def _malen(self, art, n):
        zufall = np.random.default_rng(7)
        fein = zufall.normal(0, 1, (n, n))
        grob = np.kron(zufall.normal(0, 1, (n // 16, n // 16)), np.ones((16, 16)))
        for _ in range(3):
            grob = (grob + np.roll(grob, 8, 0) + np.roll(grob, 8, 1) + np.roll(grob, -8, 0) + np.roll(grob, -8, 1)) / 5
        f, g = self.KOERNUNG[art]
        bild = np.array(self.FARBEN[art])[None, None] + (f * fein + g * grob)[..., None]
        linie, d, m = 40 if art in ("trocken", "nass") else -38, 5, n // 2      # Raster alle 10 m, feiner alle 5 m
        rand = np.zeros((n, n), bool)
        rand[:d] = rand[-d:] = rand[:, :d] = rand[:, -d:] = True
        bild[rand] += linie
        bild[m - 2:m + 2] += linie * 0.45
        bild[:, m - 2:m + 2] += linie * 0.45
        return bild

    art = Property(str, _hole, _setze, notify=geaendert)
