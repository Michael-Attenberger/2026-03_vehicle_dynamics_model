"""Abnahme A1 bis A4, C2 (neue Kamera), G2 (Kontrast) und die Daten der Diagramme."""
import unittest

import numpy as np

from modell import Aufzeichnung
from steuerung import MESSGROESSEN, Achse, Gestaltung, Kamera, Kamerastellung

from .stand import Stand


class Kameras(unittest.TestCase):
    """Die Kameras bekommen eine echte Fahrt und verschieden geneigte Autos."""

    def setUp(self):
        self.stand = Stand(self)
        self.stand.rechne(manoever="Doppelter Spurwechsel")
        self.st = self.stand.st
        self.st.setzeZeit(2.2)
        self.auto, self.kameras = self.st.wiedergabe.a, {k.name: k for k in self.st.anzeige.kameras}

    def test_a1_acht_kameras_sehen_das_auto(self):
        self.assertEqual(len(self.kameras), 8)
        for nummer, kamera in enumerate(self.st.anzeige.kameras, 1):
            self.st.tastatur.taste(str(nummer))
            self.assertEqual(self.st.takt(0).kameras[0].name, kamera.name)
            s = kamera.stellung(self.auto)
            if kamera.name not in ("Streckenrand", "Cockpit"):          # Zielpunkt ist das Auto
                self.assertLess(np.hypot(s.x - self.auto.x, s.y - self.auto.y), 2.0, kamera.name)

    def test_a2_a3_nur_das_cockpit_neigt_sich(self):
        vorher = {n: k.stellung(self.auto) for n, k in self.kameras.items()}
        self.auto.wank, self.auto.nick = self.auto.wank + 4, self.auto.nick + 3
        for name, kamera in self.kameras.items():
            if name != "Cockpit":
                self.assertEqual(kamera.stellung(self.auto), vorher[name], name)
        cockpit = self.kameras["Cockpit"].stellung(self.auto)
        self.assertAlmostEqual(cockpit.rollen, vorher["Cockpit"].rollen + 4)
        self.assertAlmostEqual(cockpit.neigung, vorher["Cockpit"].neigung - 3)

    def test_draufsicht_dreht_mit(self):
        self.assertEqual(self.kameras["Draufsicht"].stellung(self.auto).drehung, 90)
        self.st.anzeige.setzeDrehtMit(True)
        self.assertEqual(self.kameras["Draufsicht"].stellung(self.auto).drehung, self.auto.gier)

    def test_a4_ein_oder_vier_bilder(self):
        anzeige = self.st.anzeige
        self.assertEqual(len(self.st.takt(0).kameras), 4)
        anzeige.umschalten(2)                                            # Doppelklick auf das dritte Bild
        self.assertEqual([k.name for k in self.st.takt(0).kameras], ["Seite"])
        self.st.tastatur.taste("5")
        self.assertEqual([k.name for k in self.st.takt(0).kameras], ["Front"])
        anzeige.umschalten(0)
        self.assertEqual([k.name for k in self.st.takt(0).kameras], ["Verfolger", "Draufsicht", "Front", "Heck"])

    def test_freie_kamera(self):
        anzeige = self.st.anzeige
        anzeige.waehleKamera(1, anzeige.namen.index("Freie Kamera"))
        self.assertEqual([anzeige.ist_frei(i) for i in range(4)], [False, True, False, False])
        vorher = self.st.takt(0).kameras[1].stellung
        anzeige.drehen(50, 20)
        anzeige.zoomen(2)
        nachher = self.st.takt(0).kameras[1].stellung
        self.assertNotEqual(vorher.drehung, nachher.drehung)
        self.assertLess(nachher.neigung, vorher.neigung)
        self.assertLess(nachher.abstand, vorher.abstand)

    def test_c2_neue_kamera(self):
        class Drohne(Kamera):
            name = "Drohne"

            def stellung(self, auto):
                return Kamerastellung(auto.x, auto.y, 0.0, auto.gier, -45.0, 0.0, 30.0, 40.0)

        nummer = self.st.anzeige.anmelden(Drohne())
        self.st.anzeige.waehleKamera(0, nummer)
        bild = self.st.takt(0).kameras[0]
        self.assertEqual((bild.name, bild.stellung.neigung), ("Drohne", -45.0))


class Diagramme(unittest.TestCase):
    def test_spitzen_bleiben(self):
        aufzeichnung = Aufzeichnung()
        zeit, quer = (Aufzeichnung.SPALTEN.index(n) for n in ("t", "ay"))
        for n in range(9000):
            zeile = [0.0] * len(Aufzeichnung.SPALTEN)
            zeile[zeit], zeile[quer] = n / 100, {4321: 7.0, 8999: -3.0}.get(n, 0.0)
            aufzeichnung.anhaengen(zeile)
        x, y = MESSGROESSEN["Querbeschleunigung"].diagramm((aufzeichnung, None)).kurven[0][0]
        self.assertLess(len(x), 1500)
        self.assertEqual((y.max(), y.min(), x[0], x[-1]), (7, -3, 0, 89.99))

    def test_runde_achsen(self):
        self.assertEqual(Achse.rund(-8.5, 7.8), Achse(-10, 10, 5))
        self.assertEqual(Achse.rund(0, 0).schritt, 0.25)
        self.assertEqual([t for _, t in Achse(-10, 10, 5).striche()], ["−10", "−5", "0", "5", "10"])

    def test_jede_messgroesse(self):
        stand = Stand(self)
        stand.rechne(manoever="Doppelter Spurwechsel")
        stand.rechne("B", fahrzeug="SUV")
        stand.st.setzeZeit(2.0)
        self.assertEqual(len(MESSGROESSEN), 12)
        for name in MESSGROESSEN:
            d, ablesung = stand.st.fahrten.diagramm(name), stand.st.wiedergabe.ablesen(name)
            self.assertEqual([len(k) for k in d.kurven], [4, 4] if d.je_rad else [1, 1], name)
            self.assertEqual([len(t) for t in ablesung.texte], [len(k) for k in d.kurven], name)
            for kurven in d.kurven:
                for x, y in kurven:
                    self.assertTrue(d.x.von <= x.min() and x.max() <= d.x.bis + 1e-9, name)
                    self.assertTrue(d.y.von <= y.min() + 1e-9 and y.max() <= d.y.bis + 1e-9, name)


class Farben(unittest.TestCase):
    @staticmethod
    def helligkeit(farbe):
        werte = [int(farbe[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        r, g, b = (w / 12.92 if w <= 0.04045 else ((w + 0.055) / 1.055) ** 2.4 for w in werte)
        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    def kontrast(self, a, b):
        hell, dunkel = sorted((self.helligkeit(a), self.helligkeit(b)), reverse=True)
        return (hell + 0.05) / (dunkel + 0.05)

    def test_g2_kontrast(self):
        for dunkel in (False, True):
            f = Gestaltung.farben(dunkel)
            for schrift, grund in ((f.text, f.flaeche), (f.text, f.grund), (f.text_leise, f.flaeche), (f.text_leise, f.grund),
                                   (f.fehler, f.flaeche), (f.akzent, f.flaeche), (f.akzent, f.grund),
                                   (f.auf_akzent, f.akzent)):
                self.assertGreaterEqual(self.kontrast(schrift, grund), 4.5, (dunkel, schrift, grund))
        self.assertGreaterEqual(min(Gestaltung.SCHRIFT_KLEIN, Gestaltung.SCHRIFT, Gestaltung.SCHRIFT_GROSS), 11)


if __name__ == "__main__":
    unittest.main()
