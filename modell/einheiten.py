# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Reine Umrechnungen für Anzeige und Ausgabe. Innen gelten Meter, Sekunde, Kilogramm, Newton und Radiant.

Nur in dieser Datei stehen Funktionen außerhalb von Klassen (Regel OO2)."""
from math import atan2, degrees, hypot, pi

import numpy as np

G = 9.81                       # Erdbeschleunigung in m/s²
KMH = 1 / 3.6                  # 1 km/h in m/s


def zahl_text(wert, stellen):
    """Zahl mit deutschem Dezimalkomma."""
    return f"{wert:.{stellen}f}".replace(".", ",")


def tempo_kmh(u, v):
    """Tempo in km/h aus Längs- und Quertempo in m/s."""
    return 3.6 * np.hypot(u, v)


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
    """Drehzahl in Umdrehungen pro Minute."""
    return rad_pro_s * 60 / (2 * pi)


def kilowattstunden(joule):
    """Energie in kWh."""
    return joule / 3.6e6
