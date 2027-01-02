# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Abnahme A1 bis A4, A19, A20, A22, A23, A26 bis A29, A31, C2 (neue Kamera), G2 (Kontrast) und die Daten der Diagramme."""
import csv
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

    def test_a27_cockpit_dreht_sich_um_die_momentanpolachse(self):
        fz, auge = self.auto.fahrzeug, self.kameras["Cockpit"]
        self.auto.wank = self.auto.nick = 0.0
        gerade = auge.stellung(self.auto)
        self.auto.wank = 4.0
        geneigt = auge.stellung(self.auto)
        g, hoch = np.radians(self.auto.gier), gerade.z - self.auto.z - fz.momentanpolachse.hoehe(fz.sp_laengs)
        nach_links = -(geneigt.x - gerade.x) * np.sin(g) + (geneigt.y - gerade.y) * np.cos(g)
        self.assertAlmostEqual(nach_links, -hoch * np.sin(np.radians(4)), places=6)
        self.assertGreater(hoch, fz.sp_hoehe)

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


class GanzImBild(unittest.TestCase):
    """A22: Alle Ecken jedes Fahrzeugs liegen im Bild, auch wenn es neben einem viel kleineren fährt.
    A26: Von der Seite sind auch beide Enden der Momentanpolachse zu sehen."""
    SEITEN = 1.5                                                         # Breite zu Höhe, schmaler ist kein Bild

    def ecken(self, auto):
        fz, gier = auto.fahrzeug, np.radians(auto.gier)
        for vor in (-0.5, 0.5):
            for links in (-0.5, 0.5):
                for hoch in (0, fz.hoehe):
                    a, b = fz.mitte_vor_schwerpunkt + vor * fz.laenge, links * fz.breite
                    yield np.array([auto.x + a * np.cos(gier) - b * np.sin(gier), auto.y + a * np.sin(gier) + b * np.cos(gier),
                                    hoch])

    @staticmethod
    def polachse(auto):
        """Punkte der Momentanpolachse in der Szene. Die sichtbaren Enden liegen höchstens 3 cm weiter außen."""
        fz, gier = auto.fahrzeug, np.radians(auto.gier)
        for ort, hoehe in fz.momentanpolachse.linie(fz.mitte - fz.laenge / 2 - 0.035, fz.mitte + fz.laenge / 2 + 0.035):
            vor = fz.sp_laengs - ort
            yield np.array([auto.x + vor * np.cos(gier), auto.y + vor * np.sin(gier), hoehe])

    def im_bild(self, s, punkt):
        """Anteil der halben Bildbreite und Bildhöhe, 1 ist der Rand."""
        d, n = np.radians(s.drehung), np.radians(s.neigung)
        vorn = np.array([np.cos(n) * np.cos(d), np.cos(n) * np.sin(d), np.sin(n)])
        rechts = np.array([np.sin(d), -np.cos(d), 0.0])
        sicht = punkt - (np.array([s.x, s.y, s.z]) - s.abstand * vorn)
        rand = np.tan(np.radians(s.bildwinkel) / 2) * (sicht @ vorn)
        return max(abs(sicht @ rechts) / rand / self.SEITEN, abs(sicht @ np.cross(rechts, vorn)) / rand) if rand > 0 else 99

    def test_a22_alle_kameras(self):
        stand = Stand(self)
        stand.rechne(manoever="Lenksprung", fahrzeug="Kleinwagen")
        for name in stand.st.einstellungen.fahrzeuge:
            stand.rechne("B", fahrzeug=name)
            self.pruefe(stand.st, (0,), (stand.st.wiedergabe.a, stand.st.wiedergabe.b), name)      # am Start nebeneinander
        stand.st.fahrten.entferneB()
        for name in stand.st.einstellungen.fahrzeuge:
            stand.rechne(fahrzeug=name)
            self.pruefe(stand.st, (0, 1.5, 3.0), (stand.st.wiedergabe.a,), name)

    def pruefe(self, st, zeiten, autos, name):
        for zeit in zeiten:
            st.setzeZeit(zeit)
            for kamera in st.anzeige.kameras:
                if kamera.name != "Cockpit":
                    stellung = kamera.stellung(st.wiedergabe.a)
                    weit = max(self.im_bild(stellung, ecke) for auto in autos for ecke in self.ecken(auto))
                    self.assertLess(weit, 1.0, (name, kamera.name, zeit))
                if kamera.name == "Seite":
                    weit = max(self.im_bild(kamera.stellung(st.wiedergabe.a), p) for p in self.polachse(st.wiedergabe.a))
                    self.assertLess(weit, 1.0, (name, "Momentanpolachse", zeit))


