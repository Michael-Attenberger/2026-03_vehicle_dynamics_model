"""Abnahme A13 und A14 ohne Fenster: Bildspeicher, Bilder der 3D-Szene, PNG und Video aus dem zweiten Prozess."""
import time
import unittest

import numpy as np
from PySide6.QtGui import QImage

from szene import Bildprozess
from szene.bildspeicher import Bildspeicher

from ..hilfe import videolaenge
from ..steuerung.stand import Stand


class Speicher(unittest.TestCase):
    def test_bilder_wandern_unveraendert(self):
        hier = Bildspeicher()
        self.addCleanup(hier.schliessen)
        dort = Bildspeicher(hier.name)
        self.addCleanup(dort.schliessen)
        self.assertIsNone(hier.neuestes())
        for n in range(1, 6):
            punkte = bytes([n]) * (40 * 20 * 4)
            dort.ablegen(40, 20, punkte)
            bild = hier.neuestes()
            self.assertEqual((bild.nummer, bild.breite, bild.hoehe, bytes(bild.punkte)), (n, 40, 20, punkte))
            self.assertIs(hier.neuestes(), bild)
        dort.melde_erledigt(7)
        self.assertEqual(hier.erledigt, 7)
        self.assertEqual(Bildspeicher.passend(7680, 4320), Bildspeicher.GROESSTES)


class MitBildprozess(unittest.TestCase):
    """Ein zweiter Prozess für alle Prüfungen, sein Start dauert am längsten."""

    @classmethod
    def setUpClass(cls):
        cls.prozess = Bildprozess()

    @classmethod
    def tearDownClass(cls):
        cls.prozess.beenden()

    def setUp(self):
        self.stand = Stand(self, self.prozess)
        self.st = self.stand.st
        self.stand.rechne(manoever="Doppelter Spurwechsel", tempo=70)

    def warten(self, bedingung, hoechstens=40.0):
        ende = time.time() + hoechstens
        while not bedingung():
            self.assertLess(time.time(), ende, "Zeit abgelaufen. " + self.st.meldung)
            self.st.takt(0.016)
            time.sleep(0.002)

    def hole(self, breite, hoehe, teiler, anzahl=4):
        """Das Bild nach `anzahl` neuen Bildern, als Feld (Höhe, Breite, 3)."""
        self.prozess.groesse(breite, hoehe, teiler)
        letztes = None
        for _ in range(anzahl):
            bild = self.prozess.neuestes()
            nummer = bild.nummer if bild else 0
            self.st.anzeige.drehen(0, 0)                         # neuer Zustand, gleiches Aussehen
            self.prozess.zeigen(self.st.takt(0))
            self.warten(lambda: (b := self.prozess.neuestes()) is not None and b.nummer > nummer)
            letztes = self.prozess.neuestes()
        self.assertEqual((letztes.breite, letztes.hoehe), (breite, hoehe))
        return np.frombuffer(bytes(letztes.punkte), np.uint8).reshape(hoehe, breite, 4)[:, :, :3].astype(float)

    def test_bild_ist_scharf_in_voller_aufloesung(self):
        """Doppelte Auflösung muss mehr Einzelheiten zeigen und darf nicht nur vergrößert sein."""
        self.st.setzeZeit(2.4)
        self.st.anzeige.waehleKamera(0, 2)                       # Draufsicht, groß
        self.st.anzeige.setzeVier(False)
        fein, grob = self.hole(1600, 800, 2.0), self.hole(1600, 800, 1.0)
        mitte = np.s_[200:600, 400:1200]                         # dort steht keine Schrift
        self.assertLess(np.abs(fein[mitte] - grob[mitte]).mean(), 1.0)

    def test_a14_png(self):
        self.st.setzeZeit(2.0)
        for was, groesse in (("Ansicht", (1920, 1080)), ("Diagramme", (2000, 1280))):
            self.st.export.bildSpeichern(was, ("Querbeschleunigung", "Radlasten"))
            self.warten(lambda: not self.st.export.laeuft)
            self.assertFalse(self.st.fehler, self.st.meldung)
            bild = QImage(str(self.stand.dateien(f"*_{was}.png")[0]))
            self.assertEqual((bild.width(), bild.height()), groesse)
            self.assertGreater(len({bild.pixel(x, y) for x in range(0, 1900, 40) for y in range(0, 1000, 40)}), 3)

    def test_a13_video(self):
        self.st.setzeZeit(1.0)
        self.st.export.videoStarten()
        self.warten(lambda: not self.st.export.laeuft)
        self.assertFalse(self.st.fehler, self.st.meldung)
        video, = self.stand.dateien("*.mp4")
        self.assertAlmostEqual(videolaenge(video), self.st.wiedergabe.dauer, delta=0.1)
        self.assertEqual(self.st.wiedergabe.zeit, 1.0)
        # Abbrechen lässt keine halbe Datei zurück
        self.st.export.videoStarten()
        self.warten(lambda: self.st.export.anteil > 0.2)
        self.assertEqual(len(self.stand.dateien("*.mp4")), 2)
        self.st.export.abbrechen()
        self.warten(lambda: self.stand.dateien("*.mp4") == [video], 5)
        # Danach geht das nächste Bild wieder
        self.st.export.bildSpeichern()
        self.warten(lambda: not self.st.export.laeuft)
        self.assertFalse(self.st.fehler, self.st.meldung)


if __name__ == "__main__":
    unittest.main()
