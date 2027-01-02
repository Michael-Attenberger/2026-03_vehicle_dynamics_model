# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Reifen: vereinfachte Magic Formula nach Pacejka mit kombiniertem Schlupf."""
from math import atan, sin, sqrt


class Reifen:
    """Berechnet Längs- und Seitenkraft eines Reifens im Radkoordinatensystem."""
    FORM = 1.35              # Formfaktor C
    KRUEMMUNG = -0.5         # Krümmungsfaktor E
    LAENGS = 1.3             # Längssteifigkeit im Verhältnis zur Quersteifigkeit
    ABNAHME = 0.12           # so viel sinkt der Reibwert, wenn sich die Radlast verdoppelt
    DEGRESSION = 1.6         # Radlast (in Nennlasten), bei der die Steifigkeit ihr Maximum hat
    BESTER = 1.85            # normierter Schlupf mit der größten Kraft (folgt aus Form und Krümmung)
    _NORM = sin(2 * atan(1 / DEGRESSION))
    __slots__ = ("_nennlast", "_schraeg", "_reibwert")

    def __init__(self, nennlast, schraeglaufsteifigkeit, reibwert):
        self._nennlast, self._schraeg, self._reibwert = nennlast, schraeglaufsteifigkeit, reibwert

    @property
    def nennlast(self):
        return self._nennlast

    def steifigkeit(self, last):
        """Schräglaufsteifigkeit in N/rad bei dieser Radlast."""
        return self._schraeg * sin(2 * atan(last / self._nennlast / self.DEGRESSION)) / self._NORM

    def groesste_kraft(self, last, faktor):
        """Größte Kraft in N. Bei höherer Radlast sinkt der Reibwert."""
        return self._reibwert * faktor * max(0.3, 1.0 - self.ABNAHME * (last / self._nennlast - 1.0)) * last

    def kraft(self, schlupf, schraeglauf, last, faktor):
        """Längs- und Seitenkraft in N.

        schlupf      Längsschlupf, positiv beim Antreiben
        schraeglauf  Quergeschwindigkeit durch Längsgeschwindigkeit des Rads
        faktor       Faktor der Fahrbahn auf den Reibwert
        """
        if last <= 0.0:
            return 0.0, 0.0
        maximum = self.groesste_kraft(last, faktor)
        b = self.steifigkeit(last) / (self.FORM * maximum)
        sx = self.LAENGS * b * schlupf
        sy = b * schraeglauf
        s = sqrt(sx * sx + sy * sy)
        if s < 1e-9:
            return 0.0, 0.0
        kraft = maximum * sin(self.FORM * atan(s - self.KRUEMMUNG * (s - atan(s)))) / s
        return kraft * sx, -kraft * sy

    def bester_schlupf(self, last, faktor):
        """Längsschlupf, bei dem die Bremskraft am größten ist."""
        if last <= 0.0:
            return 0.05
        return self.BESTER * self.FORM * self.groesste_kraft(last, faktor) / (self.LAENGS * self.steifigkeit(last))
