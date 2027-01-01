"""Abnahme D7 für Dear PyGui: benutzt jede Funktion über ihr Bedienelement. Öffnet kurz ein Fenster."""
import importlib.util
import time
import unittest

from szene import Bildprozess

from ..steuerung.stand import Stand


@unittest.skipUnless(importlib.util.find_spec("dearpygui"), "Dear PyGui ist nicht installiert")
class DearPyGui(unittest.TestCase):
    """Die Tasten kommen aus einer Liste statt von der Tastatur."""

    @classmethod
    def setUpClass(cls):
        import dearpygui.dearpygui as dpg

        from oberflaechen.dearpygui_app import DearPyGuiOberflaeche
        from oberflaechen.dearpygui_app.tasten import Tasten
        cls.dpg, cls.prozess, cls.gedrueckt = dpg, Bildprozess(), set()
        cls.stand = Stand(cls, cls.prozess)
        cls.st = cls.stand.st
        cls.fenster = DearPyGuiOberflaeche(cls.st, cls.prozess)
        cls.fenster.tasten = Tasten(cls.st, lambda taste: taste in cls.gedrueckt)

    @classmethod
    def addCleanup(cls, tun, *werte):
        """`Stand` räumt erst nach der ganzen Klasse auf."""
        cls.addClassCleanup(tun, *werte)

    def setUp(self):
        self.laufen()                                            # das erste Bild füllt alle Texte

    @classmethod
    def tearDownClass(cls):
        cls.st.aufraeumen()
        cls.fenster.beenden()
        cls.fenster.starten()                                    # räumt auf und kehrt sofort zurück
        cls.prozess.beenden()

    def laufen(self, bedingung=None, hoechstens=40.0):
        """Lässt das Fenster laufen, bis die Bedingung gilt. Ohne Bedingung sind es fünf Bilder."""
        ende = time.time() + hoechstens
        for _ in range(5):
            self.fenster.ein_bild()
        while bedingung and not bedingung():
            self.assertLess(time.time(), ende, "Zeit abgelaufen. " + self.st.meldung)
            self.fenster.ein_bild()

    def fertig(self):
        return not self.st.beschaeftigt

    def element(self, text, art="mvButton"):
        """Bedienelement mit dieser Beschriftung."""
        return next(e for e in self.dpg.get_all_items()
                    if self.dpg.get_item_label(e) == text and self.dpg.get_item_info(e)["type"].endswith(art))

    def klicke(self, text, *werte):
        element = self.element(text)
        self.assertTrue(self.dpg.is_item_enabled(element), text)
        self.dpg.get_item_callback(element)(*werte)
        self.laufen()

    def waehle(self, eintrag, nummer=0):
        """Wählt einen Eintrag in der Klappliste, die ihn enthält. Gibt es mehrere, zählt `nummer`."""
        felder = [e for e in self.dpg.get_all_items() if self.dpg.get_item_info(e)["type"].endswith("mvCombo")
                  and eintrag in self.dpg.get_item_configuration(e)["items"]]
        self.dpg.get_item_callback(felder[nummer])(felder[nummer], eintrag)
        self.laufen()

    def schalte(self, text, an):
        self.dpg.get_item_callback(self.element(text, "mvCheckbox"))(None, an)
        self.laufen()

    def regler(self, name):
        """Regler unter dieser Beschriftung."""
        alle = self.dpg.get_all_items()
        text = next(e for e in alle if self.dpg.get_item_info(e)["type"].endswith("mvText")
                    and str(self.dpg.get_value(e)).startswith(name))
        return next(e for e in alle[alle.index(text):] if "Slider" in self.dpg.get_item_info(e)["type"])

    def zeige_regler(self, name):
        """Ist der Regler mit diesem Namen zu sehen? Ausgeblendet ist die Gruppe darüber."""
        return self.dpg.is_item_shown(self.dpg.get_item_parent(self.regler(name)))

    def schiebe(self, name, wert):
        regler = self.regler(name)
        self.dpg.get_item_callback(regler)(regler, wert)
        self.laufen()

    def taste(self, *tasten):
        self.gedrueckt.clear()
        self.gedrueckt.update(tasten)
        self.laufen()

    def rechne(self, knopf):
        self.klicke(knopf)
        self.laufen(self.fertig)

    def test_fahrten_wiedergabe_speichern(self):
        st, dpg = self.st, self.dpg
        self.waehle("Doppelter Spurwechsel")
        self.rechne("Fahrt A berechnen")
        self.waehle("SUV")
        self.rechne("Fahrt B berechnen")
        self.assertEqual(st.fahrten.b.auftrag.fahrzeug, "SUV")
        self.klicke("Pause")
        self.assertFalse(st.wiedergabe.spielt)
        zeit = st.wiedergabe.zeit
        self.klicke(">")
        self.assertGreater(st.wiedergabe.zeit, zeit)
        self.taste(dpg.mvKey_3)
        self.assertEqual(st.anzeige.auswahl[0], 2)
        self.taste(dpg.mvKey_Spacebar)
        self.assertTrue(st.wiedergabe.spielt)
        self.taste(dpg.mvKey_Left)
        self.assertFalse(st.wiedergabe.spielt)
        self.taste()
        self.klicke("1 Bild")
        self.assertEqual(len(st.takt(0).kameras), 1)
        self.klicke("4 Bilder")
        for name in ("Reibungskreis", "Radlasten"):
            self.waehle(name)
        for knopf, muster in (("Bild", "*_Ansicht.png"), ("Diagramme", "*_Diagramme.png"), ("Messwerte", "*.csv")):
            self.klicke(knopf)
            self.laufen(self.fertig)
            self.assertFalse(st.fehler, st.meldung)
            self.assertTrue(self.stand.dateien(muster), knopf)
        self.klicke("Video")
        self.assertTrue(st.export.video)
        self.assertFalse(dpg.is_item_enabled(self.element("Laden")))
        self.klicke("Abbrechen")
        self.assertIn("abgebrochen", st.meldung)
        for dunkel in (True, False):
            self.fenster.faerben(dunkel)
            self.laufen()
        self.klicke("Hilfe")

    def test_einstellungen(self):
        st, e, a = self.st, self.st.einstellungen, self.st.anzeige
        self.waehle("Kleinwagen")
        self.klicke("Fahrzeugdaten ändern …")
        self.schiebe("Masse", 1500)
        self.waehle("Allrad")
        self.assertEqual((e.regler["masse"], e.regler["antrieb"]), (1500, "allrad"))
        name = next(f for f in self.dpg.get_all_items() if self.dpg.get_item_configuration(f).get("hint") == "Eigener Name")
        self.dpg.set_value(name, "Testauto")
        self.klicke("Sichern")
        self.assertIn("Testauto", e.fahrzeuge)
        self.waehle("Kleinwagen")
        self.schiebe("Masse", 1500)
        self.klicke("Ausgangswerte")
        self.assertEqual(e.regler["masse"], 1150)
        self.assertFalse(self.zeige_regler("Rekuperation"))              # gibt es nur bei Elektroautos
        self.waehle("Kleinwagen BEV")
        self.assertTrue(self.zeige_regler("Rekuperation"))
        self.schiebe("Rekuperation", 1.5)
        self.assertEqual(e.regler["rekuperation"], 1.5)
        self.waehle("Kleinwagen")
        self.assertFalse(self.zeige_regler("Rekuperation"))
        self.klicke("Fahrzeugdaten schließen")
        self.waehle("nass", 0)
        self.waehle("Schnee", 1)
        self.assertEqual((e.links, e.rechts), ("nass", "Schnee"))
        self.waehle("Vollbremsung geradeaus")
        self.schiebe("Tempo", 60)
        self.schalte("ABS", False)
        self.rechne("Fahrt A berechnen")
        auftrag = st.fahrten.a.auftrag
        self.assertEqual((auftrag.parameter["tempo"], auftrag.abs_an, auftrag.rechts), (60, False, "Schnee"))
        for text, wert in (("Kräfte an den Rädern", "kraefte"), ("Schwimmwinkel", "schwimmwinkel"),
                           ("Reifenspuren", "spur"), ("Draufsicht dreht mit", "dreht_mit"),
                           ("Instrumente", "instrumente"), ("Bordcomputer", "bordcomputer")):
            vorher = getattr(a, wert)
            self.schalte(text, not vorher)
            self.assertEqual(getattr(a, wert), not vorher, text)
        self.waehle("3-fach")
        self.assertEqual(a.verstaerkung, 3)
        self.waehle("Cockpit", 1)
        self.assertEqual(a.auswahl[1], 1)
        self.waehle("0,25x")
        self.assertEqual(st.wiedergabe.tempo, 0.25)
        self.klicke("Messwerte")
        gespeichert = st.fahrten.a
        self.klicke("Laden")
        fenster = next(f for f in self.dpg.get_all_items() if self.dpg.get_item_info(f)["type"].endswith("mvFileDialog"))
        self.dpg.get_item_callback(fenster)(fenster, {"selections": {"x": str(self.stand.dateien("*Kleinwagen*.json")[-1])}})
        self.dpg.delete_item(fenster)
        self.laufen(self.fertig)
        self.assertIsNot(st.fahrten.a, gespeichert)
        self.assertEqual(st.fahrten.a.ergebnis, gespeichert.ergebnis)

    def test_freies_fahren(self):
        st, dpg = self.st, self.dpg
        self.waehle("Freies Fahren")
        self.klicke("Freie Fahrt starten")
        self.taste(dpg.mvKey_W)
        self.laufen(lambda: st.takt(0).autos[0].werte[7] > 10)
        self.taste(dpg.mvKey_W, dpg.mvKey_Left)
        self.laufen(lambda: st.takt(0).autos[0].werte[6] > 1)
        st.anzeige.setzeInstrumente(True)
        st.anzeige.setzeBordcomputer(False)
        self.taste(dpg.mvKey_I, dpg.mvKey_B)
        self.assertEqual((st.anzeige.instrumente, st.anzeige.bordcomputer, st.live.laeuft), (False, True, True))
        self.taste(dpg.mvKey_Escape)
        self.assertFalse(st.live.laeuft)
        self.taste(dpg.mvKey_I)
        self.assertTrue(st.anzeige.instrumente)
        self.taste()
        self.rechne("Als Fahrt B wiederholen")
        self.assertIsNotNone(st.fahrten.b)


if __name__ == "__main__":
    unittest.main()
