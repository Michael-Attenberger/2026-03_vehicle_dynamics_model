"""Startzustand: Stillstand oder gleichmäßige Fahrt geradeaus oder im Kreis, gelöst mit SciPy."""
from math import cos, sin

import numpy as np
from scipy.optimize import root

from .bewegung import Fahrzeugmodell
from .einheiten import G
from .rad import Rad
from .zustand import (ANZAHL, DREH, GIERRATE, HUB, HUBRATE, NICK, NICKRATE, SCHLUPF, SCHRAEG, U, V, VZ, WANK, WANKRATE,
                      Z, Fahrzustand, Stellwerte)


class Startzustand:
    """Sucht für ein Fahrzeug die Lage, in der es ohne Ruck losfahren kann."""
    GENAU = 1e-5                 # größter erlaubter Rest in den Bewegungsgleichungen

    def __init__(self, fahrzeug, faktor=1.0):
        """`faktor` ist der Faktor der Fahrbahn auf den Reibwert."""
        self._fz, self._faktor = fahrzeug, faktor
        self._modell = Fahrzeugmodell(fahrzeug)
        vorn = fahrzeug.anteil_vorn / 2
        self._teil = (vorn, vorn, 0.5 - vorn, 0.5 - vorn)

    def stand(self):
        """Das Auto steht in Ruhelage."""
        return Fahrzustand((0.0,) * ANZAHL)

    def gleichmaessige_fahrt(self, tempo, radius=None, querbeschleunigung=None):
        """Gleichmäßige Fahrt mit `tempo` in m/s.

        Ohne Vorgabe geradeaus, sonst Linkskurve mit gegebenem Radius (Bahn des
        Schwerpunkts) oder gegebener Querbeschleunigung. Ergebnis None, wenn das
        Tempo dafür zu hoch ist."""
        fz = self._fz
        ziel = tempo ** 2 / radius if radius else (querbeschleunigung or 0.0)
        if ziel > fz.reibwert * self._faktor * G:
            return None
        start = self._schaetzung(tempo, ziel)
        # In Stufen bis zur gewünschten Querbeschleunigung, damit der Löser sicher ankommt
        stufen = max(1, int(ziel / 1.5) + 1)
        w = start * 1.0
        w[1], w[3], w[4], w[13] = (start[i] / stufen for i in (1, 3, 4, 13))
        for n in range(1, stufen + 1):
            ay = ziel * n / stufen
            w = root(self._rest, w, args=(tempo, ay), method="hybr", tol=1e-10).x
            if max(abs(x) for x in self._rest(w, tempo, ay)) > self.GENAU:
                return None
        return self._zustand(w, tempo)

    def _schaetzung(self, tempo, ay):
        """Erste Näherung der 15 Unbekannten aus Handformeln."""
        fz, gierrate = self._fz, ay / tempo
        lenk = gierrate / tempo * fz.radstand + fz.eigenlenkgradient * ay
        beta = gierrate / tempo * (fz.radstand - fz.sp_laengs) - fz.radlast_stand[1] / fz.schraeg[1] * ay / G
        start = np.zeros(15)
        start[1], start[3], start[4], start[13], start[14] = 0.07 * ay / G * 10, beta * tempo, gierrate, lenk * 10, 0.1
        start[9:13] = [tempo - gierrate * rad.y for rad in self._modell.raeder]
        return start

    def _zustand(self, w, tempo):
        """Zustand aus den 15 Unbekannten der gleichmäßigen Fahrt."""
        s = [0.0] * ANZAHL
        s[U], s[Z], s[WANK], s[NICK], s[V], s[GIERRATE] = tempo, w[0] / 100, w[1] / 10, w[2] / 10, w[3], w[4]
        lenk = w[13] / 10
        for rad in self._modell.raeder:
            i = rad.nummer
            s[HUB + i] = w[5 + i] / 100
            s[DREH + i] = w[9 + i] / rad.radius
            vx, vy = rad.geschwindigkeit(tempo, w[3], w[4], cos(lenk), sin(lenk))
            weite = max(abs(vx), Rad.V_MIN)
            s[SCHLUPF + i] = (w[9 + i] - vx) / weite
            s[SCHRAEG + i] = vy / weite
        return Fahrzustand(tuple(s), lenk, w[14] * 1000)

    def _rest(self, w, tempo, ay):
        """Was zur gleichmäßigen Fahrt noch fehlt. Im Gleichgewicht sind alle 15 Werte null."""
        z = self._zustand(w, tempo)
        d = self._modell.ableitungen(z.werte, Stellwerte(z.lenkwinkel, [z.moment * t for t in self._teil], [0.0] * 4,
                                                         [False] * 4, [self._faktor] * 4)).ableitung
        kurve = w[4] * (tempo ** 2 + w[3] ** 2) ** 0.5 - ay
        return [d[U], d[V], d[GIERRATE], d[VZ], d[WANKRATE], d[NICKRATE], *(x / 100 for x in d[HUBRATE:HUBRATE + 4]),
                *(x / 100 for x in d[DREH:DREH + 4]), kurve]
