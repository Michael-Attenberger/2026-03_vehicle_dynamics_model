# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Startet das ganze Programm mit einer Variante und bedient es ohne Nutzer:
python -m tests.oberflaechen.fensterlauf VARIANTE ORDNER

Speichert Messwerte beider Fahrten und ein Video bei minimiertem Fenster. Der letzte Satz ist die Auswertung als JSON."""
import ctypes
import json
import os
import sys
import threading
import time
from pathlib import Path

import main
import steuerung
from modell import Fahrzeugkatalog
from oberflaechen import Oberflaechenkatalog


class Fensterlauf:
    """Hängt sich in den Takt der Steuerung. So läuft die Schleife der Oberfläche unverändert."""
    HOECHSTENS = 60.0                    # in s
    GEDULD = 8.0                         # so lange darf ein Fenster zum Wiederkommen brauchen, in s

    def __init__(self, variante, ordner):
        self._variante, self._ordner = variante, Path(ordner)
        self._oberflaeche = None
        self.ergebnis = {"variante": variante}

    def starten(self):
        lauf = self

        class Katalog(Oberflaechenkatalog):
            """Merkt sich die Oberfläche."""
            def lade(self, name):
                klasse = super().lade(name)

                def bauen(*werte):
                    lauf._oberflaeche = klasse(*werte)
                    return lauf._oberflaeche
                return bauen

        class Steuerung(steuerung.Steuerung):
            """Führt nach jedem Takt den Ablauf weiter."""
            def __init__(self, aufnahme):
                super().__init__(aufnahme, lauf._ordner, Fahrzeugkatalog(eigene=lauf._ordner / "eigene.json"))
                self._ablauf, self._bedingung = lauf.ablauf(self), lambda: not self.beschaeftigt
                self._ende = time.time() + lauf.HOECHSTENS

            def takt(self, dt):
                bild = super().takt(dt)
                if self._bedingung() or time.time() > self._ende:
                    self._bedingung = next(self._ablauf, lambda: False)
                return bild

        main.PROTOKOLL = self._ordner / "protokoll.log"
        main.Oberflaechenkatalog, steuerung.Steuerung = Katalog, Steuerung
        main.main(["--oberflaeche", self._variante])

    def ablauf(self, st):
        """Nach jedem `yield` geht es weiter, sobald die Bedingung gilt."""
        fertig = lambda: not st.beschaeftigt
        st.einstellungen.setzeFahrzeug("SUV")
        st.einstellungen.setzeFahrbahn("links", "nass")
        st.berechne("B")
        yield fertig
        anfang, zeit = time.time(), st.wiedergabe.zeit
        yield lambda: time.time() > anfang + 1
        self.ergebnis["spielt"] = st.wiedergabe.zeit > zeit
        st.export.messwerteSpeichern()
        self.ergebnis["csv"] = st.meldung
        st.export.videoStarten()
        self._minimieren()
        yield fertig
        self.ergebnis |= {"video": st.meldung, "fehler": st.fehler, "dauer": st.wiedergabe.dauer}
        if self._variante == "dearpygui":
            threading.Timer(self.GEDULD, self._aufgeben).start()
            self._hervorholen()
            yield lambda: threading.current_thread() is threading.main_thread()
        self._oberflaeche.beenden()

    def auswertung(self, beendet):
        print(json.dumps(self.ergebnis | {"beendet": beendet}), flush=True)

    def _aufgeben(self):
        """Dear PyGui wartet nach dem Hervorholen manchmal auf die nächste Mausbewegung. Hier gibt es keine Maus.
        Das Ergebnis steht dann schon fest. Das normale Beenden prüft test_dearpygui.py."""
        self.auswertung("Fenster kam nicht wieder")
        os._exit(0)

    def _minimieren(self):
        if self._variante == "fluent":
            self._oberflaeche.fenster.showMinimized()
        elif self._variante == "dearpygui":
            import dearpygui.dearpygui as dpg
            dpg.minimize_viewport()
        else:
            seite = self._oberflaeche.tasten.element.page
            seite.window.minimized = True
            seite.update()

    @staticmethod
    def _hervorholen():
        """Wie ein Klick auf das Symbol des Fensters. Dear PyGui selbst kann das nicht, solange es minimiert ist."""
        if sys.platform == "win32":
            fenster = ctypes.windll.user32.FindWindowW(None, steuerung.Gestaltung.TITEL)
            ctypes.windll.user32.ShowWindow(fenster, 9)
        elif sys.platform == "darwin":
            objc, zeiger = ctypes.CDLL("/usr/lib/libobjc.dylib"), ctypes.c_void_p
            objc.sel_registerName.restype = objc.objc_getClass.restype = zeiger
            befehl = objc.sel_registerName
            objc.objc_msgSend.restype, objc.objc_msgSend.argtypes = zeiger, [zeiger, zeiger]
            programm = objc.objc_msgSend(objc.objc_getClass(b"NSApplication"), befehl(b"sharedApplication"))
            fenster = objc.objc_msgSend(objc.objc_msgSend(programm, befehl(b"windows")), befehl(b"firstObject"))
            objc.objc_msgSend.argtypes = [zeiger, zeiger, zeiger, zeiger, ctypes.c_bool]
            objc.objc_msgSend(fenster, befehl(b"performSelectorOnMainThread:withObject:waitUntilDone:"),
                              befehl(b"deminiaturize:"), None, False)


if __name__ == "__main__":
    fensterlauf = Fensterlauf(*sys.argv[1:])
    fensterlauf.starten()
    fensterlauf.auswertung(True)
    os._exit(0)                          # ohne auf den Wecker zu warten
