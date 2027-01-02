# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Oberflaechenkatalog: weiß, welche Oberflächen es gibt, und lädt nur die gewählte."""
import importlib
import importlib.util
from typing import NamedTuple


class Eintrag(NamedTuple):
    """Wo eine Oberfläche steht und was sie braucht."""
    modul: str
    klasse: str
    pakete: tuple                # Namen zum Importieren
    anforderungen: str           # Datei mit den Versionen
    text: str


class Oberflaechenkatalog:
    """Neue Oberfläche: einen Ordner anlegen und hier eine Zeile ergänzen."""
    STANDARD = "fluent"
    _EINTRAEGE = {
        "fluent": Eintrag("oberflaechen.fluent", "FluentOberflaeche", ("PySide6",), "requirements.txt",
                          "Windows-11-Stil FluentWinUI3"),
        "dearpygui": Eintrag("oberflaechen.dearpygui_app", "DearPyGuiOberflaeche", ("dearpygui",),
                             "requirements-dearpygui.txt", "Werkzeug-Oberfläche Dear PyGui"),
        "flet": Eintrag("oberflaechen.flet_app", "FletOberflaeche", ("flet", "flet_desktop"), "requirements-flet.txt",
                        "Material 3 mit Flet"),
    }

    def namen(self):
        """Alle Oberflächen, deren Ordner vorhanden ist."""
        return [name for name, e in self._EINTRAEGE.items() if importlib.util.find_spec(e.modul)]

    def text(self, name):
        return self._EINTRAEGE[name].text

    def fehlende_pakete(self, name):
        """Was noch zu installieren ist. Im Normalfall leer."""
        return [p for p in self._EINTRAEGE[name].pakete if importlib.util.find_spec(p) is None]

    def installation(self, name):
        """Der Befehl, der die fehlenden Pakete holt."""
        return f"python -m pip install --require-hashes -r {self._EINTRAEGE[name].anforderungen}"

    def lade(self, name):
        """Klasse der Oberfläche. Erst jetzt wird ihre Bibliothek geladen."""
        eintrag = self._EINTRAEGE[name]
        return getattr(importlib.import_module(eintrag.modul), eintrag.klasse)
