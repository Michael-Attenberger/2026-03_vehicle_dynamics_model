# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Tasten: liest gedrückte Tasten und gibt sie an die gemeinsame Tastatur weiter."""
import time

import dearpygui.dearpygui as dpg


class Tasten:
    """Fragt einmal je Bildschirmbild nach. So bleibt keine Taste hängen, wenn das Fenster den Fokus verliert."""
    NAMEN = {**{getattr(dpg, f"mvKey_{z}"): str(z) for z in range(1, 10)},
             **{getattr(dpg, f"mvKey_{b}"): b for b in "ABDIMRSW"},
             dpg.mvKey_Left: "Left", dpg.mvKey_Right: "Right", dpg.mvKey_Up: "Up", dpg.mvKey_Down: "Down",
             dpg.mvKey_Spacebar: "Space", dpg.mvKey_Escape: "Esc"}
    WARTEN, FOLGE = 0.4, 0.06    # Gehaltene Pfeiltasten: erst warten, dann wiederholen, in s

    def __init__(self, steuerung, gedrueckt=dpg.is_key_down):
        """gedrueckt(taste) sagt, ob eine Taste unten ist."""
        self._st, self._gedrueckt = steuerung, gedrueckt
        self._unten = {}                     # Taste -> wann sie das nächste Mal zählt

    def lesen(self, wird_getippt):
        """`wird_getippt`: Der Nutzer schreibt gerade in ein Feld. Dann gelten nur die Fahrtasten."""
        jetzt = time.perf_counter()
        for taste, name in self.NAMEN.items():
            unten = self._gedrueckt(taste)
            if not unten:
                if self._unten.pop(taste, None):
                    self._st.tastatur.taste(name, False)
            elif taste not in self._unten:
                self._unten[taste] = jetzt + self.WARTEN
                if self._st.live.laeuft or not wird_getippt:
                    self._st.tastatur.taste(name, True)
            elif name in ("Left", "Right") and not self._st.live.laeuft and not wird_getippt and jetzt > self._unten[taste]:
                self._unten[taste] = jetzt + self.FOLGE
                self._st.tastatur.taste(name, True)
