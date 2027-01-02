# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Leisten: Werkzeuge und Kameras oben, Zeitleiste in der Mitte, Ergebnis unten."""
import dearpygui.dearpygui as dpg

from steuerung import Gestaltung


class Werkzeugleiste:
    """Speichern, laden, Hilfe, hell oder dunkel. Darunter ein oder vier Bilder und ihre Kameras."""
    ORTE = ("oben links", "oben rechts", "unten links", "unten rechts")

    def __init__(self, steuerung, bausteine, thema, dialoge, groessen, umfaerben):
        """groessen() nennt die gezeigten Messgrößen, umfaerben(dunkel) wechselt das Farbschema."""
        self._st, self._thema = steuerung, thema
        export, tipps, b = steuerung.export, Gestaltung.TIPPS, bausteine
        with dpg.group(horizontal=True):
            b.knopf("Bild", export.bildSpeichern, tipps["ansicht"], True)
            b.knopf("Video", export.videoStarten, tipps["video"], True)
            b.knopf("Diagramme", lambda: export.bildSpeichern("Diagramme", groessen()), tipps["diagramme"], True)
            b.knopf("Messwerte", export.messwerteSpeichern, tipps["messwerte"], True)
            dpg.add_spacer(width=8)
            b.knopf("Laden", dialoge.laden, tipps["laden"], True)
            ordner = b.knopf("Ordner", lambda: None)
            self._ordner = b.hinweis(ordner, "")
            with dpg.popup(ordner, mousebutton=dpg.mvMouseButton_Left):
                dpg.add_menu_item(label="Ordner öffnen", callback=lambda: export.ordnerOeffnen())
                dpg.add_menu_item(label="Anderen Ordner wählen …", callback=lambda: dialoge.ordner())
            b.knopf("Hilfe", dialoge.hilfe, tipps["hilfe"])
            dpg.add_spacer(width=8)
            b.hinweis(b.schalter("Dunkel", umfaerben, default_value=thema.dunkel), tipps["dunkel"])
        a = steuerung.anzeige
        with dpg.group(horizontal=True):
            self._eins = b.knopf("1 Bild", lambda: a.setzeVier(False))
            self._vier = b.knopf("4 Bilder", lambda: a.setzeVier(True))
            dpg.add_spacer(width=8)
            self._kameras = [b.auswahl(a.namen, lambda n, i=i: a.waehleKamera(i, n), width=136) for i in range(4)]
            for auswahl, ort in zip(self._kameras, self.ORTE):
                b.hinweis(auswahl, f"Kamera {ort}")

    def faerben(self):
        """Der gewählte Knopf bekommt einen Rahmen in der Akzentfarbe."""
        self._thema.auswaehlen(self._eins, not self._st.anzeige.vier)
        self._thema.auswaehlen(self._vier, self._st.anzeige.vier)

    def auffrischen(self, worte):
        a = self._st.anzeige
        if "anzeige" in worte:
            self.faerben()
            for i, auswahl in enumerate(self._kameras):
                dpg.configure_item(auswahl, show=a.vier or i == a.gross)
                dpg.set_value(auswahl, a.namen[a.auswahl[i]])
        if "export" in worte:
            dpg.set_value(self._ordner, f"{Gestaltung.TIPPS['ordner']}: {self._st.export.ordner}")


class Zeitleiste:
    """Start, Pause, Einzelbild, Zeitpunkt und Tempo."""

    def __init__(self, steuerung, bausteine, thema):
        self._st, self._thema = steuerung, thema
        b, tipps = bausteine, Gestaltung.TIPPS
        with dpg.group(horizontal=True):
            b.knopf("|<", lambda: steuerung.setzeZeit(0), tipps["anfang"], True, width=36)
            b.knopf("<", lambda: steuerung.einzelbild(-1), tipps["zurueck"], True, width=36)
            self._start = b.knopf("Start", steuerung.umschalten, tipps["start"], True, width=72)
            b.knopf(">", lambda: steuerung.einzelbild(1), tipps["vor"], True, width=36)
            with dpg.group():
                dpg.add_spacer(height=0)             # rückt den flachen Regler in die Mitte der Zeile
                self._regler = b.merken(dpg.add_slider_float(format="", no_input=True,
                                                             callback=lambda _, t: steuerung.setzeZeit(t)), True)
            self._text = dpg.add_text("")
            self._tempo_text = dpg.add_text("Tempo")
            self._tempo = b.auswahl([name for _, name in Gestaltung.TEMPI],
                                    lambda i: steuerung.wiedergabe.setzeTempo(Gestaltung.TEMPI[i][0]), True, width=72)
        self.faerben()

    def setzeBreite(self, breite):
        dpg.configure_item(self._regler, width=max(120, breite - 510))

    def faerben(self):
        self._thema.hervorheben(self._start)
        dpg.configure_item(self._tempo_text, color=self._thema.rgb(self._thema.farben.text_leise))

    def auffrischen(self, worte):
        w = self._st.wiedergabe
        if worte & {"fahrt", "ablauf"}:
            dpg.configure_item(self._regler, max_value=max(0.01, w.dauer))
            dpg.configure_item(self._start, label="Pause" if w.spielt else "Start")
            dpg.set_value(self._tempo, min(Gestaltung.TEMPI, key=lambda t: abs(t[0] - w.tempo))[1])
        if worte & {"zeit", "fahrt"}:
            dpg.set_value(self._regler, w.zeit)
            dpg.set_value(self._text, f"{Gestaltung.zeit_text(w.zeit)} / {Gestaltung.zeit_text(w.dauer)}")


class Ergebnis:
    """Ergebnis beider Fahrten in Worten und die letzte Meldung."""

    def __init__(self, steuerung, thema):
        self._st, self._thema = steuerung, thema
        with dpg.child_window(auto_resize_y=True, border=True) as self.element:
            thema.eng(self.element)
            self._zeilen = []
            for _ in "AB":
                with dpg.group(horizontal=True) as zeile:
                    with dpg.drawlist(12, 16):
                        punkt = dpg.draw_circle((5, 9), 5, color=(0, 0, 0, 0))
                    self._zeilen.append((zeile, punkt, dpg.add_text("")))
            self._meldung = dpg.add_text("")
        self.faerben()

    @property
    def hoehe(self):
        return dpg.get_item_rect_size(self.element)[1]

    def setzeBreite(self, breite):
        dpg.configure_item(self.element, width=breite)
        for _, _, text in self._zeilen:
            dpg.configure_item(text, wrap=breite - 48)
        dpg.configure_item(self._meldung, wrap=breite - 24)

    def faerben(self):
        f = self._thema.farben
        for (_, punkt, _), farbe in zip(self._zeilen, (f.fahrt_a, f.fahrt_b)):
            dpg.configure_item(punkt, fill=self._thema.rgb(farbe))
        dpg.configure_item(self._meldung, color=self._thema.rgb(f.fehler if self._st.fehler else f.text_leise))

    def auffrischen(self, worte):
        if "fahrt" in worte:
            for welche, (zeile, _, feld) in zip("AB", self._zeilen):
                text = self._st.fahrten.text(welche)
                dpg.configure_item(zeile, show=text is not None)
                dpg.set_value(feld, f"Fahrt {welche} ({text.kurz}): {text.ergebnis}" if text else "")
        if "meldung" in worte:
            dpg.set_value(self._meldung, ("Achtung: " if self._st.fehler else "") + self._st.meldung)
            dpg.configure_item(self._meldung, show=bool(self._st.meldung))
            self.faerben()
