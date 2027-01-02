# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Anzeige: was im Bild zu sehen ist und aus welchen Kameras."""
from .kamera import (Begleitkamera, Cockpitkamera, Draufsichtkamera, FreieKamera, Kamerabild, Streckenrandkamera,
                     Verfolgerkamera)


class Anzeige:
    """Ein großes oder vier kleine Bilder, dazu Kräfte, Spuren, Instrumente, Momentanpolachse und Verstärkung."""

    def __init__(self, geaendert):
        self._geaendert = geaendert
        self._draufsicht, self._frei = Draufsichtkamera(), FreieKamera()
        self.kameras = [Verfolgerkamera(), Cockpitkamera(), self._draufsicht, Begleitkamera("Seite", 90.0, 0.72, 11.5),
                        Begleitkamera("Front", 180.0, 0.75, 10.0), Begleitkamera("Heck", 0.0, 0.75, 10.0),
                        self._frei, Streckenrandkamera()]
        self.vier = True
        self.gross = 0                       # welches Bild bei einem großen Bild zu sehen ist
        self._auswahl = [0, 2, 3, 5]         # Nummern der vier Kameras
        self.kraefte = self.spur = self.schwimmwinkel = self.instrumente = True
        self.bordcomputer = self.momentanpolachse = False
        self.verstaerkung = 1
        self.stand = 0                       # steigt mit jeder Änderung

    def _melde(self):
        self.stand += 1
        self._geaendert.ausloesen("anzeige")

    # --- Kameras ---
    @property
    def namen(self):
        return [k.name for k in self.kameras]

    @property
    def auswahl(self):
        """Nummern der Kameras in den vier Bildern."""
        return tuple(self._auswahl)

    @property
    def gezeigt(self):
        """Nummern der Kameras, die gerade zu sehen sind: 1 oder 4."""
        return self.auswahl if self.vier else (self._auswahl[self.gross],)

    def anmelden(self, kamera):
        """Nimmt eine neue Kamera auf. Ergebnis: ihre Nummer."""
        self.kameras.append(kamera)
        self._melde()
        return len(self.kameras) - 1

    def waehleKamera(self, bild, nummer):
        """Andere Kamera für eines der vier Bilder."""
        if 0 <= nummer < len(self.kameras):
            self._auswahl[bild] = nummer
            self._melde()

    def kameraTaste(self, nummer):
        """Tasten 1 bis 8: Sie gelten für das große Bild, bei vier Bildern für das oben links."""
        self.waehleKamera(0 if self.vier else self.gross, nummer)

    def setzeVier(self, an):
        self.vier = bool(an)
        self._melde()

    def umschalten(self, bild):
        """Doppelklick: dieses Bild groß zeigen oder zurück zu vier Bildern."""
        if self.vier:
            self.gross = bild
        self.setzeVier(not self.vier)

    def bilder(self, auto):
        """Die `Kamerabild`er für diese Lage des Autos."""
        gezeigt = (self.kameras[n] for n in self.gezeigt)
        return tuple(Kamerabild(k.name, k.stellung(auto), k.pfeile) for k in gezeigt)

    # --- Freie Kamera ---
    def ist_frei(self, bild):
        """Lässt sich dieses Bild mit der Maus drehen?"""
        return self.kameras[self.gezeigt[min(bild, len(self.gezeigt) - 1)]] is self._frei

    def drehen(self, dx, dy):
        self._frei.drehen(dx, dy)
        self._melde()

    def zoomen(self, stufen):
        self._frei.zoomen(stufen)
        self._melde()

    # --- Schalter ---
    @property
    def dreht_mit(self):
        return self._draufsicht.dreht_mit

    def setzeDrehtMit(self, an):
        self._draufsicht.dreht_mit = bool(an)
        self._melde()

    def setzeKraefte(self, an):
        self.kraefte = bool(an)
        self._melde()

    def setzeSpur(self, an):
        self.spur = bool(an)
        self._melde()

    def setzeSchwimmwinkel(self, an):
        self.schwimmwinkel = bool(an)
        self._melde()

    def setzeInstrumente(self, an):
        """Tacho und Drehzahl- oder Leistungsanzeige."""
        self.instrumente = bool(an)
        self._melde()

    def setzeBordcomputer(self, an):
        self.bordcomputer = bool(an)
        self._melde()

    def setzeMomentanpolachse(self, an):
        """Rote Linie durch die Momentanpole aller Achsen von Fahrt A."""
        self.momentanpolachse = bool(an)
        self._melde()

    def setzeVerstaerkung(self, faktor):
        """Wanken und Nicken 1- bis 3-fach zeigen."""
        self.verstaerkung = max(1, min(3, int(faktor)))
        self._melde()
