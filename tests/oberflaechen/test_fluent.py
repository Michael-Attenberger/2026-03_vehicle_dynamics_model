# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Abnahme A4, A7, A18, A20, A24 und A26 im Fenster der Standard-Variante. Öffnet kurz ein Fenster."""
import time
import unittest

from PySide6.QtCore import QCoreApplication, QEvent, QPointF, QRectF, Qt, QTimer, qInstallMessageHandler
from PySide6.QtGui import QKeyEvent

from oberflaechen.fluent import FluentOberflaeche
from szene import Bildprozess

from ..steuerung.stand import Stand


class Fluent(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.meldungen = []
        qInstallMessageHandler(lambda art, ort, text: cls.meldungen.append(text))
        cls.prozess = Bildprozess()
        cls.stand = Stand(cls, cls.prozess)
        cls.st = cls.stand.st
        cls.oberflaeche = FluentOberflaeche(cls.st, cls.prozess)
        cls.fenster = cls.oberflaeche.fenster
        # Verdeckte Fenster bekommen vom Betriebssystem keine Bilder, deshalb bleibt es vorn
        cls.fenster.setFlag(Qt.WindowType.WindowStaysOnTopHint)

    @classmethod
    def addCleanup(cls, tun, *werte):
        """`Stand` räumt erst nach der ganzen Klasse auf."""
        cls.addClassCleanup(tun, *werte)

    @classmethod
    def tearDownClass(cls):
        cls.st.aufraeumen()
        cls.fenster = None
        QTimer.singleShot(0, cls.oberflaeche.beenden)
        cls.oberflaeche.starten()                                # räumt auf und kehrt sofort zurück
        cls.prozess.beenden()
        qInstallMessageHandler(None)

    def laufen(self, bedingung=None, hoechstens=40.0):
        """Lässt das Fenster laufen, bis die Bedingung gilt. Ohne Bedingung 0,15 s."""
        anfang = time.time()
        while time.time() - anfang < (hoechstens if bedingung else 0.15):
            QCoreApplication.processEvents()
            if bedingung and bedingung():
                return
            time.sleep(0.001)
        if bedingung:
            sicht = "" if self.fenster.isExposed() else "Das Fenster ist verdeckt oder minimiert. "
            self.fail(f"Zeit abgelaufen. {sicht}{self.st.meldung}")

    def elemente(self, art):
        """Alle sichtbaren Elemente dieser Art, zum Beispiel "Ansicht"."""
        offen, alle = [self.fenster.contentItem()], []
        while offen:
            element = offen.pop()
            offen += element.childItems()
            if element.metaObject().className().startswith(art) and element.isVisible():
                alle.append(element)
        return alle

    def taste(self, taste, unten=True):
        art = QEvent.Type.KeyPress if unten else QEvent.Type.KeyRelease
        QCoreApplication.sendEvent(self.fenster, QKeyEvent(art, taste, Qt.KeyboardModifier.NoModifier))

    def halte(self, taste, bedingung):
        """Hält die Taste, bis die Bedingung gilt. Schiebt sich das Fenster einer anderen Prüfung davor, lässt das Programm
        alle Tasten los. Deshalb wird immer wieder gedrückt."""
        self.laufen(lambda: self.taste(taste) or bedingung())

    def kurztaste(self, name):
        """Löst das `Shortcut` dieser Taste aus. Mit echten Tasten ginge das nur, solange kein anderes Fenster vorn ist."""
        frage = QKeyEvent(QEvent.Type.ShortcutOverride, Qt.Key[f"Key_{name}"], Qt.KeyboardModifier.NoModifier)
        frage.ignore()
        QCoreApplication.sendEvent(self.fenster, frage)
        self.assertFalse(frage.isAccepted(), name)               # sonst bekäme das Shortcut die Taste nie
        kuerzel, = [k for e in self.elemente("Main_") + self.elemente("QQuickItem") for k in e.children()
                    if k.metaObject().className() == "QQuickShortcut" and k.property("sequence") == name]
        kuerzel.activated.emit()
        self.laufen()

    def rechne(self, welche):
        self.st.berechne(welche)
        self.laufen(lambda: not self.st.beschaeftigt)
        self.assertFalse(self.st.fehler, self.st.meldung)

    def test_bilder_und_wiedergabe(self):
        st = self.st
        self.stand.manoever("Doppelter Spurwechsel")
        self.rechne("A")
        self.laufen(lambda: st.wiedergabe.zeit > 1)              # beim ersten Mal lädt die Grafik noch
        for versuch in range(5):                                 # unter Last dauern Bilder über 50 ms, dann bremst `bild`
            st.wiedergabe.setzeZeit(1)
            uhr = time.time()
            self.laufen(lambda: time.time() > uhr + 1)
            gespielt, vergangen = st.wiedergabe.zeit - 1, time.time() - uhr
            if abs(gespielt - vergangen) < 0.15:
                break
        self.assertAlmostEqual(gespielt, vergangen, delta=0.15)
        self.assertEqual(len(self.elemente("Ansicht_")), 4)
        st.anzeige.setzeVier(False)
        self.laufen()
        self.assertEqual(len(self.elemente("Ansicht_")), 1)
        st.anzeige.setzeVier(True)
        st.export.bildSpeichern()
        self.laufen(lambda: not st.beschaeftigt)
        self.assertTrue(self.stand.dateien("*_Ansicht.png"), st.meldung)

    def test_freies_fahren(self):
        st = self.st
        self.stand.manoever("Freies Fahren")
        st.hauptknopf()
        self.halte(Qt.Key.Key_Up, lambda: st.wiedergabe.a.lage.werte[7] > 10)
        self.halte(Qt.Key.Key_A, lambda: st.wiedergabe.a.lage.werte[6] > 1)
        self.taste(Qt.Key.Key_A, False)
        self.laufen(lambda: abs(st.wiedergabe.a.lage.werte[6]) < 0.5)
        for taste, schalter in (("B", "bordcomputer"), ("M", "momentanpolachse")):
            vorher = getattr(st.anzeige, schalter)
            for an in (not vorher, vorher):
                self.kurztaste(taste)
                self.assertEqual((getattr(st.anzeige, schalter), st.live.laeuft), (an, True))
        self.taste(Qt.Key.Key_Escape)
        self.assertFalse(st.live.laeuft)
        self.rechne("B")
        self.assertIsNotNone(st.fahrten.b)

    def schalte(self, text):
        """Schalter mit dieser Beschriftung betätigen, wie mit der Maus."""
        schalter, = [e for e in self.elemente("Schalter_") if e.property("text") == text]
        an = not schalter.property("an")
        schalter.geschaltet.emit(an)
        self.laufen()
        self.assertEqual(schalter.property("an"), an, text)

    def test_a20_instrumente(self):
        anzeige = self.st.anzeige
        self.stand.manoever("Doppelter Spurwechsel")
        self.rechne("A")
        self.st.fahrten.entferneB()
        self.laufen(lambda: len(self.elemente("Instrumente_")) == 1)
        self.assertEqual(len(self.elemente("Bordcomputer_")), 0)
        self.schalte("Instrumente")
        self.schalte("Bordcomputer")
        self.assertEqual((anzeige.instrumente, anzeige.bordcomputer), (False, True))
        self.assertEqual((len(self.elemente("Instrumente_")), len(self.elemente("Bordcomputer_"))), (0, 1))
        self.kurztaste("I")
        self.kurztaste("B")
        self.assertEqual((anzeige.instrumente, anzeige.bordcomputer), (True, False))
        self.assertEqual((len(self.elemente("Instrumente_")), len(self.elemente("Bordcomputer_"))), (1, 0))

    def flaechen(self):
        """Name und Fläche aller Teile, die über den 3D-Bildern liegen."""
        offen, gefunden = [e for e in self.elemente("Bildwand_")], []
        while offen:
            e = offen.pop()
            if e.isVisible() and e.opacity():
                name = e.objectName() or e.metaObject().className()
                if name == "legende" or "Schild" in name or name.startswith(("Instrumente_", "Bordcomputer_", "Auswahl_")):
                    gefunden.append((name, QRectF(e.mapToScene(QPointF(0, 0)), e.size()).adjusted(1, 1, -1, -1)))
                else:
                    offen += e.childItems()
        return gefunden

    def test_a26_momentanpolachse(self):
        """Schalter und Taste wirken sofort. Die Legende überdeckt nichts, auch nicht im kleinsten Fenster."""
        anzeige, groesse = self.st.anzeige, self.fenster.size()
        self.stand.manoever("Doppelter Spurwechsel")
        self.rechne("A")
        ebenen = len(self.elemente("QQuick3DViewport"))
        self.assertFalse(anzeige.momentanpolachse)
        self.schalte("Momentanpolachse")
        self.assertTrue(anzeige.momentanpolachse)
        self.assertEqual(len(self.elemente("QQuick3DViewport")), ebenen + 4)        # eine Ebene mehr je Bild
        anzeige.setzeVerstaerkung(3)
        anzeige.setzeBordcomputer(True)
        for breite, hoehe in ((1100, 700), (1440, 820)):
            self.fenster.resize(breite, hoehe)
            for vier in (True, False):
                anzeige.setzeVier(vier)
                self.laufen()
                self.laufen()
                teile = self.flaechen()
                self.assertLessEqual({"legende", "Instrumente", "Bordcomputer"}, {name.split("_")[0] for name, _ in teile})
                for i, (name, flaeche) in enumerate(teile):
                    for anderer, zweite in teile[i + 1:]:
                        self.assertFalse(flaeche.intersects(zweite), (breite, vier, name, anderer))
        self.fenster.resize(groesse)
        anzeige.setzeVier(True)
        anzeige.setzeVerstaerkung(1)
        anzeige.setzeBordcomputer(False)
        self.kurztaste("M")
        self.assertFalse(anzeige.momentanpolachse)
        self.assertEqual(len(self.elemente("QQuick3DViewport")), ebenen)

    def test_rekuperation_nur_bei_elektroautos(self):
        einstellungen = self.st.einstellungen
        knopf, = [e for e in self.elemente("Knopf_") if e.property("text") == "Fahrzeugdaten ändern …"]
        knopf.clicked.emit()
        for fahrzeug, anzahl in (("Limousine", 0), ("Limousine BEV", 1), ("Limousine", 0)):
            einstellungen.setzeFahrzeug(fahrzeug)
            self.laufen()
            felder = [e for e in self.elemente("Zahlenfeld_") if e.property("modelData")["schluessel"] == "rekuperation"]
            self.assertEqual(len(felder), anzahl, fahrzeug)
            if felder:
                felder[0].eingabe.emit("1,5")
                self.laufen()
                self.assertEqual((einstellungen.regler["rekuperation"], felder[0].property("wert")), (1.5, 1.5))
        knopf.clicked.emit()

    def test_a24_fahrzeugarten(self):
        einstellungen = self.st.einstellungen
        self.stand.manoever("Vollbremsung geradeaus")
        knopf, = [e for e in self.elemente("Knopf_") if e.property("text") == "Fahrzeugdaten ändern …"]
        knopf.clicked.emit()
        felder = lambda: {e.property("modelData")["schluessel"]: e for e in self.elemente("Zahlenfeld_")}
        for name, masse, tempo, waehlbar in (
                ("Lkw 8x8 32 t", (16000, 32000), 90, False), ("Kleintransporter 3,5 t", (2200, 3500), 160, True),
                ("SUV", (800, 3000), 200, True), ("Lkw 6x2 26 t", (10500, 26000), 90, False)):
            einstellungen.setzeFahrzeug(name)
            self.laufen()
            daten = {k: e.property("modelData") for k, e in felder().items()}
            self.assertEqual(tuple(daten["masse"][k] for k in ("min", "max")), masse, name)
            self.assertEqual(daten["tempo"]["max"], tempo, name)
            antriebsart = [e for e in self.elemente("QQuickText") if e.property("text") == "Antriebsart"]
            self.assertEqual(len(antriebsart), waehlbar, name)
        felder()["masse"].eingabe.emit("12000")
        self.laufen()
        self.assertEqual(einstellungen.regler["masse"], 12000)
        knopf.clicked.emit()
        self.rechne("A")
        einstellungen.setzeFahrzeug("Kleinwagen")
        self.rechne("B")
        self.assertEqual([len(auto.raeder) for auto in self.st.takt(0).autos], [6, 4])
        listen = [e for e in self.elemente("Auswahl_") if e.property("textRole") == "text"]
        self.assertEqual([len(liste.property("model").toVariant() if hasattr(liste.property("model"), "toVariant")
                              else liste.property("model")) for liste in listen], [17] * len(listen))
        self.assertGreater(len(listen), 0)
        self.stand.manoever("Doppelter Spurwechsel")
        einstellungen.setzeFahrzeug("Limousine")

    def test_a30_traktoren(self):
        """Regler, Bereiche und der Schalter für das ABS passen zu Pkw, Lkw, Traktor und Raupentraktor."""
        einstellungen = self.st.einstellungen
        self.stand.manoever("Vollbremsung geradeaus")
        knopf, = [e for e in self.elemente("Knopf_") if e.property("text") == "Fahrzeugdaten ändern …"]
        knopf.clicked.emit()
        for name, masse, tempo, entfallen, abs_an in (
                ("Fendt 500 Vario (516)", (6850, 11750), 50, {"feder_h", "daempf_h", "stabi_h"}, False),
                ("Lkw 13 t", (6300, 13000), 90, set(), True),
                ("Fendt 1100 Vario MT (1167)", (18805, 27000), 40, {"feder_h", "daempf_h", "stabi_h", "stabi_v"}, False),
                ("SUV", (800, 3000), 200, set(), True)):
            einstellungen.setzeFahrzeug(name)
            self.laufen()
            daten = {e.property("modelData")["schluessel"]: e.property("modelData") for e in self.elemente("Zahlenfeld_")}
            self.assertEqual(tuple(daten["masse"][k] for k in ("min", "max")), masse, name)
            self.assertEqual(daten["tempo"]["max"], tempo, name)
            self.assertEqual({"feder_h", "daempf_h", "stabi_h", "stabi_v"} - set(daten), entfallen, name)
            schalter, = [e for e in self.elemente("Schalter_") if e.property("text") == "ABS"]
            self.assertEqual(schalter.property("an"), abs_an, name)
        knopf.clicked.emit()
        einstellungen.setzeFahrzeug("Fendt 1100 Vario MT (1167)")
        for belag, zeit, text in (("trocken", 1.7, "Ohne Last: 3L, 3R, 4L, 4R"), ("Schnee", 2.5, "Band blockiert: links und rechts")):
            for seite in ("links", "rechts"):
                einstellungen.setzeFahrbahn(seite, belag)
            self.rechne("A")
            self.st.wiedergabe.anhalten()
            self.st.setzeZeit(zeit)
            self.laufen()
            self.assertIn(text, [e.property("text") for e in self.elemente("Schild_")])
        for seite in ("links", "rechts"):
            einstellungen.setzeFahrbahn(seite, "trocken")
        self.stand.manoever("Doppelter Spurwechsel")
        self.rechne("A")
        einstellungen.setzeFahrzeug("Kleinwagen")
        self.st.berechne("B")
        self.assertTrue(self.st.fehler)
        self.assertIn("verschieden lang", self.st.meldung)
        einstellungen.setzeFahrzeug("Fendt 200 Vario (211)")
        self.rechne("B")
        self.assertEqual([len(auto.raeder) for auto in self.st.takt(0).autos], [8, 4])
        einstellungen.setzeFahrzeug("Limousine")

    def test_keine_meldungen_von_qml(self):
        self.laufen()
        self.assertEqual([m for m in self.meldungen if ".qml" in m], [])


if __name__ == "__main__":
    unittest.main()
