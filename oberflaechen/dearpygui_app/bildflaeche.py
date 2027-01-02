# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Bildflaeche: zeigt die fertigen 3D-Bilder der Bildquelle und nimmt die Maus entgegen."""
import dearpygui.dearpygui as dpg
import numpy as np

from .thema import Thema


class Bildflaeche:
    """Ein großes oder vier kleine Bilder in einer Textur. Bei einem Video steht hier der Fortschritt."""

    def __init__(self, steuerung, bausteine, bildquelle):
        self._st, self._quelle = steuerung, bildquelle
        self._lager = dpg.add_texture_registry()
        self._textur, self._puffer, self._masse, self._nummer = None, None, None, 0
        self._zieht = None                   # letzter Ort der Maus, während die freie Kamera gedreht wird
        self._war_unten = False
        with dpg.child_window(border=False, no_scrollbar=True, no_scroll_with_mouse=True) as self.element:
            self._bild = None
            self._warten = dpg.add_text("Die 3D-Ansicht wird vorbereitet …")
            with dpg.group(show=False) as self._fortschritt:
                self._abstand = dpg.add_spacer(height=80)
                with dpg.group(horizontal=True):
                    self._einzug = dpg.add_spacer(width=10)
                    with dpg.group():
                        self._text = dpg.add_text("")
                        self._balken = dpg.add_progress_bar(width=360, height=10)
                        bausteine.knopf("Abbrechen", steuerung.export.abbrechen)
        with dpg.handler_registry():
            dpg.add_mouse_wheel_handler(callback=lambda _, stufen: self._rad(stufen))

    def groesse(self, breite, hoehe):
        """Größe in Punkten."""
        dpg.configure_item(self.element, width=breite, height=hoehe)
        dpg.configure_item(self._abstand, height=max(8, hoehe // 2 - 50))
        dpg.configure_item(self._einzug, width=max(8, breite // 2 - 190))
        if self._bild:
            dpg.configure_item(self._bild, width=breite, height=hoehe)
        self._punkte = (breite, hoehe)
        self._quelle.groesse(breite * Thema.SCHARF, hoehe * Thema.SCHARF, Thema.SCHARF)

    def zeigen(self, zustand):
        """Gibt den Zustand weiter und holt das neueste fertige Bild ab."""
        self._quelle.zeigen(zustand)
        bild = self._quelle.neuestes()
        if bild is None or bild.nummer == self._nummer:
            return
        self._nummer = bild.nummer
        if self._masse != (bild.breite, bild.hoehe):
            self._neue_textur(bild.breite, bild.hoehe)
        # Dear PyGui erwartet Kommazahlen von 0 bis 1
        np.multiply(np.frombuffer(bild.punkte, np.uint8), 1 / 255, out=self._puffer, dtype=np.float32, casting="unsafe")
        dpg.set_value(self._textur, self._puffer)

    def _neue_textur(self, breite, hoehe):
        self._masse = (breite, hoehe)
        dpg.configure_item(self._warten, show=False)
        self._puffer = np.zeros(breite * hoehe * 4, np.float32)
        alt_bild, alt_textur = self._bild, self._textur
        self._textur = dpg.add_raw_texture(breite, hoehe, self._puffer, format=dpg.mvFormat_Float_rgba, parent=self._lager)
        self._bild = dpg.add_image(self._textur, width=self._punkte[0], height=self._punkte[1], parent=self.element,
                                   show=not self._st.export.video)
        if alt_bild:
            dpg.delete_item(alt_bild)
            dpg.delete_item(alt_textur)

    def auffrischen(self, worte):
        if "export" in worte:
            video = self._st.export.video
            dpg.configure_item(self._fortschritt, show=video)
            if self._bild:
                dpg.configure_item(self._bild, show=not video)
            dpg.set_value(self._text, f"Video wird gespeichert … {100 * self._st.export.anteil:.0f} %")
            dpg.set_value(self._balken, self._st.export.anteil)

    # --- Maus ---
    def _unter_der_maus(self):
        """Nummer des Bilds unter der Maus oder None."""
        if not self._bild or not dpg.is_item_hovered(self._bild):
            return None
        if not self._st.anzeige.vier:
            return 0
        x, y = (m - o for m, o in zip(dpg.get_mouse_pos(local=False), dpg.get_item_rect_min(self._bild)))
        return (x > self._punkte[0] / 2) + 2 * (y > self._punkte[1] / 2)

    def _rad(self, stufen):
        bild = self._unter_der_maus()
        if bild is not None and self._st.anzeige.ist_frei(bild):
            self._st.anzeige.zoomen(stufen)

    def maus(self):
        """Einmal je Bildschirmbild: Doppelklick und Ziehen."""
        unten, neu = dpg.is_mouse_button_down(dpg.mvMouseButton_Left), False
        if unten and not self._war_unten:
            neu = True
        self._war_unten = unten
        if not unten:
            self._zieht = None
            return
        ort = dpg.get_mouse_pos(local=False)
        if neu:
            bild = self._unter_der_maus()
            if bild is None:
                return
            if dpg.is_mouse_button_double_clicked(dpg.mvMouseButton_Left):
                self._st.anzeige.umschalten(bild)
            elif self._st.anzeige.ist_frei(bild):
                self._zieht = ort
        elif self._zieht and ort != self._zieht:
            self._st.anzeige.drehen(ort[0] - self._zieht[0], ort[1] - self._zieht[1])
            self._zieht = ort
