# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""FletOberflaeche: das Fenster mit Flet."""
import logging
import time

import flet as ft

from steuerung import Gestaltung, Oberflaeche

from .anzeigeprogramm import Anzeigeprogramm
from .bausteine import Bausteine
from .bildflaeche import Bildflaeche
from .diagramm import Diagramm
from .dialoge import Dialoge
from .einstellungen import Einstellungsspalte
from .leisten import Ergebnis, Werkzeugleiste, Zeitleiste
from .tasten import Tasten
from .thema import Thema


class FletOberflaeche(Oberflaeche):
    """Flet zeichnet das Fenster in einem eigenen Programm. Hier läuft die Schleife, die es mit Inhalt versorgt."""
    name = "flet"
    LINKS, RAND = 300, 12        # Breite der linken Spalte und Abstand in Punkten
    LANGSAM = 1 / 30             # So lange wartet die Schleife höchstens auf ein Bild, in s
    ZEITWERTE = 1 / 20           # So oft laufen Uhr und Zahlen mit, in s
    WORTE = {"einstellung", "manoever", "fahrt", "ablauf", "zeit", "meldung", "export", "diagramm", "anzeige"}

    def __init__(self, steuerung, bildquelle):
        self._st, self._quelle = steuerung, bildquelle
        self._geaendert = set(self.WORTE)
        self._seite, self._laeuft, self._fehler = None, False, None
        self._zeit_gezeigt = 0.0

    # --- Aufbau ---
    def _baue(self):
        st, seite = self._st, self._seite
        seite.title, seite.padding, seite.spacing = Gestaltung.TITEL, self.RAND, 0
        fenster = seite.window
        fenster.width, fenster.height, fenster.min_width, fenster.min_height = 1440, 900, 1100, 700
        fenster.on_event = self._fensterereignis
        self._thema = Thema(seite)
        b = self._b = Bausteine(self._fokus)
        dialoge = Dialoge(seite, st)
        self._spalte = Einstellungsspalte(st, b, self.LINKS)
        self._werkzeuge = Werkzeugleiste(st, b, self._thema, dialoge, lambda: [d.groesse for d in self.diagramme], self.faerben)
        self.bilder = Bildflaeche(st, b, self._quelle)
        self._zeit = Zeitleiste(st, b)
        self.diagramme = [Diagramm(st, b, self._thema, g) for g in ("Querbeschleunigung", "Radlasten")]
        self._ergebnis = Ergebnis(st, b)
        rechts = ft.Column([self._werkzeuge.element, self.bilder.element, self._zeit.element,
                            ft.Row([d.element for d in self.diagramme], spacing=8), self._ergebnis.element],
                           expand=True, spacing=8)
        self._teile = (self._spalte, self._werkzeuge, self.bilder, self._zeit, *self.diagramme, self._ergebnis)
        self.tasten = Tasten(st, b, ft.Row([self._spalte.element, rechts], spacing=self.RAND, expand=True,
                                           vertical_alignment=ft.CrossAxisAlignment.STRETCH))
        self._ergebnis.faerben(self._thema.farben)
        seite.on_resize = self._anordnen
        seite.on_error = self._melde_fehler
        seite.add(ft.Container(self.tasten.element, expand=True))    # gibt dem Inhalt die Größe des Fensters
        self._anordnen()

    def _anordnen(self):
        """Verteilt den Platz neu, wenn sich das Fenster geändert hat. Das 3D-Bild bekommt den Rest."""
        breite = self._seite.width - self.LINKS - 3 * self.RAND
        for diagramm in self.diagramme:
            diagramm.setzeGroesse((breite - 8) // 2, max(200, int(self._seite.height * 0.27)))

    def faerben(self, dunkel):
        """Helles oder dunkles Farbschema."""
        self._thema.setze(dunkel)
        self._ergebnis.faerben(self._thema.farben)
        self._geaendert |= {"anzeige", "diagramm"}

    # --- Ereignisse ---
    async def _fokus(self):
        await self.tasten.fokus()

    def _fensterereignis(self, e):
        """Ist das Fenster nicht mehr vorn, kommt kein Loslassen mehr an. Dann gelten alle Tasten als losgelassen."""
        if e.type == ft.WindowEventType.BLUR:
            self._st.live.loslassen()

    @staticmethod
    def _melde_fehler(e):
        logging.getLogger(__name__).error("Fehler in der Oberfläche: %s", e.data)

    # --- Schleife ---
    async def ein_bild(self, dt):
        """Ein Durchgang: Steuerung, Anzeige, auf den Bildschirm warten."""
        zustand = self._st.takt(dt)
        worte = set(self._geaendert)
        jetzt = time.perf_counter()
        if worte == {"zeit"} and jetzt - self._zeit_gezeigt < self.ZEITWERTE:
            worte = set()                            # Jede Änderung geht an ein anderes Programm, das kostet Zeit
        if worte:
            self._zeit_gezeigt = jetzt
            self._geaendert.clear()
            for teil in self._teile:
                teil.auffrischen(worte)
            self._seite.update()
        if not self._st.export.video:
            self.bilder.zeigen(zustand)
        await self.bilder.warten(self.LANGSAM)

    async def _schleife(self):
        uhr = time.perf_counter()
        fuhr = False
        try:
            while self._laeuft:
                jetzt = time.perf_counter()
                dt, uhr = jetzt - uhr, jetzt
                await self.ein_bild(dt)
                if self._st.live.laeuft and not fuhr:
                    await self._fokus()              # Die Pfeiltasten sollen lenken und keinen Regler bewegen
                fuhr = self._st.live.laeuft
        except Exception as e:
            self._fehler = e
            await self._seite.window.destroy()

    async def _fenster(self, seite):
        self._seite, self._laeuft = seite, True
        seite.on_disconnect = seite.on_close = self._geschlossen
        self._baue()
        self._st.geaendert.verbinden(self._geaendert.add)
        seite.run_task(self._schleife)

    def _geschlossen(self):
        self._laeuft = False

    def starten(self):
        Anzeigeprogramm().bereitstellen()
        try:
            ft.run(self._fenster)
        finally:
            self._laeuft = False
            self._st.geaendert.trennen(self._geaendert.add)
        if self._fehler:
            raise self._fehler

    def beenden(self):
        if self._laeuft:
            self._laeuft = False
            self._seite.run_task(self._seite.window.destroy)
