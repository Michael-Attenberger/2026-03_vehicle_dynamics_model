"""Bewegungsgleichungen des Zweispurmodells mit 14 Freiheitsgraden.

Koordinaten nach ISO 8855: x nach vorn, y nach links, z nach oben.
Gieren positiv nach links, Wanken positiv = linke Seite steigt, Nicken positiv = Front sinkt.
Reihenfolge der Räder: vorn links, vorn rechts, hinten links, hinten rechts.

Zustand (32 Werte). z und Radhub zählen ab der Ruhelage im Stand:
   0 x   1 y   2 z   3 wanken   4 nicken   5 gieren
   6 u   7 v   8 vz  9 wankrate 10 nickrate 11 gierrate      (u, v im Fahrzeug)
  12-15 Radhub   16-19 Hubgeschwindigkeit   20-23 Raddrehzahl in rad/s
  24-27 Längsschlupf   28-31 tan(Schräglaufwinkel)           (mit Einlaufverhalten)
"""
from math import cos, sin, tanh

from .fahrzeug import G
from .reifen import EINLAUF_LAENGS, EINLAUF_QUER, reifenkraft

X, Y, Z, WANK, NICK, GIER, U, V, VZ, WANKRATE, NICKRATE, GIERRATE = range(12)
HUB, HUBRATE, DREH, SCHLUPF, SCHRAEG = 12, 16, 20, 24, 28
ANZAHL = 32

LUFT = 0.5 * 1.2 * 0.65          # halbe Luftdichte mal cw·A
ROLL = 0.011                     # Rollwiderstand
V_MIN = 1.0                      # kleinste Bezugsgeschwindigkeit für den Schlupf in m/s
EINFEDERN, AUSFEDERN = 0.7, 1.3  # Dämpferfaktoren


class Parameter:
    """Vorberechnete Werte eines Fahrzeugs, damit die Gleichungen schnell laufen."""
    __slots__ = ("fz", "m", "ms", "mr", "h", "jx", "jy", "jz", "jr", "r", "kt", "xr", "yr",
                 "fstat", "k", "c", "ks", "hr", "ca", "nenn", "mu", "spur")

    def __init__(self, fz):
        a, b, t = fz.sp_laengs, fz.radstand - fz.sp_laengs, fz.spurweite
        zwei = lambda p: (p[0], p[0], p[1], p[1])
        self.fz = fz
        self.m, self.mr, self.ms = fz.masse, fz.masse_rad, fz.masse - 4 * fz.masse_rad
        self.h, self.jx, self.jy, self.jz = fz.sp_hoehe, fz.j_wank, fz.j_nick, fz.j_gier
        self.jr, self.r, self.kt, self.spur = fz.j_rad, fz.radradius, fz.reifenfeder, t
        self.xr, self.yr = (a, a, -b, -b), (t / 2, -t / 2, t / 2, -t / 2)
        self.fstat, self.k, self.c = zwei(fz.radlast_stand), zwei(fz.feder), zwei(fz.daempfer)
        self.ks, self.hr, self.ca = zwei(fz.stabi), zwei(fz.wankzentrum), zwei(fz.schraeg)
        self.nenn, self.mu = zwei(fz.nennlast), fz.reibwert


