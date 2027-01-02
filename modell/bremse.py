# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Bremse mit Verteilung auf die Achsen und vereinfachtem ABS."""
from typing import NamedTuple

from .einheiten import G


class Radlage(NamedTuple):
    """Was Bremse und ABS über ein Rad wissen müssen."""
    rad: object                 # das `Rad` selbst
    drehzahl: float             # in rad/s
    schlupf: float
    laengskraft: float          # in N
    last: float                 # Radlast in N
    antrieb: float              # Antriebsmoment in Nm, negativ = der Motor bremst
    faktor: float               # Faktor der Fahrbahn


class AbsRegler:
    """Vereinfachter Schlupfregler: hält das Rad knapp unter dem Schlupf mit der größten Bremskraft."""
    ENDE = 4 / 3.6              # darunter ist das ABS aus, in m/s

    def __init__(self, verstaerkung):
        """So stark greift der Regler ein, in Nm je Einheit Schlupf bei einem Rad mit 0,32 m Radius."""
        self._verstaerkung = verstaerkung

    def begrenze(self, moment, lage):
        """Bremsmoment in Nm, bei dem das Rad nicht blockiert. Was der Motor schon bremst, zählt mit."""
        reifen, radius = lage.rad.reifen, lage.rad.radius
        ziel = 0.75 * reifen.bester_schlupf(lage.last, lage.faktor)
        erlaubt = (-lage.laengskraft * radius
                   + self._verstaerkung * radius / 0.32 * (lage.schlupf + ziel) * lage.last / reifen.nennlast)
        return min(moment, max(0.0, erlaubt + min(0.0, lage.antrieb)))


class Bremse:
    """Baut den Druck langsam auf und verteilt die Kraft auf die Achsen. Die Zahlen stehen in der `Fahrzeugart`."""

    def __init__(self, fahrzeug, schritt, regler=None):
        self._anteile = fahrzeug.momentanteile(fahrzeug.bremsanteile)
        self._raupe = fahrzeug.art.raupe
        self._groesstes = (fahrzeug.masse, fahrzeug.radradius, fahrzeug.art.bremskraft)
        self._aufbau = schritt / fahrzeug.art.bremsaufbau
        self._regler = regler
        self.pedal = 0.0        # wirksame Bremse von 0 bis 1

    def treten(self, pedal):
        """Die Bremskraft wächst langsam, sinkt aber sofort."""
        self.pedal = max(pedal if pedal < self.pedal else 0.0, min(pedal, self.pedal + self._aufbau))

    def momente(self, raeder, tempo):
        """Bremsmoment je Rad mit dem Vorzeichen der Drehung in Nm und je Rad, ob es fest steht.

        Das Vorzeichen gilt für den ganzen Schritt. Dreht das Rad durch null, bleibt es stehen. Gummibänder hängen über
        das Lenkgetriebe zusammen, sie halten oder laufen als Ganzes."""
        masse, radius, kraft = self._groesstes
        gesamt = self.pedal * kraft * masse * G * radius
        regeln = self._regler is not None and tempo > AbsRegler.ENDE
        momente, angriffe = [], [lage.antrieb - lage.laengskraft * lage.rad.radius for lage in raeder]
        for lage, anteil in zip(raeder, self._anteile):
            m = gesamt * anteil
            momente.append(self._regler.begrenze(m, lage) if regeln and m > 0 else m)
        if self._raupe:
            angriff, halt = sum(angriffe), sum(momente)
            angriffe = [angriff] * len(raeder)
            fest = [halt > 0 and raeder[0].drehzahl == 0.0 and abs(angriff) <= halt] * len(raeder)
        else:
            fest = [m > 0 and lage.drehzahl == 0.0 and abs(angriff) <= m
                    for m, lage, angriff in zip(momente, raeder, angriffe)]
        return [m if (lage.drehzahl if lage.drehzahl != 0.0 else angriff) > 0 else -m
                for m, lage, angriff in zip(momente, raeder, angriffe)], fest
