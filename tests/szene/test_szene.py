# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Abnahme A13, A14, A21, A25 bis A28 und A31 ohne Fenster: Bildspeicher, Bilder der 3D-Szene, PNG und Video aus dem
zweiten Prozess, dazu die Lage der 3D-Teile."""
import time
import unittest
from dataclasses import replace

import numpy as np
from PySide6.QtCore import QCoreApplication, QEvent, QObject, QUrl
from PySide6.QtGui import QColor, QGuiApplication, QImage
from PySide6.QtQml import QQmlComponent, QQmlEngine, QQmlExpression

from steuerung import Gestaltung
from szene import Bildprozess, SzenenBruecke
from szene.bildspeicher import Bildspeicher

from ..hilfe import ELEKTRO, NUTZFAHRZEUGE, RAUPE, TRAKTOREN, VERBRENNER, videolaenge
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
        self.st.anzeige.setzeInstrumente(False)
        fein, grob = self.hole(1600, 800, 2.0), self.hole(1600, 800, 1.0)
        mitte = np.s_[200:600, 400:1200]                         # dort steht keine Schrift
        self.assertLess(np.abs(fein[mitte] - grob[mitte]).mean(), 1.0)

    def test_a21_instrumente(self):
        """Instrumente und Bordcomputer liegen im Bild, und zwar nur, wenn sie an sind. Die Bildmitte bleibt frei."""
        anzeige = self.st.anzeige
        self.stand.rechne("B", fahrzeug="SUV BEV")
        self.st.setzeZeit(1.5)
        for vier in (True, False):
            anzeige.setzeVier(vier)
            bilder = {}
            for schalter in ((False, False), (True, False), (False, True), (True, True)):
                anzeige.setzeInstrumente(schalter[0])
                anzeige.setzeBordcomputer(schalter[1])
                bilder[schalter] = self.hole(1400, 900, 1.0)
            leer = bilder.pop((False, False))
            for schalter, bild in bilder.items():
                anders = np.abs(bild - leer).max(axis=2) > 24
                links, rechts = anders[:, :700].mean(), anders[:, 700:].mean()
                self.assertGreater(min(links, rechts), 0.005, (vier, schalter))          # A links und B rechts
                if not vier:
                    self.assertEqual(anders[300:600, 560:840].sum(), 0, schalter)        # dort steht das Auto
            self.assertGreater(np.abs(bilder[True, True] - bilder[True, False]).mean(), 0.5)
        anzeige.setzeVier(True)
        groessen = []
        for an in (True, False):
            anzeige.setzeInstrumente(an)
            anzeige.setzeBordcomputer(an)
            self.st.export.bildSpeichern()
            self.warten(lambda: not self.st.export.laeuft)
            bild = QImage(str(self.stand.dateien("*_Ansicht*.png")[-1])).convertToFormat(QImage.Format.Format_RGB32)
            groessen.append(np.frombuffer(bild.constBits(), np.uint8).reshape(1080, 1920, 4).astype(float))
        self.assertGreater((np.abs(groessen[0] - groessen[1]).max(axis=2) > 24).mean(), 0.01)    # auch in der Datei

    @staticmethod
    def rot(bild):
        """Wo die Farbe der Momentanpolachse zu sehen ist, als Feld (Höhe, Breite)."""
        return np.abs(bild - QColor(Gestaltung.HELL.momentanpolachse).getRgb()[:3]).max(axis=2) < 4

    def test_a26_momentanpolachse_im_bild(self):
        """In jedem Bild außer im Cockpit, nur wenn sie an ist, auch in der PNG-Datei."""
        anzeige = self.st.anzeige
        self.st.setzeZeit(1.5)
        anzeige.waehleKamera(3, anzeige.namen.index("Cockpit"))
        self.assertEqual(self.rot(self.hole(1400, 900, 1.0)).sum(), 0)
        anzeige.setzeMomentanpolachse(True)
        rot = self.rot(self.hole(1400, 900, 1.0))
        rot[:120, 350:700] = False                               # dort steht die Legende
        felder = [rot[zeilen, spalten] for zeilen in (np.s_[:448], np.s_[452:]) for spalten in (np.s_[:698], np.s_[702:])]
        for feld in felder[:3]:
            self.assertGreater(feld.sum(), 100)
        self.assertEqual(felder[3].sum(), 0)
        spalten = np.flatnonzero(felder[2].any(axis=0))          # Seite: ganz im Bild und ohne Lücke
        self.assertTrue(5 < spalten[0] and spalten[-1] < 692, (spalten[0], spalten[-1]))
        self.assertEqual(len(spalten), spalten[-1] - spalten[0] + 1)
        self.st.export.bildSpeichern()
        self.warten(lambda: not self.st.export.laeuft)
        datei = QImage(str(self.stand.dateien("*_Ansicht*.png")[-1])).convertToFormat(QImage.Format.Format_RGBA8888)
        punkte = np.frombuffer(datei.constBits(), np.uint8).reshape(1080, 1920, 4)[:, :, :3].astype(float)
        self.assertGreater(self.rot(punkte[542:, :958]).sum(), 200)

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


class Lage:
    """A25 und A27: Hier entsteht kein Bild. Gefragt wird nur, wo die 3D-Teile von Fahrt A liegen.
    Dreimal, damit die Prüfungen gleichzeitig laufen."""
    FAHRZEUGE, WANKEN = (), 1.5          # so weit neigt sich jedes mindestens, in Grad
    QML = """import QtQuick
        import QtQuick3D
        import Fahrszene
        Node {
            Auto { objectName: "auto"; zustand: szenenBruecke.A; verstaerkung: szenenBruecke.verstaerkung }
            Node { eulerRotation.x: 90; Momentanpolachse { objectName: "achse" } }      // hebt die Umrechnung auf
        }"""

    @classmethod
    def setUpClass(cls):
        cls.app = QGuiApplication.instance() or QGuiApplication(["tests", "-platform", "offscreen"])
        # Meldet die 3D-Formen bei QML an
        from szene import boden, karosserie, nutzfahrzeug, raupenband, spur, traktorform  # noqa: F401
        cls.engine, cls.bruecke = QQmlEngine(), SzenenBruecke()
        cls.bruecke.einrichten(cls.engine)
        cls.bauteil = QQmlComponent(cls.engine)
        cls.bauteil.setData(cls.QML.encode(), QUrl())
        cls.wurzel = cls.bauteil.create()
        assert cls.wurzel is not None, cls.bauteil.errorString()

    @classmethod
    def tearDownClass(cls):
        cls.wurzel.deleteLater()
        QCoreApplication.sendPostedEvents(cls.wurzel, QEvent.Type.DeferredDelete)

    def setUp(self):
        self.stand = Stand(self)

    def frage(self, teil, ausdruck):
        """Wert eines QML-Ausdrucks an diesem Teil."""
        frage = QQmlExpression(self.engine.rootContext(), teil, ausdruck)
        wert = frage.evaluate()
        self.assertFalse(frage.hasError(), frage.error().toString())
        return wert[0] if isinstance(wert, tuple) else wert

    def ort(self, teil, x=0.0, y=0.0, z=0.0):
        """Punkt eines Teils in Fahrzeugkoordinaten in m."""
        p = self.frage(teil, f"mapPositionToScene(Qt.vector3d({x}, {y}, {z}))")
        return np.array([p.x(), p.y(), p.z()])

    def modelle(self, name):
        """Alle 3D-Körper unter diesem Teil."""
        teil = self.wurzel.findChild(QObject, name)
        return [t for t in teil.findChildren(QObject) if t.metaObject().className().startswith("QQuick3DModel")]

    def zeige(self, zustand, **werte):
        """Zeigt Fahrt A am Ursprung. `werte` ersetzt einzelne Werte der Lage."""
        lage = zustand.autos[0]
        neu = list(lage.werte)
        for stelle, wert in {0: 0.0, 1: 0.0, 5: 0.0, **{int(k[1:]): w for k, w in werte.items()}}.items():
            neu[stelle] = wert
        self.bruecke.setzen(replace(zustand, autos=(replace(lage, werte=tuple(neu)), None)))
        QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)      # Teile des vorigen Fahrzeugs sind sonst noch da

    def test_a25_genau_ein_meter(self):
        """Gemessen an den gezeichneten Teilen des stehenden Fahrzeugs."""
        for name in self.FAHRZEUGE:
            self.stand.rechne(manoever="Lenksprung", fahrzeug=name)
            fz = self.stand.st.fahrten.a.fahrzeug
            self.zeige(self.stand.st.takt(0), w2=0.0, w3=0.0, w4=0.0)
            x = []
            for teil in self.modelle("auto"):
                geometrie = teil.property("geometry")
                if geometrie is not None and geometrie.vertexData().size():
                    x += [self.ort(teil, grenze.x())[0] for grenze in (geometrie.boundsMin(), geometrie.boundsMax())]
                elif teil.property("source").toString() == "#Cube" and abs(self.ort(teil)[0]) > 1.5:     # Leuchten
                    x += [self.ort(teil, ecke)[0] for ecke in (-50, 50)]
            rund = [t for t in self.modelle("achse") if t.property("source").toString() == "#Sphere"]
            stangen = [t for t in self.modelle("achse") if t.property("source").toString() == "#Cylinder"]
            punkte = np.array([self.ort(t) for t in rund])
            self.assertAlmostEqual(punkte[0][0] - max(x), 1, delta=1e-3, msg=name)
            self.assertAlmostEqual(min(x) - punkte[-1][0], 1, delta=1e-3, msg=name)
            soll = [(fz.sp_laengs - a.ort, 0, a.wankzentrum) for a in fz.achsen]
            np.testing.assert_allclose(punkte[1:-1], soll, atol=1e-3, err_msg=name)
            for stange, vorn, hinten in zip(stangen, punkte[:-1], punkte[1:], strict=True):     # Qt: Zylinder von -50 bis 50
                np.testing.assert_allclose([self.ort(stange, y=50), self.ort(stange, y=-50)], [vorn, hinten], atol=1e-3)
            self.assertEqual({self.frage(t, "materials[0].baseColor").name() for t in rund + stangen},
                             {Gestaltung.HELL.momentanpolachse})

    def test_a27_der_aufbau_wankt_um_die_achse(self):
        """Ein Punkt des Aufbaus auf der Achse bleibt beim Wanken in der Mitte. Das Auge im Cockpit macht mit."""
        anzeige = self.stand.st.anzeige
        cockpit = next(k for k in anzeige.kameras if k.name == "Cockpit")
        for name in self.FAHRZEUGE:
            lauf = self.stand.rechne(manoever="Stationäre Kreisfahrt", fahrzeug=name)
            fz, auto = lauf.fahrzeug, self.stand.st.wiedergabe.a
            self.stand.st.setzeZeit(0.9 * lauf.dauer)
            self.assertGreater(auto.wank, self.WANKEN, name)
            for verstaerkung in (1, 3):
                anzeige.setzeVerstaerkung(verstaerkung)
                self.zeige(self.stand.st.takt(0))
                aufbau = next(t for t in self.modelle("auto") if t.property("geometry") is not None)
                am_schwerpunkt = self.ort(aufbau, 0, 0, fz.momentanpolachse.hoehe(fz.sp_laengs) - fz.sp_hoehe)
                self.assertLess(abs(am_schwerpunkt[1]), 1e-3, name)
                if verstaerkung == 1:
                    for achse in fz.achsen:
                        p = self.ort(aufbau, fz.sp_laengs - achse.ort, 0, achse.wankzentrum - fz.sp_hoehe)
                        self.assertLess(abs(p[1]), 0.02, (name, achse.ort))
                    hinten, links, hoch = cockpit.auge(fz)
                    auge = self.ort(aufbau, fz.mitte_vor_schwerpunkt + fz.laenge / 2 - hinten, links, hoch - fz.sp_hoehe)
                    s, g = cockpit.stellung(auto), np.radians(auto.gier)
                    dx, dy = s.x - auto.x, s.y - auto.y
                    kamera = [dx * np.cos(g) + dy * np.sin(g), dy * np.cos(g) - dx * np.sin(g), s.z]
                    np.testing.assert_allclose(kamera, auge, atol=0.02, err_msg=name)


class LagePkw(Lage, unittest.TestCase):
    FAHRZEUGE = VERBRENNER + ELEKTRO


class LageZweiAchsen(Lage, unittest.TestCase):
    FAHRZEUGE = NUTZFAHRZEUGE[:5]


class LageMehrAchsen(Lage, unittest.TestCase):
    FAHRZEUGE = NUTZFAHRZEUGE[5:]


class LageTraktoren(Lage, unittest.TestCase):
    """A28 und A31: dazu Räder und Bänder."""
    FAHRZEUGE, WANKEN = TRAKTOREN, 0.5

    def punkte(self, teil):
        """Alle Ecken dieses Netzes in Fahrzeugkoordinaten in m."""
        geometrie = teil.property("geometry")
        ecken = np.frombuffer(bytes(geometrie.vertexData()), np.float32).reshape(-1, geometrie.stride() // 4)[:, :3]
        null, achsen = self.ort(teil), [self.ort(teil, *e) for e in np.eye(3)]
        return null + ecken @ (np.array(achsen) - null)

    def gummi(self, art):
        """Alle Reifen oder Bänder als Punkte in der Szene."""
        netze = [t for t in self.modelle("auto") if type(t.property("geometry")).__name__ == art]
        return [self.punkte(t) for t in netze if t.property("geometry").vertexData().size()]

    def test_a28_reifen_stehen_auf_der_strasse(self):
        """Größe und Spurweite wie in der SPEC. Auch beim Bremsen und mit dreifacher Verstärkung schwebt hinten kein Rad."""
        for name in TRAKTOREN[:-1]:
            self.stand.rechne(manoever="Vollbremsung geradeaus", fahrzeug=name)
            fz = self.stand.st.fahrten.a.fahrzeug
            self.zeige(self.stand.st.takt(0), w2=0.0, w3=0.0, w4=0.0)
            reifen = sorted(self.gummi("Stollenreifen"), key=lambda p: (-round(p[:, 0].mean(), 1), -p[:, 1].mean()))
            self.assertEqual(len(reifen), 4, name)
            for p, (achse, seite) in zip(reifen, ((a, s) for a in fz.achsen for s in (1, -1))):
                self.assertAlmostEqual(np.ptp(p[:, 2]), 2 * achse.radius, delta=0.06, msg=name)       # der Durchmesser
                self.assertAlmostEqual(np.ptp(p[:, 1]), achse.reifenbreite, delta=0.03, msg=name)
                self.assertAlmostEqual(p[:, 1].mean(), seite * achse.spurweite / 2, delta=0.03, msg=name)
                self.assertAlmostEqual(p[:, 0].mean(), fz.sp_laengs - achse.ort, delta=0.03, msg=name)
                self.assertAlmostEqual(p[:, 2].min(), 0, delta=0.06, msg=name)
            for verstaerkung in (1, 3):
                self.stand.st.anzeige.setzeVerstaerkung(verstaerkung)
                self.stand.st.setzeZeit(1.0)
                self.zeige(self.stand.st.takt(0))
                for p in self.gummi("Stollenreifen"):
                    self.assertAlmostEqual(p[:, 2].min(), 0, delta=0.08, msg=(name, verstaerkung))
            self.stand.st.anzeige.setzeVerstaerkung(1)

    def test_a28_band_steht_auf_der_strasse_still(self):
        """Der Traktor fährt 5 cm. Unten bleiben die Stollen an ihrem Ort, oben laufen sie nach vorn."""
        self.stand.rechne(manoever="Vollbremsung geradeaus", fahrzeug=RAUPE)
        fz, zustand, lagen = self.stand.st.fahrten.a.fahrzeug, self.stand.st.takt(0), []
        for weg in (0.0, 0.05):
            auto = replace(zustand.autos[0], baender=(weg, weg))
            self.zeige(replace(zustand, autos=(auto, None)))
            lagen.append(self.gummi("Raupenband"))
        for vorher, nachher, seite in zip(*lagen, (1, -1)):
            self.assertAlmostEqual(vorher[:, 1].mean(), seite * fz.achsen[0].spurweite / 2, delta=0.01)
            self.assertAlmostEqual(np.ptp(vorher[:, 1]), fz.achsen[0].reifenbreite, delta=0.02)
            self.assertAlmostEqual(vorher[:, 2].min(), 0, delta=0.01)
            bewegt, wandert = np.abs(nachher - vorher).max(axis=1) > 1e-4, (nachher - vorher)[:, 0]
            unten = bewegt & (vorher[:, 2] < 0.02) & (np.abs(vorher[:, 0] - fz.sp_laengs + 1.5) < 1)
            self.assertGreater(unten.sum(), 20)
            np.testing.assert_allclose(wandert[unten], -0.05, atol=1e-3)
            self.assertGreater(wandert[bewegt & (vorher[:, 2] > 1.2)].min(), 0)
        self.assertEqual(len(self.gummi("Stollenreifen")), 0)


if __name__ == "__main__":
    unittest.main()