def ableitungen(p, s, lenk, antrieb, bremse, fest, faktor):
    """Zeitableitung des Zustands.

    lenk     Lenkwinkel der Vorderräder in rad
    antrieb  Antriebsmoment je Rad in Nm
    bremse   Bremsmoment je Rad in Nm, mit dem Vorzeichen der Raddrehung
    fest     True für jedes blockierte Rad
    faktor   Faktor der Fahrbahn auf den Reibwert je Rad

    Ergebnis: Ableitungen, Längs- und Querbeschleunigung, (Fx, Fy, Fz) je Rad.
    """
    z, wank, nick, gier = s[2], s[3], s[4], s[5]
    u, v, vz, wr, nr, gr = s[6], s[7], s[8], s[9], s[10], s[11]
    d = [0.0] * ANZAHL
    cl, sl = cos(lenk), sin(lenk)
    fx_sum = fy_sum = mz = fz_sum = mx = my = 0.0
    kraefte = []
    for li in (0, 2):
        re = li + 1
        vorn = li == 0
        # Einfederung und ihre Geschwindigkeit, positiv beim Einfedern
        x, yl, yr = p.xr[li], p.yr[li], p.yr[re]
        weg = (s[12 + li] - (z - x * nick + yl * wank), s[12 + re] - (z - x * nick + yr * wank))
        rate = (s[16 + li] - (vz - x * nr + yl * wr), s[16 + re] - (vz - x * nr + yr * wr))
        stabi = p.ks[li] * (weg[0] - weg[1])
        achse = []
        for i, seite in ((li, 0), (re, 1)):
            y = p.yr[i]
            feder = (p.k[i] * weg[seite]
                     + p.c[i] * rate[seite] * (EINFEDERN if rate[seite] > 0 else AUSFEDERN)
                     + (-stabi if seite else stabi))
            last = p.fstat[i] - p.kt * s[12 + i]
            if last < 0.0:
                last = 0.0
            # Geschwindigkeit des Radaufstandspunkts, vorn in Radrichtung gedreht
            vx, vy = u - gr * y, v + gr * x
            if vorn:
                vx, vy = vx * cl + vy * sl, vy * cl - vx * sl
            weite = vx if vx > V_MIN else -vx if vx < -V_MIN else V_MIN
            dreh = s[20 + i]
            d[24 + i] = ((dreh * p.r - vx) / weite - s[24 + i]) * weite / EINLAUF_LAENGS
            d[28 + i] = (vy / weite - s[28 + i]) * weite / EINLAUF_QUER
            fx, fy = reifenkraft(s[24 + i], s[28 + i], last, p.nenn[i], p.ca[i], p.mu * faktor[i])
            if not fest[i]:
                d[20 + i] = (antrieb[i] - bremse[i] - fx * p.r - ROLL * last * p.r * tanh(5 * dreh)) / p.jr
            bx, by = (fx * cl - fy * sl, fx * sl + fy * cl) if vorn else (fx, fy)
            fx_sum += bx
            fy_sum += by
            mz += x * by - y * bx
            fz_sum += feder
            mx += y * feder + (p.h - p.hr[i]) * by
            my += -x * feder - p.h * bx
            achse.append((i, by, feder, last))
            kraefte.append((fx, fy, last))
        # Seitenkraft, die über das Wankzentrum direkt auf die Räder wirkt
        ab = (achse[0][1] + achse[1][1]) * p.hr[li] / p.spur
        for (i, _, feder, last), stuetz in zip(achse, (-ab, ab)):
            d[12 + i] = s[16 + i]
            d[16 + i] = (last - p.fstat[i] - feder + stuetz) / p.mr
    fx_sum -= LUFT * u * abs(u)
    ax, ay = fx_sum / p.m, fy_sum / p.m
    cg, sg = cos(gier), sin(gier)
    d[0], d[1], d[2] = u * cg - v * sg, u * sg + v * cg, vz
    d[3], d[4], d[5] = wr, nr, gr
    d[6], d[7], d[8] = ax + gr * v, ay - gr * u, fz_sum / p.ms
    d[9], d[10], d[11] = mx / p.jx, my / p.jy, mz / p.jz
    return d, ax, ay, kraefte


def rk4(p, s, h, lenk, antrieb, bremse, fest, faktor):
    """Ein Schritt mit dem Runge-Kutta-Verfahren 4. Ordnung."""
    args = (lenk, antrieb, bremse, fest, faktor)
    k1, ax, ay, kraefte = ableitungen(p, s, *args)
    k2 = ableitungen(p, [a + h / 2 * b for a, b in zip(s, k1)], *args)[0]
    k3 = ableitungen(p, [a + h / 2 * b for a, b in zip(s, k2)], *args)[0]
    k4 = ableitungen(p, [a + h * b for a, b in zip(s, k3)], *args)[0]
    neu = [a + h / 6 * (b + 2 * c + 2 * e + f) for a, b, c, e, f in zip(s, k1, k2, k3, k4)]
    return neu, ax, ay, kraefte
