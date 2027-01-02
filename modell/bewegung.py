# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Bewegungsgleichungen des Zweispurmodells mit 14, 18 oder 22 Freiheitsgraden, mit Raupen 15, und das Rechenverfahren."""
from math import cos, sin, tanh

from .einheiten import G
from .rad import Rad
from .raupe import Raupenlaufwerk
from .zustand import Bewegung, Zustandsplan


class Fahrzeugmodell:
    """Das Fahrzeug aus Sicht der Mechanik: ein Aufbau auf vier, sechs oder acht Rädern."""

    def __init__(self, fahrzeug):
        fz = self.fahrzeug = fahrzeug
        self.plan = Zustandsplan.fuer(len(fz.radorte))
        self.raeder = tuple(Rad(fz, i, self.plan) for i in range(self.plan.raeder))
        # Je Achse: linkes Rad, rechtes Rad und die Werte der Achse
        self._achsen = tuple(zip(self.raeder[::2], self.raeder[1::2], fz.achsen))
        self._aufbau = fz.masse - sum(2 * achse.masse_rad for achse in fz.achsen)
        # Neigt sich der Aufbau, rückt sein Schwerpunkt nach außen. Moment in Nm je rad Wankwinkel, mit der Höhe
        # des Schwerpunkts über den Wankzentren, nach der Achslast gemittelt
        lasten = fz.radlasten_stand
        hebel = sum((fz.sp_hoehe - a.wankzentrum) * last for a, last in zip(fz.achsen, lasten)) / sum(lasten)
        self._pendel = self._aufbau * G * hebel
        self._laufwerk = Raupenlaufwerk(fz, self.raeder, self.plan) if fz.art.raupe else None

    def radorte(self, x, y, cos_gier, sin_gier):
        """Punkte (x, y) auf der Fahrbahn, an denen die Räder stehen."""
        return [(x + r.x * cos_gier - r.y * sin_gier, y + r.x * sin_gier + r.y * cos_gier) for r in self.raeder]

    def ableitungen(self, zustand, stellwerte):
        """Zeitableitung des Zustands, Beschleunigungen und Radkräfte."""
        s, fz = zustand, self.fahrzeug
        lenk, antrieb, bremse, fest, faktor = stellwerte
        z, wank, nick, gier = s[2], s[3], s[4], s[5]
        u, v, vz, wr, nr, gr = s[6], s[7], s[8], s[9], s[10], s[11]
        hub, hubrate, drehung = self.plan.hub, self.plan.hubrate, self.plan.dreh
        ab_schlupf, ab_schraeg = self.plan.schlupf, self.plan.schraeg
        d = [0.0] * self.plan.anzahl
        hoehe, rollen = fz.sp_hoehe, fz.art.rollwiderstand
        fx_sum = fy_sum = mz = fz_sum = mx = my = 0.0
        kraefte = []
        for links, rechts, werte in self._achsen:
            wankzentrum, lenkwinkel = werte.wankzentrum, lenk * werte.lenkanteil
            cl, sl = cos(lenkwinkel), sin(lenkwinkel)
            # Einfederung und ihre Geschwindigkeit, positiv beim Einfedern
            li, re, x = links.nummer, rechts.nummer, links.x
            weg = (s[hub + li] - (z - x * nick + links.y * wank), s[hub + re] - (z - x * nick + rechts.y * wank))
            rate = (s[hubrate + li] - (vz - x * nr + links.y * wr), s[hubrate + re] - (vz - x * nr + rechts.y * wr))
            stabi = werte.stabi * (weg[0] - weg[1])
            achse = []
            for rad, einfederung, geschwindigkeit, stuetze in ((links, weg[0], rate[0], stabi),
                                                               (rechts, weg[1], rate[1], -stabi)):
                i, y, radius = rad.nummer, rad.y, rad.radius
                feder = rad.federkraft(einfederung, geschwindigkeit) + stuetze
                last = rad.radlast(s[hub + i], s[hubrate + i])
                vx, vy = rad.geschwindigkeit(u, v, gr, cl, sl)
                dreh = s[drehung + i]
                d[ab_schlupf + i], d[ab_schraeg + i] = rad.schlupfrate(s, dreh, vx, vy)
                fx, fy = rad.bodenkraft(s, last, faktor[i])
                if not fest[i]:
                    d[drehung + i] = (antrieb[i] - bremse[i] - fx * radius
                                      - rollen * last * radius * tanh(5 * dreh)) / werte.j_rad
                bx, by = (fx * cl - fy * sl, fx * sl + fy * cl) if rad.gelenkt else (fx, fy)
                fx_sum += bx
                fy_sum += by
                mz += x * by - y * bx
                fz_sum += feder
                mx += y * feder + (hoehe - wankzentrum) * by
                my += -x * feder - hoehe * bx
                achse.append((rad, by, feder, last))
                kraefte.append((fx, fy, last))
            # Seitenkraft, die über das Wankzentrum direkt auf die Räder wirkt: In einer Linkskurve drückt sie das
            # rechte Rad auf die Straße und entlastet das linke
            ab = (achse[0][1] + achse[1][1]) * wankzentrum / werte.spurweite
            for (rad, _, feder, last), stuetz in zip(achse, (ab, -ab)):
                d[hub + rad.nummer] = s[hubrate + rad.nummer]
                d[hubrate + rad.nummer] = (last - rad.last_stand - feder + stuetz) / werte.masse_rad
        if self._laufwerk:
            self._laufwerk.koppeln(d, s, lenk, fest)
        fx_sum -= fz.luft * u * abs(u)
        mx += self._pendel * wank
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
