# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Dialoge: Datei öffnen, Ordner wählen und Hilfe."""
import dearpygui.dearpygui as dpg

from steuerung import Gestaltung


class Dialoge:
    """Nutzt das eingebaute Dateifenster von Dear PyGui."""
    GROESSE = (760, 460)

    def __init__(self, steuerung, thema):
        self._st, self._thema = steuerung, thema
        self._hilfe = None

    def laden(self):
        """Gespeicherte Fahrt öffnen."""
        with self._dateifenster("Gespeicherte Fahrt öffnen", lambda _, wahl: self._gewaehlt(wahl)):
            dpg.add_file_extension(".json")

    def _gewaehlt(self, wahl):
        """Nur eine wirklich angeklickte Datei zählt."""
        dateien = list(wahl.get("selections", {}).values())
        if dateien:
            self._st.lade(dateien[0])

    def ordner(self):
        """Anderen Ordner für Ergebnisse wählen."""
        self._dateifenster("Ordner für Ergebnisse", lambda _, wahl: self._st.export.setzeOrdner(wahl["file_path_name"]),
                           directory_selector=True)

    def _dateifenster(self, titel, tun, **mehr):
        ordner = self._st.export.ordner
        return dpg.file_dialog(label=titel, callback=tun, cancel_callback=lambda: None, modal=True,
                               width=self.GROESSE[0], height=self.GROESSE[1],
                               default_path=str(ordner if ordner.is_dir() else ordner.parent), **mehr)

    def hilfe(self):
        """Zeigt daten/hilfe.md. Überschriften und Listen bleiben erkennbar, Fettschrift gibt es hier nicht."""
        if self._hilfe and dpg.does_item_exist(self._hilfe):
            dpg.delete_item(self._hilfe)
        b, h = dpg.get_viewport_client_width(), dpg.get_viewport_client_height()
        breite = min(820, b - 80)
        with dpg.window(label="Hilfe", modal=True, no_collapse=True, no_resize=True, width=breite, height=h - 96,
                        pos=((b - breite) // 2, 48)) as self._hilfe:
            self._thema.eng(self._hilfe)
            for zeile in Gestaltung.hilfetext().splitlines():
                text = zeile.replace("**", "").strip()
                if text.startswith("#"):
                    dpg.add_spacer(height=6)
                    self._thema.gross(dpg.add_text(text.lstrip("# ")))
                elif text.startswith("- "):
                    dpg.add_text(text[2:], bullet=True, wrap=breite - 60)
                elif text:
                    dpg.add_text(text, wrap=breite - 40)
