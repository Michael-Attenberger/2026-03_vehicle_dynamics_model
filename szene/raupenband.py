# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Gummi mit Stollen: das umlaufende Band des Raupentraktors und die Reifen der Radtraktoren."""
import numpy as np
from PySide6.QtCore import Property, Signal
from PySide6.QtQml import QmlElement

from .netz import Netz

QML_IMPORT_NAME = "Fahrformen"
QML_IMPORT_MAJOR_VERSION = 1


class Stollennetz(Netz):
    """Baut schräge Stollen auf eine gewölbte Fläche. Sie stehen links und rechts abwechselnd, wie bei Ackerreifen."""
    HOCH, DICK = 0.045, 0.055    # Höhe über dem Gummi und Dicke eines Stollens in m
    _SEITEN = np.array([(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])    # Ecken je Seite

    @classmethod
    def _stollen(cls, flaeche, anfang, abstand, anzahl, breite, schraege):
        """`flaeche(weg, hoch)` liefert den Punkt (x, z) an dieser Stelle des Umlaufs, `hoch` über dem Gummi.

        `anzahl` Stollen je Seite im `abstand`. Jeder reicht von der Mitte bis zum Rand und ist dabei um `schraege`
        versetzt. Ergebnis: ein Teilnetz."""
        nummer = np.arange(2 * anzahl)
        seite = np.where(nummer % 2, -1.0, 1.0)
        innen = anfang + nummer * abstand / 2
        # Acht Ecken je Stollen: unten und oben je innen vorn, außen vorn, außen hinten, innen hinten
        weg = innen[:, None] + np.array([0.5, 0.5, -0.5, -0.5]) * cls.DICK - np.array([0, 1, 1, 0]) * schraege
        quer = seite[:, None] * np.array([0.0, 0.5, 0.5, 0.0]) * breite
        ecken = np.concatenate([np.stack([x, quer, z], 2) for x, z in (flaeche(weg, -0.01), flaeche(weg, cls.HOCH))], 1)
        vier = ecken[:, cls._SEITEN]                                          # Stollen, Seite, Ecke, xyz
        normalen = np.cross(vier[:, :, 1] - vier[:, :, 0], vier[:, :, 2] - vier[:, :, 0])
        normalen /= np.linalg.norm(normalen, axis=2, keepdims=True) + 1e-12
        aussen = vier.mean(2) - ecken.mean(1, keepdims=True)
        normalen *= np.sign((normalen * aussen).sum(2, keepdims=True))
        k = np.arange(len(nummer) * 6)[:, None] * 4
        dreiecke = np.concatenate([k + (0, 1, 2), k + (0, 2, 3)])
        return vier.reshape(-1, 3), np.repeat(normalen.reshape(-1, 3), 4, axis=0), dreiecke


@QmlElement
class Stollenreifen(Stollennetz):
    """Reifen eines Radtraktors. Er dreht sich um die y-Achse, seine Mitte ist der Ursprung."""
    geaendert = Signal()
    # Querschnitt von der Felge zur Lauffläche: Anteil des Radius und der halben Breite
    PROFIL = ((0.60, 0.80), (0.72, 0.97), (0.84, 1.00), (0.93, 0.95), (1.0, 0.86), (1.0, 0.0))

    def __init__(self, eltern=None):
        super().__init__(eltern)
        self._radius = self._breite = 0.0

    def _bauen(self):
        if min(self._radius, self._breite) <= 0:
            self.setzen([], [], [])
            return
        r, halb = self._radius - self.HOCH, self._breite / 2
        ring = [(a * r, b * halb) for a, b in self.PROFIL] + [(a * r, -b * halb) for a, b in self.PROFIL[-2::-1]]
        winkel = np.linspace(0, 2 * np.pi, 49)
        gitter = np.array([[(a * np.cos(w), b, a * np.sin(w)) for a, b in ring] for w in winkel])
        normal = np.cross(np.gradient(gitter, axis=0), np.gradient(gitter, axis=1))
        normal /= np.linalg.norm(normal, axis=2, keepdims=True) + 1e-9
        # Nach außen: weg vom Kreis in der Mitte des Gummis
        mitte = np.stack([0.8 * r * np.cos(winkel), 0 * winkel, 0.8 * r * np.sin(winkel)], 1)[:, None]
        normal *= np.where((normal * (gitter - mitte)).sum(2, keepdims=True) < 0, -1, 1)
        gummi = gitter.reshape(-1, 3), normal.reshape(-1, 3), self._gitterdreiecke(len(winkel), len(ring))
        anzahl = round(2 * np.pi * r / 0.29)

        def flaeche(weg, hoch):
            return (r + hoch) * np.cos(weg / r), (r + hoch) * np.sin(weg / r)
        stollen = self._stollen(flaeche, 0.0, 2 * np.pi * r / anzahl, anzahl, 0.96 * self._breite, 0.20)
        self.setzen(*self._zusammen(gummi, stollen))

    def _setze_radius(self, wert):
        self._radius = wert
        self._bauen()

    def _setze_breite(self, wert):
        self._breite = wert
        self._bauen()

    radius = Property(float, lambda s: s._radius, _setze_radius, notify=geaendert)
    breite = Property(float, lambda s: s._breite, _setze_breite, notify=geaendert)


@QmlElement
class Raupenband(Stollennetz):
    """Gummiband einer Seite, um Leitrad und Antriebsrad gespannt. Der Ursprung liegt auf der Straße unter dem Schwerpunkt.

    `weg` ist der gefahrene Weg des Bands in m. Um ihn sind die Stollen weitergelaufen. Bei Fahrzeugen ohne Raupen bleibt
    das Netz leer."""
    geaendert = Signal()
    GUMMI = 0.035                # Dicke des Bands ohne Stollen in m
    LEITRAD, LAUFROLLE = 0.64, 0.26      # Radius mit Band im Bild in m. Die Auflagestellen rechnen alle mit demselben Radius

    def __init__(self, eltern=None):
        super().__init__(eltern)
        self._auto, self._weg, self._breite = None, 0.0, 0.0
        self._kontur = self._gummi = None

    @classmethod
    def rollen(cls, fz):
        """Radius (ohne Band) jeder Rolle im Bild in m, von vorn nach hinten, und die Dicke des Bands mit Stollen."""
        dick = cls.GUMMI + cls.HOCH
        mitten = [cls.LAUFROLLE] * (len(fz.achsen) - 2)
        return [r - dick for r in (cls.LEITRAD, *mitten, fz.radradius)], dick

    # --- Umlauf ---
    def _spannen(self, fz):
        """Merkt sich den Umlauf: je Abschnitt Länge, Mitte, Radius und Winkel. Ein gerades Stück hat den Radius 0."""
        hinten, vorn = (np.array([fz.sp_laengs - ort, r]) for ort, r in ((fz.radstand, fz.radradius), (0.0, self.LEITRAD)))
        r0, r1, abstand = fz.radradius - self.HOCH, self.LEITRAD - self.HOCH, vorn - hinten
        # Unten liegt das Band auf der Straße, oben läuft es schräg vom großen zum kleinen Rad
        neigung = np.arctan2(abstand[1], abstand[0])
        oben = np.pi / 2 + neigung - np.arcsin((r0 - r1) / np.hypot(*abstand))
        ecken = [hinten + (0, -r0), vorn + (0, -r1), vorn + r1 * np.array([np.cos(oben), np.sin(oben)]),
                 hinten + r0 * np.array([np.cos(oben), np.sin(oben)])]
        self._kontur = (
            (np.hypot(*(ecken[1] - ecken[0])), ecken[0], 0.0, 0.0), (r1 * (oben + np.pi / 2), vorn, r1, -np.pi / 2),
            (np.hypot(*(ecken[3] - ecken[2])), ecken[2], 0.0, oben + np.pi / 2), (r0 * (3 * np.pi / 2 - oben), hinten, r0, oben))

    def _punkt(self, weg, hoch):
        """Punkte (x, z) des Umlaufs, gezählt vom Antriebsrad unten nach vorn, `hoch` über dem Gummi."""
        weg = np.mod(weg, sum(stueck[0] for stueck in self._kontur))
        x, z, anfang = np.zeros_like(weg), np.zeros_like(weg), 0.0
        for laenge, (x0, z0), radius, winkel in self._kontur:
            hier, s = (weg >= anfang) & (weg < anfang + laenge), weg - anfang
            if radius:
                a = winkel + s / radius
                px, pz = x0 + (radius + hoch) * np.cos(a), z0 + (radius + hoch) * np.sin(a)
            else:                                # `winkel` ist die Laufrichtung, außen liegt rechts davon
                px = x0 + s * np.cos(winkel) + hoch * np.sin(winkel)
                pz = z0 + s * np.sin(winkel) - hoch * np.cos(winkel)
            x, z, anfang = np.where(hier, px, x), np.where(hier, pz, z), anfang + laenge
        return x, z

    # --- Netz ---
    def _neu(self):
        """Anderes Fahrzeug: Das Gummi ohne Stollen entsteht nur einmal."""
        fz = self._auto.fahrzeug if self._auto is not None else None
        self._kontur = self._gummi = None
        if fz is None or not fz.art.raupe:
            self.setzen([], [], [])
            return
        self._spannen(fz)
        self._breite = fz.achsen[0].reifenbreite
        weg, halb = np.linspace(0, sum(stueck[0] for stueck in self._kontur), 121), self._breite / 2
        (xa, za), (xi, zi) = self._punkt(weg, 0.0), self._punkt(weg, -self.GUMMI)
        quer = np.stack([xa - xi, 0 * xa, za - zi], 1) / self.GUMMI           # nach außen
        seite = np.tile([0.0, 1.0, 0.0], (len(weg), 1))
        punkte, normalen, dreiecke = [], [], []
        aussen, innen = ([np.stack([x, 0 * x + y, z], 1) for y in (halb, -halb)] for x, z in ((xa, za), (xi, zi)))
        for p, q, normale in ((*aussen, quer), (*innen, -quer), (aussen[0], innen[0], seite), (aussen[1], innen[1], -seite)):
            dreiecke.append(self._gitterdreiecke(len(weg), 2) + 2 * len(weg) * len(punkte))
            punkte.append(np.stack([p, q], 1).reshape(-1, 3))
            normalen.append(np.repeat(normale, 2, axis=0))
        self._gummi = np.vstack(punkte), np.vstack(normalen), np.vstack(dreiecke)
        self._drehen()

    def _drehen(self):
        if self._gummi is None:
            return
        umlauf = sum(stueck[0] for stueck in self._kontur)
        anzahl = round(umlauf / 0.22)
        # Unten steht das Band auf der Straße still, der Traktor fährt darüber nach vorn: Dort wandert es nach hinten
        stollen = self._stollen(self._punkt, -(self._weg % umlauf), umlauf / anzahl, anzahl, 0.98 * self._breite, -0.16)
        self.setzen(*self._zusammen(self._gummi, stollen))

    # --- Eigenschaften für QML ---
    def _setze_auto(self, auto):
        self._auto = auto
        if auto is not None:
            auto.fahrzeugGeaendert.connect(self._neu)
        self._neu()

    def _setze_weg(self, weg):
        if weg != self._weg:
            self._weg = weg
            self._drehen()

    auto = Property("QObject*", lambda s: s._auto, _setze_auto, notify=geaendert)
    weg = Property(float, lambda s: s._weg, _setze_weg, notify=geaendert)
