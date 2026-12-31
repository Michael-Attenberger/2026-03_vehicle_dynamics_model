"""Simulation in festen Schritten von 1 ms: Lenkung, Antrieb, Bremse, ABS und Aufzeichnung."""
from array import array
from math import atan2, cos, degrees, hypot, pi, radians, sin

import numpy as np

from .bewegung import DREH, GIER, GIERRATE, HUB, NICK, SCHLUPF, SCHRAEG, U, V, WANK, X, Y, Z, Parameter, rk4
from .fahrzeug import G
from .reifen import bester_schlupf

H = 1e-3                          # Rechenschritt in s
AUFZEICHNUNG = 10                 # jede 10. Rechnung wird gespeichert (0,01 s)
LENKRATE = radians(600)           # Lenkrad, höchstens 600 Grad pro Sekunde
LENKWINKEL_MAX = radians(35)      # am Vorderrad
BREMSKRAFT = 1.5                  # größte Bremskraft in Vielfachen des Gewichts
BREMSE_VORN = 0.70
BREMSAUFBAU = 0.15                # Zeit bis zur vollen Bremskraft in s
ZUGKRAFT = 0.5                    # größte Zugkraft in Vielfachen des Gewichts
RAD_FREI = 50 / 3.6               # so schnell dürfen durchdrehende Räder immer laufen (Umfang in m/s)
ABS_ENDE = 4 / 3.6                # darunter ist das ABS aus
KIPPWINKEL = radians(15)
RAEDER = ("VL", "VR", "HL", "HR")
NORMAL, BLOCKIERT, ABGEHOBEN = 0, 1, 2

SPALTEN = (["t", "x", "y", "z", "u", "v", "ax", "ay", "gier", "gierrate", "wank", "nick",
            "lenkrad", "gas", "bremse", "gier_kamera"]
           + [f"{n}_{r}" for n in ("last", "laengs", "seite", "schlupf", "schraeg", "drehzahl", "hub", "federweg",
                                   "drehung", "lage") for r in RAEDER])
SP = {n: i for i, n in enumerate(SPALTEN)}


