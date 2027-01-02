# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Thema: Farben, Schrift und Abstände. Dear PyGui bringt selbst nur ein altmodisches Aussehen mit."""
import subprocess
import sys
from pathlib import Path

import dearpygui.dearpygui as dpg

from steuerung import Gestaltung


class Thema:
    """Helles und dunkles Farbschema aus der gemeinsamen Gestaltung."""
    SCHARF = 2 if sys.platform == "darwin" else 1          # Bildpunkte je Punkt auf dem Bildschirm
    SCHRIFTEN = ("/System/Library/Fonts/SFNS.ttf", "C:/Windows/Fonts/segoeui.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")

    def __init__(self, dunkel=None):
        self.dunkel = self._system_dunkel() if dunkel is None else dunkel
        self._themen, self._knoepfe, self._rahmen, self._linien = {}, {}, {}, {}
        self._eng = None
        for d in (False, True):
            farben = Gestaltung.farben(d)
            self._themen[d], self._knoepfe[d] = self._grundthema(farben), self._hauptknopf(farben)
            self._rahmen[d] = self._gewaehlt(farben)
        self._lade_schrift()
        dpg.bind_theme(self._themen[self.dunkel])

    @property
    def farben(self):
        return Gestaltung.farben(self.dunkel)

    def setze(self, dunkel):
        """Wechselt das Farbschema. Linien und Hauptknöpfe färbt jeder Teil danach selbst neu."""
        self.dunkel = dunkel
        dpg.bind_theme(self._themen[dunkel])

    @staticmethod
    def _system_dunkel():
        """Ist das Betriebssystem dunkel eingestellt?"""
        try:
            if sys.platform == "darwin":
                antwort = subprocess.run(["defaults", "read", "-g", "AppleInterfaceStyle"], capture_output=True, text=True,
                                         check=False, timeout=5)
                return antwort.stdout.strip() == "Dark"
            if sys.platform == "win32":
                import winreg
                with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                                    r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize") as schluessel:
                    return winreg.QueryValueEx(schluessel, "AppsUseLightTheme")[0] == 0
        except (OSError, subprocess.SubprocessError):
            pass
        return False

    # --- Schrift ---
    def _lade_schrift(self):
        """Schrift des Betriebssystems. Ohne sie bleibt die eingebaute."""
        pfad = next((p for p in self.SCHRIFTEN if Path(p).exists()), None)
        self._gross = self._klein = None
        if pfad is None:
            return
        with dpg.font_registry():
            # Auf scharfen Bildschirmen doppelt so groß laden und halb so groß zeichnen
            normal, self._gross, self._klein = (dpg.add_font(pfad, g * self.SCHARF) for g in (
                Gestaltung.SCHRIFT, Gestaltung.SCHRIFT_GROSS, Gestaltung.SCHRIFT_KLEIN))
        dpg.set_global_font_scale(1 / self.SCHARF)
        dpg.bind_font(normal)

    def gross(self, element):
        if self._gross:
            dpg.bind_item_font(element, self._gross)
        return element

    def klein(self, element):
        if self._klein:
            dpg.bind_item_font(element, self._klein)
        return element

    # --- Farben ---
    @staticmethod
    def rgb(farbe, deckend=255):
        """Aus "#rrggbb" wird (r, g, b, deckend)."""
        return (*bytes.fromhex(farbe[1:]), deckend)

    @classmethod
    def _mischen(cls, a, b, anteil):
        return tuple(round(x + (y - x) * anteil) for x, y in zip(cls.rgb(a), cls.rgb(b)))

    def _grundthema(self, f):
        rgb = self.rgb
        feld = rgb(f.rand if f.dunkel else f.grund)
        ueber = self._mischen(f.rand if f.dunkel else f.grund, f.akzent, 0.18)
        gesperrt = self._mischen(f.text_leise, f.flaeche, 0.45)
        farben = {
            "WindowBg": rgb(f.grund), "ChildBg": rgb(f.flaeche), "PopupBg": rgb(f.flaeche), "Border": rgb(f.rand), "BorderShadow": (0, 0, 0, 0),
            "Text": rgb(f.text), "TextDisabled": gesperrt, "FrameBg": feld, "FrameBgHovered": ueber, "FrameBgActive": ueber,
            "Button": feld, "ButtonHovered": ueber, "ButtonActive": self._mischen(f.flaeche, f.akzent, 0.4),
            "Header": self._mischen(f.flaeche, f.akzent, 0.25), "HeaderHovered": ueber, "HeaderActive": ueber,
            "CheckMark": rgb(f.akzent), "SliderGrab": rgb(f.akzent), "SliderGrabActive": rgb(f.akzent),
            "ScrollbarBg": rgb(f.flaeche), "ScrollbarGrab": self._mischen(f.rand, f.text_leise, 0.3),
            "ScrollbarGrabHovered": rgb(f.text_leise), "ScrollbarGrabActive": rgb(f.text_leise),
            "TitleBg": rgb(f.rand), "TitleBgActive": rgb(f.rand), "TitleBgCollapsed": rgb(f.rand),
            "ResizeGrip": rgb(f.rand), "ResizeGripHovered": ueber, "ResizeGripActive": ueber, "Separator": rgb(f.rand),
            "TableHeaderBg": rgb(f.rand), "TextSelectedBg": self._mischen(f.flaeche, f.akzent, 0.4),
            "ModalWindowDimBg": (0, 0, 0, 110), "PlotHistogram": rgb(f.akzent)}
        masse = {"FrameRounding": (6,), "ChildRounding": (8,), "GrabRounding": (8,), "PopupRounding": (8,),
                 "WindowRounding": (8,), "ScrollbarRounding": (8,), "FramePadding": (10, 6), "ItemSpacing": (8, 8),
                 "WindowPadding": (12, 12), "FrameBorderSize": (1,), "ScrollbarSize": (10,), "GrabMinSize": (14,),
                 "WindowBorderSize": (0,)}
        bild = {"PlotBg": rgb(f.flaeche), "FrameBg": rgb(f.flaeche), "PlotBorder": rgb(f.rand), "AxisGrid": rgb(f.gitter),
                "AxisTick": rgb(f.gitter), "AxisText": rgb(f.text_leise), "AxisBg": (0, 0, 0, 0),
                "AxisBgHovered": (0, 0, 0, 0), "AxisBgActive": (0, 0, 0, 0)}
        with dpg.theme() as thema:
            with dpg.theme_component(dpg.mvAll):
                for name, farbe in farben.items():
                    dpg.add_theme_color(getattr(dpg, "mvThemeCol_" + name), farbe)
                for name, wert in masse.items():
                    dpg.add_theme_style(getattr(dpg, "mvStyleVar_" + name), *wert)
                for name, farbe in bild.items():
                    dpg.add_theme_color(getattr(dpg, "mvPlotCol_" + name), farbe, category=dpg.mvThemeCat_Plots)
                dpg.add_theme_style(dpg.mvPlotStyleVar_PlotPadding, 8, 8, category=dpg.mvThemeCat_Plots)
            with dpg.theme_component(dpg.mvSliderFloat):                # flacher Regler
                dpg.add_theme_style(dpg.mvStyleVar_FramePadding, 10, 1)
            for art in (dpg.mvButton, dpg.mvCombo, dpg.mvCheckbox, dpg.mvSliderFloat, dpg.mvInputText):
                with dpg.theme_component(art, enabled_state=False):
                    if art == dpg.mvSliderFloat:
                        dpg.add_theme_style(dpg.mvStyleVar_FramePadding, 10, 1)
                    for name in ("Text", "CheckMark", "SliderGrab", "SliderGrabActive"):
                        dpg.add_theme_color(getattr(dpg, "mvThemeCol_" + name), gesperrt)
                    for name in ("FrameBgHovered", "FrameBgActive", "ButtonHovered", "ButtonActive"):
                        dpg.add_theme_color(getattr(dpg, "mvThemeCol_" + name), feld)
        return thema

    def _hauptknopf(self, f):
        with dpg.theme() as thema:
            with dpg.theme_component(dpg.mvButton):
                dpg.add_theme_color(dpg.mvThemeCol_Button, self.rgb(f.akzent))
                for name in ("ButtonHovered", "ButtonActive"):
                    dpg.add_theme_color(getattr(dpg, "mvThemeCol_" + name), self._mischen(f.akzent, f.text, 0.15))
                dpg.add_theme_color(dpg.mvThemeCol_Text, self.rgb(f.auf_akzent))
            with dpg.theme_component(dpg.mvButton, enabled_state=False):
                blass = self._mischen(f.akzent, f.flaeche, 0.55)
                for name in ("Button", "ButtonHovered", "ButtonActive"):
                    dpg.add_theme_color(getattr(dpg, "mvThemeCol_" + name), blass)
                dpg.add_theme_color(dpg.mvThemeCol_Text, self.rgb(f.auf_akzent))
        return thema

    def hervorheben(self, knopf, an=True):
        """Füllt einen Knopf mit der Akzentfarbe."""
        dpg.bind_item_theme(knopf, self._knoepfe[self.dunkel] if an else 0)

    def auswaehlen(self, knopf, an):
        """Kennzeichnet den gewählten von mehreren Knöpfen mit einem Rahmen in der Akzentfarbe."""
        dpg.bind_item_theme(knopf, self._rahmen[self.dunkel] if an else 0)

    def _gewaehlt(self, f):
        with dpg.theme() as thema, dpg.theme_component(dpg.mvButton):
            dpg.add_theme_color(dpg.mvThemeCol_Border, self.rgb(f.akzent))
            dpg.add_theme_color(dpg.mvThemeCol_Button, self._mischen(f.flaeche, f.akzent, 0.2))
            dpg.add_theme_style(dpg.mvStyleVar_FrameBorderSize, 2)
        return thema

    def linie(self, element, farbe, breite=2.0):
        """Färbt eine Linie im Diagramm."""
        self._im_diagramm(element, farbe, breite, dpg.mvPlotMarker_None)

    def punkt(self, element, farbe):
        """Färbt einen Punkt im Diagramm, mit weißem Rand."""
        self._im_diagramm(element, farbe, 2.0, dpg.mvPlotMarker_Circle)

    def _im_diagramm(self, element, farbe, breite, marke):
        schluessel = (farbe, breite, marke)
        if schluessel not in self._linien:
            weiss = (255, 255, 255, 255)
            with dpg.theme() as thema, dpg.theme_component(dpg.mvAll):
                for name, wert in (("Line", self.rgb(farbe)), ("MarkerFill", self.rgb(farbe)), ("MarkerOutline", weiss)):
                    dpg.add_theme_color(getattr(dpg, "mvPlotCol_" + name), wert, category=dpg.mvThemeCat_Plots)
                for name, wert in (("LineWeight", breite), ("Marker", marke), ("MarkerSize", 6)):
                    dpg.add_theme_style(getattr(dpg, "mvPlotStyleVar_" + name), wert, category=dpg.mvThemeCat_Plots)
            self._linien[schluessel] = thema
        dpg.bind_item_theme(element, self._linien[schluessel])

    def eng(self, element):
        """Wenig Abstand zwischen den Zeilen, für lange Texte und Legenden."""
        if self._eng is None:
            with dpg.theme() as self._eng, dpg.theme_component(dpg.mvAll):
                dpg.add_theme_style(dpg.mvStyleVar_ItemSpacing, 8, 2)
        dpg.bind_item_theme(element, self._eng)
