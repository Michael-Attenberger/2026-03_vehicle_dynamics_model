# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Formen der Traktoren: Motorhaube, Kabine und Kotflügel. Absichtlich neutral, ohne Vorbild einer Marke."""
import numpy as np
from PySide6.QtQml import QmlElement

from .fahrzeugform import Fahrzeugform

QML_IMPORT_NAME = "Fahrformen"
QML_IMPORT_MAJOR_VERSION = 1


@QmlElement
class Traktorform(Fahrzeugform):
    """Radtraktor und Raupentraktor. Teile: blech (Haube), glas, dach, innen, aufbau (Kotflügel und Kabinendach), rahmen.

    Die neun Traktoren sind verschieden groß. Deshalb sind die Maße Anteile, und gemessen wird von der Hinterachse aus."""
    #   kabine: hinteres und vorderes Ende als Anteil des Radstands      haube: halbe Breite als Anteil der Fahrzeugbreite
    #   nase: Ende der Haube als Anteil des vorderen Überhangs      sitz: Lenkrad vor der Hinterachse in m
    FORMEN = {"traktor": dict(kabine=(-.17, .42), haube=.165, nase=.80, sitz=.80),
              "raupe": dict(kabine=(-.13, .47), haube=.19, nase=.82, sitz=1.00)}
    BODEN, HAUBE, UNTEN = 0.44, (0.53, 0.60), 0.32       # Kabinenboden, Haube vorn und hinten, ihr Rand, Anteile der Höhe
    DACH = 0.17                                          # Dicke des Kabinendachs in m

    # --- Lage der Teile, alle Längen als x vom Schwerpunkt aus in m ---
    @staticmethod
    def _enden(fz):
        """Front und Heck."""
        mitte = fz.mitte_vor_schwerpunkt
        return mitte + fz.laenge / 2, mitte - fz.laenge / 2

    @staticmethod
    def _hinterachse(fz):
        return fz.sp_laengs - fz.radstand

    @classmethod
    def _kabine(cls, fz):
        """Hinteres und vorderes Ende der Kabine und ihre halbe Breite. Sie passt zwischen die Hinterräder."""
        hinten, vorn = (cls._hinterachse(fz) + anteil * fz.radstand for anteil in cls.FORMEN[fz.form]["kabine"])
        achse = fz.achsen[-1]
        return hinten, vorn, (achse.spurweite - achse.reifenbreite) / 2 + 0.12

    @classmethod
    def _nase(cls, fz):
        """Vorderes Ende der Haube."""
        front, _ = cls._enden(fz)
        return fz.sp_laengs + cls.FORMEN[fz.form]["nase"] * (front - fz.sp_laengs)

    @classmethod
    def _kotfluegel(cls, fz):
        """Linie (x, z) über dem Hinterrad oder über dem Band, von vorn nach hinten."""
        x, r = cls._hinterachse(fz), fz.radradius
        if fz.art.raupe:
            return [(x + 1.30, 2 * r - 0.06), (x + 0.75, 2 * r + 0.10), (x - 0.45, 2 * r + 0.10), (x - 0.85, 2 * r - 0.10)]
        return [(x + (r + 0.10) * np.cos(w), r + (r + 0.10) * np.sin(w)) for w in np.radians(np.linspace(22, 152, 12))]

    @classmethod
    def leuchten(cls, fz):
        nase, (x, z) = cls._nase(fz), cls._kotfluegel(fz)[-1]
        innen = 0.62 * cls.FORMEN[fz.form]["haube"] * fz.breite
        orte = (nase - 0.01, innen, 0.45 * fz.hoehe, 0.20), (x - 0.02, fz.breite / 2 - 0.22, z + 0.02, 0.24)
        return [(ort, seite * y, hoch, 0.06, breit, 0.13) for ort, y, hoch, breit in orte for seite in (1, -1)]

    @classmethod
    def lenkrad(cls, fz):
        return cls._hinterachse(fz) + cls.FORMEN[fz.form]["sitz"], 0.0, fz.hoehe - 1.34, 1.15

    # --- Die Teile ---
    def _blech(self, fz, form):
        """Motorhaube, vorn rund."""
        nase, (_, kabine, _) = self._nase(fz), self._kabine(fz)
        anteil = np.concatenate([np.linspace(0, 0.18, 24) ** 1.5 / 0.18 ** 0.5, np.linspace(0.20, 1, 20)])
        x = nase - (nase - kabine) * anteil
        rund = np.sqrt(1 - np.clip(1 - (nase - x) / (0.12 * fz.hoehe), 0, 1) ** 2)       # 0 an der Nase, dann 1
        vorn, hinten = (hoch * fz.hoehe for hoch in self.HAUBE)
        oben = vorn - 0.10 * fz.hoehe * (1 - rund) + (hinten - vorn) * (nase - x) / (nase - kabine)
        unten, w = np.full_like(x, self.UNTEN * fz.hoehe), form["haube"] * fz.breite * (0.72 + 0.28 * rund)
        h = oben - unten
        seite = [(0.90 * w, unten), (w, unten + 0.25 * h), (w, unten + 0.72 * h), (0.93 * w, unten + 0.90 * h),
                 (0.72 * w, oben), (0.35 * w, oben + 0.02), (0 * w, oben + 0.025)]
        gitter = self._gitter(x, seite)
        return self._zusammen(self._flaechen(gitter, (unten + oben) / 2), self._deckel(gitter[0], 1),
                              self._deckel(gitter[-1], -1))

    def _glas(self, fz, form):
        """Scheiben rundum. Die Tür reicht bis zum Boden, dahinter beginnt das Glas über dem Kotflügel."""
        hinten, vorn, w = self._kabine(fz)
        boden, oben, rad = self.BODEN * fz.hoehe, fz.hoehe - self.DACH + 0.01, 2 * fz.radradius + 0.14
        tuer = hinten + 0.42 * (vorn - hinten)
        netze = [self._tafel([(x, -w, unten), (x, w, unten), (x, w, oben), (x, -w, oben)], (richtung, 0, 0))
                 for x, unten, richtung in ((vorn, boden, 1), (hinten, max(boden, 0.56 * fz.hoehe), -1))]
        for s in (1, -1):
            netze += [self._tafel([(a, s * w, unten), (b, s * w, unten), (b, s * w, oben), (a, s * w, oben)], (0, s, 0))
                      for a, b, unten in ((tuer, vorn, boden), (hinten, tuer, rad))]
        return self._zusammen(*netze)

    def _dach(self, fz, form):
        """Himmel der Kabine, nur von innen zu sehen."""
        hinten, vorn, w = self._kabine(fz)
        z = fz.hoehe - self.DACH - 0.01
        return self._zusammen(self._balken((vorn, 0, z), (hinten, 0, z), 2 * w, 0.03))

    def _innen(self, fz, form):
        """Dunkle Teile in der Kabine: Armaturen vor dem Lenkrad und die Wand neben den Hinterrädern."""
        hinten, vorn, w = self._kabine(fz)
        x, _, z, _ = self.lenkrad(fz)
        boden, rad = self.BODEN * fz.hoehe, 2 * fz.radradius + 0.14
        netze = [self._balken((x + 0.10, 0, boden), (x + 0.10, 0, z - 0.05), 0.34, 0.16),
                 self._balken((hinten, 0, boden), (vorn - 0.02, 0, boden), 2 * w, 0.04)]
        ende = min(vorn - 0.05, self._hinterachse(fz) + fz.radradius + 0.10)
        innen = (fz.achsen[-1].spurweite - fz.achsen[-1].reifenbreite) / 2 - 0.03
        mitte = (boden + rad) / 2
        netze += [self._balken((hinten, s * innen, mitte), (ende, s * innen, mitte), 0.03, rad - boden) for s in (1, -1)]
        return self._zusammen(*netze)

    def _aufbau(self, fz, form):
        """Kabinendach und Kotflügel."""
        hinten, vorn, w = self._kabine(fz)
        unten, oben = fz.hoehe - self.DACH, fz.hoehe
        umriss = [(vorn + 0.16, unten), (vorn + 0.18, unten + 0.06), (vorn + 0.02, oben), (hinten + 0.02, oben),
                  (hinten - 0.14, unten + 0.06), (hinten - 0.12, unten)]
        netze = [self._prisma(umriss, -w - 0.07, w + 0.07)]
        achse, linie = fz.achsen[-1], self._kotfluegel(fz)
        aussen = min(fz.breite / 2, (achse.spurweite + achse.reifenbreite) / 2)
        breit, mitte = aussen - w + 0.06, (aussen + w - 0.06) / 2
        for (x0, z0), (x1, z1) in zip(linie, linie[1:]):
            netze += [self._balken((x0, s * mitte, z0), (x1, s * mitte, z1), breit, 0.045) for s in (1, -1)]
        return self._zusammen(*netze)

    def _rahmen(self, fz, form):
        """Dunkle Teile: Rumpf, Achsen, Säulen der Kabine, Auspuff, Tritte und die Anbauböcke an beiden Enden."""
        hinten, vorn, w = self._kabine(fz)
        (front, heck), x, r, h = self._enden(fz), self._hinterachse(fz), fz.radradius, fz.hoehe
        boden, unten, nase = self.BODEN * h, h - self.DACH + 0.02, self._nase(fz)
        netze = [self._balken((x - 0.45, 0, 0.30 * h), (nase - 0.15, 0, 0.30 * h), 0.50, 0.16 * h),          # Rumpf
                 self._balken((hinten, 0, boden - 0.10), (vorn, 0, boden - 0.10), 2 * w - 0.10, 0.16),       # Kabinenboden
                 self._balken((vorn + 0.10, -w, 0.56 * h), (vorn + 0.10, -w, h - 0.06), 0.10, 0.10),         # Auspuff
                 self._balken((nase - 0.20, 0, 0.24 * h), (front - 0.06, 0, 0.24 * h), 0.55, 0.10),          # Bock vorn
                 self._balken((front - 0.14, 0, 0.24 * h), (front, 0, 0.24 * h), 0.95, 0.14 * h)]
        for achse in (fz.achsen[0], fz.achsen[-1]):
            ort, halb = fz.sp_laengs - achse.ort, achse.spurweite / 2
            netze.append(self._balken((ort, -halb, achse.radius), (ort, halb, achse.radius), 0.24, 0.24))
        for s in (1, -1):
            for ort in (vorn, hinten + 0.42 * (vorn - hinten), hinten):                                      # Säulen
                netze.append(self._balken((ort, s * w, boden), (ort, s * w, unten), 0.07, 0.07))
            netze += [self._balken((x - 0.30, s * 0.42, 0.72 * r), (heck, s * 0.42, 0.50 * r), 0.09, 0.11),   # Hubwerk
                      self._balken((x - 0.30, s * 0.30, boden - 0.10), (x - 0.75, s * 0.36, 0.62 * r), 0.07, 0.07)]
            if not fz.art.raupe:
                tritt = x + r + 0.14
                netze.append(self._balken((tritt, s * 0.36 * fz.breite, (boden + 0.5) / 2),
                                          (tritt + 0.16 * fz.radstand, s * 0.36 * fz.breite, (boden + 0.5) / 2),
                                          0.16 * fz.breite, boden - 0.5))
        return self._zusammen(*netze)
