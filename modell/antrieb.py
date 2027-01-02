# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Antrieb: verteilt das Motormoment auf die Räder. Hier stehen die Oberklassen und der Verbrennungsmotor."""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from math import nan
from typing import ClassVar, NamedTuple

from .einheiten import G
from .getriebe import Getriebe, Stufengetriebe, Variogetriebe


class Antriebsstand(NamedTuple):
    """Was der Antrieb gerade tut. Was es bei diesem Antrieb nicht gibt, ist `nan`."""
    motordrehzahl: float        # in rad/s
    leistung: float             # an den Rädern in W, negativ = der Motor lädt die Batterie
    gang: float = nan
    ladezustand: float = nan    # von 0 bis 1
    verbraucht: float = nan     # seit dem Anfang der Fahrt in J
    zurueckgewonnen: float = nan


class Antrieb(ABC):
    """Treibt die Räder an. Drehen sie durch, greift ein Drehzahlbegrenzer.

    In jedem Rechenschritt fragt die Simulation erst nach den `momenten` und meldet mit `nachfuehren`, was daraus
    wurde."""
    RAD_FREI = 50 / 3.6         # so schnell dürfen durchdrehende Räder immer laufen (Umfang in m/s)
    RAMPE = 0.5                 # vor der Höchstgeschwindigkeit fällt die Kraft auf diesem Stück ab, in m/s

    def __init__(self, fahrzeug):
        self._fz = fahrzeug
        # Anteil am Moment je Rad. Die angetriebenen Achsen sind fest verbunden, links und rechts wirkt gleich viel.
        self._teile = fahrzeug.momentanteile([achse.antriebsanteil for achse in fahrzeug.achsen])
        self._radien = [achse.radius for achse in fahrzeug.achsen for _ in ("links", "rechts")]
        self._raeder = [i for i, teil in enumerate(self._teile) if teil > 0]

    def groesstes_moment(self, drehzahlen, tempo):
        """Größtes Antriebsmoment an allen Rädern zusammen in Nm.

        Die Motorleistung zählt an den Antriebsrädern. Ihr Umfang läuft höchstens
        mit 50 km/h oder dem 1,5-fachen des Fahrzeugtempos."""
        umfang = max(0.0, max(drehzahlen[i] * self._radien[i] for i in self._raeder))
        grenze = max(self.RAD_FREI, 1.5 * abs(tempo))
        return self._zugkraft(umfang) * self._fz.radradius * max(0.0, min(1.0, 10 * (1 - umfang / grenze)))

    @classmethod
    def _abgeregelt(cls, kraft, umfang, hoechsttempo):
        """Zugkraft mit Begrenzer: Kurz vor der Höchstgeschwindigkeit sinkt sie auf null."""
        return kraft * max(0.0, min(1.0, (hoechsttempo - umfang) / cls.RAMPE))

    def momente(self, gas, raeder, tempo):
        """Antriebsmoment je Rad in Nm. `raeder` enthält eine `Radlage` je Rad."""
        moment = self.moment_fuer(gas, self.groesstes_moment([lage.drehzahl for lage in raeder], tempo))
        return [moment * teil for teil in self._teile]

    def _raddrehzahl(self, raeder):
        """Mittlere Drehzahl der angetriebenen Räder in rad/s, umgerechnet auf den `radradius` des Fahrzeugs."""
        radius = self._fz.radradius
        return max(0.0, sum(raeder[i].drehzahl * (self._radien[i] / radius) for i in self._raeder) / len(self._raeder))

    @abstractmethod
    def _zugkraft(self, umfang):
        """Größte Kraft des Motors an den Rädern in N, wenn ihr Umfang mit diesem Tempo läuft."""

    @abstractmethod
    def moment_fuer(self, gas, groesstes):
        """Antriebsmoment in Nm bei dieser Pedalstellung. `groesstes` kommt aus `groesstes_moment`."""

    @abstractmethod
    def gas_fuer(self, moment, groesstes):
        """Umkehrung davon: die Pedalstellung von 0 bis 1, die dieses Moment ergibt."""

    @abstractmethod
    def beginnen(self, gas, raeder):
        """Am Anfang der Fahrt: Anzeige passend zum Tempo einstellen. Es vergeht keine Zeit."""

    @abstractmethod
    def nachfuehren(self, gas, raeder, bremse):
        """Nach jedem Rechenschritt: Drehzahl, Leistung und Energie. `bremse` ist das Bremsmoment je Rad in Nm."""

    @property
    @abstractmethod
    def stand(self):
        """`Antriebsstand` für die Aufzeichnung."""


