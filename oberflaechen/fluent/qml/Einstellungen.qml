// SPDX-FileCopyrightText: 2027 Michael Attenberger
// SPDX-License-Identifier: GPL-3.0-only
import QtQuick
import QtQuick.Controls.FluentWinUI3
import QtQuick.Layouts
import Fahrszene

// Linke Spalte: Fahrzeug, Fahrbahn, Manöver und Anzeige wählen, unten die Knöpfe zum Berechnen
ColumnLayout {
    spacing: 0
    ScrollView {
        id: rolle
        Layout.fillWidth: true; Layout.fillHeight: true
        contentWidth: availableWidth
        ColumnLayout {
            x: 12; width: rolle.availableWidth - 24
            spacing: 8
            Item { implicitHeight: 4 }
            Karte {
                titel: "Fahrzeug"
                enabled: steuerung.frei
                Auswahl {
                    model: steuerung.fahrzeuge; currentIndex: steuerung.fahrzeuge.indexOf(steuerung.fahrzeug)
                    onActivated: steuerung.setzeFahrzeug(currentText)
                    Accessible.name: "Fahrzeug"
                }
                Fahrzeugdaten {}
            }
            Karte {
                titel: "Fahrbahn"
                enabled: steuerung.frei
                GridLayout {
                    columns: 2; columnSpacing: 8; rowSpacing: 4
                    Repeater {
                        model: steuerung.seiten
                        Text { required property string modelData; text: modelData; font.pixelSize: Stil.normal; color: Stil.textLeise }
                    }
                    Auswahl {
                        model: steuerung.belaege; currentIndex: steuerung.belaege.indexOf(steuerung.links)
                        onActivated: steuerung.setzeFahrbahn("links", currentText)
                        Accessible.name: "Fahrbahn " + steuerung.seiten[0]
                    }
                    Auswahl {
                        model: steuerung.belaege; currentIndex: steuerung.belaege.indexOf(steuerung.rechts)
                        onActivated: steuerung.setzeFahrbahn("rechts", currentText)
                        Accessible.name: "Fahrbahn " + steuerung.seiten[1]
                    }
                }
            }
            Karte {
                titel: "Manöver"
                enabled: steuerung.frei
                Auswahl {
                    model: steuerung.manoever; currentIndex: steuerung.manoeverNummer
                    onActivated: (i) => steuerung.setzeManoever(i)
                    Accessible.name: "Manöver"
                }
                Repeater {
                    model: steuerung.parameterListe
                    Zahlenfeld {
                        wert: steuerung.parameterWerte[modelData.schluessel] ?? 0
                        gesperrt: modelData.schluessel === "lenkrad" && steuerung.lenkradAuto
                        onEingabe: (t) => steuerung.setzeParameter(modelData.schluessel, t)
                    }
                }
                Schalter {
                    visible: steuerung.parameterWerte.lenkrad !== undefined
                    text: steuerung.textWinkel
                    an: steuerung.lenkradAuto; onGeschaltet: (an) => steuerung.setzeLenkradAuto(an)
                }
                Schalter { visible: steuerung.hatAbs; text: "ABS"; an: steuerung.absAn; onGeschaltet: (an) => steuerung.setzeAbs(an) }
            }
            Karte {
                titel: "Anzeigen"
                Schalter { text: "Kräfte an den Rädern"; an: steuerung.kraefte; onGeschaltet: (an) => steuerung.schalte("Kraefte", an) }
                Schalter { text: "Schwimmwinkel"; an: steuerung.schwimmwinkel; onGeschaltet: (an) => steuerung.schalte("Schwimmwinkel", an) }
                Schalter { text: "Reifenspuren"; an: steuerung.spur; onGeschaltet: (an) => steuerung.schalte("Spur", an) }
                Schalter { text: "Instrumente"; an: steuerung.instrumente; onGeschaltet: (an) => steuerung.schalte("Instrumente", an) }
                Schalter { text: "Bordcomputer"; an: steuerung.bordcomputer; onGeschaltet: (an) => steuerung.schalte("Bordcomputer", an) }
                Schalter {
                    text: "Momentanpolachse"
                    an: steuerung.momentanpolachse; onGeschaltet: (an) => steuerung.schalte("Momentanpolachse", an)
                }
                Schalter { text: "Draufsicht dreht mit"; an: steuerung.drehtMit; onGeschaltet: (an) => steuerung.schalte("DrehtMit", an) }
                RowLayout {
                    Text { Layout.fillWidth: true; text: "Neigung"; font.pixelSize: Stil.normal; color: Stil.text }
                    Auswahl {
                        Layout.fillWidth: false; implicitWidth: 104
                        model: steuerung.verstaerkungen; currentIndex: steuerung.verstaerkung - 1
                        onActivated: (i) => steuerung.setzeVerstaerkung(i + 1)
                        Accessible.name: "Neigung verstärken"
                    }
                }
            }
            Item { implicitHeight: 4 }
        }
    }
    ColumnLayout {
        Layout.margins: 12
        spacing: 8
        Knopf {
            Layout.fillWidth: true; implicitHeight: 36
            highlighted: true; font { pixelSize: Stil.gross; weight: Font.DemiBold }
            enabled: steuerung.frei || steuerung.live
            text: steuerung.textA; onClicked: steuerung.hauptknopf()
        }
        RowLayout {
            Layout.fillWidth: true
            Knopf { Layout.fillWidth: true; implicitHeight: 36; enabled: steuerung.frei; text: steuerung.textB; onClicked: steuerung.berechneB() }
            Knopf {
                visible: steuerung.fahrtB.kurz !== undefined; enabled: steuerung.frei
                text: "✕"; tipp: steuerung.tipps.b_weg; implicitHeight: 36; implicitWidth: 40
                Accessible.name: tipp
                onClicked: steuerung.entferneB()
            }
        }
    }
}
