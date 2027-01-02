# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Elektroantrieb: Motor mit einem Gang, der beim Gaswegnehmen und Bremsen die Batterie lädt (Rekuperation)."""
from dataclasses import dataclass, replace
from math import inf
from types import MappingProxyType
from typing import ClassVar

from .antrieb import Antrieb, Antriebsdaten, Antriebsstand
from .bremse import AbsRegler
from .einheiten import KMH
from .stellgroesse import Stellgroesse


class Batterie:
    """Zählt, was hinausgeht und was zurückkommt."""
    START = 0.8                 # Ladezustand am Anfang jeder Fahrt

    def __init__(self, kapazitaet):
        """Kapazität in J."""
        self._kapazitaet = kapazitaet
        self.verbraucht = self.zurueckgewonnen = 0.0         # in J

    def belasten(self, leistung, dauer):
        """Leistung in W für diese Dauer in s. Positiv = die Batterie gibt Strom ab."""
        if leistung > 0:
            self.verbraucht += leistung * dauer
        else:
            self.zurueckgewonnen -= leistung * dauer

    @property
    def ladezustand(self):
        """Von 0 bis 1."""
        return self.START - (self.verbraucht - self.zurueckgewonnen) / self._kapazitaet


class Elektroantrieb(Antrieb):
    """Das Gaspedal hat zwei Teile: Ab 10 % Weg treibt der Motor an, darunter gewinnt er Strom zurück."""
    WIRKUNGSGRAD = 0.9          # zwischen Batterie und Rad, in jeder Richtung
    PEDAL_NULL = 0.1            # bei dieser Pedalstellung rollt das Auto
    NEBENVERBRAUCH = 500.0      # Licht und Steuergeräte in W
    LADEN_AB, LADEN_VOLL = 5 * KMH, 15 * KMH     # dazwischen wächst die Wirkung, damit es keinen Ruck gibt

    def __init__(self, fahrzeug, daten, schritt):
        super().__init__(fahrzeug)
        self._daten, self._schritt = daten, schritt
        self._null = self.PEDAL_NULL if daten.rekuperation > 0 else 0.0
        self._moment = daten.drehmoment * daten.uebersetzung             # größtes Moment an den Rädern in Nm
        self._regler = AbsRegler(fahrzeug.art.abs_verstaerkung)
        self._batterie = Batterie(daten.kapazitaet)
        self._motordrehzahl = self._leistung = 0.0

    # --- Antreiben ---
    def _zugkraft(self, umfang):
        kraft = min(self._moment / self._fz.radradius, self._fz.leistung / max(1.0, umfang))
        return self._abgeregelt(kraft, umfang, self._daten.hoechsttempo)

    def moment_fuer(self, gas, groesstes):
        return max(0.0, gas - self._null) / (1 - self._null) * groesstes

    def gas_fuer(self, moment, groesstes):
        """Ohne Moment rollt das Auto. Zum Bremsen ist diese Frage nicht gedacht."""
        anteil = min(1.0, max(0.0, moment) / groesstes) if groesstes > 0 else float(moment > 0)
        return self._null + (1 - self._null) * anteil

    def momente(self, gas, raeder, tempo):
        if gas >= self._null:
            return super().momente(gas, raeder, tempo)
        moment = (1 - gas / self._null) * self._schleppmoment(abs(tempo))
        # Der Motor lässt nach, bevor ein Rad auf glatter Straße blockiert
        return [-self._regler.begrenze(moment * teil, lage) if teil else 0.0 for teil, lage in zip(self._teile, raeder)]

    # --- Zurückgewinnen ---
    def _ladefaktor(self, tempo):
        return max(0.0, min(1.0, (tempo - self.LADEN_AB) / (self.LADEN_VOLL - self.LADEN_AB)))

    def _schleppmoment(self, tempo):
        """Bremsmoment des Motors an allen Rädern bei losgelassenem Pedal in Nm."""
        kraft = min(self._daten.rekuperation * self._fz.masse, self._daten.ladeleistung / max(1.0, tempo))
        return self._ladefaktor(tempo) * kraft * self._fz.radradius

    def _bremsmoment(self, drehzahl):
        """So stark kann der Motor höchstens bremsen, an allen Rädern zusammen in Nm."""
        umfang = drehzahl * self._fz.radradius
        return self._ladefaktor(umfang) * min(self._moment, self._daten.ladeleistung / max(1.0, umfang) * self._fz.radradius)

    def _radleistung(self, lage, teil, reibbremse):
        """Leistung des Motors an einem Rad in W. Beim Bremsen übernimmt er von der Reibbremse, so viel er kann."""
        if lage.antrieb > 0:
            return lage.antrieb * lage.drehzahl
        if reibbremse > 0 and reibbremse >= self._regler.begrenze(inf, lage):
            return 0.0                       # Das ABS regelt dieses Rad, dann bremst nur die Reibbremse
        return -min(reibbremse - lage.antrieb, self._bremsmoment(lage.drehzahl) * teil) * lage.drehzahl

    # --- Messen ---
    def beginnen(self, gas, raeder):
        self._messen(raeder, [0.0] * len(raeder))

    def nachfuehren(self, gas, raeder, bremse):
        self._messen(raeder, bremse)
        motor = self._leistung / self.WIRKUNGSGRAD if self._leistung > 0 else self._leistung * self.WIRKUNGSGRAD
        self._batterie.belasten(motor, self._schritt)
        self._batterie.belasten(self.NEBENVERBRAUCH, self._schritt)

    def _messen(self, raeder, bremse):
        self._motordrehzahl = self._raddrehzahl(raeder) * self._daten.uebersetzung
        self._leistung = sum(self._radleistung(raeder[i], self._teile[i], abs(bremse[i])) for i in self._raeder)

    @property
    def stand(self):
        b = self._batterie
        return Antriebsstand(self._motordrehzahl, self._leistung, ladezustand=b.ladezustand, verbraucht=b.verbraucht,
                             zurueckgewonnen=b.zurueckgewonnen)


@dataclass(frozen=True)
class Elektrodaten(Antriebsdaten):
    """Werte von Elektromotor und Batterie."""
    REGLER: ClassVar = MappingProxyType({
        "rekuperation": Stellgroesse("Rekuperation beim Gaswegnehmen", "m/s²", 0.0, 2.5, 0.1, 1, 0.8)})

    drehmoment: float           # des Motors in Nm
    uebersetzung: float
    hoechsttempo: float         # in m/s
    kapazitaet: float           # nutzbar, in J
    ladeleistung: float         # größte Leistung beim Zurückgewinnen in W
    rekuperation: float         # Verzögerung bei losgelassenem Pedal in m/s²

    @classmethod
    def aus_json(cls, d):
        return cls(float(d["drehmoment_Nm"]), float(d["uebersetzung"]), d["hoechsttempo_km_h"] * KMH,
                   d["batterie_kWh"] * 3.6e6, d["ladeleistung_kW"] * 1e3, d["rekuperation_m_s2"])

    def baue(self, fahrzeug, schritt):
        return Elektroantrieb(fahrzeug, self, schritt)

    @property
    def reglerwerte(self):
        return {"rekuperation": self.rekuperation}

    def mit_reglern(self, werte):
        return replace(self, rekuperation=werte["rekuperation"])
