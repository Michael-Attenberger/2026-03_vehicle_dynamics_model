# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""DearPyGuiOberflaeche: das Fenster mit Dear PyGui."""
import time

import dearpygui.dearpygui as dpg

from steuerung import Gestaltung, Oberflaeche

from .bausteine import Bausteine
from .bildflaeche import Bildflaeche
from .diagramm import Diagramm
from .dialoge import Dialoge
from .einstellungen import Einstellungsspalte
from .leisten import Ergebnis, Werkzeugleiste, Zeitleiste
from .nebentakt import Nebentakt
from .tasten import Tasten
from .thema import Thema


class DearPyGuiOberflaeche(Oberflaeche):
    """Dear PyGui zeichnet das ganze Fenster bei jedem Bild neu. Die Schleife dafür steht hier."""
    name = "dearpygui"
    LINKS, RAND = 300, 12        # Breite der linken Spalte und Abstand in Punkten
    ZEILE = 38                   # Höhe einer Zeile mit Knöpfen
    KUERZESTES = 1 / 250         # Ein minimiertes Fenster wartet nicht auf den Bildschirm, in s
    WORTE = {"einstellung", "manoever", "fahrt", "ablauf", "zeit", "meldung", "export", "diagramm", "anzeige"}

    def __init__(self, steuerung, bildquelle):
        self._st = steuerung
        self._geaendert = set(self.WORTE)
        dpg.create_context()
        # Aufrufe laufen in der eigenen Schleife, sonst kämen sie aus einem anderen Thread
        dpg.configure_app(manual_callback_management=True)
        self._thema = Thema()
        self._b = Bausteine(self._thema)
        self._dialoge = Dialoge(steuerung, self._thema)
        self.tasten = Tasten(steuerung)
        self._baue(bildquelle)
        steuerung.geaendert.verbinden(self._geaendert.add)
        # Höher als der Bildschirm darf das Fenster nicht sein: Dear PyGui merkt nicht, wenn das System es kürzt
        dpg.create_viewport(title=Gestaltung.TITEL, width=1440, height=760, min_width=1100, min_height=700)
        dpg.setup_dearpygui()
        dpg.show_viewport()
        dpg.set_primary_window(self._fenster, True)
        self._masse, self._uhr = None, time.perf_counter()
        self._nebentakt = Nebentakt(steuerung)

    def _baue(self, bildquelle):
        st, b, t = self._st, self._b, self._thema
        with dpg.window() as self._fenster:
            with dpg.group(horizontal=True):
                self._spalte = Einstellungsspalte(st, b, t, self.LINKS)
                with dpg.group():
                    self._werkzeuge = Werkzeugleiste(st, b, t, self._dialoge, lambda: [d.groesse for d in self.diagramme],
                                                     self.faerben)
                    self._bilder = Bildflaeche(st, b, bildquelle)
                    self._zeit = Zeitleiste(st, b, t)
                    with dpg.group(horizontal=True):
                        self.diagramme = [Diagramm(st, b, t, g) for g in ("Querbeschleunigung", "Radlasten")]
                    self._ergebnis = Ergebnis(st, t)
        self._teile = (self._spalte, self._werkzeuge, self._bilder, self._zeit, *self.diagramme, self._ergebnis)

    def faerben(self, dunkel):
        """Helles oder dunkles Farbschema."""
        self._thema.setze(dunkel)
        for teil in (self._spalte, self._werkzeuge, self._zeit, *self.diagramme, self._ergebnis):
            teil.faerben()

    def _anordnen(self):
        """Verteilt den Platz neu, wenn sich Fenster oder Ergebnistext geändert haben."""
        masse = (dpg.get_viewport_client_width(), dpg.get_viewport_client_height(), self._ergebnis.hoehe)
        if masse == self._masse or masse[2] < 1:
            return
        self._masse = (b, h, fuss) = masse
        breite = b - self.LINKS - 2 * self.RAND - 8
        unten = max(200, int(h * 0.25))
        self._bilder.groesse(breite, max(160, h - unten - fuss - 3 * self.ZEILE - 2 * self.RAND - 16))
        self._zeit.setzeBreite(breite)
        for diagramm in self.diagramme:
            diagramm.setzeGroesse((breite - 8) // 2, unten)
        self._ergebnis.setzeBreite(breite)

    def ein_bild(self):
        """Ein Durchgang: Eingaben, Steuerung, Anzeige."""
        jetzt = time.perf_counter()
        dt, self._uhr = jetzt - self._uhr, jetzt
        dpg.run_callbacks(dpg.get_callback_queue())
        self.tasten.lesen(self._b.wird_getippt)
        self._bilder.maus()
        for diagramm in self.diagramme:
            diagramm.maus()
        zustand = self._st.takt(dt)
        worte = set(self._geaendert)
        self._geaendert.clear()
        for teil in self._teile if worte else ():
            teil.auffrischen(worte)
        self._anordnen()
        if not self._st.export.video:
            self._bilder.zeigen(zustand)
        with self._nebentakt.zeichnen():
            dpg.render_dearpygui_frame()
        rest = self.KUERZESTES - (time.perf_counter() - jetzt)
        if rest > 0:
            time.sleep(rest)

    def starten(self):
        try:
            while dpg.is_dearpygui_running():
                self.ein_bild()
        finally:
            self._nebentakt.beenden()
            self._st.geaendert.trennen(self._geaendert.add)
            dpg.destroy_context()

    def beenden(self):
        dpg.stop_dearpygui()
