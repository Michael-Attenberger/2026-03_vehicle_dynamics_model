// SPDX-FileCopyrightText: 2027 Michael Attenberger
// SPDX-License-Identifier: GPL-3.0-only
import QtQuick
import QtQuick.Controls.FluentWinUI3
import QtQuick.Layouts
import Fahrszene

// Regler für das gewählte Fahrzeug, ausklappbar
ColumnLayout {
    id: daten
    Layout.fillWidth: true
    spacing: 8
    property bool offen: false
    Knopf { Layout.fillWidth: true; text: daten.offen ? "Fahrzeugdaten schließen" : "Fahrzeugdaten ändern …"; onClicked: daten.offen = !daten.offen }
    ColumnLayout {
        visible: daten.offen
        Layout.fillWidth: true
        spacing: 8
        Repeater {
            model: steuerung.reglerListe
            Zahlenfeld {
                wert: steuerung.reglerWerte[modelData.schluessel] ?? 0
                onEingabe: (t) => steuerung.setzeRegler(modelData.schluessel, t)
            }
        }
        // Bei Lkw und Traktoren gehören die angetriebenen Achsen fest zum Fahrzeug
        Text { visible: steuerung.antrieb >= 0; text: "Antriebsart"; font.pixelSize: Stil.normal; color: Stil.text }
        Auswahl {
            visible: steuerung.antrieb >= 0
            model: steuerung.antriebe; currentIndex: steuerung.antrieb
            onActivated: (i) => steuerung.setzeAntrieb(i)
            Accessible.name: "Antriebsart"
        }
        Knopf { Layout.fillWidth: true; text: "Ausgangswerte"; tipp: steuerung.tipps.ausgangswerte; onClicked: steuerung.setzeAusgangswerte() }
        RowLayout {
            Layout.fillWidth: true
            TextField {
                id: eigenerName
                Layout.fillWidth: true; implicitHeight: 32
                placeholderText: "Eigener Name"; font.pixelSize: Stil.normal; maximumLength: 40
                onAccepted: steuerung.sichereFahrzeug(text)
            }
            Knopf { text: "Sichern"; onClicked: steuerung.sichereFahrzeug(eigenerName.text) }
        }
    }
}
