# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Momentanpolachse: die Linie durch die Momentanpole (Wankzentren) aller Achsen."""
from dataclasses import dataclass
from typing import ClassVar


@dataclass(frozen=True)
class Momentanpolachse:
    """Unveränderlich. Um diese Linie neigt sich der Aufbau. Orte in m hinter der ersten Achse, Höhen in m über der Straße."""
    UEBERSTAND: ClassVar = 1.0   # so weit ragt die Linie vorn und hinten über das Fahrzeug hinaus, in m

    punkte: tuple                # (Ort, Höhe) des Momentanpols jeder Achse, von vorn nach hinten

    @classmethod
    def aus(cls, achsen):
        """Die Linie zu diesen `Fahrzeugachse`n."""
        return cls(tuple((achse.ort, achse.wankzentrum) for achse in achsen))

    def hoehe(self, ort):
        """Höhe der Linie an dieser Stelle. Vor der ersten und hinter der letzten Achse läuft sie gerade weiter."""
        abschnitte = list(zip(self.punkte, self.punkte[1:]))
        (x0, z0), (x1, z1) = next((a for a in abschnitte if ort <= a[1][0]), abschnitte[-1])
        return z0 + (ort - x0) * (z1 - z0) / (x1 - x0)

    def linie(self, front, heck):
        """Alle Punkte mit den beiden Enden. `front` und `heck` sind die Enden des Fahrzeugs."""
        vorn, hinten = front - self.UEBERSTAND, heck + self.UEBERSTAND
        return (vorn, self.hoehe(vorn)), *self.punkte, (hinten, self.hoehe(hinten))
