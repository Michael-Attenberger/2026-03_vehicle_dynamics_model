"""Bewegungsgleichungen des Zweispurmodells mit 14 Freiheitsgraden und das Rechenverfahren."""
from math import cos, sin, tanh

from .rad import Rad
from .zustand import ANZAHL, DREH, HUB, HUBRATE, SCHLUPF, SCHRAEG, Bewegung


class Fahrzeugmodell:
    """Das Auto aus Sicht der Mechanik: ein Aufbau auf vier Rädern."""
    LUFT = 0.5 * 1.2 * 0.65          # halbe Luftdichte mal cw·A
    ROLL = 0.011                     # Rollwiderstand

    def __init__(self, fahrzeug):
        fz = self.fahrzeug = fahrzeug
        self.raeder = tuple(Rad(fz, i) for i in range(4))
        vl, vr, hl, hr = self.raeder
        # Je Achse: linkes Rad, rechtes Rad, Stabilisator, Höhe des Wankzentrums
        self._achsen = ((vl, vr, fz.stabi[0], fz.wankzentrum[0]), (hl, hr, fz.stabi[1], fz.wankzentrum[1]))
        self._aufbau = fz.masse - 4 * fz.masse_rad

    def radorte(self, x, y, cos_gier, sin_gier):
        """Punkte (x, y) auf der Fahrbahn, an denen die Räder stehen."""
        return [(x + r.x * cos_gier - r.y * sin_gier, y + r.x * sin_gier + r.y * cos_gier) for r in self.raeder]

    def ableitungen(self, zustand, stellwerte):
        """Zeitableitung des Zustands, Beschleunigungen und Radkräfte."""
        s, fz = zustand, self.fahrzeug
        lenk, antrieb, bremse, fest, faktor = stellwerte
        z, wank, nick, gier = s[2], s[3], s[4], s[5]
        u, v, vz, wr, nr, gr = s[6], s[7], s[8], s[9], s[10], s[11]
        d = [0.0] * ANZAHL
        cl, sl = cos(lenk), sin(lenk)
        hoehe, masse_rad = fz.sp_hoehe, fz.masse_rad
        fx_sum = fy_sum = mz = fz_sum = mx = my = 0.0
        kraefte = []
        for links, rechts, stabi_steif, wankzentrum in self._achsen:
            # Einfederung und ihre Geschwindigkeit, positiv beim Einfedern
            li, re, x = links.nummer, rechts.nummer, links.x
            weg = (s[HUB + li] - (z - x * nick + links.y * wank), s[HUB + re] - (z - x * nick + rechts.y * wank))
            rate = (s[HUBRATE + li] - (vz - x * nr + links.y * wr), s[HUBRATE + re] - (vz - x * nr + rechts.y * wr))
            stabi = stabi_steif * (weg[0] - weg[1])
            achse = []
            for rad, einfederung, geschwindigkeit, stuetze in ((links, weg[0], rate[0], stabi),
                                                               (rechts, weg[1], rate[1], -stabi)):
                i, y, radius = rad.nummer, rad.y, rad.radius
                feder = rad.federkraft(einfederung, geschwindigkeit) + stuetze
                last = rad.radlast(s[HUB + i])
                vx, vy = rad.geschwindigkeit(u, v, gr, cl, sl)
                dreh = s[DREH + i]
                d[SCHLUPF + i], d[SCHRAEG + i] = rad.schlupfrate(s, dreh, vx, vy)
                fx, fy = rad.bodenkraft(s, last, faktor[i])
                if not fest[i]:
                    d[DREH + i] = (antrieb[i] - bremse[i] - fx * radius
                                   - self.ROLL * last * radius * tanh(5 * dreh)) / fz.j_rad
                bx, by = (fx * cl - fy * sl, fx * sl + fy * cl) if rad.gelenkt else (fx, fy)
                fx_sum += bx
                fy_sum += by
                mz += x * by - y * bx
                fz_sum += feder
                mx += y * feder + (hoehe - wankzentrum) * by
                my += -x * feder - hoehe * bx
                achse.append((rad, by, feder, last))
                kraefte.append((fx, fy, last))
            # Seitenkraft, die über das Wankzentrum direkt auf die Räder wirkt
            ab = (achse[0][1] + achse[1][1]) * wankzentrum / fz.spurweite
            for (rad, _, feder, last), stuetz in zip(achse, (-ab, ab)):
                d[HUB + rad.nummer] = s[HUBRATE + rad.nummer]
                d[HUBRATE + rad.nummer] = (last - rad.last_stand - feder + stuetz) / masse_rad
        fx_sum -= self.LUFT * u * abs(u)
        ax, ay = fx_sum / fz.masse, fy_sum / fz.masse
        cg, sg = cos(gier), sin(gier)
        d[0], d[1], d[2] = u * cg - v * sg, u * sg + v * cg, vz
        d[3], d[4], d[5] = wr, nr, gr
        d[6], d[7], d[8] = ax + gr * v, ay - gr * u, fz_sum / self._aufbau
        d[9], d[10], d[11] = mx / fz.j_wank, my / fz.j_nick, mz / fz.j_gier
        return Bewegung(d, ax, ay, kraefte)


class RungeKutta4:
    """Runge-Kutta-Verfahren 4. Ordnung mit festem Schritt."""

    def __init__(self, schrittweite=1e-3):
        self.schrittweite = schrittweite

    def schritt(self, modell, zustand, stellwerte):
        """Neuer Zustand nach einem Schritt und die Bewegung am Anfang des Schritts."""
        h, f, s = self.schrittweite, modell.ableitungen, zustand
        anfang = f(s, stellwerte)
        k1 = anfang.ableitung
        k2 = f([a + h / 2 * b for a, b in zip(s, k1)], stellwerte).ableitung
        k3 = f([a + h / 2 * b for a, b in zip(s, k2)], stellwerte).ableitung
        k4 = f([a + h * b for a, b in zip(s, k3)], stellwerte).ableitung
        return [a + h / 6 * (b + 2 * c + 2 * e + g) for a, b, c, e, g in zip(s, k1, k2, k3, k4)], anfang
