"""Getriebe: Gang und Motordrehzahl eines Verbrenners. Nur für die Anzeige, die Zugkraft hängt nicht davon ab."""
from math import pi


class Getriebe:
    """Automatik. Drehzahlen in rad/s. Die Grenzen zum Schalten hängen vom Gaspedal ab."""
    EINE = pi / 30                          # 1 Umdrehung pro Minute in rad/s
    HOCH = 2000 * EINE                      # ohne Gas wird darüber hochgeschaltet, mit Vollgas bei der Höchstdrehzahl
    RUNTER, RUNTER_GAS = 1050 * EINE, 1900 * EINE
    KUPPLUNG = 1400 * EINE                  # so weit dreht der Motor beim Anfahren mit Vollgas über dem Leerlauf
    PAUSE = 0.3                             # kürzeste Zeit zwischen zwei Schaltungen in s
    DAUER = 0.2                             # so lange dauert der Übergang der Drehzahl in s
    TRAEGHEIT = 0.08                        # der Motor folgt dem Gaspedal beim Anfahren verzögert, in s

    def __init__(self, gaenge, achse, leerlauf, hoechstdrehzahl, schritt):
        """Übersetzungen der Gänge und der Achse, `schritt` ist die Rechenschrittweite in s."""
        self._uebersetzung = [g * achse for g in gaenge]
        self._leerlauf, self._hoechstdrehzahl, self._schritt = leerlauf, hoechstdrehzahl, schritt
        self._stufe = 0                     # Nummer des Gangs, ab 0
        self._wirksam = self._uebersetzung[0]
        self._weg = 0.0                     # so ändert sich die wirksame Übersetzung je Schritt beim Schalten
        self._seit = self.PAUSE             # Zeit seit der letzten Schaltung
        self._kupplung = self.drehzahl = leerlauf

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
        return self.RUNTER + gas * self.RUNTER_GAS

    def _schalten(self, drehzahl, gas):
        if drehzahl > self.HOCH + gas * (self._hoechstdrehzahl - self.HOCH) and self._stufe < len(self._uebersetzung) - 1:
            self._stufe += 1
        elif drehzahl < self._runter(gas) and self._stufe > 0:
            self._stufe -= 1
        else:
            return
        self._seit = 0.0
        self._weg = (self._uebersetzung[self._stufe] - self._wirksam) * self._schritt / self.DAUER

    def _ziel_kupplung(self, gas):
        """Nur im ersten Gang schleift die Kupplung, sonst gilt der Leerlauf."""
        return self._leerlauf + (self.KUPPLUNG * gas if self._stufe == 0 else 0.0)

    def _drehen(self, raddrehzahl):
        self.drehzahl = min(self._hoechstdrehzahl, max(self._kupplung, raddrehzahl * self._wirksam))
