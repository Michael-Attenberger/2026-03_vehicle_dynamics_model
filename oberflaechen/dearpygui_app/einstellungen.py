# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Einstellungsspalte: Fahrzeug, Fahrbahn, Manöver und Anzeige wählen, unten die Knöpfe zum Berechnen."""
import dearpygui.dearpygui as dpg

from steuerung import Gestaltung

from .bausteine import Zahlenfeld


class Einstellungsspalte:
    """Linke Seite des Fensters."""
    FUSS = 92                    # Platz für die Knöpfe unten

    def __init__(self, steuerung, bausteine, thema, breite):
        self._st, self._b, self._thema = steuerung, bausteine, thema
        self._e = steuerung.einstellungen
        self._parameter, self._regler = {}, {}
        self._breite = breite
        with dpg.group():
            with dpg.child_window(width=breite, height=-self.FUSS, border=False):
                self._fahrzeugkarte()
                self._fahrbahnkarte()
                with bausteine.karte("Manöver"):
                    self._manoever = bausteine.auswahl(self._e.manoever, self._e.setzeManoever, True, width=-1)
                    self._platz = dpg.add_group()
                    self._abs = bausteine.schalter("ABS", self._e.setzeAbs, True)
                self._anzeigekarte()
            self._knopf_a = bausteine.knopf("", steuerung.hauptknopf, height=36, width=breite)
            thema.gross(self._knopf_a)
            with dpg.group(horizontal=True):
                self._knopf_b = bausteine.knopf("", lambda: steuerung.berechne("B"), sperrbar=True, height=36)
                self._b_weg = bausteine.knopf("x", steuerung.fahrten.entferneB, Gestaltung.TIPPS["b_weg"], True,
                                              height=36, width=36)
        self._baue_felder()
        self.faerben()

    # --- Karten ---
    def _fahrzeugkarte(self):
        b, e = self._b, self._e
        with b.karte("Fahrzeug"):
            self._fahrzeug = b.auswahl(e.fahrzeuge, lambda i: e.setzeFahrzeug(e.fahrzeuge[i]), True, width=-1)
            self._mehr = b.knopf("Fahrzeugdaten ändern …", self._auf_zu, width=-1)
            with dpg.group(show=False) as self._daten:
                self._reglerplatz = dpg.add_group()
                with dpg.group() as self._antriebszeile:
                    dpg.add_text("Antriebsart")
                    self._antrieb = b.auswahl(Gestaltung.ANTRIEBSNAMEN.values(),
                                              lambda i: e.setzeRegler("antrieb", e.antriebe[i]), True, width=-1)
                b.knopf("Ausgangswerte", e.setzeAusgangswerte, Gestaltung.TIPPS["ausgangswerte"], True, width=-1)
                with dpg.group(horizontal=True):
                    self._name = b.eingabe(lambda text: None, True, hint="Eigener Name", width=170)
                    b.knopf("Sichern", lambda: e.sichereFahrzeug(dpg.get_value(self._name)), "", True)

    def _fahrbahnkarte(self):
        b, e = self._b, self._e
        with b.karte("Fahrbahn"):
            with dpg.table(header_row=False):
                dpg.add_table_column()
                dpg.add_table_column()
                with dpg.table_row():
                    self._seiten = dpg.add_text(), dpg.add_text()
                with dpg.table_row():
                    self._belaege = [b.auswahl(e.belaege, lambda i, s=seite: e.setzeFahrbahn(s, e.belaege[i]), True, width=-1)
                                     for seite in ("links", "rechts")]

    def _anzeigekarte(self):
        b, a = self._b, self._st.anzeige
        with b.karte("Anzeigen"):
            self._schalter = {name: b.schalter(text, tun) for name, text, tun in (
                ("kraefte", "Kräfte an den Rädern", a.setzeKraefte), ("schwimmwinkel", "Schwimmwinkel", a.setzeSchwimmwinkel),
                ("spur", "Reifenspuren", a.setzeSpur), ("instrumente", "Instrumente", a.setzeInstrumente),
                ("bordcomputer", "Bordcomputer", a.setzeBordcomputer),
                ("momentanpolachse", "Momentanpolachse", a.setzeMomentanpolachse), ("dreht_mit", "Draufsicht dreht mit", a.setzeDrehtMit))}
            with dpg.group(horizontal=True):
                dpg.add_text("Neigung")
                self._neigung = b.auswahl([name for _, name in Gestaltung.VERSTAERKUNGEN],
                                          lambda i: a.setzeVerstaerkung(Gestaltung.VERSTAERKUNGEN[i][0]), width=-1)

    def _auf_zu(self):
        offen = not dpg.is_item_shown(self._daten)
        dpg.configure_item(self._daten, show=offen)
        dpg.configure_item(self._mehr, label="Fahrzeugdaten schließen" if offen else "Fahrzeugdaten ändern …")

    def _baue_felder(self):
        """Regler des gewählten Fahrzeugs und Felder des gewählten Manövers, mit den passenden Grenzen."""
        self._regler = self._felder(self._reglerplatz, self._e.reglerListe, self._e.setzeRegler)
        self._parameter = self._felder(self._platz, self._e.parameterListe, self._e.setzeParameter)
        self._auto = None
        if "lenkrad" in self._parameter:
            self._auto = self._b.schalter(self._e.textWinkel, self._e.setzeLenkradAuto, True, parent=self._platz)

    def _felder(self, platz, liste, tun):
        """Ersetzt die Zahlenfelder in `platz`. tun(schlüssel, text) übernimmt eine Eingabe."""
        dpg.delete_item(platz, children_only=True)
        dpg.push_container_stack(platz)
        felder = {k: Zahlenfeld(self._b, g, lambda text, k=k: tun(k, text)) for k, g in liste.items()}
        dpg.pop_container_stack()
        return felder

    # --- Auffrischen ---
    def faerben(self):
        self._thema.hervorheben(self._knopf_a)
        for text in self._seiten:
            dpg.configure_item(text, color=self._thema.rgb(self._thema.farben.text_leise))

    def auffrischen(self, worte):
        """Übernimmt Änderungen der Steuerung. `worte` sagt, was sich geändert hat."""
        if "manoever" in worte:
            self._baue_felder()
        if worte & {"ablauf", "manoever", "fahrt"}:
            self._ablauf()
        if worte & {"einstellung", "manoever", "ablauf"}:
            self._werte()
        if "anzeige" in worte:
            a = self._st.anzeige
            for name, schalter in self._schalter.items():
                dpg.set_value(schalter, getattr(a, name))
            dpg.set_value(self._neigung, dict(Gestaltung.VERSTAERKUNGEN)[a.verstaerkung])

    def _ablauf(self):
        self._b.sperren(self._st.beschaeftigt)
        dpg.configure_item(self._knopf_a, label=self._st.text_a, enabled=not self._st.beschaeftigt or self._st.live.laeuft)
        mit_b = self._st.fahrten.b is not None
        dpg.configure_item(self._knopf_b, label=self._st.text_b, width=self._breite - 44 * mit_b)
        dpg.configure_item(self._b_weg, show=mit_b)

    def _werte(self):
        e, frei = self._e, not self._st.beschaeftigt
        dpg.configure_item(self._fahrzeug, items=e.fahrzeuge)
        dpg.set_value(self._fahrzeug, e.fahrzeug)
        for k, feld in self._regler.items():
            feld.setze(e.regler[k], not frei)
        antrieb = e.regler.get("antrieb")                                # fehlt bei Lkw und Traktoren, dort steht er fest
        dpg.configure_item(self._antriebszeile, show=bool(antrieb))
        if antrieb:
            dpg.set_value(self._antrieb, Gestaltung.ANTRIEBSNAMEN[antrieb])
        for feld, text, name, belag in zip(self._belaege, self._seiten, e.seiten, (e.links, e.rechts)):
            dpg.set_value(feld, belag)
            dpg.set_value(text, name)
        dpg.set_value(self._manoever, e.art.name)
        for k, feld in self._parameter.items():
            feld.setze(e.parameter[k], not frei or (k == "lenkrad" and e.lenkrad_auto))
        if self._auto:
            dpg.set_value(self._auto, e.lenkrad_auto)
        dpg.configure_item(self._abs, show=e.art.hat_abs)
        dpg.set_value(self._abs, e.abs_an)
