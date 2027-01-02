# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Dialoge: Datei öffnen, Ordner wählen und Hilfe."""
import flet as ft

from steuerung import Gestaltung

from .thema import Thema


class Dialoge:
    """Dateien und Ordner wählt der Nutzer im Fenster des Betriebssystems."""

    def __init__(self, seite, steuerung):
        self._seite, self._st = seite, steuerung
        self._dateien = ft.FilePicker()

    def _anfang(self):
        """In diesem Ordner beginnt die Auswahl."""
        ordner = self._st.export.ordner
        return str(ordner if ordner.is_dir() else ordner.parent)

    async def laden(self):
        """Gespeicherte Fahrt öffnen."""
        wahl = await self._dateien.pick_files("Gespeicherte Fahrt öffnen", self._anfang(), ft.FilePickerFileType.CUSTOM,
                                              ["json"])
        if wahl:
            self._st.lade(wahl[0].path)

    async def ordner(self):
        """Anderen Ordner für Ergebnisse wählen."""
        pfad = await self._dateien.get_directory_path("Ordner für Ergebnisse", self._anfang())
        if pfad:
            self._st.export.setzeOrdner(pfad)

    def hilfe(self):
        """Zeigt daten/hilfe.md."""
        text = ft.Markdown(Gestaltung.hilfetext(), selectable=True, md_style_sheet=ft.MarkdownStyleSheet(
            p_text_style=ft.TextStyle(size=Thema.NORMAL), h1_text_style=ft.TextStyle(size=20, weight=ft.FontWeight.W_600),
            h2_text_style=ft.TextStyle(size=Thema.GROSS, weight=ft.FontWeight.W_600), block_spacing=8))
        self._seite.show_dialog(ft.AlertDialog(
            content=ft.Column([text], width=720, scroll=ft.ScrollMode.AUTO),
            actions=[ft.TextButton("Schließen", on_click=lambda: self._seite.pop_dialog())]))
