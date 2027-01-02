# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Bausteine: Karte, Knopf, Auswahl, Schalter und Zahlenfeld. Gleiches Verhalten an jeder Stelle."""
from contextlib import contextmanager

import dearpygui.dearpygui as dpg


class Bausteine:
    """Erzeugt Bedienelemente im gerade offenen Behälter."""

    def __init__(self, thema):
        self._thema = thema
        self._sperrbar = []                  # was während einer Berechnung gesperrt ist
        self._eingaben = []                  # Textfelder

    # --- Behälter ---
    @contextmanager
    def karte(self, titel):
        """Zusammengehörige Einstellungen mit Überschrift."""
        with dpg.child_window(auto_resize_y=True, border=True) as karte:
            self._thema.gross(dpg.add_text(titel))
            yield karte

    # --- Elemente ---
    def knopf(self, text, tun, tipp="", sperrbar=False, **mehr):
        knopf = dpg.add_button(label=text, callback=lambda: tun(), **mehr)
        if tipp:
            self.hinweis(knopf, tipp)
        return self.merken(knopf, sperrbar)

    @staticmethod
    def hinweis(element, text):
        """Erscheint beim Darüberfahren. Ergebnis: das Textelement, falls sich der Hinweis ändert."""
        with dpg.tooltip(element, delay=0.5):
            return dpg.add_text(text)

    def auswahl(self, liste, tun, sperrbar=False, **mehr):
        """Klappliste. `tun` bekommt die Nummer des Eintrags."""
        return self.merken(dpg.add_combo(
            list(liste), callback=lambda feld, text: tun(dpg.get_item_configuration(feld)["items"].index(text)), **mehr), sperrbar)

    def schalter(self, text, tun, sperrbar=False, **mehr):
        return self.merken(dpg.add_checkbox(label=text, callback=lambda _, an: tun(an), **mehr), sperrbar)

    def eingabe(self, tun, sperrbar=False, **mehr):
        """Textfeld. `tun` läuft nach der Eingabetaste oder beim Verlassen des Felds."""
        feld = dpg.add_input_text(**mehr)
        with dpg.item_handler_registry() as register:
            dpg.add_item_deactivated_after_edit_handler(callback=lambda: tun(dpg.get_value(feld)))
        dpg.bind_item_handler_registry(feld, register)
        self._eingaben.append(feld)
        return self.merken(feld, sperrbar)

    def merken(self, element, sperrbar):
        if sperrbar:
            self._sperrbar.append(element)
        return element

    # --- Zustand ---
    def sperren(self, gesperrt):
        self._sperrbar = [e for e in self._sperrbar if dpg.does_item_exist(e)]
        for element in self._sperrbar:
            dpg.configure_item(element, enabled=not gesperrt)

    @property
    def wird_getippt(self):
        """Steht der Schreibpunkt in einem Textfeld? Dann gelten die Kurztasten nicht."""
        self._eingaben = [e for e in self._eingaben if dpg.does_item_exist(e)]
        return any(dpg.is_item_active(e) for e in self._eingaben)


class Zahlenfeld:
    """Beschriftung, Eingabefeld und Regler für eine `Stellgroesse`."""

    def __init__(self, bausteine, stellgroesse, tun):
        """`tun` bekommt den neuen Wert als Text."""
        self._groesse, self._tun = stellgroesse, tun
        g = stellgroesse
        with dpg.group() as self.element:
            with dpg.table(header_row=False, policy=dpg.mvTable_SizingStretchProp):
                dpg.add_table_column()
                dpg.add_table_column(width_fixed=True, init_width_or_weight=72)
                with dpg.table_row():
                    dpg.add_text(g.name + (f" in {g.einheit}" if g.einheit else ""), wrap=185)
                    self._feld = bausteine.eingabe(self._tippen, sperrbar=True, width=70)
            self._regler = bausteine.merken(dpg.add_slider_float(
                min_value=g.kleinster, max_value=g.groesster, format="", no_input=True, width=-1,
                callback=lambda _, wert: self._tun(f"{round(wert / g.schritt) * g.schritt:.3f}")), True)
        self._wert = None

    def _tippen(self, text):
        self._tun(text)
        self.setze(self._wert)               # War die Eingabe falsch, steht wieder der alte Wert da

    def setze(self, wert, gesperrt=None):
        self._wert = wert
        dpg.set_value(self._feld, self._groesse.text(wert))
        dpg.set_value(self._regler, wert)
        if gesperrt is not None:
            for element in (self._feld, self._regler):
                dpg.configure_item(element, enabled=not gesperrt)
