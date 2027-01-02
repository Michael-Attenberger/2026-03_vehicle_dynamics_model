# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Bildflaeche: zeigt die fertigen 3D-Bilder der Bildquelle und nimmt die Maus entgegen."""
import asyncio
import time

import flet as ft


class Bildflaeche:
    """Ein großes oder vier kleine Bilder. Bei einem Video steht hier der Fortschritt.

    Jedes Bild geht an das getrennte Anzeigeprogramm. In voller Auflösung ist das zu viel für eine flüssige Bewegung,
    deshalb ist ein bewegtes Bild halb so fein. Sobald es steht, kommt es in voller Auflösung."""
    FEIN, GROB = 2, 1            # Bildpunkte je Punkt der Oberfläche
    RUHE = 0.25                  # so lange muss das Bild stehen, in s
    GEDULD = 1.0                 # so lange wird auf die Rückmeldung zu einem Bild gewartet, in s
    RADSTUFE = 50                # so viele Punkte meldet eine Stufe am Mausrad

    def __init__(self, steuerung, bausteine, bildquelle):
        self._st, self._quelle = steuerung, bildquelle
        self._punkte = None                  # Breite und Höhe auf dem Bildschirm
        self._zustand, self._bewegt = None, 0.0
        self._nummer, self._auftrag = 0, None
        self._dreht = False
        self._gezeigt = False                # War schon ein Bild zu sehen?
        self._bild = ft.RawImage(
            fit=ft.BoxFit.FILL, filter_quality=ft.FilterQuality.MEDIUM, ack_timeout=self.GEDULD)
        self._maus = ft.GestureDetector(
            self._bild, on_double_tap_down=self._doppelklick, on_pan_start=self._beginne, on_pan_update=self._ziehe,
            on_scroll=self._rad, drag_interval=16, left=0, top=0, right=0, bottom=0)
        self._warten = bausteine.leise("Die 3D-Ansicht wird vorbereitet …")
        self._text, self._balken = bausteine.text(), ft.ProgressBar(width=360, value=0)
        self._fortschritt = ft.Column(
            [self._text, self._balken, bausteine.knopf("Abbrechen", steuerung.export.abbrechen, art=ft.OutlinedButton)],
            tight=True, visible=False, horizontal_alignment=ft.CrossAxisAlignment.CENTER)
        self.element = ft.Container(
            ft.Stack([ft.Container(self._warten, alignment=ft.Alignment.CENTER, left=0, top=0, right=0, bottom=0), self._maus,
                      ft.Container(self._fortschritt, alignment=ft.Alignment.CENTER, left=0, top=0, right=0, bottom=0)]),
            expand=True, border_radius=12, clip_behavior=ft.ClipBehavior.ANTI_ALIAS, on_size_change=self._neue_groesse,
            size_change_interval=50)

    def _neue_groesse(self, e):
        self._punkte = (e.width, e.height)

    def zeigen(self, zustand):
        """Gibt den Zustand weiter und schickt das neueste fertige Bild los, falls das vorige schon zu sehen ist."""
        if self._punkte is None:
            return
        jetzt = time.perf_counter()
        if zustand is not self._zustand:
            self._zustand, self._bewegt = zustand, jetzt
        teiler = self.GROB if jetzt - self._bewegt < self.RUHE else self.FEIN
        self._quelle.groesse(*(round(p * teiler) for p in self._punkte), teiler)
        self._quelle.zeigen(zustand)
        if self._auftrag is not None and not self._auftrag.done():
            return
        bild = self._quelle.neuestes()
        if bild is not None and bild.nummer != self._nummer:
            self._nummer = bild.nummer
            self._auftrag = asyncio.create_task(self._schicken(bild.breite, bild.hoehe, bytes(bild.punkte)))

    async def _schicken(self, breite, hoehe, punkte):
        """Endet, sobald das Bild zu sehen ist. Ein verdecktes Fenster antwortet manchmal nicht, das stört nicht."""
        try:
            await self._bild.render_rgba(breite, hoehe, punkte, premultiplied=True)
        except (TimeoutError, RuntimeError):
            return
        if not self._gezeigt:
            self._gezeigt, self._warten.visible = True, False
            self._warten.update()

    async def warten(self, hoechstens):
        """Wartet, bis das letzte Bild zu sehen ist. So läuft die Schleife im Takt des Bildschirms."""
        if self._auftrag is None or self._auftrag.done():
            await asyncio.sleep(min(hoechstens, 1 / 120))
        else:
            await asyncio.wait({self._auftrag}, timeout=hoechstens)

    def auffrischen(self, worte):
        if "export" in worte:
            export = self._st.export
            self._fortschritt.visible, self._maus.visible = export.video, not export.video
            self._warten.visible = not export.video and not self._gezeigt
            self._text.value = f"Video wird gespeichert … {100 * export.anteil:.0f} %"
            self._balken.value = export.anteil

    # --- Maus ---
    def _nummer_bei(self, ort):
        """Nummer des Bilds an diesem Ort."""
        if not self._st.anzeige.vier:
            return 0
        breite, hoehe = self._punkte
        return int(ort.x > breite / 2) + 2 * int(ort.y > hoehe / 2)

    def _doppelklick(self, e):
        self._st.anzeige.umschalten(self._nummer_bei(e.local_position))

    def _beginne(self, e):
        self._dreht = self._st.anzeige.ist_frei(self._nummer_bei(e.local_position))

    def _ziehe(self, e):
        if self._dreht and e.local_delta:
            self._st.anzeige.drehen(e.local_delta.x, e.local_delta.y)

    def _rad(self, e):
        if self._st.anzeige.ist_frei(self._nummer_bei(e.local_position)):
            self._st.anzeige.zoomen(-e.scroll_delta.y / self.RADSTUFE)