class Instrumente(unittest.TestCase):
    """Tacho, Motordrehzahl oder Leistung und Bordcomputer."""

    def setUp(self):
        self.stand = Stand(self)
        self.st = self.stand.st

    def messwerte(self):
        """Inhalt der CSV-Datei: Spalte -> Zahlen. Leere Zellen sind None."""
        vorher = self.stand.dateien("*.csv")
        self.st.export.messwerteSpeichern()
        datei, = set(self.stand.dateien("*.csv")).difference(vorher)
        with open(datei, encoding="utf-8-sig", newline="") as f:
            kopf, *zeilen = csv.reader(f, delimiter=";")
        return {k: [float(w.replace(",", ".")) if w else None for w in spalte] for k, *spalte in zip(kopf, *zeilen)}

    @staticmethod
    def zahl(text):
        """"1,25 km" wird zu (1250, 10): die Zahl und eine Einheit der letzten Stelle."""
        zahl, einheit = text.replace("−", "-").split()
        mal = 1000 if einheit in ("km", "kWh") else 1
        return float(zahl.replace(",", ".")) * mal, 10.0 ** -len(zahl.partition(",")[2]) * mal

    def test_a19_wie_in_der_datei(self):
        for fahrzeug, manoever, tempo in (
                ("Limousine", "Vollbremsung geradeaus", 130), ("SUV BEV", "Vollbremsung geradeaus", 130),
                ("Kleinwagen BEV", "Stationäre Kreisfahrt", None), ("Kleinwagen", "Lenksprung", 90),
                ("Lkw 8x6 32 t", "Lenksprung", 60), ("Fendt 700 Vario (728)", "Vollbremsung geradeaus", 55),
                ("Fendt 1100 Vario MT (1167)", "Lenksprung", 35)):
            self.stand.rechne(manoever=manoever, fahrzeug=fahrzeug, **({"tempo": tempo} if tempo else {}))
            datei, auftrag = self.messwerte(), self.st.fahrten.a.auftrag
            for n in range(0, len(datei["Zeit [s]"]), 97):
                self.st.setzeZeit(datei["Zeit [s]"][n])
                anzeige, zeile = self.st.takt(0).autos[0].instrumente, {k: w[n] for k, w in datei.items()}
                tafel = dict(anzeige.zeilen)
                self.assertEqual(anzeige.titel, f"A · {auftrag.name_fahrzeug}")
                self.assertAlmostEqual(anzeige.tempo, zeile["Geschwindigkeit [km/h]"], delta=0.1)
                soll = {"Strecke": zeile["Strecke [m]"], "Fahrzeit": zeile["Zeit [s]"]}
                if "BEV" in fahrzeug:
                    self.assertAlmostEqual(anzeige.zweiter, zeile["Leistung [kW]"], delta=0.1)
                    self.assertEqual(anzeige.zusatz, "lädt" if round(anzeige.zweiter) < 0 else "")
                    soll |= {"Ladezustand": zeile["Ladezustand [%]"], "Verbraucht": 1000 * zeile["Verbrauchte Energie [kWh]"],
                             "Zurückgewonnen": 1000 * zeile["Zurückgewonnene Energie [kWh]"]}
                else:
                    self.assertAlmostEqual(anzeige.zweiter, zeile["Motordrehzahl [1/min]"], delta=1)
                    if "Fendt" in fahrzeug:
                        self.assertIsNone(zeile["Gang"])
                        self.assertEqual((anzeige.zusatz, tafel["Getriebe"]), ("stufenlos", "stufenlos"))
                    else:
                        self.assertEqual((anzeige.zusatz, tafel["Gang"]), (f"Gang {zeile['Gang']:.0f}", f"{zeile['Gang']:.0f}"))
                    soll["Leistung"] = zeile["Leistung [kW]"]
                for name, wert in soll.items():
                    gezeigt, stelle = self.zahl(tafel[name])
                    self.assertAlmostEqual(gezeigt, wert, delta=stelle, msg=(fahrzeug, n, name))
                if n:
                    self.assertAlmostEqual(self.zahl(tafel["Ø Tempo"])[0], 3.6 * soll["Strecke"] / soll["Fahrzeit"], delta=1)

    def test_skalen(self):
        """Jeder Wert liegt auf der Skala. Der rote Bereich beginnt bei der Höchstdrehzahl."""
        for fahrzeug in self.st.einstellungen.fahrzeuge:
            for manoever in ("Vollbremsung geradeaus", "Lenksprung"):
                self.stand.rechne(manoever=manoever, fahrzeug=fahrzeug)
                for zeit in np.linspace(0, self.st.wiedergabe.dauer, 9):
                    self.st.setzeZeit(zeit)
                    anzeige = self.st.takt(0).autos[0].instrumente
                    skala = anzeige.skala
                    self.assertTrue(skala.von <= anzeige.zweiter <= skala.bis, (fahrzeug, anzeige))
                    self.assertTrue(0 <= anzeige.tempo <= anzeige.tacho.bis, (fahrzeug, anzeige))
            if "BEV" in fahrzeug:
                self.assertEqual((skala.einheit, skala.gruen_bis), ("kW", 0))
                self.assertLess(skala.von, 0)
            else:
                self.assertEqual(skala.einheit, "1/min")
                grenzen = next((g for wort, *g in (("Fendt", 1700, 3000), ("Lkw", 2200, 3000), ("transporter", 4200, 5000))
                                if wort in fahrzeug), (5800, 7000))
                self.assertTrue(grenzen[0] <= round(skala.rot_ab) < skala.bis == grenzen[1], (fahrzeug, skala))
            self.assertEqual(anzeige.tacho.bis, 80 if "Fendt" in fahrzeug else 120 if "Lkw" in fahrzeug else 260, fahrzeug)

    def test_a20_schalter_und_tasten(self):
        st, anzeige = self.st, self.st.anzeige
        self.stand.rechne(manoever="Stationäre Kreisfahrt", fahrzeug="Limousine BEV")
        sichtbar = lambda: (st.takt(0).instrumente, st.takt(0).bordcomputer)
        self.assertEqual(sichtbar(), (True, False))                      # so startet das Programm
        anzeige.setzeInstrumente(False)
        anzeige.setzeBordcomputer(True)
        self.assertEqual(sichtbar(), (False, True))
        self.assertTrue(st.tastatur.taste("I") and st.tastatur.taste("B"))
        self.assertEqual(sichtbar(), (True, False))
        st.tastatur.taste("I", False)
        st.tastatur.taste("B", False)
        self.assertEqual(sichtbar(), (True, False))                      # Loslassen bewirkt nichts
        self.stand.manoever("Freies Fahren")
        st.hauptknopf()
        st.tastatur.taste("Up")
        for _ in range(120):
            bild = st.takt(1 / 60)
        st.tastatur.taste("I")
        st.tastatur.taste("B")
        self.assertEqual(sichtbar(), (False, True))
        self.assertTrue(st.live.laeuft)
        self.assertGreater(bild.autos[0].instrumente.zweiter, 50)        # kW bei Vollgas
        st.live.beenden()


