"""Vereinfachte Magic Formula nach Pacejka mit kombiniertem Schlupf."""
from math import atan, sin, sqrt

C = 1.35                 # Formfaktor
E = -0.5                 # Krümmungsfaktor
LAENGS = 1.3             # Längssteifigkeit im Verhältnis zur Quersteifigkeit
ABNAHME = 0.12           # so viel sinkt der Reibwert, wenn sich die Radlast verdoppelt
DEGRESSION = 1.6         # Radlast (in Nennlasten), bei der die Steifigkeit ihr Maximum hat
S_MAX = 1.85             # normierter Schlupf mit der größten Kraft (folgt aus C und E)
EINLAUF_LAENGS = 0.15    # Einlauflänge in m
EINLAUF_QUER = 0.50
_NORM = sin(2 * atan(1 / DEGRESSION))


def steifigkeit(fz, nennlast, schraeg):
    """Schräglaufsteifigkeit in N/rad bei der Radlast fz."""
    return schraeg * sin(2 * atan(fz / nennlast / DEGRESSION)) / _NORM


def reifenkraft(kappa, tan_alpha, fz, nennlast, schraeg, reibwert):
    """Längs- und Seitenkraft im Radkoordinatensystem, in N.

    kappa      Längsschlupf, positiv beim Antreiben
    tan_alpha  Quergeschwindigkeit durch Längsgeschwindigkeit des Rads
    reibwert   Reibwert des Reifens mal Faktor der Fahrbahn
    """
    if fz <= 0.0:
        return 0.0, 0.0
    maximum = reibwert * max(0.3, 1.0 - ABNAHME * (fz / nennlast - 1.0)) * fz
    b = steifigkeit(fz, nennlast, schraeg) / (C * maximum)
    sx = LAENGS * b * kappa
    sy = b * tan_alpha
    s = sqrt(sx * sx + sy * sy)
    if s < 1e-9:
        return 0.0, 0.0
    kraft = maximum * sin(C * atan(s - E * (s - atan(s)))) / s
    return kraft * sx, -kraft * sy


def bester_schlupf(fz, nennlast, schraeg, reibwert):
    """Längsschlupf, bei dem die Bremskraft am größten ist."""
    if fz <= 0.0:
        return 0.05
    maximum = reibwert * max(0.3, 1.0 - ABNAHME * (fz / nennlast - 1.0)) * fz
    return S_MAX * C * maximum / (LAENGS * steifigkeit(fz, nennlast, schraeg))
