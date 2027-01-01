"""Abnahme A6 bis A9, A12, A15 und A18 ohne Fenster, dazu Tastatur und Meldungen."""
import unittest

import numpy as np

from .stand import Stand


class Wiedergabe(unittest.TestCase):
    def setUp(self):
        self.stand = Stand(self)
        self.st = self.stand.st

    def test_a7_zeit_tempo_einzelbild(self):
        self.stand.rechne(manoever="Doppelter Spurwechsel")
        st, w = self.st, self.st.wiedergabe
        st.setzeZeit(2.0)
        st.einzelbild(1)
        self.assertAlmostEqual(w.zeit, 2 + 1 / 30)
        w.setzeTempo(0.5)
        st.umschalten()
        for _ in range(60):
            st.takt(1 / 60)
        self.assertAlmostEqual(w.zeit, 2 + 1 / 30 + 0.5)
        st.umschalten()
        bild = st.takt(1 / 60)
        self.assertIs(bild, st.takt(1 / 60))                     # steht: dasselbe Bild, nichts neu zu zeichnen
        st.setzeZeit(w.dauer + 5)
        self.assertEqual(w.zeit, w.dauer)
        st.umschalten()                                          # am Ende beginnt die Fahrt von vorn
        self.assertLess(st.takt(0.01).zeit, 0.1)

    def test_a6_a7_bild_und_messwerte_gehoeren_zusammen(self):
        lauf = self.stand.rechne(manoever="Doppelter Spurwechsel")
        self.st.setzeZeit(3.0)
        auto, a = self.st.takt(0).autos[0], lauf.aufzeichnung
        self.assertAlmostEqual(auto.werte[0], a.spalte("x")[300])
        for rad in range(4):
            self.assertEqual(auto.raeder[rad][4:7], tuple(a.je_rad(n)[300, rad] for n in ("last", "laengs", "seite")))
        self.assertEqual(self.st.wiedergabe.ablesen("Radlasten").texte[0][0], f"{a.je_rad('last')[300, 0]:.0f} N")

    def test_a8_vergleich(self):
        a = self.stand.rechne(manoever="Vollbremsung geradeaus")
        b = self.stand.rechne("B", links="nass")
        self.assertGreater(b.dauer, a.dauer)
        self.assertGreater(b.aufzeichnung.spalte("x")[-1], a.aufzeichnung.spalte("x")[-1])      # längerer Weg
        self.assertTrue(all(self.st.takt(0).autos))
        self.stand.manoever("Stationäre Kreisfahrt")
        self.st.berechne("B")
        self.assertIn("dasselbe Manöver", self.st.meldung)
        self.st.fahrten.entferneB()
        self.assertIsNone(self.st.takt(0).autos[1])

    def test_a9_ausgangswerte(self):
        e = self.st.einstellungen
        erst = self.stand.rechne(manoever="Doppelter Spurwechsel", fahrzeug="SUV")
        e.setzeRegler("sp_hoehe", "0,8")
        self.st.berechne("A")
        self.stand.warten()
        hoch = self.st.fahrten.a
        wank = [np.abs(lauf.aufzeichnung.spalte("wank")).max() for lauf in (erst, hoch)]
        self.assertGreater(wank[1], wank[0])
        e.setzeAusgangswerte()
        self.st.berechne("A")
        self.stand.warten()
        np.testing.assert_array_equal(self.st.fahrten.a.aufzeichnung.tabelle(), erst.aufzeichnung.tabelle())


