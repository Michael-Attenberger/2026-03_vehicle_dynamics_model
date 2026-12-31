"""Startzustand: gleichmäßige Fahrt geradeaus oder im Kreis, gelöst mit SciPy."""
from math import cos, sin

import numpy as np
from scipy.optimize import root

from .bewegung import ANZAHL, DREH, GIERRATE, HUB, NICK, SCHLUPF, SCHRAEG, U, V, V_MIN, WANK, Z, Parameter, ableitungen
from .fahrzeug import G


def stand():
    """Das Auto steht in Ruhelage."""
    return [0.0] * ANZAHL


def _aufbauen(p, tempo, w):
    """Zustand aus den 15 Unbekannten der gleichmäßigen Fahrt."""
    s = [0.0] * ANZAHL
    s[U], s[Z], s[WANK], s[NICK], s[V], s[GIERRATE] = tempo, w[0] / 100, w[1] / 10, w[2] / 10, w[3], w[4]
    lenk = w[13] / 10
    for i in range(4):
        s[HUB + i] = w[5 + i] / 100
        s[DREH + i] = w[9 + i] / p.r
        vx, vy = tempo - w[4] * p.yr[i], w[3] + w[4] * p.xr[i]
        if i < 2:
            vx, vy = vx * cos(lenk) + vy * sin(lenk), vy * cos(lenk) - vx * sin(lenk)
        weite = max(abs(vx), V_MIN)
        s[SCHLUPF + i] = (w[9 + i] - vx) / weite
        s[SCHRAEG + i] = vy / weite
    return s, lenk, w[14] * 1000


def gleichmaessige_fahrt(fz, tempo, faktor=1.0, radius=None, querbeschleunigung=None):
    """Zustand, Lenkwinkel (rad) und Antriebsmoment (Nm) für eine gleichmäßige Fahrt.

    Ohne Vorgabe geradeaus, sonst Linkskurve mit gegebenem Radius (Bahn des
    Schwerpunkts) oder gegebener Querbeschleunigung. Ergebnis None, wenn das
    Tempo dafür zu hoch ist.
    """
    p = Parameter(fz)
    ay = tempo ** 2 / radius if radius else (querbeschleunigung or 0.0)
    if ay > fz.reibwert * faktor * G:
        return None
    gr = ay / tempo
    vorn = fz.anteil_vorn / 2
    teil = (vorn, vorn, 0.5 - vorn, 0.5 - vorn)
    mu = [faktor] * 4
    frei, null = [False] * 4, [0.0] * 4

    def fehler(w):
        s, lenk, moment = _aufbauen(p, tempo, w)
        d = ableitungen(p, s, lenk, [moment * t for t in teil], null, frei, mu)[0]
        kurve = w[4] * (tempo ** 2 + w[3] ** 2) ** 0.5 - ay
        return [d[6], d[7], d[11], d[8], d[9], d[10], *(x / 100 for x in d[16:20]), *(x / 100 for x in d[20:24]), kurve]

    lenk = gr / tempo * fz.radstand + fz.eigenlenkgradient * ay
    beta = gr / tempo * (fz.radstand - fz.sp_laengs) - fz.radlast_stand[1] / fz.schraeg[1] * ay / G
    start = np.zeros(15)
    start[1], start[3], start[4], start[13], start[14] = 0.07 * ay / G * 10, beta * tempo, gr, lenk * 10, 0.1
    start[9:13] = [tempo - gr * y for y in p.yr]
    # In Stufen bis zur gewünschten Querbeschleunigung, damit der Löser sicher ankommt
    ziel, stufen = ay, max(1, int(ay / 1.5) + 1)
    w = start * 1.0
    w[1], w[3], w[4], w[13] = (start[i] / stufen for i in (1, 3, 4, 13))
    for n in range(1, stufen + 1):
        ay = ziel * n / stufen
        loesung = root(fehler, w, method="hybr", tol=1e-10)
        w = loesung.x
        if max(abs(x) for x in fehler(w)) > 1e-5:
            return None
    s, lenk, moment = _aufbauen(p, tempo, w)
    return s, lenk, moment
