# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Getriebe: Gang und Motordrehzahl eines Verbrenners. Nur für die Anzeige, die Zugkraft hängt nicht davon ab."""
from abc import ABC, abstractmethod
from math import nan, pi


class Getriebe(ABC):
    """Verbindet Motor und Räder. Drehzahlen in rad/s. Die Motordrehzahl steht in `drehzahl`."""
    EINE = pi / 30                          # 1 Umdrehung pro Minute in rad/s
    gang = nan                              # Nummer des Gangs, `nan` = es gibt keine Gänge

    def __init__(self, leerlauf, schritt):
        """`schritt` ist die Rechenschrittweite in s."""
        self._leerlauf, self._schritt = leerlauf, schritt
        self.drehzahl = leerlauf

    @abstractmethod
    def waehlen(self, raddrehzahl, gas):
        """Am Anfang der Fahrt: passend zum Tempo einstellen. Es vergeht keine Zeit."""

    @abstractmethod
    def nachfuehren(self, raddrehzahl, gas):
        """Ein Rechenschritt: die Motordrehzahl bestimmen."""


class Stufengetriebe(Getriebe):
    """Automatik mit Gängen. Die Grenzen zum Schalten hängen vom Gaspedal ab."""
    PAUSE = 0.3                             # kürzeste Zeit zwischen zwei Schaltungen in s
    DAUER = 0.2                             # so lange dauert der Übergang der Drehzahl in s
    TRAEGHEIT = 0.08                        # der Motor folgt dem Gaspedal beim Anfahren verzögert, in s

    def __init__(self, gaenge, achse, leerlauf, hoechstdrehzahl, schaltwerte, schritt):
        """Übersetzungen der Gänge und der Achse.

        Die vier Schaltwerte: Ohne Gas wird über dem ersten hochgeschaltet, mit Vollgas bei der Höchstdrehzahl.
        Heruntergeschaltet wird ohne Gas unter dem zweiten, mit Vollgas liegt die Grenze um den dritten höher. Beim
        Anfahren mit Vollgas dreht der Motor um den vierten über dem Leerlauf."""
        super().__init__(leerlauf, schritt)
        self._uebersetzung, self._hoechstdrehzahl = [g * achse for g in gaenge], hoechstdrehzahl
        self._hoch, self._herunter, self._herunter_gas, self._schleifen = schaltwerte
        self._stufe = 0                     # Nummer des Gangs, ab 0
        self._wirksam = self._uebersetzung[0]
        self._weg = 0.0                     # so ändert sich die wirksame Übersetzung je Schritt beim Schalten
        self._seit = self.PAUSE             # Zeit seit der letzten Schaltung
        self._kupplung = leerlauf

    @property
    def gang(self):
        return self._stufe + 1

    def waehlen(self, raddrehzahl, gas):
        """Am Anfang der Fahrt: der höchste Gang, aus dem nicht gleich wieder heruntergeschaltet wird."""
        self._stufe = len(self._uebersetzung) - 1
        while self._stufe > 0 and raddrehzahl * self._uebersetzung[self._stufe] < 1.1 * self._runter(gas):
            self._stufe -= 1
        self._wirksam = self._uebersetzung[self._stufe]
        self._kupplung = self._ziel_kupplung(gas)
        self._drehen(raddrehzahl)

    def nachfuehren(self, raddrehzahl, gas):
        """Ein Rechenschritt: schalten, wenn es nötig ist, und die Motordrehzahl bestimmen."""
        self._seit += self._schritt
        if self._seit >= self.PAUSE:
            self._schalten(raddrehzahl * self._uebersetzung[self._stufe], gas)
        ziel = self._uebersetzung[self._stufe]
        self._wirksam = ziel if abs(ziel - self._wirksam) <= abs(self._weg) else self._wirksam + self._weg
        self._kupplung += (self._ziel_kupplung(gas) - self._kupplung) * self._schritt / self.TRAEGHEIT
        self._drehen(raddrehzahl)

    def _runter(self, gas):
        return self._herunter + gas * self._herunter_gas

    def _schalten(self, drehzahl, gas):
        if drehzahl > self._hoch + gas * (self._hoechstdrehzahl - self._hoch) and self._stufe < len(self._uebersetzung) - 1:
            self._stufe += 1
        elif drehzahl < self._runter(gas) and self._stufe > 0:
            self._stufe -= 1
        else:
            return
        self._seit = 0.0
        self._weg = (self._uebersetzung[self._stufe] - self._wirksam) * self._schritt / self.DAUER

    def _ziel_kupplung(self, gas):
        """Nur im ersten Gang schleift die Kupplung, sonst gilt der Leerlauf."""
        return self._leerlauf + (self._schleifen * gas if self._stufe == 0 else 0.0)

    def _drehen(self, raddrehzahl):
        self.drehzahl = min(self._hoechstdrehzahl, max(self._kupplung, raddrehzahl * self._wirksam))


class Variogetriebe(Getriebe):
    """Stufenlos. Der Motor dreht so schnell, wie es Gaspedal oder Tempo verlangen, der größere Wert gilt."""
    TRAEGHEIT = 0.4                         # so verzögert folgt die Drehzahl, in s

    def __init__(self, leerlauf, nenndrehzahl, je_umdrehung, schritt):
        """`je_umdrehung` ist die kleinste Drehzahl des Motors im Verhältnis zu der des Rads."""
        super().__init__(leerlauf, schritt)
        self._nenndrehzahl, self._je_umdrehung = nenndrehzahl, je_umdrehung

    def waehlen(self, raddrehzahl, gas):
        self.drehzahl = self._ziel(raddrehzahl, gas)

    def nachfuehren(self, raddrehzahl, gas):
        self.drehzahl += (self._ziel(raddrehzahl, gas) - self.drehzahl) * self._schritt / self.TRAEGHEIT

    def _ziel(self, raddrehzahl, gas):
        pedal = self._leerlauf + gas * (self._nenndrehzahl - self._leerlauf)
        return min(self._nenndrehzahl, max(pedal, raddrehzahl * self._je_umdrehung))