class Simulation:
    """Eine Fahrt. Nimmt Lenkradwinkel, Gas und Bremse entgegen und rechnet weiter."""

    def __init__(self, fz, fahrbahn, zustand, abs_an=True, lenkwinkel=0.0, moment=0.0):
        self.fz, self.fahrbahn, self.abs_an = fz, fahrbahn, abs_an
        self.p = Parameter(fz)
        self.s = list(zustand)
        self.n = 0
        self.lenkrad = lenkwinkel * fz.lenkuebersetzung
        self.bremse = 0.0
        self.gas = min(1.0, moment / self.groesstes_moment) if moment > 0 else 0.0
        self.ax = self.ay = 0.0
        self.kraefte = [(0.0, 0.0, f) for f in self.p.fstat]
        self.drehung = [0.0] * 4
        self.fest = [False] * 4
        self.gier_kamera = self.s[GIER]
        self.gekippt = False
        self._einseitig = 0
        self._daten = array("d")
        self._aufzeichnen()

    # --- Größen, die Fahrer und Anzeige brauchen ---
    @property
    def t(self):
        return self.n * H

    @property
    def tempo(self):
        return hypot(self.s[U], self.s[V])

    @property
    def groesstes_moment(self):
        """Größtes Antriebsmoment an allen Rädern zusammen.

        Die Motorleistung zählt an den Antriebsrädern. Drehen sie durch, greift ein
        Drehzahlbegrenzer: höchstens 50 km/h oder das 1,5-fache des Fahrzeugtempos."""
        fz, dreh = self.fz, self.s[DREH:DREH + 4]
        vorn = fz.anteil_vorn
        umfang = fz.radradius * max(max(dreh[0], dreh[1]) if vorn > 0 else 0.0, max(dreh[2], dreh[3]) if vorn < 1 else 0.0)
        kraft = min(ZUGKRAFT * fz.masse * G, fz.leistung / max(1.0, umfang))
        grenze = max(RAD_FREI, 1.5 * abs(self.s[U]))
        return kraft * fz.radradius * max(0.0, min(1.0, 10 * (1 - umfang / grenze)))

    def schritt(self, lenkrad, gas, bremse):
        """Rechnet 1 ms weiter. lenkrad in rad, gas und bremse von 0 bis 1."""
        p, s = self.p, self.s
        grenze = LENKWINKEL_MAX * self.fz.lenkuebersetzung
        ziel = max(-grenze, min(grenze, lenkrad))
        self.lenkrad += max(-LENKRATE * H, min(LENKRATE * H, ziel - self.lenkrad))
        self.gas = gas
        self.bremse = max(bremse if bremse < self.bremse else 0.0, min(bremse, self.bremse + H / BREMSAUFBAU))

        cg, sg = cos(s[GIER]), sin(s[GIER])
        faktor = [self.fahrbahn.faktor(s[X] + p.xr[i] * cg - p.yr[i] * sg, s[Y] + p.xr[i] * sg + p.yr[i] * cg)
                  for i in range(4)]
        moment = gas * self.groesstes_moment
        vorn = self.fz.anteil_vorn / 2
        antrieb = [moment * vorn] * 2 + [moment * (0.5 - vorn)] * 2

        # Bremse: Das Vorzeichen gilt für den ganzen Schritt. Dreht das Rad durch null, bleibt es stehen.
        gesamt = self.bremse * BREMSKRAFT * p.m * G * p.r
        mit_abs = self.abs_an and self.tempo > ABS_ENDE
        bremse_vz = [0.0] * 4
        for i in range(4):
            m = gesamt * (BREMSE_VORN if i < 2 else 1 - BREMSE_VORN) / 2
            fx, _, last = self.kraefte[i]
            if mit_abs and m > 0:
                m = min(m, self._abs_moment(i, fx, last, faktor[i]))
            dreh = s[DREH + i]
            angriff = antrieb[i] - fx * p.r
            self.fest[i] = m > 0 and dreh == 0.0 and abs(angriff) <= m
            richtung = dreh if dreh != 0.0 else angriff
            bremse_vz[i] = m if richtung > 0 else -m
        alt = s[DREH:DREH + 4]
        s, self.ax, self.ay, self.kraefte = rk4(p, s, H, self.lenkrad / self.fz.lenkuebersetzung, antrieb,
                                                bremse_vz, self.fest, faktor)
        for i in range(4):
            if bremse_vz[i] and alt[i] * s[DREH + i] < 0:
                s[DREH + i] = 0.0
            self.drehung[i] += s[DREH + i] * H
        self.s = s
        self.n += 1
        # Die Verfolger-Kamera dreht sich weich mit
        self.gier_kamera += (s[GIER] - self.gier_kamera) * H / 0.35
        self._kippen_pruefen()
        if self.n % AUFZEICHNUNG == 0:
            self._aufzeichnen()

    def _abs_moment(self, i, fx, last, faktor):
        """Vereinfachter Schlupfregler: hält das Rad knapp unter dem Schlupf mit der größten Bremskraft."""
        p = self.p
        ziel = 0.75 * bester_schlupf(last, p.nenn[i], p.ca[i], p.mu * faktor)
        return max(0.0, -fx * p.r + 1.5e4 * p.r / 0.32 * (self.s[SCHLUPF + i] + ziel) * last / p.nenn[i])

    def _kippen_pruefen(self):
        last = [k[2] for k in self.kraefte]
        oben = (last[0] <= 0 and last[2] <= 0) or (last[1] <= 0 and last[3] <= 0)
        self._einseitig = self._einseitig + 1 if oben else 0
        # 50 ms Geduld, damit ein kurzes Hüpfen der Räder nicht als Kippen zählt
        if self._einseitig * H >= 0.05 or abs(self.s[WANK]) > KIPPWINKEL:
            self.gekippt = True

    # --- Aufzeichnung ---
    def _aufzeichnen(self):
        s, p = self.s, self.p
        tempo = self.tempo
        zeile = [self.t, s[X], s[Y], s[Z], s[U], s[V], self.ax, self.ay, s[GIER], s[GIERRATE], s[WANK], s[NICK],
                 self.lenkrad, self.gas, self.bremse, self.gier_kamera]
        zeile += [k[2] for k in self.kraefte] + [k[0] for k in self.kraefte] + [k[1] for k in self.kraefte]
        zeile += s[SCHLUPF:SCHLUPF + 4] + s[SCHRAEG:SCHRAEG + 4] + s[DREH:DREH + 4] + s[HUB:HUB + 4]
        zeile += [s[HUB + i] - (s[Z] - p.xr[i] * s[NICK] + p.yr[i] * s[WANK]) for i in range(4)]
        zeile += self.drehung
        for i in range(4):
            steht = abs(s[DREH + i] * p.r) < 0.1 * tempo and tempo > 1.05 * ABS_ENDE
            zeile.append(ABGEHOBEN if self.kraefte[i][2] <= 0 else BLOCKIERT if steht else NORMAL)
        self._daten.extend(zeile)

    @property
    def anzahl(self):
        return len(self._daten) // len(SPALTEN)

    def daten(self, letzte=None):
        """Messwerte als Tabelle (Zeilen = Zeit, Spalten = SPALTEN), auf Wunsch nur die letzten Zeilen."""
        werte = self._daten if letzte is None else self._daten[-letzte * len(SPALTEN):]
        return np.array(werte, dtype=float).reshape(-1, len(SPALTEN))


def schwimmwinkel(u, v):
    """Winkel zwischen Fahrzeugachse und Fahrtrichtung in Grad. Unter 1 m/s nicht sinnvoll, dann 0."""
    if isinstance(u, np.ndarray):
        return np.where(np.hypot(u, v) > 1.0, np.degrees(np.arctan2(v, u)), 0.0)
    return degrees(atan2(v, u)) if hypot(u, v) > 1.0 else 0.0


def schlupf_prozent(schlupf):
    """Schlupf für die Anzeige: −100 % = Rad blockiert, +100 % = Rad dreht auf der Stelle durch."""
    schlupf = np.asarray(schlupf)
    return 100 * np.where(schlupf > 0, schlupf / (1 + np.abs(schlupf)), np.maximum(schlupf, -1.0))


def umdrehungen(rad_pro_s):
    return rad_pro_s * 60 / (2 * pi)
