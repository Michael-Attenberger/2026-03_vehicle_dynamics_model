# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Thema: überträgt die gemeinsamen Farben in ein Farbschema von Material 3."""
import flet as ft

from steuerung import Gestaltung


class Thema:
    """Hell und dunkel. Flet färbt fast alles selbst um, nur gezeichnete Diagramme fragen nach `farben`."""
    KLEIN, NORMAL, GROSS = Gestaltung.SCHRIFT_KLEIN, Gestaltung.SCHRIFT, Gestaltung.SCHRIFT_GROSS
    RUND = 12                    # Ecken der Karten

    def __init__(self, seite):
        self._seite = seite
        seite.theme, seite.dark_theme = self._schema(Gestaltung.HELL), self._schema(Gestaltung.DUNKEL)
        seite.bgcolor = ft.Colors.SURFACE_CONTAINER_LOW
        self.setze(seite.platform_brightness == ft.Brightness.DARK)

    def setze(self, dunkel):
        self.dunkel = bool(dunkel)
        self._seite.theme_mode = ft.ThemeMode.DARK if self.dunkel else ft.ThemeMode.LIGHT

    @property
    def farben(self):
        return Gestaltung.farben(self.dunkel)

    @classmethod
    def _schema(cls, f):
        auswahl = "#284a6e" if f.dunkel else "#d5e5f7"       # Hintergrund gewählter Elemente
        farben = ft.ColorScheme(
            primary=f.akzent, on_primary=f.auf_akzent, secondary=f.akzent, on_secondary=f.auf_akzent,
            secondary_container=auswahl, on_secondary_container=f.text, primary_container=auswahl,
            on_primary_container=f.text, surface=f.flaeche, on_surface=f.text, on_surface_variant=f.text_leise,
            surface_container_lowest=f.flaeche, surface_container_low=f.grund, surface_container=f.flaeche,
            surface_container_high=f.flaeche, surface_container_highest=f.rand, outline=f.fahrzeugachse,
            outline_variant=f.rand, error=f.fehler, surface_tint=ft.Colors.TRANSPARENT,
            inverse_surface=f.text, on_inverse_surface=f.flaeche)
        knopf = ft.ButtonStyle(text_style=ft.TextStyle(size=cls.NORMAL), padding=ft.Padding.symmetric(horizontal=12))
        return ft.Theme(
            color_scheme=farben, visual_density=ft.VisualDensity.COMPACT,
            slider_theme=ft.SliderTheme(track_height=4, padding=ft.Padding.symmetric(horizontal=8)),
            tooltip_theme=ft.TooltipTheme(text_style=ft.TextStyle(size=cls.NORMAL, color=f.flaeche), wait_duration=500),
            filled_button_theme=ft.FilledButtonTheme(style=knopf), text_button_theme=ft.TextButtonTheme(style=knopf),
            outlined_button_theme=ft.OutlinedButtonTheme(style=knopf))
