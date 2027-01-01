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

    def begrenze(self, moment, lage):
        """Bremsmoment in Nm, bei dem das Rad nicht blockiert. Was der Motor schon bremst, zählt mit."""
        reifen, radius = lage.rad.reifen, lage.rad.radius
        ziel = 0.75 * reifen.bester_schlupf(lage.last, lage.faktor)
        erlaubt = -lage.laengskraft * radius + 1.5e4 * radius / 0.32 * (lage.schlupf + ziel) * lage.last / reifen.nennlast
        return min(moment, max(0.0, erlaubt + min(0.0, lage.antrieb)))


class Bremse:
    """Baut den Druck in 0,15 s auf und verteilt die Kraft 70 % vorn, 30 % hinten."""
    KRAFT = 1.5                 # größte Bremskraft in Vielfachen des Gewichts
    VORN = 0.70
    AUFBAU = 0.15               # Zeit bis zur vollen Bremskraft in s

    def __init__(self, fahrzeug, schritt, regler=None):
        self._groesstes = (fahrzeug.masse, fahrzeug.radradius)
        self._aufbau = schritt / self.AUFBAU
        self._regler = regler
        self.pedal = 0.0        # wirksame Bremse von 0 bis 1

    def treten(self, pedal):
        """Die Bremskraft wächst langsam, sinkt aber sofort."""
        self.pedal = max(pedal if pedal < self.pedal else 0.0, min(pedal, self.pedal + self._aufbau))

    def momente(self, raeder, tempo):
        """Bremsmoment je Rad mit dem Vorzeichen der Drehung in Nm und je Rad, ob es fest steht.

        Das Vorzeichen gilt für den ganzen Schritt. Dreht das Rad durch null, bleibt es stehen."""
        masse, radius = self._groesstes
        gesamt = self.pedal * self.KRAFT * masse * G * radius
        regeln = self._regler is not None and tempo > AbsRegler.ENDE
        momente, fest = [], []
        for lage in raeder:
            m = gesamt * (self.VORN if lage.rad.gelenkt else 1 - self.VORN) / 2
            if regeln and m > 0:
                m = self._regler.begrenze(m, lage)
            angriff = lage.antrieb - lage.laengskraft * radius
            fest.append(m > 0 and lage.drehzahl == 0.0 and abs(angriff) <= m)
            momente.append(m if (lage.drehzahl if lage.drehzahl != 0.0 else angriff) > 0 else -m)
        return momente, fest