class Eingabe(unittest.TestCase):
    def setUp(self):
        self.stand = Stand(self)
        self.st, self.e = self.stand.st, self.stand.st.einstellungen

    def test_a15_ungueltige_eingaben(self):
        for text in ("100", "abc", "", "nan", "1e9"):
            self.assertFalse(self.e.setzeRegler("masse", text))
            self.assertTrue(self.st.fehler)
            self.assertIn("800 bis 3000 kg", self.st.meldung)
            self.assertEqual(self.e.regler["masse"], 1600)
        self.assertTrue(self.e.setzeRegler("sp_hoehe", "0,60"))
        self.assertEqual((self.e.regler["sp_hoehe"], self.st.meldung), (0.6, ""))
        self.e.setzeAusgangswerte()
        self.assertEqual(self.e.regler["sp_hoehe"], 0.55)

    def test_lenkrad_vorschlag(self):
        self.stand.manoever("Lenksprung")
        vorher = self.e.parameter["lenkrad"]
        self.e.setzeParameter("tempo", "100")
        self.assertNotEqual(self.e.parameter["lenkrad"], vorher)         # passt sich dem Tempo an
        self.e.setzeParameter("lenkrad", "30")
        self.e.setzeParameter("tempo", "80")
        self.assertEqual((self.e.parameter["lenkrad"], self.e.lenkrad_auto), (30, False))

    def test_rekuperation(self):
        """Der Regler gehört zu den Elektroautos. Er gilt nur für sie."""
        self.assertIn("rekuperation", self.e.reglerListe)
        self.assertNotIn("rekuperation", self.e.regler)
        self.e.setzeFahrzeug("SUV BEV")
        self.assertEqual(self.e.regler["rekuperation"], 0.8)
        self.e.setzeRegler("rekuperation", "3")
        self.assertTrue(self.st.fehler)
        self.e.setzeRegler("rekuperation", "1,5")
        self.assertFalse(self.st.fehler, self.st.meldung)
        self.stand.manoever("Vollbremsung geradeaus")
        self.st.berechne("A")
        self.stand.warten()
        self.assertEqual(self.st.fahrten.a.fahrzeug.reglerwerte["rekuperation"], 1.5)
        self.e.sichereFahrzeug("Sparsam")
        self.e.setzeFahrzeug("Kleinwagen")
        self.assertNotIn("rekuperation", self.e.regler)
        self.e.setzeFahrzeug("Sparsam")
        self.assertEqual(self.e.regler["rekuperation"], 1.5)

    def test_a12_laden(self):
        erst = self.stand.rechne(manoever="Bremsen in der Kurve", fahrzeug="SUV", links="nass", tempo=70)
        self.st.export.messwerteSpeichern()
        self.assertFalse(self.st.fehler, self.st.meldung)
        datei, = self.stand.dateien("*.json")
        self.stand.rechne(manoever="Doppelter Spurwechsel")
        self.st.lade(datei)
        self.stand.warten()
        np.testing.assert_array_equal(self.st.fahrten.a.aufzeichnung.tabelle(), erst.aufzeichnung.tabelle())
        self.assertEqual((self.e.fahrzeug, self.e.links, self.e.art.name), ("SUV", "nass", "Bremsen in der Kurve"))

    def test_laden_falsche_datei(self):
        datei = self.stand.ordner / "falsch.json"
        for inhalt in ("", "{}", "[1, 2]", '{"fahrzeug": "Panzer"}'):
            datei.write_text(inhalt, encoding="utf-8")
            self.st.lade(datei)
            self.assertTrue(self.st.fehler, inhalt)
            self.assertFalse(self.st.beschaeftigt)
        self.st.lade(self.stand.ordner / "fehlt.json")
        self.assertIn("nicht gelesen", self.st.meldung)

    def test_gesperrt_waehrend_der_berechnung(self):
        self.st.berechne("A")
        lauf = self.st.fahrten
        self.assertTrue(self.st.beschaeftigt)
        self.st.berechne("B")
        self.st.export.messwerteSpeichern()
        self.assertTrue(self.st.fehler)
        self.stand.warten()
        self.assertIsNone(lauf.b)


class FreiesFahren(unittest.TestCase):
    def setUp(self):
        self.stand = Stand(self)
        self.st = self.stand.st

    def fahre(self, sekunden):
        for _ in range(round(sekunden * 60)):
            self.st.takt(1 / 60)
        return self.st.takt(0).autos[0].werte

    def test_a18_fahren_sichern_wiederholen(self):
        st, e = self.st, self.st.einstellungen
        e.setzeRegler("masse", "2000")
        e.sichereFahrzeug("Limousine")
        self.assertTrue(st.fehler)                               # vergebener Name
        e.sichereFahrzeug("Beladen")
        e.setzeFahrzeug("SUV")
        e.setzeFahrzeug("Beladen")
        self.assertEqual(e.regler["masse"], 2000)
        self.stand.manoever("Freies Fahren")
        st.hauptknopf()
        self.assertTrue(st.live.laeuft)
        st.tastatur.taste("Up")
        self.fahre(1.5)
        st.tastatur.taste("A")
        werte = self.fahre(0.5)
        self.assertGreater(werte[7], 10)                         # fährt
        self.assertGreater(werte[6], 1)                          # lenkt nach links
        st.tastatur.taste("R")
        self.assertLess(self.fahre(0.1)[0], 1)                   # zurückgesetzt
        st.tastatur.taste("A", False)
        self.assertGreater(self.fahre(0.6)[7], 2)                # die gehaltene Gastaste gilt weiter
        st.live.loslassen()                                      # Fenster verliert den Fokus
        tempo = self.fahre(0.3)[7]
        self.assertLessEqual(self.fahre(0.5)[7], tempo + 0.01)
        st.tastatur.taste("Esc")
        self.assertFalse(st.live.laeuft)
        erst = st.fahrten.a
        e.setzeFahrzeug("Beladen")
        st.berechne("B")
        self.stand.warten()
        np.testing.assert_array_equal(st.fahrten.b.aufzeichnung.spalte("x"), erst.aufzeichnung.spalte("x"))

    def test_tasten_ausserhalb_der_fahrt(self):
        self.stand.rechne(manoever="Stationäre Kreisfahrt")
        st = self.st
        self.assertTrue(st.tastatur.taste("Space"))
        self.assertTrue(st.wiedergabe.spielt)
        st.tastatur.taste("Space", False)
        self.assertTrue(st.wiedergabe.spielt)                    # Loslassen bewirkt nichts
        st.tastatur.taste("Right")
        self.assertFalse(st.wiedergabe.spielt)
        for taste in ("Q", "W", "Esc", "9", "Up"):
            self.assertFalse(st.tastatur.taste(taste), taste)


if __name__ == "__main__":
    unittest.main()
