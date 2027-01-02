# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Formen der Transporter und Lkw: Kastenwagen, Koffer und Kippmulde."""
import numpy as np
from PySide6.QtQml import QmlElement

from .fahrzeugform import Fahrzeugform

QML_IMPORT_NAME = "Fahrformen"
QML_IMPORT_MAJOR_VERSION = 1


@QmlElement
class Nutzfahrzeug(Fahrzeugform):
    """Teile: blech (Fahrerhaus oder Kasten), glas, dach, innen, aufbau (Koffer oder Mulde), rahmen."""
    # Alle Maße in m. Punkte (a, z): a hinter der Front, z über der Straße.
    #   haus: Länge des Fahrerhauses, 0 = Blech bis zum Heck      dach: Linie über Haube, Scheibe und Dach
    #   scheibe: unterer und oberer Rand      fenster: Ecken des Seitenfensters      nase: so viel schmaler ist die Front
    #   leuchten: Lage von Scheinwerfer und Rückleuchte, je (Anteil der Breite, Höhe)      lenkrad: (a, links, Höhe)
    _FERNVERKEHR = dict(
        boden=.42, haus=2.25, dach=[(0, 1.62), (.17, 2.82), (.30, 2.93), (.45, 2.95)], scheibe=((.03, 1.72), (.155, 2.70)),
        fenster=[(.38, 1.78), (.50, 2.62), (1.45, 2.62), (1.45, 1.78)], nase=.04,
        leuchten=((.40, .86), (.42, .86)), lenkrad=(.56, .65, 2.06), spiegel=(1.85, 2.50))
    FORMEN = {
        "kastenwagen": dict(
            boden=.30, haus=0, dach=[(0, .88), (.05, 1.06), (.80, 1.36), (.88, 1.42), (1.62, 2.44), (1.85, 2.56), (2.3, 2.60)],
            scheibe=((.94, 1.49), (1.57, 2.36)), fenster=[(1.28, 1.42), (1.84, 2.20), (2.35, 2.20), (2.35, 1.42)], nase=.16,
            leuchten=((.38, .86), (.455, 1.15)), lenkrad=(1.36, .45, 1.45), spiegel=(1.40, 1.72)),
        "leichtkoffer": dict(
            boden=.36, haus=1.80, dach=[(0, 1.24), (.17, 2.34), (.28, 2.43), (.42, 2.45)], scheibe=((.03, 1.33), (.155, 2.23)),
            fenster=[(.36, 1.40), (.48, 2.16), (1.25, 2.16), (1.25, 1.40)], nase=.05,
            leuchten=((.40, .84), (.42, .70)), lenkrad=(.50, .60, 1.64), spiegel=(1.45, 2.00)),
        "koffer": _FERNVERKEHR, "kipper": _FERNVERKEHR}

    @staticmethod
    def _front(fz):
        """Lage der Front als x in m."""
        return fz.mitte_vor_schwerpunkt + fz.laenge / 2

    @staticmethod
    def _boden(fz):
        """Höhe der Unterkante des Aufbaus: knapp über den Reifen."""
        return 2 * fz.radradius + 0.12

    @classmethod
    def leuchten(cls, fz):
        (av, zv), (ah, zh) = cls.FORMEN[fz.form]["leuchten"]
        front, hoch = cls._front(fz), 0.16 if cls.FORMEN[fz.form]["haus"] else 0.34
        return [(x, seite * anteil * fz.breite, z, 0.06, breite, hoehe)
                for x, anteil, z, breite, hoehe in ((front - 0.02, av, zv, 0.34, 0.16),
                                                    (front - fz.laenge + 0.01, ah, zh, 0.34 if hoch < 0.2 else 0.12, hoch))
                for seite in (1, -1)]

    @classmethod
    def lenkrad(cls, fz):
        a, links, hoch = cls.FORMEN[fz.form]["lenkrad"]
        return cls._front(fz) - a, links, hoch, 1.25

    # --- Die Teile ---
    def _blech(self, fz, form):
        """Fahrerhaus oder ganzer Kasten mit Radhäusern."""
        ende, linie = form["haus"] or fz.laenge, np.array(form["dach"])
        a = np.unique(np.concatenate([np.linspace(0, ende, 140), np.linspace(0, 0.5, 30), linie[:, 0]]))
        x = self._front(fz) - a
        oben, unten = np.interp(a, *linie.T), self._radhaus(fz, x, np.full_like(a, form["boden"]))
        w = fz.breite / 2 * (1 - form["nase"] * np.clip(1 - a / 0.6, 0, 1) ** 2)
        seite = [(w, unten), (w, (unten + oben) / 2), (w, oben - 0.16), (w, oben - 0.07), (w - 0.02, oben - 0.02),
                 (w - 0.07, oben), (w - 0.16, oben), (0 * w, oben)]
        gitter = self._gitter(x, seite)
        return self._zusammen(self._flaechen(gitter, (unten + oben) / 2), self._deckel(gitter[0], 1),
                              self._deckel(gitter[-1], -1))

    def _glas(self, fz, form):
        """Scheiben, etwas vor dem Blech."""
        front, w = self._front(fz), fz.breite / 2
        (xu, zu), (xo, zo) = ((front - a + 0.015, z + 0.01) for a, z in form["scheibe"])
        breit, ecken = 0.86 * w, [(front - a, z) for a, z in form["fenster"]]
        return self._zusammen(
            self._tafel([(xu, -breit, zu), (xu, breit, zu), (xo, breit, zo), (xo, -breit, zo)], (1, 0, 0)),
            *(self._tafel([(x, s * (w + 0.006), z) for x, z in ecken], (0, s, 0)) for s in (1, -1)))

    def _dach(self, fz, form):
        """Säulen und Dach, nur von innen zu sehen."""
        front, w = self._front(fz), fz.breite / 2 - 0.09
        (a0, z0), (a1, z1) = form["scheibe"]
        netze = [self._balken((front - a1 - 0.10, 0, z1 + 0.05), (front - a1 - 1.4, 0, z1 + 0.05), 2 * w, 0.04)]
        for s in (1, -1):
            netze += [self._balken((front - a0 - 0.05, s * w, z0 - 0.1), (front - a1 - 0.05, s * w, z1 + 0.05), 0.08, 0.10),
                      self._balken((front - a0 - 0.05, s * w, z0 - 0.1), (front - a1 - 1.4, s * w, z0 - 0.1), 0.06, 0.20)]
        return self._zusammen(*netze)

    def _innen(self, fz, form):
        """Dunkle Ablage unter der Scheibe, nur aus dem Cockpit zu sehen."""
        front, (a, z) = self._front(fz), form["scheibe"][0]
        return self._zusammen(self._balken((front - a - 0.04, 0, z - 0.06), (front - a - 0.36, 0, z - 0.06),
                                           0.90 * fz.breite, 0.08))

    def _aufbau(self, fz, form):
        """Koffer oder Kippmulde hinter dem Fahrerhaus."""
        if not form["haus"]:
            return self._balken((0, 0, 0), (0.001, 0, 0), 0.001, 0.001)       # Beim Kastenwagen gehört alles zum Blech
        vorn, hinten, unten = self._front(fz) - form["haus"] - 0.15, self._front(fz) - fz.laenge, self._boden(fz)
        if fz.form != "kipper":
            hoch = (unten + fz.hoehe) / 2
            return self._zusammen(self._balken((vorn, 0, hoch), (hinten, 0, hoch), fz.breite, fz.hoehe - unten))
        w, dick, schraege = fz.breite / 2 - 0.05, 0.07, 0.38
        oben = [(vorn, fz.hoehe), (hinten, fz.hoehe - 0.20)]
        wand = [(vorn, unten), *oben, (hinten + schraege, unten)]
        ladung = [(vorn, unten), *((x, z - 0.16) for x, z in oben), (hinten + schraege, unten)]
        netze = [self._prisma(wand, w - dick, w), self._prisma(wand, -w, dick - w), self._prisma(ladung, dick - w, w - dick),
                 self._balken((vorn - dick / 2, 0, unten), (vorn - dick / 2, 0, fz.hoehe), 2 * w, dick),
                 self._balken((hinten + schraege, 0, unten), (hinten, 0, fz.hoehe - 0.20), 2 * w, dick)]
        for anteil in (0.02, 0.26, 0.50, 0.74):       # Rippen an den Seitenwänden
            x = vorn + anteil * (hinten - vorn)
            kante = fz.hoehe - 0.20 * anteil
            netze += [self._balken((x, s * (w + 0.02), unten), (x, s * (w + 0.02), kante), 0.05, 0.10) for s in (1, -1)]
        return self._zusammen(*netze)

    def _rahmen(self, fz, form):
        """Dunkle Teile: Rahmen, Achsen, Stoßfänger, Seitenschutz und Spiegel."""
        front, w, r = self._front(fz), fz.breite / 2, fz.radradius
        heck, hoch = front - fz.laenge, self._boden(fz)
        unten, oben = form["spiegel"]
        netze = [self._balken((front - a, s * (w + 0.12), unten), (front - a, s * (w + 0.12), oben), 0.20, 0.06)
                 for a in (form["scheibe"][1][0] + 0.12,) for s in (1, -1)]
        for achse in fz.achsen:
            x, halb = fz.sp_laengs - achse.ort, achse.spurweite / 2
            netze.append(self._balken((x, -halb, r), (x, halb, r), 0.14, 0.14))
        # Fuge zwischen den Türen am Heck
        netze.append(self._balken((heck - 0.004, 0, hoch + 0.05), (heck - 0.004, 0, fz.hoehe - 0.25), 0.03, 0.02))
        if not form["haus"]:
            netze += [self._balken((front - 0.25, 0, 0.50), (heck + 0.20, 0, 0.50), 0.62 * fz.breite, 0.40),
                      self._balken((front + 0.02, 0, 0.42), (front - 0.10, 0, 0.42), 1.66 * w, 0.26),
                      self._balken((heck + 0.10, 0, 0.42), (heck - 0.04, 0, 0.42), 1.90 * w, 0.24)]
            return self._zusammen(*netze)
        netze += [self._balken((front - 0.3, s * 0.42, hoch - 0.16), (heck + 0.05, s * 0.42, hoch - 0.16), 0.12, 0.28)
                  for s in (1, -1)]
        mitte = (form["boden"] + hoch) / 2
        netze += [self._balken((front - 0.15, 0, mitte), (front - form["haus"] + 0.05, 0, mitte), 1.2, hoch - form["boden"]),
                  self._balken((front + 0.03, 0, 0.56), (front - 0.12, 0, 0.56), 2 * w + 0.01, 0.34),
                  self._balken((heck + 0.02, 0, hoch - 0.25), (heck + 0.10, 0, hoch - 0.25), 1.94 * w, 0.26),
                  self._balken((front - form["haus"] - 0.15, 0, hoch - 0.03), (heck + 0.45, 0, hoch - 0.03), 1.9 * w, 0.06)]
        for a, b in zip(fz.achsen, fz.achsen[1:]):    # Seitenschutz, wo zwischen den Rädern genug Platz ist
            von, bis = fz.sp_laengs - a.ort - r - 0.25, fz.sp_laengs - b.ort + r + 0.25
            von = min(von, front - form["haus"] - 0.1)
            if von - bis > 0.8:
                netze += [self._balken((von, s * (w - 0.06), z), (bis, s * (w - 0.06), z), 0.05, 0.12)
                          for s in (1, -1) for z in (0.50, 0.80)]
        return self._zusammen(*netze)