class Momentanpolachse(unittest.TestCase):
    def test_a26_schalter_und_taste(self):
        stand = Stand(self)
        st = stand.st
        stand.rechne(manoever="Lenksprung")
        sichtbar = lambda: st.takt(0).momentanpolachse
        self.assertFalse(sichtbar())                                     # so startet das Programm
        st.anzeige.setzeMomentanpolachse(True)
        self.assertTrue(sichtbar())
        self.assertTrue(st.tastatur.taste("M"))
        self.assertFalse(sichtbar())
        st.tastatur.taste("M", False)
        self.assertFalse(sichtbar())                                     # Loslassen bewirkt nichts
        stand.manoever("Freies Fahren")
        st.hauptknopf()
        st.tastatur.taste("M")
        self.assertEqual((sichtbar(), st.live.laeuft), (True, True))
        st.live.beenden()


class Diagramme(unittest.TestCase):
    def test_spitzen_bleiben(self):
        aufzeichnung = Aufzeichnung(4)
        zeit, quer = (aufzeichnung.spalten.index(n) for n in ("t", "ay"))
        for n in range(9000):
            zeile = [0.0] * len(aufzeichnung.spalten)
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
        for a, b, anzahl, raeder in (("Limousine", "SUV BEV", 14, [4, 4]), ("SUV", "Lkw 6x4 26 t", 17, [4, 4]),
                                     ("Lkw 8x8 32 t", "Lkw 13 t", 17, [4, 4]),
                                     ("Fendt 200 Vario (211)", "Fendt 1100 Vario MT (1167)", 17, [4, 4])):
            with self.subTest((a, b)):
                self.pruefe_alle(a, b, anzahl, raeder)

    def pruefe_alle(self, a, b, anzahl, raeder):
        stand = Stand(self)
        stand.rechne(manoever="Vollbremsung geradeaus", fahrzeug=a)
        stand.rechne("B", fahrzeug=b)
        stand.st.setzeZeit(2.0)
        namen = stand.st.fahrten.messgroessen
        self.assertEqual((len(MESSGROESSEN), len(namen)), (17, anzahl))
        for name in namen:
            d, ablesung = stand.st.fahrten.diagramm(name), stand.st.wiedergabe.ablesen(name)
            self.assertEqual(d.titel, namen[name])
            if "Achse 3 und 4" in name:          # nicht jedes Fahrzeug hat diese Räder
                soll = [max(0, min(4, 2 * len(lauf.fahrzeug.achsen) - 4)) for lauf in (stand.st.fahrten.a, stand.st.fahrten.b)]
            else:
                soll = raeder if d.je_rad else [1, 1]
            self.assertEqual([len(k) for k in d.kurven], soll, name)
            self.assertEqual([len(t) for t in ablesung.texte], [4, 4] if d.je_rad else [1, 1], name)
            self.assertEqual([t.count("–") for t in ablesung.texte], [4 - n for n in soll] if d.je_rad else [0, 0], name)
            for kurven in d.kurven:
                for x, y in kurven:
                    self.assertTrue(d.x.von <= x.min() and x.max() <= d.x.bis + 1e-9, name)
                    self.assertTrue(d.y.von <= y.min() + 1e-9 and y.max() <= d.y.bis + 1e-9, name)


