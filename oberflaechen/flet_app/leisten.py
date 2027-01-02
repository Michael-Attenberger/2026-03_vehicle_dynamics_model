# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Leisten: Werkzeuge und Kameras oben, Zeitleiste in der Mitte, Ergebnis unten."""
import flet as ft

from steuerung import Gestaltung


class Werkzeugleiste:
    """Speichern, laden, Hilfe, hell oder dunkel. Darunter ein oder vier Bilder und ihre Kameras."""
    ORTE = ("oben links", "oben rechts", "unten links", "unten rechts")

    def __init__(self, steuerung, bausteine, thema, dialoge, groessen, umfaerben):
        """groessen() nennt die gezeigten Messgrößen, umfaerben(dunkel) wechselt das Farbschema."""
        self._st, self._thema = steuerung, thema
        export, tipps, b, s = steuerung.export, Gestaltung.TIPPS, bausteine, ft.Icons
        self._ordner = ft.PopupMenuButton(
            content=ft.Container(ft.Row([ft.Icon(s.FOLDER_OUTLINED, size=18, color=ft.Colors.PRIMARY),
                                         b.text("Ordner", color=ft.Colors.PRIMARY)], spacing=8, tight=True),
                                 padding=ft.Padding.symmetric(horizontal=12, vertical=8)),
            items=[ft.PopupMenuItem("Ordner öffnen", on_click=lambda: b.bedient(export.ordnerOeffnen)),
                   ft.PopupMenuItem("Anderen Ordner wählen …", on_click=lambda: b.bedient(dialoge.ordner))])
        self._dunkel = b.knopf("", lambda: umfaerben(not thema.dunkel), tipps["dunkel"], s.DARK_MODE_OUTLINED, ft.IconButton)
        werkzeuge = ft.Row([
            b.knopf("Bild", export.bildSpeichern, tipps["ansicht"], s.PHOTO_CAMERA_OUTLINED, sperrbar=True),
            b.knopf("Video", export.videoStarten, tipps["video"], s.VIDEOCAM_OUTLINED, sperrbar=True),
            b.knopf("Diagramme", lambda: export.bildSpeichern("Diagramme", groessen()), tipps["diagramme"],
                    s.INSERT_CHART_OUTLINED, sperrbar=True),
            b.knopf("Messwerte", export.messwerteSpeichern, tipps["messwerte"], s.TABLE_VIEW_OUTLINED, sperrbar=True),
            b.knopf("Laden", dialoge.laden, tipps["laden"], s.FILE_OPEN_OUTLINED, sperrbar=True),
            self._ordner,
            b.knopf("Hilfe", dialoge.hilfe, tipps["hilfe"], s.HELP_OUTLINE),
            ft.Container(expand=True), self._dunkel], spacing=0, height=36)
        a = steuerung.anzeige
        self._anzahl = ft.SegmentedButton(
            selected=["4"], show_selected_icon=False, on_change=lambda: b.bedient(a.setzeVier, "4" in self._anzahl.selected),
            segments=[ft.Segment(value=n, label=b.text(t)) for n, t in (("1", "1 Bild"), ("4", "4 Bilder"))])
        self._kameras = [b.auswahl(a.namen, lambda n, i=i: a.waehleKamera(i, n), expand=True, tooltip=f"Kamera {ort}")
                         for i, ort in enumerate(self.ORTE)]
        self.element = ft.Column([werkzeuge, ft.Row([self._anzahl, *self._kameras], spacing=8)], spacing=4, tight=True)

    def auffrischen(self, worte):
        a = self._st.anzeige
        if "anzeige" in worte:
            self._anzahl.selected = ["4" if a.vier else "1"]
            for i, auswahl in enumerate(self._kameras):
                auswahl.visible, auswahl.value = a.vier or i == a.gross, a.namen[a.auswahl[i]]
            self._dunkel.icon = ft.Icons.LIGHT_MODE_OUTLINED if self._thema.dunkel else ft.Icons.DARK_MODE_OUTLINED
        if "export" in worte:
            self._ordner.tooltip = f"{Gestaltung.TIPPS['ordner']}: {self._st.export.ordner}"


