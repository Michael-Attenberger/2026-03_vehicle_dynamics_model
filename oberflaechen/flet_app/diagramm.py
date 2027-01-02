# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Diagramm: eine Messgröße über der Zeit oder der Reibungskreis, gezeichnet auf der Zeichenfläche von Flet."""
import flet as ft
import flet.canvas as cv

from .thema import Thema


class Diagramm:
    """Fahrt A durchgezogen, Fahrt B gestrichelt. Der Zeitstrich liegt als eigenes Element darüber."""
    LINKS, RECHTS, OBEN, UNTEN = 48, 12, 8, 20       # Platz für die Beschriftung
    STRICHELUNG = [8, 5]
    KOPF, ZEILE = 40, 18                             # Höhe von Auswahl und einer Zeile Legende
    BREIT = 620                                      # ab dieser Breite passt die Legende in eine Zeile
    PUNKT = 10

    def __init__(self, steuerung, bausteine, thema, groesse):
        self._st, self._b, self._thema = steuerung, bausteine, thema
        self.groesse = groesse
        self._daten, self._masse, self._werte = None, None, []
        self._einheit = bausteine.leise(no_wrap=True, expand=True, overflow=ft.TextOverflow.ELLIPSIS)
        self._legende = ft.Row(spacing=0, run_spacing=0, wrap=True)
        self._linien = cv.Canvas()
        self._strich = ft.Container(width=1.5, left=0)
        self._punkte = [ft.Container(width=self.PUNKT, height=self.PUNKT, border_radius=self.PUNKT / 2, visible=False)
                        for _ in "AB"]
        self._bild = ft.Stack([self._linien, self._strich, *self._punkte])
        self._auswahl = bausteine.auswahl([], self._waehlen, width=290)
        self.element = bausteine.flaeche(ft.Column([
            ft.Row([self._auswahl, self._einheit], height=self.KOPF - 4), self._legende,
            ft.GestureDetector(self._bild, on_tap_down=self._klick, on_pan_start=self._klick, on_pan_update=self._klick,
                               drag_interval=16)], spacing=4, tight=True), innen=8)

    def _waehlen(self, nummer):
        self.groesse = list(self._st.fahrten.messgroessen)[nummer]
        self.fuellen()

    def setzeGroesse(self, breite, hoehe):
        """Größe der Karte in Punkten."""
        self._masse = (breite, hoehe)
        self.element.width, self.element.height = breite, hoehe
        self.fuellen()

    # --- Umrechnen ---
    def _teilung(self):
        """Nullpunkt und Bildpunkte je Einheit."""
        d = self._daten
        b, h = self._flaeche[0] - self.LINKS - self.RECHTS, self._flaeche[1] - self.OBEN - self.UNTEN
        if d.kreis:
            b = min(b, h)                            # gleiche Teilung in beide Richtungen
        return b / (d.x.bis - d.x.von), h / (d.y.bis - d.y.von)

    def _ort(self, x, y):
        je_x, je_y = self._teilung()
        return self.LINKS + (x - self._daten.x.von) * je_x, self.OBEN + (self._daten.y.bis - y) * je_y

    # --- Zeichnen ---
    def fuellen(self):
        """Holt Linien und Achsen neu."""
        if self._masse is None:
            return
        d = self._daten = self._st.fahrten.diagramm(self.groesse)
        self.groesse = d.name                        # Achse 3 und 4 gibt es nicht bei jedem Fahrzeug
        self._b.fuellen(self._auswahl, self._st.fahrten.messgroessen.values())
        self._auswahl.value = d.titel
        self._baue_legende()
        zeilen = -(-len(self._werte) // self._je_zeile())
        self._flaeche = (self._masse[0] - 16, self._masse[1] - 16 - self.KOPF - 4 - zeilen * self.ZEILE)
        for teil in (self._linien, self._bild):
            teil.width, teil.height = self._flaeche
        f = self._thema.farben
        formen = self._gitter(f)
        for welche, kurven in enumerate(d.kurven):
            for i, (x, y) in enumerate(kurven):
                farbe = f.raeder[i] if d.je_rad else (f.fahrt_a, f.fahrt_b)[welche]
                formen.append(self._linie(*self._ort(x, y), farbe, self.STRICHELUNG if welche else None))
        self._linien.shapes = formen
        self._strich.visible = not d.kreis and not self._st.wiedergabe.live
        self._strich.bgcolor = f.text
        self._strich.top, self._strich.height = self.OBEN, self._flaeche[1] - self.OBEN - self.UNTEN
        for punkt, farbe in zip(self._punkte, (f.fahrt_a, f.fahrt_b)):
            punkt.bgcolor = farbe
        self.ablesen()

    def _gitter(self, f):
        """Linien und Zahlen der Achsen, beim Reibungskreis auch die Kreise."""
        d, formen = self._daten, []
        gitter = ft.Paint(color=f.gitter, stroke_width=1)
        schrift = ft.TextStyle(size=Thema.KLEIN, color=f.text_leise)
        (x0, y1), (x1, y0) = self._ort(d.x.von, d.y.bis), self._ort(d.x.bis, d.y.von)
        for wert, text in d.y.striche():
            _, y = self._ort(0, wert)
            formen += [cv.Line(x0, y, x1, y, gitter),
                       cv.Text(x0 - 6, y, text, schrift, alignment=ft.Alignment.CENTER_RIGHT)]
        for wert, text in d.x.striche():
            x, _ = self._ort(wert, 0)
            formen += [cv.Line(x, y1, x, y0, gitter),
                       cv.Text(x, y0 + 4, text, schrift, alignment=ft.Alignment.TOP_CENTER)]
        if d.kreis:
            mitte, kreis = self._ort(0, 0), ft.Paint(color=f.fahrzeugachse, stroke_width=1, style=ft.PaintingStyle.STROKE)
            formen += [cv.Circle(*mitte, r * self._teilung()[1], kreis) for r in (0.5, 1.0)]
            formen.append(cv.Text(x1 + 12, y1, "waagerecht: quer\nsenkrecht: längs\nKreise: 0,5 g und 1 g", schrift))
        return formen

    @staticmethod
    def _linie(x, y, farbe, strichelung):
        ecken = list(zip(x.tolist(), y.tolist()))
        stift = ft.Paint(color=farbe, stroke_width=2, stroke_dash_pattern=strichelung, style=ft.PaintingStyle.STROKE)
        if strichelung is None:
            return cv.Points(ecken, cv.PointMode.POLYGON, stift)     # viel weniger Daten als ein Pfad
        return cv.Path([cv.Path.MoveTo(*ecken[0]), *(cv.Path.LineTo(*ecke) for ecke in ecken[1:])], stift)

    # --- Legende und Werte ---
    def _je_zeile(self):
        return 2 if self._daten.je_rad and self._masse[0] < self.BREIT else 4

    def _baue_legende(self):
        d, f = self._daten, self._thema.farben
        namen = list(d.radnamen) or ["Fahrt A"] + ["Fahrt B"] * d.mit_b
        farben = f.raeder if d.je_rad else (f.fahrt_a, f.fahrt_b)
        self._einheit.value = f"in {d.einheit}" + (" · gestrichelt: Fahrt B" if d.je_rad and d.mit_b else "")
        bauplan = (self.groesse, tuple(namen), farben, self._masse)
        if self._werte and bauplan == self._bauplan:
            return
        self._bauplan = bauplan
        self._werte, felder = [], []
        platz = (self._masse[0] - 24) // self._je_zeile() if d.je_rad else 160
        for i, (name, farbe) in enumerate(zip(namen, farben)):
            text = self._b.leise(name, no_wrap=True)
            breiten = (6, 6) if i and not d.je_rad else (16,)
            marke = ft.Row([ft.Container(width=b, height=3, bgcolor=farbe) for b in breiten], spacing=4)
            felder.append(ft.Container(ft.Row([marke, text], spacing=6), width=platz, height=self.ZEILE))
            self._werte.append((name, text))
        self._legende.controls = felder

    def ablesen(self):
        """Werte und Punkte zum gezeigten Zeitpunkt."""
        if self._daten is None:
            return
        ablesung, d = self._st.wiedergabe.ablesen(self.groesse), self._daten
        for i, (name, text) in enumerate(self._werte):
            if d.je_rad:
                text.value = f"{name} {' | '.join(t[i].split(' ')[0] for t in ablesung.texte if t)}"
            else:
                text.value = f"{name} {ablesung.texte[i][0] if ablesung.texte[i] else ''}"
        for punkt, ort in zip(self._punkte, ablesung.punkte):
            punkt.visible = d.kreis and bool(ort)
            if punkt.visible:
                x, y = self._ort(*ort)
                punkt.left, punkt.top = x - self.PUNKT / 2, y - self.PUNKT / 2
        if self._strich.visible:
            zeit = min(self._st.wiedergabe.zeit, d.x.bis)
            self._strich.left = self._ort(zeit, 0)[0] - 0.75

    def auffrischen(self, worte):
        if worte & {"fahrt", "diagramm", "ablauf"}:
            self.fuellen()
        elif "zeit" in worte and not self._st.wiedergabe.live:
            self.ablesen()

    def _klick(self, e):
        """Klicken und Ziehen wählt den Zeitpunkt."""
        if self._daten is not None and not self._daten.kreis:
            self._st.setzeZeit(self._daten.x.von + (e.local_position.x - self.LINKS) / self._teilung()[0])
