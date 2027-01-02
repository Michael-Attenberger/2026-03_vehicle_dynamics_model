# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Fahrzeugform: was die Formen aller Fahrzeuge gemeinsam haben."""
import numpy as np
from PySide6.QtCore import Property, Signal

from .netz import Netz


class Fahrzeugform(Netz):
    """Ein Teil eines Fahrzeugs als Dreiecksnetz. In QML: Karosserie { auto: ...; teil: "blech" }.

    Eine Unterklasse baut nur die Formen, die in ihrer Tabelle `FORMEN` stehen. Bei allen anderen bleibt sie leer."""
    geaendert = Signal()
    FORMEN = {}                  # Name der Form -> Maße
    TEILE = ("blech", "glas", "dach", "innen", "aufbau", "rahmen")
    TIEFE_RADHAUS = 0.07         # Luft zwischen Reifen und Radhaus in m

    def __init__(self, eltern=None):
        super().__init__(eltern)
        self._auto, self._teil = None, "blech"

    @classmethod
    def fuer(cls, fahrzeug):
        """Die Unterklasse, die dieses Fahrzeug bauen kann."""
        return next(art for art in cls.__subclasses__() if fahrzeug.form in art.FORMEN)

    @classmethod
    def leuchten(cls, fz):
        """Scheinwerfer und Rückleuchten, je (x, y, z, Tiefe, Breite, Höhe) in m. Die vorderen zuerst."""
        raise NotImplementedError

    @classmethod
    def lenkrad(cls, fz):
        """Mitte des Lenkrads (x, y, z) in m und seine Größe im Vergleich zum Pkw."""
        raise NotImplementedError

    def _bauen(self):
        fz = self._auto.fahrzeug if self._auto is not None else None
        punkte, normalen, dreiecke = self._netz(fz, self._teil)
        # Ursprung ist der Schwerpunkt
        self.setzen(punkte - np.array([0, 0, fz.sp_hoehe]) if len(punkte) else [], normalen, dreiecke)

    def _netz(self, fz, teil):
        """Punkte, Normalen und Dreiecke eines Teils. Leer, wenn diese Form ihn nicht hat."""
        bauen = getattr(self, "_" + teil, None) if teil in self.TEILE else None
        if fz is None or fz.form not in self.FORMEN or bauen is None:
            return [], [], []
        return bauen(fz, self.FORMEN[fz.form])

    def enden(self, fz):
        """Vorderste und hinterste sichtbare Stelle des Fahrzeugs als x in m."""
        teile = [punkte[:, 0] for punkte in (self._netz(fz, teil)[0] for teil in self.TEILE) if len(punkte)]
        x = np.concatenate([*teile, *([x - tief / 2, x + tief / 2] for x, _, _, tief, _, _ in self.leuchten(fz))])
        return float(x.max()), float(x.min())

    # --- Hilfen für die Unterklassen ---
    @classmethod
    def _radhaus(cls, fz, x, unten):
        """Hebt die Unterkante über jedem Rad zu einem Bogen an."""
        bogen = fz.radradius + cls.TIEFE_RADHAUS
        for achse in fz.achsen:
            xr = fz.sp_laengs - achse.ort
            im = np.abs(x - xr) < bogen
            unten[im] = np.maximum(unten[im], fz.radradius + np.sqrt(bogen ** 2 - (x[im] - xr) ** 2))
        return unten

    @staticmethod
    def _gitter(x, seite):
        """Aus den Punkten einer Seite (y, z) den ganzen Ring bauen: rechts hoch, links herunter."""
        ring = [(-y, z) for y, z in seite] + list(seite[-2::-1])
        return np.stack([np.stack([x, y, z], 1) for y, z in ring], 1)

    # --- Eigenschaften für QML ---
    def _hole_teil(self):
        return self._teil

    def _setze_teil(self, teil):
        self._teil = teil
        self._bauen()

    def _hole_auto(self):
        return self._auto

    def _setze_auto(self, auto):
        self._auto = auto
        if auto is not None:
            auto.fahrzeugGeaendert.connect(self._bauen)
        self._bauen()

    teil = Property(str, _hole_teil, _setze_teil, notify=geaendert)
    auto = Property("QObject*", _hole_auto, _setze_auto, notify=geaendert)
