# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Einstellungsspalte: Fahrzeug, Fahrbahn, Manöver und Anzeige wählen, unten die Knöpfe zum Berechnen."""
import flet as ft

from steuerung import Gestaltung

from .bausteine import Zahlenfeld


class Einstellungsspalte:
    """Linke Seite des Fensters."""

    def __init__(self, steuerung, bausteine, breite):
        self._st, self._b = steuerung, bausteine
        self._e = steuerung.einstellungen
        self._parameter, self._regler, self._auto = {}, {}, None
        self._platz, self._reglerplatz = (ft.Column(spacing=8, tight=True) for _ in range(2))
        karten = ft.Column([self._fahrzeugkarte(), self._fahrbahnkarte(), self._manoeverkarte(), self._anzeigekarte()],
                           spacing=8, scroll=ft.ScrollMode.AUTO, expand=True)
        b, symbole = bausteine, ft.Icons
        self._knopf_a = b.knopf("", steuerung.hauptknopf, symbol=symbole.PLAY_ARROW, art=ft.FilledButton, height=40)
        self._knopf_b = b.knopf("", lambda: steuerung.berechne("B"), art=ft.OutlinedButton, sperrbar=True, height=40,
                                expand=True)
        self._b_weg = b.knopf("", steuerung.fahrten.entferneB, Gestaltung.TIPPS["b_weg"], symbole.CLOSE, ft.IconButton, True)
        self.element = ft.Column([karten, self._knopf_a, ft.Row([self._knopf_b, self._b_weg], spacing=4)],
                                 width=breite, spacing=8, horizontal_alignment=ft.CrossAxisAlignment.STRETCH)
        self._baue_felder()

    # --- Karten ---
    def _fahrzeugkarte(self):
        b, e, tipps = self._b, self._e, Gestaltung.TIPPS
        self._fahrzeug = b.auswahl(e.fahrzeuge, lambda i: e.setzeFahrzeug(e.fahrzeuge[i]), True, expand=True)
        self._mehr = b.knopf("Fahrzeugdaten ändern", self._auf_zu, symbol=ft.Icons.TUNE, art=ft.OutlinedButton, expand=True)
        self._antrieb = b.auswahl(Gestaltung.ANTRIEBSNAMEN.values(), lambda i: e.setzeRegler("antrieb", e.antriebe[i]),
                                  True, expand=True)
        self._name = b.eingabe(lambda text: None, True, hint_text="Eigener Name", expand=True)
        self._antriebszeile = ft.Row([b.text("Antriebsart", width=84), self._antrieb])
        self._daten = ft.Column([
            self._reglerplatz, self._antriebszeile,
            ft.Row([b.knopf("Ausgangswerte", e.setzeAusgangswerte, tipps["ausgangswerte"], ft.Icons.RESTART_ALT,
                            ft.OutlinedButton, True, expand=True)]),
            ft.Row([self._name, b.knopf("Sichern", lambda: e.sichereFahrzeug(self._name.value or ""), sperrbar=True)])],
            spacing=8, tight=True, visible=False)
        return b.karte("Fahrzeug", ft.Row([self._fahrzeug]), ft.Row([self._mehr]), self._daten)

    def _fahrbahnkarte(self):
        b, e = self._b, self._e
        self._seiten = b.leise(), b.leise()
        self._belaege = [b.auswahl(e.belaege, lambda i, s=seite: e.setzeFahrbahn(s, e.belaege[i]), True, expand=True)
                         for seite in ("links", "rechts")]
        return b.karte("Fahrbahn", ft.Row([
            ft.Column([text, ft.Row([feld])], spacing=4, tight=True, expand=True)
            for text, feld in zip(self._seiten, self._belaege)], spacing=8))

    def _manoeverkarte(self):
        b, e = self._b, self._e
        self._manoever = b.auswahl(e.manoever, e.setzeManoever, True, expand=True)
        self._abszeile, self._abs = b.schalter("ABS", e.setzeAbs, True)
        return b.karte("Manöver", ft.Row([self._manoever]), self._platz, self._abszeile)

    def _anzeigekarte(self):
        b, a = self._b, self._st.anzeige
        zeilen, self._schalter = [], {}
        for name, text, tun in (("kraefte", "Kräfte an den Rädern", a.setzeKraefte),
                                ("schwimmwinkel", "Schwimmwinkel", a.setzeSchwimmwinkel),
                                ("spur", "Reifenspuren", a.setzeSpur),
                                ("instrumente", "Instrumente", a.setzeInstrumente),
                                ("bordcomputer", "Bordcomputer", a.setzeBordcomputer),
                                ("momentanpolachse", "Momentanpolachse", a.setzeMomentanpolachse),
                                ("dreht_mit", "Draufsicht dreht mit", a.setzeDrehtMit)):
            zeile, self._schalter[name] = b.schalter(text, tun)
            zeilen.append(zeile)
        self._neigung = b.auswahl([name for _, name in Gestaltung.VERSTAERKUNGEN],
                                  lambda i: a.setzeVerstaerkung(Gestaltung.VERSTAERKUNGEN[i][0]), width=124)
        return b.karte("Anzeigen", ft.Column([*zeilen, ft.Row([b.text("Neigung", expand=True), self._neigung])],
                                             spacing=4, tight=True))

    def _auf_zu(self):
        offen = self._daten.visible = not self._daten.visible
        self._mehr.content = "Fahrzeugdaten schließen" if offen else "Fahrzeugdaten ändern"

    def _baue_felder(self):
        """Regler des gewählten Fahrzeugs und Felder des gewählten Manövers, mit den passenden Grenzen."""
        e, alte = self._e, (*self._regler.values(), *self._parameter.values())
        self._b.vergessen([t for feld in alte for t in feld.teile] + [self._auto])
        self._regler, self._parameter = (
            {k: Zahlenfeld(self._b, g, lambda text, k=k, tun=tun: tun(k, text)) for k, g in liste.items()}
            for liste, tun in ((e.reglerListe, e.setzeRegler), (e.parameterListe, e.setzeParameter)))
        self._reglerplatz.controls = [feld.element for feld in self._regler.values()]
        zeilen, self._auto = [feld.element for feld in self._parameter.values()], None
        if "lenkrad" in self._parameter:
            zeile, self._auto = self._b.schalter(e.textWinkel, e.setzeLenkradAuto, True)
            zeilen.append(zeile)
        self._platz.controls = zeilen

    # --- Auffrischen ---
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
                schalter.value = getattr(a, name)
            self._neigung.value = dict(Gestaltung.VERSTAERKUNGEN)[a.verstaerkung]

    def _ablauf(self):
        st = self._st
        self._b.sperren(st.beschaeftigt)
        self._knopf_a.content, self._knopf_a.disabled = st.text_a, st.beschaeftigt and not st.live.laeuft
        self._knopf_a.icon = ft.Icons.STOP if st.live.laeuft else ft.Icons.PLAY_ARROW
        self._knopf_b.content = st.text_b
        self._b_weg.visible = st.fahrten.b is not None

    def _werte(self):
        e, frei = self._e, not self._st.beschaeftigt
        self._b.fuellen(self._fahrzeug, e.fahrzeuge)
        self._fahrzeug.value = e.fahrzeug
        for k, feld in self._regler.items():
            feld.setze(e.regler[k], not frei)
        antrieb = e.regler.get("antrieb")                    # fehlt bei Lkw und Traktoren, dort steht er fest
        self._antriebszeile.visible = bool(antrieb)
        if antrieb:
            self._antrieb.value = Gestaltung.ANTRIEBSNAMEN[antrieb]
        for feld, text, name, belag in zip(self._belaege, self._seiten, e.seiten, (e.links, e.rechts)):
            feld.value, text.value = belag, name
        self._manoever.value = e.art.name
        for k, feld in self._parameter.items():
            feld.setze(e.parameter[k], not frei or (k == "lenkrad" and e.lenkrad_auto))
        if self._auto:
            self._auto.value = e.lenkrad_auto
        self._abszeile.visible, self._abs.value = e.art.hat_abs, e.abs_an