class Zeitleiste:
    """Start, Pause, Einzelbild, Zeitpunkt und Tempo."""

    def __init__(self, steuerung, bausteine):
        self._st, self._b = steuerung, bausteine
        b, tipps, s = bausteine, Gestaltung.TIPPS, ft.Icons

        def symbol(name, tun, bild, **mehr):
            return b.knopf("", tun, tipps[name], bild, ft.IconButton, True, **mehr)

        self._start = symbol("start", steuerung.umschalten, s.PLAY_ARROW, style=ft.ButtonStyle(
            bgcolor={ft.ControlState.DISABLED: ft.Colors.OUTLINE_VARIANT, ft.ControlState.DEFAULT: ft.Colors.PRIMARY},
            color={ft.ControlState.DISABLED: ft.Colors.OUTLINE, ft.ControlState.DEFAULT: ft.Colors.ON_PRIMARY}))
        self._zieht = False
        self._regler = b.merken(ft.Slider(min=0, max=1, value=0, expand=True, height=32, on_change=self._ziehen,
                                          on_change_end=self._losgelassen), True)
        self._text = b.text(width=104, text_align=ft.TextAlign.RIGHT)
        self._tempo = b.auswahl([name for _, name in Gestaltung.TEMPI],
                                lambda i: steuerung.wiedergabe.setzeTempo(Gestaltung.TEMPI[i][0]), True, width=100)
        self.element = ft.Row([
            symbol("anfang", lambda: steuerung.setzeZeit(0), s.SKIP_PREVIOUS),
            symbol("zurueck", lambda: steuerung.einzelbild(-1), s.CHEVRON_LEFT), self._start,
            symbol("vor", lambda: steuerung.einzelbild(1), s.CHEVRON_RIGHT), self._regler, self._text,
            ft.Container(width=8), b.leise("Tempo", b.text().size), self._tempo], spacing=4, height=40)

    def _ziehen(self):
        self._zieht = True
        self._st.setzeZeit(self._regler.value)

    def _losgelassen(self):
        self._zieht = False
        return self._b.bedient(self.auffrischen, {"zeit"})

    def auffrischen(self, worte):
        w = self._st.wiedergabe
        if worte & {"fahrt", "ablauf"}:
            self._regler.value = 0                   # der Wert darf nie über dem neuen Ende liegen
            self._regler.max = max(0.01, w.dauer)
            self._start.icon = ft.Icons.PAUSE if w.spielt else ft.Icons.PLAY_ARROW
            self._tempo.value = min(Gestaltung.TEMPI, key=lambda t: abs(t[0] - w.tempo))[1]
        if worte & {"zeit", "fahrt", "ablauf"}:
            if not self._zieht:
                self._regler.value = min(w.zeit, self._regler.max)
            self._text.value = f"{Gestaltung.zeit_text(w.zeit)} / {Gestaltung.zeit_text(w.dauer)}"


class Ergebnis:
    """Ergebnis beider Fahrten in Worten und die letzte Meldung."""

    def __init__(self, steuerung, bausteine):
        self._st = steuerung
        self._zeilen = []
        for _ in "AB":
            punkt, text = ft.Container(width=10, height=10, border_radius=5), bausteine.text(expand=True)
            self._zeilen.append((ft.Row([punkt, text], spacing=8, visible=False), punkt, text))
        self._meldung = bausteine.text()
        self.element = bausteine.flaeche(ft.Column([*(z for z, _, _ in self._zeilen), self._meldung], spacing=4, tight=True))

    def faerben(self, farben):
        for (_, punkt, _), farbe in zip(self._zeilen, (farben.fahrt_a, farben.fahrt_b)):
            punkt.bgcolor = farbe

    def auffrischen(self, worte):
        if "fahrt" in worte:
            for welche, (zeile, _, feld) in zip("AB", self._zeilen):
                text = self._st.fahrten.text(welche)
                zeile.visible = text is not None
                feld.value = f"Fahrt {welche} ({text.kurz}): {text.ergebnis}" if text else ""
        if "meldung" in worte:
            self._meldung.value = ("Achtung: " if self._st.fehler else "") + self._st.meldung
            self._meldung.visible = bool(self._st.meldung)
            self._meldung.color = ft.Colors.ERROR if self._st.fehler else ft.Colors.ON_SURFACE_VARIANT
