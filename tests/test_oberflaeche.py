"""Abnahme der Oberfläche: A1 bis A4, A7, A8, A12, A13, A15 und A18. Öffnet kurz ein Fenster."""
import struct
import tempfile
import time
import unittest
from pathlib import Path

import numpy as np
from PySide6.QtCore import QCoreApplication, QEvent, Qt, QUrl, qInstallMessageHandler
from PySide6.QtGui import QImage, QKeyEvent

import main
from modell.simulation import SP
from oberflaeche import diagramme, kamera
from oberflaeche.steuerung import Steuerung

from .hilfe import FAHRZEUGE


class Kameras(unittest.TestCase):
    def test_a1_bis_a3(self):
        fz = FAHRZEUGE["Limousine"]
        ruhig = kamera.stellungen(5, 2, 0, 0, 0, 30, 0.5, fz, (0, -12))
        geneigt = kamera.stellungen(5, 2, 0, 4, 3, 30, 0.5, fz, (0, -12))
        self.assertEqual(len(ruhig), 8)
        for n in (kamera.VERFOLGER, kamera.DRAUFSICHT, kamera.SEITE, kamera.FRONT, kamera.HECK, kamera.RAND):
            self.assertEqual(ruhig[n], geneigt[n])          # neigen sich nicht mit
        self.assertAlmostEqual(geneigt[kamera.COCKPIT][5], 4)               # Horizont kippt mit
        self.assertAlmostEqual(geneigt[kamera.COCKPIT][4], ruhig[kamera.COCKPIT][4] - 3)
        self.assertEqual(ruhig[kamera.DRAUFSICHT][3], 90)
        self.assertEqual(kamera.stellungen(5, 2, 0, 0, 0, 30, 0.5, fz, (0, -12), True)[kamera.DRAUFSICHT][3], 30)


class Diagrammdaten(unittest.TestCase):
    def test_spitzen_bleiben(self):
        x = np.arange(9000.0)
        y = np.zeros(9000)
        y[4321], y[8999] = 7, -3
        a, b = diagramme.verdichten(x, y)
        self.assertLess(len(a), 1500)
        self.assertEqual((b.max(), b.min(), a[0], a[-1]), (7, -3, 0, 8999))

    def test_achse(self):
        self.assertEqual(diagramme.achse(-8.5, 7.8), (-10, 10, 5))
        self.assertEqual(diagramme.achse(0, 0)[2], 0.25)


