# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Simulation: eine Fahrt in festen Schritten von 1 ms."""
from math import cos, hypot, radians, sin

from .aufzeichnung import Aufzeichnung
from .bewegung import Fahrzeugmodell, RungeKutta4
from .bremse import AbsRegler, Bremse, Radlage
from .lenkung import Lenkung
from .zustand import GIER, GIERRATE, NICK, U, V, WANK, X, Y, Z, Stellwerte


class Simulation:
    """Nimmt Lenkradwinkel, Gas und Bremse entgegen und bewegt das Auto weiter."""
    SCHRITT = 1e-3                    # in s
    JE_ZEILE = 10                     # jeder 10. Schritt wird aufgezeichnet (0,01 s)
    KIPPWINKEL = radians(15)
    KIPPZEIT = 0.2                    # so lange müssen alle Räder einer Seite in der Luft sein, in s
    KAMERA_TRAEGHEIT = 0.35           # die Verfolger-Kamera dreht sich weich mit, in s

    def __init__(self, fahrzeug, fahrbahn, start, mit_abs=True):
        self.fahrzeug, self.fahrbahn = fahrzeug, fahrbahn
        self._modell = Fahrzeugmodell(fahrzeug)
        plan, raeder = self._modell.plan, self._modell.plan.raeder
        # Wo im Zustand die Werte aller Räder stehen
        self._hub, self._dreh = slice(plan.hub, plan.hubrate), slice(plan.dreh, plan.schlupf)
        self._schlupf, self._schraeg = slice(plan.schlupf, plan.schraeg), slice(plan.schraeg, plan.anzahl)
        self._verfahren = RungeKutta4(self.SCHRITT)
        self._lenkung = Lenkung(fahrzeug.lenkuebersetzung, fahrzeug.art.lenkwinkel, start.lenkwinkel, self.SCHRITT)
        self._antrieb = fahrzeug.antriebsdaten.baue(fahrzeug, self.SCHRITT)
        self._bremse = Bremse(fahrzeug, self.SCHRITT, AbsRegler(fahrzeug.art.abs_verstaerkung) if mit_abs else None)
        self.aufzeichnung = Aufzeichnung(raeder)
        self._zustand = list(start.werte)
        self._schritte, self._weg = 0, 0.0
        self.gas = self.gas_fuer(start.moment) if start.moment > 0 else 0.0
        self._ax = self._ay = 0.0
        self._kraefte = [(0.0, 0.0, rad.last_stand) for rad in self._modell.raeder]
        self._drehung = [0.0] * raeder
        self._gier_kamera = self._zustand[GIER]
        self.gekippt = False
        self._einseitig = 0
        lagen = self._radlagen([fahrbahn.faktor(self.x, self.y)] * raeder)
        self._antrieb.beginnen(self.gas, self._mit_antrieb(lagen))
        self._aufzeichnen()

    # --- Größen, die Fahrer und Anzeige brauchen ---
    @property
    def schritte(self):
        return self._schritte

    @property
    def t(self):
        return self._schritte * self.SCHRITT

    @property
    def x(self):
        return self._zustand[X]

    @property
    def y(self):
        return self._zustand[Y]

    @property
    def hoehe(self):
        return self._zustand[Z]

    @property
    def gier(self):
        return self._zustand[GIER]

    @property
    def wank(self):
        return self._zustand[WANK]

    @property
    def nick(self):
        return self._zustand[NICK]

    @property
    def gierrate(self):
        return self._zustand[GIERRATE]

    @property
    def laengstempo(self):
        return self._zustand[U]

    @property
    def quertempo(self):
        return self._zustand[V]

    @property
    def tempo(self):
        return hypot(self._zustand[U], self._zustand[V])

    @property
    def lenkrad(self):
        return self._lenkung.lenkrad

    @property
    def groesster_schlupf(self):
        return max(self._zustand[self._schlupf])

    @property
    def radlasten(self):
        return [last for _, _, last in self._kraefte]

    @property
    def groesstes_moment(self):
        """Größtes Antriebsmoment an allen Rädern zusammen in Nm."""
        return self._antrieb.groesstes_moment(self._zustand[self._dreh], self._zustand[U])

    @property
    def antriebsmoment(self):
        """Antriebsmoment an allen Rädern zusammen in Nm bei der jetzigen Pedalstellung."""
        return self._antrieb.moment_fuer(self.gas, self.groesstes_moment)

    def gas_fuer(self, moment):
        """Pedalstellung von 0 bis 1, die dieses Antriebsmoment ergibt."""
        return self._antrieb.gas_fuer(moment, self.groesstes_moment)

    # --- Ein Rechenschritt ---
    def schritt(self, eingaben):
        """Rechnet 1 ms weiter."""
        lenkrad, self.gas, pedal = eingaben
        s, tempo = self._zustand, self.tempo
        lenkwinkel = self._lenkung.nachfuehren(lenkrad)
        self._bremse.treten(pedal)
        orte = self._modell.radorte(s[X], s[Y], cos(s[GIER]), sin(s[GIER]))
        faktor = [self.fahrbahn.faktor(x, y) for x, y in orte]
        alt = s[self._dreh]
        lagen = self._mit_antrieb(self._radlagen(faktor))
        bremse, fest = self._bremse.momente(lagen, tempo)
        self._antrieb.nachfuehren(self.gas, lagen, bremse)
        stellwerte = Stellwerte(lenkwinkel, [lage.antrieb for lage in lagen], bremse, fest, faktor)
        s, bewegung = self._verfahren.schritt(self._modell, s, stellwerte)
        _, self._ax, self._ay, self._kraefte = bewegung
        for i, stelle in enumerate(range(self._dreh.start, self._dreh.stop)):
            if bremse[i] and alt[i] * s[stelle] < 0:
                s[stelle] = 0.0
            self._drehung[i] += s[stelle] * self.SCHRITT
        self._zustand = s
        self._schritte += 1
        self._weg += tempo * self.SCHRITT
        self._gier_kamera += (s[GIER] - self._gier_kamera) * self.SCHRITT / self.KAMERA_TRAEGHEIT
        self._kippen_pruefen()
        if self._schritte % self.JE_ZEILE == 0:
            self._aufzeichnen()

    def _radlagen(self, faktor):
        """Eine `Radlage` je Rad, noch ohne Antrieb."""
        s = self._zustand
        return [Radlage(rad, dreh, schlupf, laengs, last, 0.0, reibung) for rad, dreh, schlupf, (laengs, _, last), reibung
                in zip(self._modell.raeder, s[self._dreh], s[self._schlupf], self._kraefte, faktor)]

    def _mit_antrieb(self, lagen):
        momente = self._antrieb.momente(self.gas, lagen, self._zustand[U])
        return [lage._replace(antrieb=moment) for lage, moment in zip(lagen, momente)]

    def _kippen_pruefen(self):
        lasten = self.radlasten
        oben = max(lasten[::2]) <= 0 or max(lasten[1::2]) <= 0       # alle linken oder alle rechten Räder
        self._einseitig = self._einseitig + 1 if oben else 0
        # Etwas Geduld, damit ein kurzes Hüpfen der Räder nicht als Kippen zählt
        if self._einseitig * self.SCHRITT >= self.KIPPZEIT or abs(self._zustand[WANK]) > self.KIPPWINKEL:
            self.gekippt = True

    def _aufzeichnen(self):
        s, tempo, a, antrieb = self._zustand, self.tempo, self.aufzeichnung, self._antrieb.stand
        zeile = [self.t, s[X], s[Y], s[Z], s[U], s[V], self._ax, self._ay, s[GIER], s[GIERRATE], s[WANK], s[NICK],
                 self.lenkrad, self.gas, self._bremse.pedal, self._gier_kamera, self._weg,
                 antrieb.motordrehzahl, antrieb.leistung, antrieb.gang, antrieb.ladezustand, antrieb.verbraucht,
                 antrieb.zurueckgewonnen]
        zeile += [k[2] for k in self._kraefte] + [k[0] for k in self._kraefte] + [k[1] for k in self._kraefte]
        zeile += s[self._schlupf] + s[self._schraeg] + s[self._dreh] + s[self._hub]
        zeile += [hub - (s[Z] - r.x * s[NICK] + r.y * s[WANK]) for r, hub in zip(self._modell.raeder, s[self._hub])]
        zeile += self._drehung
        for rad, dreh, (_, _, last) in zip(self._modell.raeder, s[self._dreh], self._kraefte):
            steht = abs(dreh * rad.radius) < 0.1 * tempo and tempo > 1.05 * AbsRegler.ENDE
            zeile.append(a.ABGEHOBEN if last <= 0 else a.BLOCKIERT if steht else a.NORMAL)
        a.anhaengen(zeile)
