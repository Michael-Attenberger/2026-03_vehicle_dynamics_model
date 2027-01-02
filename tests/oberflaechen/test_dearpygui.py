# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Abnahme D7 und A24 für Dear PyGui: benutzt jede Funktion über ihr Bedienelement. Öffnet kurz ein Fenster."""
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
        self.fenster.ein_bild()                                  # zeigt, was sich zuletzt geändert hat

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
        """Regler unter dieser Beschriftung. None, wenn es ihn bei diesem Fahrzeug nicht gibt."""
        alle = self.dpg.get_all_items()
        text = next((e for e in alle if self.dpg.get_item_info(e)["type"].endswith("mvText")
                     and str(self.dpg.get_value(e)).startswith(name)), None)
        return text and next(e for e in alle[alle.index(text):] if "Slider" in self.dpg.get_item_info(e)["type"])

    def bereich(self, name):
        """Kleinster und größter Wert dieses Reglers."""
        regler = self.dpg.get_item_configuration(self.regler(name))
        return regler["min_value"], regler["max_value"]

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
        self.assertIsNone(self.regler("Rekuperation"))                   # gibt es nur bei Elektroautos
        self.waehle("Kleinwagen BEV")
        self.schiebe("Rekuperation", 1.5)
        self.assertEqual(e.regler["rekuperation"], 1.5)
        self.waehle("Kleinwagen")
        self.assertIsNone(self.regler("Rekuperation"))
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
                           ("Instrumente", "instrumente"), ("Bordcomputer", "bordcomputer"),
                           ("Momentanpolachse", "momentanpolachse")):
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

    def test_a24_fahrzeugarten(self):
        st, dpg = self.st, self.dpg
        self.waehle("Vollbremsung geradeaus")
        antriebsart = next(e for e in dpg.get_all_items() if dpg.get_value(e) == "Antriebsart")
        for name, masse, tempo, waehlbar in (
                ("Lkw 8x8 32 t", (16000, 32000), 90, False), ("Kleintransporter 3,5 t", (2200, 3500), 160, True),
                ("SUV", (800, 3000), 200, True), ("Lkw 6x2 26 t", (10500, 26000), 90, False)):
            self.waehle(name)
            self.assertEqual((self.bereich("Masse"), self.bereich("Tempo")[1]), (masse, tempo), name)
            self.assertEqual(dpg.is_item_shown(dpg.get_item_parent(antriebsart)), waehlbar, name)
        self.schiebe("Masse", 12000)
        self.assertEqual(st.einstellungen.regler["masse"], 12000)
        self.rechne("Fahrt A berechnen")
        self.waehle("Kleinwagen")
        self.rechne("Fahrt B berechnen")
        self.assertEqual([len(auto.raeder) for auto in st.takt(0).autos], [6, 4])
        self.waehle("Radlasten Achse 3 und 4")
        self.assertIn("Radlasten Achse 3 und 4", [d.groesse for d in self.fenster.diagramme])
        self.waehle("SUV")
        self.rechne("Fahrt A berechnen")                                 # diese Räder gibt es jetzt nicht mehr
        self.assertNotIn("Radlasten Achse 3 und 4", [d.groesse for d in self.fenster.diagramme])
        self.assertFalse(st.fehler, st.meldung)
        st.fahrten.entferneB()

    def test_a30_traktoren(self):
        st, dpg = self.st, self.dpg
        self.waehle("Vollbremsung geradeaus")
        for name, masse, tempo, hinten, vorn, abs_an in (
                ("Fendt 500 Vario (516)", (6850, 11750), 50, False, True, False),
                ("Lkw 13 t", (6300, 13000), 90, True, True, True),
                ("Fendt 1100 Vario MT (1167)", (18805, 27000), 40, False, False, False),
                ("SUV", (800, 3000), 200, True, True, True)):
            self.waehle(name)
            self.assertEqual((self.bereich("Masse"), self.bereich("Tempo")[1]), (masse, tempo), name)
            self.assertEqual((bool(self.regler("Federn hinten")), bool(self.regler("Stabilisator vorn"))), (hinten, vorn), name)
            self.assertEqual(dpg.get_value(self.element("ABS", "mvCheckbox")), abs_an, name)
        self.waehle("Doppelter Spurwechsel")
        self.waehle("Fendt 1100 Vario MT (1167)")
        self.rechne("Fahrt A berechnen")
        self.waehle("Kleinwagen")
        self.rechne("Fahrt B berechnen")
        self.assertTrue(st.fehler)
        self.assertIn("verschieden lang", st.meldung)
        self.waehle("Fendt 200 Vario (211)")
        self.rechne("Fahrt B berechnen")
        self.assertEqual([len(auto.raeder) for auto in st.takt(0).autos], [8, 4])
        self.assertFalse(st.fehler, st.meldung)
        st.fahrten.entferneB()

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
        st.anzeige.setzeMomentanpolachse(False)
        self.taste(dpg.mvKey_I, dpg.mvKey_B, dpg.mvKey_M)
        self.assertEqual((st.anzeige.instrumente, st.anzeige.bordcomputer, st.anzeige.momentanpolachse, st.live.laeuft),
                         (False, True, True, True))
        self.taste(dpg.mvKey_Escape)
        self.assertFalse(st.live.laeuft)
        self.taste(dpg.mvKey_I)
        self.assertTrue(st.anzeige.instrumente)
        self.taste()
        self.rechne("Als Fahrt B wiederholen")
        self.assertIsNotNone(st.fahrten.b)


if __name__ == "__main__":
    unittest.main()
