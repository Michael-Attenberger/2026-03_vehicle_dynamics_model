# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Abnahme D7 und A24 für Flet: benutzt jede Funktion über ihr Bedienelement. Öffnet kurz ein Fenster."""
import asyncio
import hashlib
import importlib.util
import inspect
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from szene import Bildprozess

from ..steuerung.stand import Stand

DA = importlib.util.find_spec("flet") and importlib.util.find_spec("flet_desktop")


@unittest.skipUnless(DA, "Flet ist nicht installiert")
class Flet(unittest.TestCase):
    """Ruft dieselben Funktionen auf, die Flet nach einem Klick oder Tastendruck aufruft."""

    def setUp(self):
        import flet as ft

        from oberflaechen.flet_app import FletOberflaeche
        from oberflaechen.flet_app.anzeigeprogramm import Anzeigeprogramm
        if not Anzeigeprogramm().vorhanden:
            self.skipTest("Das Anzeigeprogramm von Flet ist noch nicht geladen. Bitte die Variante einmal starten.")
        self.ft, self.prozess = ft, Bildprozess()
        self.addCleanup(self.prozess.beenden)
        self.stand = Stand(self, self.prozess)
        self.st = self.stand.st
        self.fenster = FletOberflaeche(self.st, self.prozess)
        self.absturz = None

    def starte(self, ablauf):
        """Öffnet das Fenster und führt den Ablauf darin aus."""
        takt = self.st.takt

        def erster_takt(dt):
            self.st.takt = takt
            self.seite.run_task(ausfuehren)
            return takt(dt)

        async def ausfuehren():
            try:
                await ablauf()
            except BaseException as e:
                self.absturz = e
            self.fenster.beenden()

        self.st.takt = erster_takt
        self.fenster.starten()
        self.st.aufraeumen()
        if self.absturz:
            raise self.absturz

    @property
    def seite(self):
        return self.fenster.tasten.element.page

    async def warten(self, bedingung=None, hoechstens=40.0):
        ende = time.time() + hoechstens
        await asyncio.sleep(0.1)
        while bedingung and not bedingung():
            self.assertLess(time.time(), ende, "Zeit abgelaufen. " + self.st.meldung)
            await asyncio.sleep(0.01)

    async def fertig(self):
        await self.warten(lambda: not self.st.beschaeftigt)

    def elemente(self):
        """Alle Elemente des Fensters, auch verschachtelte."""
        offen = [self.fenster.tasten.element]
        while offen:
            element = offen.pop()
            yield element
            kinder = [getattr(element, "content", None), *(getattr(element, "controls", None) or ())]
            offen += [k for k in kinder if isinstance(k, self.ft.Control)]

    async def bediene(self, element, ereignis, *werte):
        self.assertFalse(element.disabled)
        ergebnis = getattr(element, ereignis)(*werte)
        if inspect.isawaitable(ergebnis):
            await ergebnis
        await self.warten()

    async def klicke(self, text):
        """Knopf mit dieser Beschriftung oder diesem Hinweis."""
        knopf = next(e for e in self.elemente() if text in (getattr(e, "content", None), getattr(e, "tooltip", None))
                     and hasattr(e, "on_click"))
        await self.bediene(knopf, "on_click")

    async def waehle(self, eintrag, nummer=0):
        """Klappliste mit diesem Eintrag. Gibt es mehrere, zählt `nummer` in der Reihenfolge des Fensters."""
        felder = [e for e in self.elemente() if isinstance(e, self.ft.Dropdown) and eintrag in [o.key for o in e.options]]
        feld = felder[::-1][nummer]                              # `elemente` beginnt unten rechts
        feld.value = eintrag
        await self.bediene(feld, "on_select")

    def zeile(self, text, art):
        """Element dieser Art, das in derselben Zeile oder Gruppe wie der Text steht."""
        for gruppe in self.elemente():
            teile = getattr(gruppe, "controls", None) or ()
            texte = [t for e in teile for t in (e, *(getattr(e, "controls", None) or ()))]
            if any(isinstance(t, self.ft.Text) and str(t.value).startswith(text) for t in texte):
                treffer = [e for e in teile if isinstance(e, art)]
                if treffer:
                    return treffer[0]
        raise AssertionError(text)

    async def schalte(self, text, an):
        schalter = self.zeile(text, self.ft.Switch)
        schalter.value = an
        await self.bediene(schalter, "on_change")

    async def schiebe(self, name, wert):
        regler = self.zeile(name, self.ft.Slider)
        regler.value = wert
        await self.bediene(regler, "on_change")
        await self.bediene(regler, "on_change_end")

    def gibt_es(self, name):
        """Steht dieser Text im Fenster und ist er nicht ausgeblendet?"""
        text = [e for e in self.elemente() if isinstance(e, self.ft.Text) and str(e.value).startswith(name)]
        return bool(text) and all(e.visible for e in self.elemente() if text[0] in (getattr(e, "controls", None) or ()))

    async def taste(self, name, unten=True):
        tasten = self.fenster.tasten.element
        (tasten.on_key_down if unten else tasten.on_key_up)(SimpleNamespace(key=getattr(self.ft.KeyboardKey, name)))
        await self.warten()

    def test_fahrten_wiedergabe_speichern(self):
        async def ablauf():
            st = self.st
            await self.klicke("Fahrt A berechnen")
            await self.fertig()
            await self.waehle("SUV")
            await self.klicke("Fahrt B berechnen")
            await self.fertig()
            self.assertEqual(st.fahrten.b.auftrag.fahrzeug, "SUV")
            await self.klicke("Start und Pause")
            self.assertFalse(st.wiedergabe.spielt)
            zeit = st.wiedergabe.zeit
            await self.klicke("Ein Bild vor")
            self.assertGreater(st.wiedergabe.zeit, zeit)
            await self.taste("DIGIT_3")
            self.assertEqual(st.anzeige.auswahl[0], 2)
            await self.taste("SPACE")
            self.assertTrue(st.wiedergabe.spielt)
            await self.taste("ARROW_LEFT")
            self.assertFalse(st.wiedergabe.spielt)
            for name in ("Reibungskreis", "Radlasten"):
                await self.waehle(name)
            for knopf, muster in (("Bild", "*_Ansicht.png"), ("Diagramme", "*_Diagramme.png"), ("Messwerte", "*.csv")):
                await self.klicke(knopf)
                await self.fertig()
                self.assertFalse(st.fehler, st.meldung)
                self.assertTrue(self.stand.dateien(muster), knopf)
            await self.klicke("Video")
            self.assertTrue(st.export.video)
            await self.klicke("Abbrechen")
            self.assertIn("abgebrochen", st.meldung)
            await self.klicke("Helles oder dunkles Farbschema")
            await self.klicke("Hilfe")
            # Eingabefeld: falscher Wert wird abgelehnt, der alte steht wieder da. Beim Tippen ruhen die Kurztasten.
            feld = next(e for e in self.elemente() if isinstance(e, self.ft.TextField) and e.value == "50")
            feld.on_focus()
            await self.taste("SPACE")
            self.assertFalse(st.wiedergabe.spielt)
            feld.value = "999"
            await self.bediene(feld, "on_blur")
            self.assertEqual((st.fehler, feld.value), (True, "50"))
        self.starte(ablauf)

    def test_einstellungen(self):
        async def datei(*_):
            return [SimpleNamespace(path=str(self.stand.dateien("*Kleinwagen*.json")[-1]))]

        async def ablauf():
            st, e, a = self.st, self.st.einstellungen, self.st.anzeige
            await self.waehle("Kleinwagen")
            await self.klicke("Fahrzeugdaten ändern")
            await self.schiebe("Masse", 1500)
            await self.waehle("Allrad")
            self.assertEqual((e.regler["masse"], e.regler["antrieb"]), (1500, "allrad"))
            name = next(f for f in self.elemente() if isinstance(f, self.ft.TextField) and f.hint_text == "Eigener Name")
            name.value = "Testauto"
            await self.klicke("Sichern")
            self.assertIn("Testauto", e.fahrzeuge)
            await self.waehle("Kleinwagen")
            await self.schiebe("Masse", 1500)
            await self.klicke("Ausgangswerte")
            self.assertEqual(e.regler["masse"], 1150)
            self.assertFalse(self.gibt_es("Rekuperation"))               # nur bei Elektroautos
            await self.waehle("Kleinwagen BEV")
            self.assertTrue(self.gibt_es("Rekuperation"))
            await self.schiebe("Rekuperation", 1.5)
            self.assertEqual(e.regler["rekuperation"], 1.5)
            await self.waehle("Kleinwagen")
            self.assertFalse(self.gibt_es("Rekuperation"))
            await self.klicke("Fahrzeugdaten schließen")
            await self.waehle("nass", 0)
            await self.waehle("Schnee", 1)
            self.assertEqual((e.links, e.rechts), ("nass", "Schnee"))
            await self.waehle("Vollbremsung geradeaus")
            await self.schiebe("Tempo in", 60)
            await self.schalte("ABS", False)
            await self.klicke("Fahrt A berechnen")
            await self.fertig()
            auftrag = st.fahrten.a.auftrag
            self.assertEqual((auftrag.parameter["tempo"], auftrag.abs_an, auftrag.rechts), (60, False, "Schnee"))
            for text, wert in (("Kräfte an den Rädern", "kraefte"), ("Schwimmwinkel", "schwimmwinkel"),
                               ("Reifenspuren", "spur"), ("Draufsicht dreht mit", "dreht_mit"),
                               ("Instrumente", "instrumente"), ("Bordcomputer", "bordcomputer"),
                               ("Momentanpolachse", "momentanpolachse")):
                vorher = getattr(a, wert)
                await self.schalte(text, not vorher)
                self.assertEqual(getattr(a, wert), not vorher, text)
            await self.waehle("3-fach")
            self.assertEqual(a.verstaerkung, 3)
            await self.waehle("Cockpit", 1)
            self.assertEqual(a.auswahl[1], 1)
            await self.waehle("0,25x")
            self.assertEqual(st.wiedergabe.tempo, 0.25)
            await self.klicke("Messwerte")
            gespeichert = st.fahrten.a
            with mock.patch.object(self.ft.FilePicker, "pick_files", datei):
                await self.klicke("Laden")
            await self.fertig()
            self.assertIsNot(st.fahrten.a, gespeichert)
            self.assertEqual(st.fahrten.a.ergebnis, gespeichert.ergebnis)
        self.starte(ablauf)

    def test_a24_fahrzeugarten(self):
        async def ablauf():
            st = self.st
            await self.waehle("Vollbremsung geradeaus")
            for name, masse, tempo, waehlbar in (
                    ("Lkw 8x8 32 t", (16000, 32000), 90, False), ("Kleintransporter 3,5 t", (2200, 3500), 160, True),
                    ("SUV", (800, 3000), 200, True), ("Lkw 6x2 26 t", (10500, 26000), 90, False)):
                await self.waehle(name)
                regler = self.zeile("Masse", self.ft.Slider)
                self.assertEqual((regler.min, regler.max), masse, name)
                self.assertEqual(self.zeile("Tempo in", self.ft.Slider).max, tempo, name)
                self.assertEqual(self.gibt_es("Antriebsart"), waehlbar, name)
            await self.schiebe("Masse", 12000)
            self.assertEqual(st.einstellungen.regler["masse"], 12000)
            await self.klicke("Fahrt A berechnen")
            await self.fertig()
            await self.waehle("Kleinwagen")
            await self.klicke("Fahrt B berechnen")
            await self.fertig()
            self.assertEqual([len(auto.raeder) for auto in st.takt(0).autos], [6, 4])
            await self.waehle("Radlasten Achse 3 und 4")
            self.assertIn("Radlasten Achse 3 und 4", [d.groesse for d in self.fenster.diagramme])
            await self.waehle("SUV")
            await self.klicke("Fahrt A berechnen")                       # diese Räder gibt es jetzt nicht mehr
            await self.fertig()
            await self.warten()
            self.assertNotIn("Radlasten Achse 3 und 4", [d.groesse for d in self.fenster.diagramme])
            self.assertFalse(st.fehler, st.meldung)
        self.starte(ablauf)

    def test_a30_traktoren(self):
        async def ablauf():
            st = self.st
            await self.waehle("Vollbremsung geradeaus")
            for name, masse, tempo, hinten, vorn, abs_an in (
                    ("Fendt 500 Vario (516)", (6850, 11750), 50, False, True, False),
                    ("Lkw 13 t", (6300, 13000), 90, True, True, True),
                    ("Fendt 1100 Vario MT (1167)", (18805, 27000), 40, False, False, False),
                    ("SUV", (800, 3000), 200, True, True, True)):
                await self.waehle(name)
                regler = self.zeile("Masse", self.ft.Slider)
                self.assertEqual((regler.min, regler.max), masse, name)
                self.assertEqual(self.zeile("Tempo in", self.ft.Slider).max, tempo, name)
                self.assertEqual((self.gibt_es("Federn hinten"), self.gibt_es("Stabilisator vorn")), (hinten, vorn), name)
                self.assertEqual(self.zeile("ABS", self.ft.Switch).value, abs_an, name)
            await self.waehle("Doppelter Spurwechsel")
            await self.waehle("Fendt 1100 Vario MT (1167)")
            await self.klicke("Fahrt A berechnen")
            await self.fertig()
            await self.waehle("Kleinwagen")
            await self.klicke("Fahrt B berechnen")
            self.assertTrue(st.fehler)
            self.assertIn("verschieden lang", st.meldung)
            await self.waehle("Fendt 200 Vario (211)")
            await self.klicke("Fahrt B berechnen")
            await self.fertig()
            self.assertEqual([len(auto.raeder) for auto in st.takt(0).autos], [8, 4])
            self.assertFalse(st.fehler, st.meldung)
        self.starte(ablauf)

    def test_freies_fahren(self):
        async def ablauf():
            st = self.st
            await self.waehle("Freies Fahren")
            await self.klicke("Freie Fahrt starten")
            await self.taste("W")
            await self.warten(lambda: st.wiedergabe.a.lage.werte[7] > 10)
            await self.taste("ARROW_LEFT")
            await self.warten(lambda: st.wiedergabe.a.lage.werte[6] > 1)
            await self.taste("ARROW_LEFT", False)
            await self.warten(lambda: abs(st.wiedergabe.a.lage.werte[6]) < 0.5)
            await self.taste("I")
            await self.taste("B")
            await self.taste("M")
            self.assertEqual((st.anzeige.instrumente, st.anzeige.bordcomputer, st.anzeige.momentanpolachse, st.live.laeuft),
                             (False, True, True, True))
            await self.taste("ESCAPE")
            self.assertFalse(st.live.laeuft)
            await self.taste("I")
            self.assertTrue(st.anzeige.instrumente)
            await self.klicke("Als Fahrt B wiederholen")
            await self.fertig()
            self.assertIsNotNone(st.fahrten.b)
        self.starte(ablauf)


