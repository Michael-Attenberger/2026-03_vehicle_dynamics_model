# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Diagramm: eine Messgröße über der Zeit oder der Reibungskreis. Nutzt die eingebauten Diagramme von Dear PyGui."""
import dearpygui.dearpygui as dpg
import numpy as np


class Diagramm:
    """Fahrt A durchgezogen, Fahrt B gestrichelt."""
    STRICH, LUECKE = 8.0, 5.0    # in Bildpunkten
    KOPF = 72                    # Höhe von Auswahl und Legende
    BREIT = 560                  # ab dieser Breite passt die Legende in eine Zeile

    def __init__(self, steuerung, bausteine, thema, groesse):
        self._st, self._thema = steuerung, thema
        self.groesse = groesse
        self._daten = None
        self._zieht = False
        self._masse = (400, 200)
        with dpg.child_window(border=True, no_scrollbar=True, no_scroll_with_mouse=True) as self.element:
            with dpg.group(horizontal=True):
                self._auswahl = bausteine.auswahl([], self._waehlen, width=232)
                self._einheit = thema.klein(dpg.add_text(""))
            self._legende = dpg.add_group()
            thema.eng(self._legende)
            self._werte = []
            with dpg.plot(no_title=True, no_menus=True, no_mouse_pos=True, no_box_select=True) as self._bild:
                self._x = dpg.add_plot_axis(dpg.mvXAxis, no_highlight=True)
                self._y = dpg.add_plot_axis(dpg.mvYAxis, no_highlight=True)
                leer = [0.0, 0.0]
                self._kreise = [dpg.add_line_series(r * np.cos(w), r * np.sin(w), parent=self._y)
                                for w in (np.linspace(0, 2 * np.pi, 91),) for r in (0.5, 1.0)]
                self._linien = [[dpg.add_line_series(leer, leer, parent=self._y) for _ in range(4)] for _ in "AB"]
                self._orte = [dpg.add_scatter_series([0.0], [0.0], parent=self._y) for _ in "AB"]
                self._zeit = dpg.add_inf_line_series([0.0], parent=self._y)
            self._erklaerung = thema.klein(dpg.add_text("waagerecht: quer, senkrecht: längs\nKreise: 0,5 g und 1 g"))

    def _waehlen(self, nummer):
        self.groesse = list(self._st.fahrten.messgroessen)[nummer]
        self.fuellen()

    def setzeGroesse(self, breite, hoehe):
        """Größe der Karte in Punkten."""
        self._masse = (breite, hoehe)
        dpg.configure_item(self.element, width=breite, height=hoehe)
        self.fuellen()

    # --- Füllen ---
    def fuellen(self):
        """Holt Linien und Achsen neu."""
        d = self._daten = self._st.fahrten.diagramm(self.groesse)
        self.groesse = d.name                            # Achse 3 und 4 gibt es nicht bei jedem Fahrzeug
        dpg.configure_item(self._auswahl, items=list(self._st.fahrten.messgroessen.values()))
        dpg.set_value(self._auswahl, d.titel)
        breite, hoehe = self._masse[0] - 24, self._masse[1] - self.KOPF - 18 * (d.je_rad and self._masse[0] < self.BREIT)
        for achse, a in ((self._x, d.x), (self._y, d.y)):
            dpg.set_axis_limits(achse, a.von, a.bis)
            dpg.set_axis_ticks(achse, tuple((text, wert) for wert, text in a.striche()))
        if d.kreis:
            breite = min(breite, hoehe + 11)             # gleiche Teilung in beide Richtungen
        dpg.configure_item(self._bild, width=breite, height=hoehe)
        for welche, linien in enumerate(self._linien):
            for i, linie in enumerate(linien):
                da = i < len(d.kurven[welche])
                if da:
                    x, y = d.kurven[welche][i]
                    if welche:
                        x, y = self._stricheln(x, y, breite - 50, hoehe - 30)
                    dpg.set_value(linie, [np.ascontiguousarray(w, float) for w in (x, y)])
                dpg.configure_item(linie, show=da)
        for kreis in self._kreise:
            dpg.configure_item(kreis, show=d.kreis)
        dpg.configure_item(self._erklaerung, show=d.kreis)
        if d.kreis:
            dpg.configure_item(self._erklaerung, pos=(breite + 24, self.KOPF))
        dpg.configure_item(self._zeit, show=not d.kreis and not self._st.wiedergabe.live)
        self._baue_legende()
        self.faerben()
        self.ablesen()

    def _stricheln(self, x, y, breite, hoehe):
        """Dear PyGui kennt keine gestrichelten Linien. Lücken entstehen durch fehlende Werte (nan)."""
        d = self._daten
        weg = np.hypot(np.diff(x) / (d.x.bis - d.x.von) * breite, np.diff(y) / (d.y.bis - d.y.von) * hoehe)
        laenge = np.concatenate([[0.0], np.cumsum(weg)])
        ort = np.arange(0.0, laenge[-1] + 1.0, 1.0)
        y_neu = np.interp(ort, laenge, y)
        y_neu[ort % (self.STRICH + self.LUECKE) > self.STRICH] = np.nan
        return np.interp(ort, laenge, x), y_neu

    def _baue_legende(self):
        dpg.delete_item(self._legende, children_only=True)
        d = self._daten
        namen = list(d.radnamen) or ["Fahrt A"] + ["Fahrt B"] * d.mit_b
        je_zeile = 2 if d.je_rad and self._masse[0] < self.BREIT else 4
        self._werte, self._marken = [], []
        for anfang in range(0, len(namen), je_zeile):
            with dpg.group(horizontal=True, parent=self._legende):
                for i, name in enumerate(namen[anfang:anfang + je_zeile], anfang):
                    with dpg.drawlist(16, 12):
                        teile = ((0, 6), (10, 16)) if i and not d.je_rad else ((0, 16),)
                        self._marken.append([dpg.draw_line((a, 8), (b, 8), thickness=3) for a, b in teile])
                    self._werte.append((name, self._thema.klein(dpg.add_text(name))))
        dpg.set_value(self._einheit, f"in {d.einheit}"
                      + ("  ·  gestrichelt: Fahrt B" if d.je_rad and d.mit_b else ""))

    def faerben(self):
        f = self._thema.farben
        je_rad = self._daten is not None and self._daten.je_rad
        for welche, farbe in enumerate((f.fahrt_a, f.fahrt_b)):
            for i, linie in enumerate(self._linien[welche]):
                self._thema.linie(linie, f.raeder[i] if je_rad else farbe)
            self._thema.punkt(self._orte[welche], farbe)
        for kreis in self._kreise:
            self._thema.linie(kreis, f.fahrzeugachse, 1.0)
        self._thema.linie(self._zeit, f.text, 1.5)
        for i, marke in enumerate(self._marken):
            for strich in marke:
                dpg.configure_item(strich, color=self._thema.rgb(f.raeder[i] if je_rad else (f.fahrt_a, f.fahrt_b)[i]))
        for text in (self._einheit, self._erklaerung):
            dpg.configure_item(text, color=self._thema.rgb(f.text_leise))

    def ablesen(self):
        """Werte und Punkte zum gezeigten Zeitpunkt."""
        ablesung, d = self._st.wiedergabe.ablesen(self.groesse), self._daten
        for i, (name, text) in enumerate(self._werte):
            if d.je_rad:
                werte = [t[i].split(" ")[0] for t in ablesung.texte if t]
                dpg.set_value(text, f"{name} {' | '.join(werte)}")
            else:
                dpg.set_value(text, f"{name} {ablesung.texte[i][0] if ablesung.texte[i] else ''}")
        for ort, punkt in zip(self._orte, ablesung.punkte):
            dpg.configure_item(ort, show=d.kreis and bool(punkt))
            if punkt:
                dpg.set_value(ort, [[punkt[0]], [punkt[1]]])
        dpg.set_value(self._zeit, [[self._st.wiedergabe.zeit]])

    def auffrischen(self, worte):
        if worte & {"fahrt", "diagramm", "ablauf"}:
            self.fuellen()
        elif "zeit" in worte and not self._st.wiedergabe.live:
            self.ablesen()

    def maus(self):
        """Klicken und Ziehen wählt den Zeitpunkt."""
        if not dpg.is_mouse_button_down(dpg.mvMouseButton_Left):
            self._zieht = False
        elif self._daten and not self._daten.kreis:
            if not self._zieht and dpg.is_mouse_button_clicked(dpg.mvMouseButton_Left):
                self._zieht = dpg.is_item_hovered(self._bild)
            if self._zieht and dpg.is_item_hovered(self._bild):
                self._st.setzeZeit(dpg.get_plot_mouse_pos()[0])
