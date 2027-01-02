# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Tasten: übersetzt die Tastennamen von Flet und gibt sie an die gemeinsame Tastatur weiter."""
import flet as ft


class Tasten:
    """Umschließt den ganzen Fensterinhalt. Gedrückt, gehalten und losgelassen kommen getrennt an."""
    NAMEN = {"ARROW_LEFT": "Left", "ARROW_RIGHT": "Right", "ARROW_UP": "Up", "ARROW_DOWN": "Down", "SPACE": "Space",
             "ESCAPE": "Esc", **{f"{art}_{n}": str(n) for art in ("DIGIT", "NUMPAD") for n in range(1, 10)}}
    EIGENE = ("Left", "Right", "Space")      # braucht ein gewählter Knopf oder Regler selbst

    def __init__(self, steuerung, bausteine, inhalt):
        self._st, self._b = steuerung, bausteine
        self.element = ft.KeyboardListener(inhalt, autofocus=True, on_key_down=self.gedrueckt, on_key_up=self.losgelassen,
                                           on_key_repeat=self.gehalten)

    @classmethod
    def name(cls, taste):
        """Gemeinsamer Name einer Taste von Flet, zum Beispiel "Left" oder "W"."""
        roh = getattr(taste, "name", str(taste)).upper()
        return cls.NAMEN.get(roh, roh)

    async def fokus(self):
        """Ab jetzt kommen Tasten wieder hier an und nicht bei einem Regler."""
        await self.element.focus()

    def _gilt(self, name):
        """Beim freien Fahren gelten alle Tasten, sonst nicht beim Tippen und nicht auf einem gewählten Element."""
        if self._st.live.laeuft:
            return True
        return not self._b.wird_getippt and not (self._b.etwas_gewaehlt and name in self.EIGENE)

    def gedrueckt(self, e):
        name = self.name(e.key)
        if self._gilt(name):
            self._st.tastatur.taste(name, True)

    def gehalten(self, e):
        """Nur die Einzelbilder laufen weiter, solange die Taste gehalten wird."""
        if self.name(e.key) in ("Left", "Right") and not self._st.live.laeuft:
            self.gedrueckt(e)

    def losgelassen(self, e):
        self._st.tastatur.taste(self.name(e.key), False)