class Antriebsdaten(ABC):
    """Die Werte eines Antriebs. Sie gehören zum Fahrzeug und bauen den passenden `Antrieb`."""
    REGLER: ClassVar = {}       # Werte, die der Nutzer nur bei diesem Antrieb ändern darf

    @classmethod
    @abstractmethod
    def aus_json(cls, d):
        """Liest die Werte aus dem Eintrag der JSON-Datei."""

    @abstractmethod
    def baue(self, fahrzeug, schritt):
        """Neuer `Antrieb` für eine Fahrt. `schritt` ist die Rechenschrittweite in s."""

    @property
    def reglerwerte(self):
        """Stellung der Regler aus REGLER, die genau diesen Antrieb ergibt."""
        return {}

    def mit_reglern(self, werte):
        """Neue Antriebsdaten mit dieser Reglerstellung."""
        return self


class Verbrenner(Antrieb):
    """Motor mit begrenzter Leistung. Das Getriebe bestimmt nur die angezeigte Drehzahl (Entscheidung E23)."""

    def __init__(self, fahrzeug, getriebe):
        super().__init__(fahrzeug)
        self._getriebe = getriebe
        self._leistung = 0.0

    def _zugkraft(self, umfang):
        kraft = min(self._fz.art.zugkraft * self._fz.masse * G, self._fz.leistung / max(1.0, umfang))
        return self._abgeregelt(kraft, umfang, self._fz.hoechsttempo)

    def moment_fuer(self, gas, groesstes):
        return gas * groesstes

    def gas_fuer(self, moment, groesstes):
        if groesstes <= 0:
            return 1.0 if moment > 0 else 0.0
        return max(0.0, min(1.0, moment / groesstes))

    def beginnen(self, gas, raeder):
        self._getriebe.waehlen(self._raddrehzahl(raeder), gas)
        self._messen(raeder)

    def nachfuehren(self, gas, raeder, bremse):
        self._getriebe.nachfuehren(self._raddrehzahl(raeder), gas)
        self._messen(raeder)

    def _messen(self, raeder):
        self._leistung = sum(lage.antrieb * lage.drehzahl for lage in raeder)

    @property
    def stand(self):
        return Antriebsstand(self._getriebe.drehzahl, self._leistung, self._getriebe.gang)


@dataclass(frozen=True)
class Verbrennerdaten(Antriebsdaten):
    """Übersetzungen und Drehzahlen eines Verbrennungsmotors mit Automatik."""
    SCHALTEN: ClassVar = (2000, 1050, 1900, 1400)       # Schaltwerte in 1/min, wenn in der Datei keine stehen

    gaenge: tuple
    achse: float
    leerlauf: float             # in rad/s
    hoechstdrehzahl: float      # in rad/s, hier beginnt der rote Bereich
    schaltwerte: tuple          # vier Zahlen in rad/s, siehe `Stufengetriebe`

    @classmethod
    def aus_json(cls, d):
        return cls(tuple(float(g) for g in d["gaenge"]), float(d["achse"]), d["leerlauf_1_min"] * Getriebe.EINE,
                   d["hoechstdrehzahl_1_min"] * Getriebe.EINE,
                   tuple(wert * Getriebe.EINE for wert in d.get("schaltwerte_1_min", cls.SCHALTEN)))

    def baue(self, fahrzeug, schritt):
        return Verbrenner(fahrzeug, Stufengetriebe(self.gaenge, self.achse, self.leerlauf, self.hoechstdrehzahl,
                                                   self.schaltwerte, schritt))


@dataclass(frozen=True)
class Variodaten(Antriebsdaten):
    """Drehzahlen eines Verbrennungsmotors mit stufenlosem Getriebe, in rad/s."""
    leerlauf: float
    nenndrehzahl: float
    bei_hoechsttempo: float     # so schnell dreht der Motor mindestens, wenn das Fahrzeug nicht schneller darf

    @classmethod
    def aus_json(cls, d):
        return cls(*(d[name] * Getriebe.EINE for name in ("leerlauf_1_min", "nenndrehzahl_1_min", "bei_hoechsttempo_1_min")))

    @property
    def hoechstdrehzahl(self):
        """Hier beginnt der rote Bereich."""
        return self.nenndrehzahl

    def baue(self, fahrzeug, schritt):
        je_umdrehung = self.bei_hoechsttempo / fahrzeug.hoechsttempo * fahrzeug.radradius
        return Verbrenner(fahrzeug, Variogetriebe(self.leerlauf, self.nenndrehzahl, je_umdrehung, schritt))