@unittest.skipUnless(DA, "Flet ist nicht installiert")
class Laden(unittest.TestCase):
    """R8: Das Anzeigeprogramm wird nur mit richtiger Prüfsumme benutzt. Läuft ohne Internet."""

    def test_pruefsumme(self):
        from oberflaechen.flet_app.anzeigeprogramm import Anzeigeprogramm
        with tempfile.TemporaryDirectory() as temp:
            ordner = Path(temp)
            (ordner / "probe.zip").write_bytes(b"Inhalt")

            class Probe(Anzeigeprogramm):
                """Lädt eine kleine Datei aus dem eigenen Ordner."""
                PRUEFSUMMEN = {"probe.zip": hashlib.sha256(b"Inhalt").hexdigest()}

            saetze = []
            probe = Probe("probe.zip", ordner.as_uri() + "/", ordner / "lager", saetze.append)
            self.assertFalse(probe.vorhanden)
            probe.laden(ordner / "ziel")
            self.assertEqual((ordner / "ziel").read_bytes(), b"Inhalt")
            self.assertIn(str(ordner / "lager"), saetze[0])              # Ort ist genannt
            (ordner / "probe.zip").write_bytes(b"veraendert")
            with self.assertRaisesRegex(SystemExit, "verändert"):
                probe.laden(ordner / "ziel")
            (ordner / "probe.zip").unlink()
            with self.assertRaisesRegex(SystemExit, "nicht laden"):
                probe.laden(ordner / "ziel")
            with self.assertRaisesRegex(SystemExit, "keine geprüfte Datei"):
                Probe("anderes.zip", ordner.as_uri() + "/", ordner / "lager", saetze.append).laden(ordner / "ziel")


if __name__ == "__main__":
    unittest.main()
