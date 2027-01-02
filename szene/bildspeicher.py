# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Bildspeicher: gemeinsamer Speicher für fertige Bilder zwischen zwei Prozessen."""
from multiprocessing import shared_memory

from steuerung import Bild


class Bildspeicher:
    """Drei Plätze im Wechsel. So ist nie ein halb geschriebenes Bild zu sehen, und niemand muss warten.

    Aufbau: 8 Zahlen zu je 8 Byte (Nummer, Platz, erledigte Zustände), je Platz Breite und Höhe, danach die drei Bilder."""
    PLAETZE, KOPF = 3, 128
    GROESSTES = (3840, 2160)
    _NUMMER, _PLATZ, _ERLEDIGT, _MASSE = 0, 1, 2, 4

    def __init__(self, name=None):
        """Ohne Namen entsteht ein neuer Speicher, mit Namen wird ein vorhandener benutzt."""
        self._platz = self.GROESSTES[0] * self.GROESSTES[1] * 4
        self._eigen = name is None
        if self._eigen:
            self._speicher = shared_memory.SharedMemory(create=True, size=self.KOPF + self.PLAETZE * self._platz)
        else:
            self._speicher = shared_memory.SharedMemory(name=name, track=False)
        self._kopf = self._speicher.buf[:self.KOPF].cast("q")
        if self._eigen:
            self._kopf[:] = memoryview(bytes(self.KOPF)).cast("q")
        self._gezeigt = None                 # das zuletzt herausgegebene Bild

    @property
    def name(self):
        return self._speicher.name

    @property
    def erledigt(self):
        """So viele Zustände hat der Zeichner schon abgeholt."""
        return self._kopf[self._ERLEDIGT]

    def melde_erledigt(self, anzahl):
        self._kopf[self._ERLEDIGT] = anzahl

    @classmethod
    def passend(cls, breite, hoehe):
        """Größe, die sicher in einen Platz passt. Das Seitenverhältnis bleibt."""
        faktor = min(1.0, cls.GROESSTES[0] / max(1, breite), cls.GROESSTES[1] / max(1, hoehe))
        return max(2, int(breite * faktor)), max(2, int(hoehe * faktor))

    def ablegen(self, breite, hoehe, punkte):
        """Legt ein Bild auf den nächsten Platz und gibt es erst dann frei."""
        nummer = self._kopf[self._NUMMER] + 1
        platz = nummer % self.PLAETZE
        anfang = self.KOPF + platz * self._platz
        self._speicher.buf[anfang:anfang + len(punkte)] = punkte
        self._kopf[self._MASSE + 2 * platz], self._kopf[self._MASSE + 2 * platz + 1] = breite, hoehe
        self._kopf[self._PLATZ] = platz
        self._kopf[self._NUMMER] = nummer

    def neuestes(self):
        """Das letzte fertige `Bild` oder None. Es gilt nur bis zum nächsten Bild, danach wird sein Platz neu beschrieben."""
        nummer = self._kopf[self._NUMMER]
        if nummer == 0 or (self._gezeigt and self._gezeigt.nummer == nummer):
            return self._gezeigt
        self._vergessen()
        platz = nummer % self.PLAETZE
        breite, hoehe = self._kopf[self._MASSE + 2 * platz], self._kopf[self._MASSE + 2 * platz + 1]
        anfang = self.KOPF + platz * self._platz
        self._gezeigt = Bild(nummer, breite, hoehe, self._speicher.buf[anfang:anfang + breite * hoehe * 4])
        return self._gezeigt

    def _vergessen(self):
        bild, self._gezeigt = self._gezeigt, None
        if bild is not None:
            bild.punkte.release()

    def schliessen(self):
        """Gibt den Speicher frei. Wer ihn angelegt hat, löscht ihn auch."""
        if self._speicher is None:
            return
        self._vergessen()
        speicher, self._speicher = self._speicher, None
        self._kopf.release()
        speicher.close()
        if self._eigen:
            speicher.unlink()
