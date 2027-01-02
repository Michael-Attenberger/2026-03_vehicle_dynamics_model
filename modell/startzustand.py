# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Startzustand: Stillstand oder gleichmäßige Fahrt geradeaus oder im Kreis, gelöst mit SciPy."""
from math import cos, sin

import numpy as np
from scipy.optimize import root

from .bewegung import Fahrzeugmodell
from .einheiten import G
from .rad import Rad
from .zustand import GIERRATE, NICK, NICKRATE, U, V, VZ, WANK, WANKRATE, Z, Fahrzustand, Stellwerte


class Startzustand:
    """Sucht für ein Fahrzeug die Lage, in der es ohne Ruck losfahren kann.

    Der Löser kennt 7 Unbekannte und 2 je Rad: Höhe, Wanken, Nicken, Quertempo und Gierrate des Aufbaus, dann
    Hub und Umfangstempo jedes Rads, zuletzt Lenkwinkel und Antriebsmoment. Alle sind auf ähnliche Größe gebracht."""
    GENAU = 1e-5                 # größter erlaubter Rest in den Bewegungsgleichungen

    def __init__(self, fahrzeug, faktor=1.0):
        """`faktor` ist der Faktor der Fahrbahn auf den Reibwert."""
        self._fz, self._faktor = fahrzeug, faktor
        self._modell = Fahrzeugmodell(fahrzeug)
        self._teil = tuple(achse.antriebsanteil / 2 for achse in fahrzeug.achsen for _ in ("links", "rechts"))
        raeder = self._modell.plan.raeder
        self._hub, self._umfang = slice(5, 5 + raeder), slice(5 + raeder, 5 + 2 * raeder)
        self._lenk, self._moment = 5 + 2 * raeder, 6 + 2 * raeder            # Stellen in den Unbekannten

    def stand(self):
        """Das Auto steht in Ruhelage."""
        return Fahrzustand((0.0,) * self._modell.plan.anzahl)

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
        kurve = [1, 3, 4, self._lenk]
        w[kurve] = start[kurve] / stufen
        for n in range(1, stufen + 1):
            ay = ziel * n / stufen
            w = root(self._rest, w, args=(tempo, ay), method="hybr", tol=1e-10).x
            if max(abs(x) for x in self._rest(w, tempo, ay)) > self.GENAU:
                return None
        return self._zustand(w, tempo)

    def _schaetzung(self, tempo, ay):
        """Erste Näherung der Unbekannten aus Handformeln."""
        fz, gierrate = self._fz, ay / tempo
        lenk = gierrate / tempo * fz.wirksamer_radstand + fz.eigenlenkgradient * ay
        beta = gierrate / tempo * (fz.radstand - fz.sp_laengs) - fz.radlasten_stand[-1] / fz.achsen[-1].schraeg * ay / G
        start = np.zeros(self._moment + 1)
        start[1], start[3], start[4], start[self._lenk], start[self._moment] = (
            0.07 * ay / G * 10, beta * tempo, gierrate, lenk * 10, 0.1)
        start[self._umfang] = [tempo - gierrate * rad.y for rad in self._modell.raeder]
        return start

    def _zustand(self, w, tempo):
        """Zustand aus den Unbekannten der gleichmäßigen Fahrt."""
        plan = self._modell.plan
        s = [0.0] * plan.anzahl
        s[U], s[Z], s[WANK], s[NICK], s[V], s[GIERRATE] = tempo, w[0] / 100, w[1] / 10, w[2] / 10, w[3], w[4]
        lenk = w[self._lenk] / 10
        for rad, hub, umfang in zip(self._modell.raeder, w[self._hub], w[self._umfang]):
            i, winkel = rad.nummer, lenk * rad.achse.lenkanteil
            s[plan.hub + i] = hub / 100
            s[plan.dreh + i] = umfang / rad.radius
            vx, vy = rad.geschwindigkeit(tempo, w[3], w[4], cos(winkel), sin(winkel))
            weite = max(abs(vx), Rad.V_MIN)
            s[plan.schlupf + i] = (umfang - vx) / weite
            s[plan.schraeg + i] = vy / weite
        return Fahrzustand(tuple(s), lenk, w[self._moment] * 1000)

    def _rest(self, w, tempo, ay):
        """Was zur gleichmäßigen Fahrt noch fehlt. Im Gleichgewicht sind alle Werte null."""
        z, plan = self._zustand(w, tempo), self._modell.plan
        n = plan.raeder
        d = self._modell.ableitungen(z.werte, Stellwerte(z.lenkwinkel, [z.moment * t for t in self._teil], [0.0] * n,
                                                         [False] * n, [self._faktor] * n)).ableitung
        kurve = w[4] * (tempo ** 2 + w[3] ** 2) ** 0.5 - ay
        return [d[U], d[V], d[GIERRATE], d[VZ], d[WANKRATE], d[NICKRATE], *(x / 100 for x in d[plan.hubrate:plan.schlupf]),
                kurve]
