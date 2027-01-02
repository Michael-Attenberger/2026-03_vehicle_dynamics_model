# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Bausteine: Karte, Knopf, Auswahl, Schalter und Zahlenfeld. Gleiches Verhalten an jeder Stelle."""
from inspect import isawaitable

import flet as ft

from .thema import Thema


class Bausteine:
    """Erzeugt Bedienelemente und merkt sich, welche bei einer Berechnung gesperrt sind und wo der Nutzer tippt."""
    RAHMEN = ft.OutlineInputBorder(border_radius=8, side=ft.BorderSide(1, ft.Colors.OUTLINE))

    def __init__(self, fertig):
        """`await fertig()` läuft nach jeder Bedienung. Dann bekommen die Kurztasten den Fokus zurück."""
        self._fertig = fertig
        self._sperrbar = []
        self._tippt = None                   # das Textfeld mit dem Schreibpunkt
        self._gewaehlt = None                # das Element, das mit der Tabulatortaste gewählt ist

    # --- Anzeigen ---
    @staticmethod
    def text(wert="", groesse=Thema.NORMAL, **mehr):
        return ft.Text(wert, size=groesse, **mehr)

    @classmethod
    def leise(cls, wert="", groesse=Thema.KLEIN, **mehr):
        return cls.text(wert, groesse, color=ft.Colors.ON_SURFACE_VARIANT, **mehr)

    @classmethod
    def karte(cls, titel, *inhalt, **mehr):
        """Zusammengehöriges mit Überschrift."""
        kopf = [cls.text(titel, Thema.GROSS, weight=ft.FontWeight.W_600)] if titel else []
        return cls.flaeche(ft.Column([*kopf, *inhalt], spacing=8, tight=True), **mehr)

    @staticmethod
    def flaeche(inhalt, innen=12, **mehr):
        return ft.Container(inhalt, bgcolor=ft.Colors.SURFACE, border_radius=Thema.RUND, padding=innen, **mehr)

    # --- Bedienen ---
    def knopf(self, text, tun, tipp=None, symbol=None, art=ft.TextButton, sperrbar=False, **mehr):
        """Knopf mit Text, mit Symbol oder mit beidem."""
        if art is ft.IconButton:
            knopf = ft.IconButton(symbol, icon_size=20, **mehr)
        else:
            knopf = art(text, icon=symbol, **mehr)
        knopf.tooltip, knopf.on_click = tipp, lambda: self.bedient(tun)
        return self.merken(knopf, sperrbar)

    def auswahl(self, liste, tun, sperrbar=False, **mehr):
        """Klappliste. `tun` bekommt die Nummer des Eintrags."""
        feld = ft.Dropdown(text_size=Thema.NORMAL, dense=True, border=self.RAHMEN, menu_height=380,
                           content_padding=ft.Padding.symmetric(horizontal=12, vertical=8), **mehr)
        self.fuellen(feld, liste)
        feld.on_select = lambda: self.bedient(tun, [o.key for o in feld.options].index(feld.value))
        return self.merken(feld, sperrbar)

    @staticmethod
    def fuellen(feld, liste):
        """Tauscht die Einträge einer Klappliste, falls sie sich geändert haben."""
        if [o.key for o in feld.options] != list(liste):
            feld.options = [ft.DropdownOption(key=name, text=name) for name in liste]

    def schalter(self, text, tun, sperrbar=False):
        """Ergebnis: Zeile und Schalter."""
        schalter = ft.Switch(scale=0.8, on_change=lambda: self.bedient(tun, schalter.value))
        self.merken(schalter, sperrbar)
        return ft.Row([self.text(text, expand=True), schalter], height=32), schalter

    def eingabe(self, tun, sperrbar=False, **mehr):
        """Textfeld. `tun` läuft nach der Eingabetaste oder beim Verlassen des Felds."""
        def verlassen():
            self._tippt = None
            tun(feld.value)

        def betreten():
            self._tippt = feld

        feld = ft.TextField(text_size=Thema.NORMAL, dense=True, border=self.RAHMEN,
                            on_focus=betreten, on_blur=verlassen,
                            on_submit=lambda: self.bedient(tun, feld.value),
                            content_padding=ft.Padding.symmetric(horizontal=8, vertical=8), **mehr)
        return self.merken(feld, sperrbar, fokus=False)

    def merken(self, element, sperrbar, fokus=True):
        if sperrbar:
            self._sperrbar.append(element)
        if fokus and hasattr(element, "on_focus"):
            element.on_focus, element.on_blur = lambda: self._waehlen(element), lambda: self._waehlen(None)
        return element

    def _waehlen(self, element):
        self._gewaehlt = element

    async def bedient(self, tun, *werte):
        """Führt eine Bedienung aus und gibt den Fokus an die Kurztasten zurück."""
        ergebnis = tun(*werte)
        if isawaitable(ergebnis):
            await ergebnis
        self._tippt = self._gewaehlt = None
        await self._fertig()

    # --- Zustand ---
    def sperren(self, gesperrt):
        for element in self._sperrbar:
            element.disabled = gesperrt

    def vergessen(self, elemente):
        """Diese Elemente gibt es nicht mehr."""
        self._sperrbar = [e for e in self._sperrbar if e not in elemente]

    @property
    def wird_getippt(self):
        return self._tippt is not None

    @property
    def etwas_gewaehlt(self):
        """Leertaste und Pfeile gehören dann dem gewählten Element."""
        return self._gewaehlt is not None


class Zahlenfeld:
    """Beschriftung, Eingabefeld und Regler für eine `Stellgroesse`."""

    def __init__(self, bausteine, stellgroesse, tun):
        """`tun` bekommt den neuen Wert als Text."""
        self._b, self._groesse, self._tun, self._wert = bausteine, stellgroesse, tun, stellgroesse.startwert
        self._zieht = False
        g = stellgroesse
        self._feld = bausteine.eingabe(self._tippen, True, width=72, text_align=ft.TextAlign.RIGHT)
        self._regler = bausteine.merken(ft.Slider(
            min=g.kleinster, max=g.groesster, value=g.kleinster, height=24, on_change=self._ziehen, on_change_end=self._losgelassen), True)
        self.teile = (self._feld, self._regler)
        self.element = ft.Column([
            ft.Row([bausteine.text(g.name + (f" in {g.einheit}" if g.einheit else ""), expand=True), self._feld]),
            self._regler], spacing=0, tight=True)

    def _tippen(self, text):
        if text != self._groesse.text(self._wert):
            self._tun(text)                  # War die Eingabe falsch, steht gleich wieder der alte Wert da

    def _uebergeben(self):
        schritt = self._groesse.schritt
        self._tun(f"{round(self._regler.value / schritt) * schritt:.3f}")

    def _ziehen(self):
        self._zieht = True
        self._uebergeben()

    def _losgelassen(self):
        self._zieht = False
        return self._b.bedient(self._uebergeben)

    def setze(self, wert, gesperrt=None):
        self._wert = wert
        self._feld.value = self._groesse.text(wert)
        if not self._zieht:                  # sonst springt der Regler unter der Maus zurück
            self._regler.value = wert
        if gesperrt is not None:
            self._feld.disabled = self._regler.disabled = gesperrt
