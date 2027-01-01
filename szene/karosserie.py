"""Karosserie aus Querschnitten, passend zu den Maßen des Fahrzeugs."""
import numpy as np
from PySide6.QtCore import Property, Signal
from PySide6.QtQml import QmlElement

from .netz import Netz

QML_IMPORT_NAME = "Fahrformen"
QML_IMPORT_MAJOR_VERSION = 1


@QmlElement
class Karosserie(Netz):
    """In QML: Karosserie { auto: ...; teil: "blech" }. Teile: blech, glas, dach, innen."""
    geaendert = Signal()
    # Seitenlinien: Lage von vorn (0) bis hinten (1) und Höhe über der Straße in m
    FORMEN = {
        "klein": dict(boden=0.19, haube=[(0, .52), (.03, .68), (.10, .80), (.24, .95), (.60, .98), (.96, .97), (1, .80)],
                      dach=(.20, .40, .84, .985), gurt=.95),
        "limousine": dict(boden=0.17, haube=[(0, .50), (.03, .66), (.10, .76), (.27, .92), (.70, .95), (.94, .96), (1, .74)],
                          dach=(.25, .43, .69, .88), gurt=.92),
        "suv": dict(boden=0.25, haube=[(0, .66), (.03, .88), (.10, 1.00), (.24, 1.10), (.60, 1.13), (.97, 1.13), (1, .92)],
                    dach=(.20, .38, .86, .985), gurt=1.10),
    }

    def __init__(self, eltern=None):
        super().__init__(eltern)
        self._auto, self._teil = None, "blech"

    def _bauen(self):
        fz = self._auto.fahrzeug if self._auto is not None else None
        if fz is not None:
            punkte, normalen, dreiecke = {"blech": self._blech, "glas": self._glas, "dach": self._dach,
                                          "innen": self._innen}[self._teil](fz, self.FORMEN[fz.form])
            self.setzen(punkte - np.array([0, 0, fz.sp_hoehe]), normalen, dreiecke)      # Ursprung ist der Schwerpunkt

    # --- Die vier Teile ---
    @staticmethod
    def _x(fz, q):
        """Lage q von vorn (0) bis hinten (1) als x in m."""
        return fz.sp_laengs + 0.46 * (fz.laenge - fz.radstand) - np.asarray(q, float) * fz.laenge

    def _blech(self, fz, form):
        haube, halb = np.array(form["haube"]), fz.breite / 2
        q = np.unique(np.concatenate([np.linspace(0, 1, 90), [0.004, 0.012, 0.988, 0.996]]))
        x = self._x(fz, q)
        unten = (np.full_like(q, form["boden"]) + 0.10 * np.clip((0.05 - q) / 0.05, 0, 1)
                 + 0.12 * np.clip((q - .95) / .05, 0, 1))
        bogen = fz.radradius + 0.07
        for xr in (fz.sp_laengs, fz.sp_laengs - fz.radstand):
            im = np.abs(x - xr) < bogen
            unten[im] = np.maximum(unten[im], fz.radradius + np.sqrt(bogen ** 2 - (x[im] - xr) ** 2))
        linie = np.interp(q, haube[:, 0], haube[:, 1])
        oben = np.maximum(np.convolve(np.pad(linie, 2, mode="edge"), np.ones(5) / 5, "valid"), unten + 0.05)
        w = halb * (1 - 0.16 * np.clip((0.10 - q) / 0.10, 0, 1) ** 2 - 0.10 * np.clip((q - 0.90) / 0.10, 0, 1) ** 2)
        h = oben - unten
        seite = [(0.93 * w, unten), (0.99 * w, unten + 0.10 * h), (w, unten + 0.45 * h), (0.985 * w, unten + 0.80 * h),
                 (0.94 * w, oben - 0.03 * h), (0.86 * w, oben), (0.45 * w, oben + 0.015), (0 * w, oben + 0.02)]
        gitter = self._gitter(x, seite)
        return self._zusammen(self._flaechen(gitter, (unten + oben) / 2), self._deckel(gitter[0], 1),
                              self._deckel(gitter[-1], -1))

    def _glas(self, fz, form):
        x1, _, _, x4 = form["dach"]
        q = np.linspace(x1, x4, 50)
        z, w, hub = self._haus(fz, form, q)
        unten, breit = np.full_like(q, form["gurt"] - 0.05), np.full_like(q, self._breiten(fz)[0])
        seite = [(breit, unten), ((breit + w) / 2, (unten + z) / 2), (w, z - 0.03 * hub), (0.9 * w, z - 0.005),
                 (0.5 * w, z + 0.008), (0 * w, z + 0.012)]
        return self._zusammen(self._flaechen(self._gitter(self._x(fz, q), seite), np.full_like(q, form["gurt"] - 0.2)))

    def _dach(self, fz, form):
        x1, x2, x3, x4 = form["dach"]
        q = np.linspace(x2 - 0.02, x3 + 0.02, 50)
        z, w, _ = self._haus(fz, form, q)
        seite = [(1.02 * w, z - 0.055), (1.0 * w, z - 0.02), (0.9 * w, z + 0.008), (0.5 * w, z + 0.022), (0 * w, z + 0.026)]
        netze = [self._flaechen(self._gitter(self._x(fz, q), seite), np.full_like(q, form["gurt"]))]
        unten, oben = self._breiten(fz)
        gurt, dach = form["gurt"], fz.hoehe - .03
        for s in (1, -1):                # drei Dachsäulen je Seite
            for von, hoehe, bis, dick, breit in ((x1 + .01, gurt - .02, x2, .06, .06), (x4 - .015, gurt - .02, x3, .09, .09),
                                                 ((x2 + x3) / 2 + .02, gurt - .03, (x2 + x3) / 2, .08, .05)):
                netze.append(self._balken((float(self._x(fz, von)), s * unten, hoehe),
                                          (float(self._x(fz, bis)), s * oben, dach), dick, breit))
        return self._zusammen(*netze)

    def _innen(self, fz, form):
        """Dunkle Ablage unter der Scheibe, nur aus dem Cockpit zu sehen."""
        x1, _, _, x4 = form["dach"]
        punkt = lambda q, hoch: (float(self._x(fz, q)), 0.0, form["gurt"] + hoch)
        return self._zusammen(self._balken(punkt(x1 + 0.035, 0.045), punkt(x1 + 0.13, 0.045), 0.81 * fz.breite, 0.05),
                              self._balken(punkt(x1 + 0.13, 0.02), punkt(x4 - 0.05, 0.02), 0.75 * fz.breite, 0.02))

    # --- Hilfen ---
    @staticmethod
    def _breiten(fz):
        """Halbe Breite des Aufbaus an der Gürtellinie und am Dach."""
        return 0.93 * fz.breite / 2, 0.70 * fz.breite / 2

    @staticmethod
    def _gitter(x, seite):
        """Aus den Punkten einer Seite (y, z) den ganzen Ring bauen: rechts hoch, links herunter."""
        ring = [(-y, z) for y, z in seite] + list(seite[-2::-1])
        return np.stack([np.stack([x, y, z], 1) for y, z in ring], 1)

    def _haus(self, fz, form, q):
        """Höhe, halbe Breite und Hub (0 am Fuß der Scheiben, 1 auf dem Dach) des Aufbaus."""
        x1, x2, x3, x4 = form["dach"]
        vorn, hinten = np.clip((q - x1) / (x2 - x1), 0, 1), np.clip((x4 - q) / (x4 - x3), 0, 1)
        weich = hinten * hinten * (3 - 2 * hinten)
        hub = np.minimum(1 - (1 - vorn) ** 1.35, weich * 0.35 + 0.65 * (1 - (1 - hinten) ** 1.35))
        unten, oben = self._breiten(fz)
        return form["gurt"] - 0.03 + hub * (fz.hoehe - form["gurt"] + 0.03), unten + (oben - unten) * hub, hub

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
