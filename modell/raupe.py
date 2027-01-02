# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Raupenlaufwerk: Ein Fahrzeug auf zwei Gummibändern lenkt, indem ein Band schneller läuft als das andere."""
from math import tan


class Raupenlaufwerk:
    """Koppelt die Drehzahlen aller Auflagestellen (Entscheidung E39).

    Jede Seite hat ein Band, alle Stellen darunter laufen gleich schnell. Ein Lenkgetriebe verbindet beide Bänder: Was
    das eine schneller wird, wird das andere langsamer. So bleibt für die Drehung ein einziger Freiheitsgrad."""
    RUECKFUEHREN = 100.0         # so schnell verschwinden kleine Abweichungen vom Verhältnis der Bänder, in 1/s

    def __init__(self, fahrzeug, raeder, plan):
        """`raeder` sind die Auflagestellen als `Rad`, `plan` ist der `Zustandsplan`."""
        self._dreh = range(plan.dreh, plan.dreh + plan.raeder)
        self._traegheit = [rad.achse.j_rad for rad in raeder]
        # Wirkung des Lenkwinkels auf jede Stelle: In einer Linkskurve läuft das linke Band langsamer
        je_winkel = fahrzeug.achsen[0].spurweite / 2 / fahrzeug.radstand
        self._wirkung = [-je_winkel if rad.y > 0 else je_winkel for rad in raeder]

    def verhaeltnis(self, lenkwinkel):
        """Geschwindigkeit jeder Stelle im Vergleich zur Fahrt geradeaus. `lenkwinkel` in rad, positiv nach links."""
        steigung = tan(lenkwinkel)
        return [1.0 + wirkung * steigung for wirkung in self._wirkung]

    def koppeln(self, ableitung, zustand, lenkwinkel, fest):
        """Ersetzt die Drehbeschleunigungen in `ableitung`, die jede Stelle für sich allein hätte."""
        if fest[0]:
            for stelle in self._dreh:
                ableitung[stelle] = 0.0
            return
        teile = self.verhaeltnis(lenkwinkel)
        drehzahl = sum(g * zustand[i] for g, i in zip(teile, self._dreh)) / sum(g * g for g in teile)
        # Alle Momente zusammen beschleunigen die Trägheit beider Bänder
        rate = (sum(g * j * ableitung[i] for g, j, i in zip(teile, self._traegheit, self._dreh))
                / sum(g * g * j for g, j in zip(teile, self._traegheit)))
        for g, i in zip(teile, self._dreh):
            ableitung[i] = rate * g + self.RUECKFUEHREN * (drehzahl * g - zustand[i])
