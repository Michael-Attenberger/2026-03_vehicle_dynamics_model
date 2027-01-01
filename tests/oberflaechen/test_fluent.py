"""Abnahme A4, A7, A18 und A20 im Fenster der Standard-Variante. Öffnet kurz ein Fenster."""
import time
import unittest

from PySide6.QtCore import QCoreApplication, QEvent, Qt, QTimer, qInstallMessageHandler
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
        zeit, uhr = st.wiedergabe.zeit, time.time()
        self.laufen(lambda: time.time() > uhr + 1)
        self.assertAlmostEqual(st.wiedergabe.zeit - zeit, time.time() - uhr, delta=0.15)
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
        self.taste(Qt.Key.Key_Up)
        self.laufen(lambda: st.wiedergabe.a.lage.werte[7] > 10)
        self.taste(Qt.Key.Key_A)
        self.laufen(lambda: st.wiedergabe.a.lage.werte[6] > 1)
        self.taste(Qt.Key.Key_A, False)
        self.laufen(lambda: abs(st.wiedergabe.a.lage.werte[6]) < 0.5)
        for an in (not st.anzeige.bordcomputer, st.anzeige.bordcomputer):
            self.kurztaste("B")
            self.assertEqual((st.anzeige.bordcomputer, st.live.laeuft), (an, True))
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

    def test_keine_meldungen_von_qml(self):
        self.laufen()
        self.assertEqual([m for m in self.meldungen if ".qml" in m], [])


if __name__ == "__main__":
    unittest.main()