class Fenster(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.meldungen = []
        qInstallMessageHandler(lambda art, ort, text: cls.meldungen.append(text))
        cls.temp = tempfile.TemporaryDirectory()
        cls.ordner = Path(cls.temp.name)
        cls.app, cls.engine, cls.st = main.erzeuge(Steuerung(cls.ordner, cls.ordner / "eigene.json"))
        cls.fenster = cls.engine.rootObjects()[0]
        # Verdeckte Fenster bekommen vom Betriebssystem keine Bilder, deshalb bleibt es vorn
        cls.fenster.setFlag(Qt.WindowType.WindowStaysOnTopHint)
        cls.warten(lambda: not cls.st.rechnet)

    @classmethod
    def tearDownClass(cls):
        cls.st.aufraeumen()
        cls.app.removeEventFilter(cls.st)
        cls.fenster.close()
        del cls.fenster, cls.engine
        qInstallMessageHandler(None)
        cls.temp.cleanup()

    @classmethod
    def warten(cls, bedingung=None, hoechstens=40.0):
        """Lässt das Fenster laufen, bis die Bedingung gilt. Eine Zahl wartet so viele Sekunden."""
        ende = time.time() + (bedingung if isinstance(bedingung, float) else hoechstens)
        while time.time() < ende:
            QCoreApplication.processEvents()
            if callable(bedingung) and bedingung():
                return
            time.sleep(0.001)
        if callable(bedingung):
            sicht = "" if cls.fenster.isExposed() else "Das Fenster ist verdeckt oder minimiert. "
            raise AssertionError(f"Zeit abgelaufen. {sicht}{cls.st.meldung}")

    def rechne(self, welche="A", manoever=None, links="trocken", rechts=None, fahrzeug="Limousine", **parameter):
        st = self.st
        st.setzeFahrzeug(fahrzeug)
        st.setzeFahrbahn("links", links)
        st.setzeFahrbahn("rechts", rechts or links)
        if manoever is not None:
            st.setzeManoever(manoever)
        for k, w in parameter.items():
            self.assertTrue(st.setzeParameter(k, str(w)), st.meldung)
        st.berechne(welche)
        self.warten(lambda: not st.rechnet)
        self.assertFalse(st.fehler, st.meldung)
        if st.spielt:
            st.umschalten()

    def elemente(self, art=""):
        """Alle Elemente des Fensters im sichtbaren Baum, auf Wunsch nur eine Art, zum Beispiel "Ansicht"."""
        offen, alle = [self.fenster.contentItem()], []
        while offen:
            x = offen.pop()
            offen += x.childItems()
            if x.metaObject().className().startswith(art):
                alle.append(x)
        return alle

    def taste(self, taste, unten):
        art = QEvent.Type.KeyPress if unten else QEvent.Type.KeyRelease
        QCoreApplication.sendEvent(self.fenster, QKeyEvent(art, taste, Qt.KeyboardModifier.NoModifier))

    def test_a4_ein_oder_vier_bilder(self):
        self.rechne(manoever=2)
        ansichten = self.elemente("Ansicht_")
        self.assertEqual(len(ansichten), 4)
        self.fenster.setProperty("vier", False)
        self.warten(0.2)
        self.assertEqual(sum(a.property("visible") for a in ansichten), 1)
        self.fenster.setProperty("vier", True)
        self.warten(0.2)
        self.assertEqual(sum(a.property("visible") for a in ansichten), 4)

    def test_a7_wiedergabe(self):
        self.rechne(manoever=2)
        st = self.st
        st.setzeZeit(2.0)
        st.einzelbild(1)
        self.assertAlmostEqual(st.zeit, 2 + 1 / 30)
        st.setzeTempo(0.5)
        st.umschalten()
        t, uhr = st.zeit, time.time()
        self.warten(1.0)
        self.assertAlmostEqual((st.zeit - t) / (time.time() - uhr), 0.5, delta=0.1)
        st.umschalten()
        stehen = st.zeit
        self.warten(0.1)
        self.assertEqual(st.zeit, stehen)
        st.setzeTempo(1.0)
        # Anzeige und Messwerte gehören zum selben Zeitpunkt
        st.setzeZeit(3.0)
        self.assertAlmostEqual(st.autoA.werte[0], st.autoA.lauf.daten[300, SP["x"]])
        self.assertAlmostEqual(st.autoA.raeder[0][4], st.autoA.lauf.daten[300, SP["last_VL"]])      # A6

    def test_a8_vergleich(self):
        self.rechne(manoever=3)
        self.rechne("B", links="nass")
        a, b = self.st.autoA.lauf, self.st.autoB.lauf
        self.assertGreater(b.bremsweg, a.bremsweg)
        self.assertTrue(self.st.autoB.da)
        self.st.setzeManoever(0)
        self.st.berechne("B")
        self.assertIn("dasselbe Manöver", self.st.meldung)

    def test_a12_laden(self):
        self.rechne(manoever=4, links="nass", fahrzeug="SUV", tempo=70)
        self.st.speichereCsv()
        self.assertFalse(self.st.fehler, self.st.meldung)
        daten = self.st.autoA.lauf.daten
        datei = max(self.ordner.glob("*Kurvenbremsung*.json"))
        self.rechne(manoever=2)
        self.st.ladeFahrt(QUrl.fromLocalFile(str(datei)))
        self.warten(lambda: not self.st.rechnet)
        np.testing.assert_array_equal(daten, self.st.autoA.lauf.daten)
        self.assertEqual((self.st.fahrzeug, self.st.links, self.st.manoever), ("SUV", "nass", "kurve"))

    def test_a13_video_und_bild(self):
        self.rechne(manoever=2, tempo=70)
        dauer = self.st.dauer
        self.st.setzeZeit(1.0)
        self.st.videoStarten()
        self.warten(lambda: not self.st.exportiert)
        self.assertFalse(self.st.fehler, self.st.meldung)
        roh = max(self.ordner.glob("*.mp4")).read_bytes()
        i = roh.index(b"mvhd") + 4
        teiler, laenge = struct.unpack(">II", roh[i + 12:i + 20]) if roh[i] == 0 else struct.unpack(">IQ", roh[i + 20:i + 32])
        self.assertAlmostEqual(laenge / teiler, dauer, delta=0.1)
        self.assertEqual(self.st.zeit, 1.0)
        # Abbrechen lässt keine halbe Datei zurück
        vorher = set(self.ordner.glob("*.mp4"))
        self.st.videoStarten()
        self.warten(lambda: self.st.exportAnteil > 0.2)
        self.st.videoAbbrechen()
        self.warten(0.6)
        self.assertEqual(set(self.ordner.glob("*.mp4")), vorher)
        for was, groesse in (("Ansicht", (1920, 1080)), ("Diagramme", (2000, 1280))):
            self.st.bildSpeichern(was)
            self.warten(lambda: self.st._png_pfad is None)
            bild = QImage(str(max(self.ordner.glob(f"*_{was}*.png"))))
            self.assertEqual((bild.width(), bild.height()), groesse)

    def test_a15_ungueltige_eingaben(self):
        st = self.st
        st.setzeFahrzeug("Limousine")
        for text in ("100", "abc", "", "nan", "1e9"):
            self.assertFalse(st.setzeRegler("masse", text))
            self.assertIn("800 bis 3000 kg", st.meldung)
            self.assertEqual(st.reglerWerte["masse"], 1600)
        self.assertTrue(st.setzeRegler("sp_hoehe", "0,60"))
        self.assertEqual(st.reglerWerte["sp_hoehe"], 0.6)
        st.ausgangswerteSetzen()
        self.assertEqual(st.reglerWerte["sp_hoehe"], 0.55)

    def test_a18_eigenes_fahrzeug_und_freie_fahrt(self):
        st = self.st
        st.setzeFahrzeug("Limousine")
        st.setzeRegler("masse", "2000")
        st.speichereFahrzeug("Limousine")
        self.assertTrue(st.fehler)                              # vergebener Name
        st.speichereFahrzeug("Beladen")
        st.setzeFahrzeug("SUV")
        st.setzeFahrzeug("Beladen")
        self.assertEqual(st.reglerWerte["masse"], 2000)
        st.setzeManoever(5)
        st.berechne("A")
        self.assertTrue(st.live)
        self.taste(Qt.Key.Key_Up, True)
        self.warten(1.5)
        self.taste(Qt.Key.Key_A, True)
        self.warten(0.5)
        self.assertGreater(st.autoA.werte[7], 10)               # fährt
        self.assertGreater(st.autoA.werte[6], 1)                # lenkt nach links
        self.taste(Qt.Key.Key_R, True)
        self.warten(0.1)
        self.assertLess(st.autoA.werte[0], 1)                   # zurückgesetzt
        self.taste(Qt.Key.Key_A, False)
        self.warten(0.6)
        self.assertGreater(st.autoA.werte[7], 2)                # die gehaltene Gastaste gilt weiter
        self.taste(Qt.Key.Key_Escape, True)
        self.assertFalse(st.live)
        eingaben = st.autoA.lauf.auftrag.eingaben
        self.rechne("B", fahrzeug="Kleinwagen")
        self.assertEqual(st.autoB.lauf.auftrag.eingaben, eingaben)
        d1 = self.elemente("Diagramm_")[0]
        d1.setProperty("groesse", "Reibungskreis")
        self.fenster.setProperty("verstaerkung", 3)
        self.warten(0.2)
        schilder = [x.property("text") for x in self.elemente() if x.property("visible")]
        self.assertIn("Neigung 3-fach verstärkt", schilder)
        self.fenster.setProperty("verstaerkung", 1)
        d1.setProperty("groesse", "Querbeschleunigung")

    def test_zz_keine_warnungen(self):
        """Läuft zuletzt: Die Oberfläche darf keine Fehler gemeldet haben."""
        self.assertEqual([m for m in self.meldungen if ".qml" in m or "Error" in m], [])


if __name__ == "__main__":
    unittest.main()