class AlleRaeder(unittest.TestCase):
    """A23 und A29: Drei und vier Achsen in Diagramm und Datei, auch die Auflagestellen der Raupe."""
    SPALTEN = {"Radlasten": ("Radlast {} [N]", 0.06), "Schlupf": ("Schlupf {} [%]", 6e-4),
               "Schräglaufwinkel": ("Schräglaufwinkel {} [Grad]", 6e-5)}

    def test_a23_diagramm_und_datei(self):
        for fahrzeug, achsen in (("Lkw 6x2 26 t", 3), ("Lkw 8x4 32 t", 4), ("Fendt 1100 Vario MT (1167)", 4)):
            stand = Stand(self)
            lauf = stand.rechne(manoever="Bremsen in der Kurve", fahrzeug=fahrzeug)
            stand.st.export.messwerteSpeichern()
            csv_datei, json_datei = *stand.dateien("*.csv"), *stand.dateien("*.json")
            with open(csv_datei, encoding="utf-8-sig", newline="") as f:
                kopf, *zeilen = csv.reader(f, delimiter=";")
            gezeigt = set()
            for name, titel in stand.st.fahrten.messgroessen.items():
                groesse = name.removesuffix(" Achse 3 und 4")
                if groesse not in self.SPALTEN:
                    continue
                self.assertIn(" Achse ", titel)
                d, (spalte, grenze) = stand.st.fahrten.diagramm(name), self.SPALTEN[groesse]
                for rad, (x, y) in zip(d.radnamen, d.kurven[0]):
                    gezeigt.add((groesse, rad))
                    werte = np.array([float(z[kopf.index(spalte.format(rad))].replace(",", ".")) for z in zeilen])
                    np.testing.assert_allclose(y, werte[np.round(x * 100).astype(int)], atol=grenze, err_msg=(name, rad))
            self.assertEqual(len(gezeigt), 3 * 2 * achsen)               # jedes Rad ist zu sehen
            stand.rechne(manoever="Lenksprung", fahrzeug="Kleinwagen")
            stand.st.lade(json_datei)
            stand.warten()
            np.testing.assert_array_equal(stand.st.fahrten.a.aufzeichnung.tabelle(), lauf.aufzeichnung.tabelle())

    def test_legende_der_kraftpfeile(self):
        stand = Stand(self)
        for fahrzeug, newton in (("Limousine", 5e3), ("Kleintransporter 3,5 t", 10e3), ("Lkw 8x8 32 t", 40e3)):
            stand.rechne(manoever="Vollbremsung geradeaus", fahrzeug=fahrzeug)
            self.assertEqual(stand.st.takt(0).buehne.kraft_je_meter, newton, fahrzeug)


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
