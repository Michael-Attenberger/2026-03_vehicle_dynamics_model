# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Ablauf beim Speichern von Bild, Diagrammen und Video, geprüft mit einer Aufnahme ohne Grafik."""
import unittest

from .stand import Stand, Testaufnahme


class Speichern(unittest.TestCase):
    def setUp(self):
        self.stand = Stand(self)
        self.st, self.aufnahme = self.stand.st, self.stand.aufnahme

    def test_bild_und_diagramme(self):
        self.st.export.bildSpeichern()
        self.assertTrue(self.st.fehler)                          # noch keine Fahrt
        self.stand.rechne(manoever="Doppelter Spurwechsel")
        self.st.setzeZeit(1.5)
        for was, endung in (("Ansicht", "_Ansicht.png"), ("Diagramme", "_Diagramme.png")):
            self.st.export.bildSpeichern(was, ("Gierrate", "Radlasten"))
            self.assertTrue(self.st.export.laeuft and not self.st.export.video)
            self.stand.warten()
            self.assertIn(endung, self.st.meldung)
        (_, _, zustand), (_, _, blatt) = self.aufnahme.auftraege
        self.assertEqual(zustand.zeit, 1.5)
        self.assertEqual((blatt.zeit, [d.name for d, _ in blatt.diagramme]), (1.5, ["Gierrate", "Radlasten"]))

    def test_video_hat_alle_bilder(self):
        self.stand.rechne(manoever="Doppelter Spurwechsel")
        self.st.setzeZeit(1.0)
        self.st.wiedergabe.setzeTempo(0.5)
        dauer = self.st.wiedergabe.dauer
        self.st.export.videoStarten()
        self.stand.warten()
        bilder = [a[1].zeit for a in self.aufnahme.auftraege if a[0] == "videobild"]
        self.assertEqual(len(bilder), round(dauer / 0.5 * 30))   # halbes Tempo, doppelte Länge
        self.assertAlmostEqual(bilder[30], 0.5)
        self.assertEqual(self.aufnahme.namen()[-1], "ende")
        self.assertEqual(self.st.wiedergabe.zeit, 1.0)           # danach steht die Anzeige wie vorher

    def test_video_abbrechen(self):
        self.stand.rechne(manoever="Doppelter Spurwechsel")
        self.st.export.videoStarten()
        for _ in range(20):
            self.st.takt(0.016)
        self.assertTrue(0 < self.st.export.anteil < 1)
        self.st.aufraeumen()
        self.assertEqual(self.aufnahme.namen()[-1], "abbruch")
        self.assertFalse(self.st.export.laeuft)

    def test_fehler_beim_schreiben(self):
        stand = Stand(self, Testaufnahme(fehler="Der Datenträger ist voll."))
        stand.rechne(manoever="Doppelter Spurwechsel")
        stand.st.export.videoStarten()
        stand.warten()
        self.assertEqual((stand.st.meldung, stand.st.fehler), ("Der Datenträger ist voll.", True))
        self.assertIn("abbruch", stand.aufnahme.namen())

    def test_ordner_nicht_beschreibbar(self):
        self.stand.rechne(manoever="Doppelter Spurwechsel")
        sperre = self.stand.ordner / "datei"
        sperre.write_text("kein Ordner")
        self.st.export.setzeOrdner(sperre)
        for tun in (self.st.export.messwerteSpeichern, self.st.export.bildSpeichern, self.st.export.videoStarten):
            tun()
            self.assertIn("Speichern nicht möglich", self.st.meldung)
            self.assertFalse(self.st.beschaeftigt)


if __name__ == "__main__":
    unittest.main()
