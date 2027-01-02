// SPDX-FileCopyrightText: 2027 Michael Attenberger
// SPDX-License-Identifier: GPL-3.0-only
import QtQuick
import QtQuick.Controls.FluentWinUI3
import QtQuick.Layouts
import Fahrszene

// Obere Zeile: ein oder vier Bilder, speichern, laden, Hilfe, hell oder dunkel
RowLayout {
    id: leiste
    property var groessen: []                        // gezeigte Diagramme
    property bool schmal: false
    signal laden()
    signal ordnerWaehlen()
    signal hilfe()
    spacing: 0
    TabBar {
        Layout.alignment: Qt.AlignVCenter; Layout.preferredWidth: 168
        currentIndex: steuerung.vier ? 1 : 0
        TabButton { text: "1 Bild"; width: 76; font.pixelSize: Stil.normal; focusPolicy: Qt.TabFocus; onClicked: steuerung.schalte("Vier", false) }
        TabButton { text: "4 Bilder"; width: 84; font.pixelSize: Stil.normal; focusPolicy: Qt.TabFocus; onClicked: steuerung.schalte("Vier", true) }
    }
    Item { Layout.fillWidth: true }
    Werkzeug { schmal: leiste.schmal; enabled: steuerung.frei; text: "Bild"; icon.name: "camera-photo"; tipp: steuerung.tipps.ansicht; onClicked: steuerung.ansichtSpeichern() }
    Werkzeug { schmal: leiste.schmal; enabled: steuerung.frei; text: "Video"; icon.name: "camera-video"; tipp: steuerung.tipps.video; onClicked: steuerung.videoStarten() }
    Werkzeug { schmal: leiste.schmal; enabled: steuerung.frei; text: "Diagramme"; icon.name: "insert-image"; tipp: steuerung.tipps.diagramme; onClicked: steuerung.diagrammeSpeichern(leiste.groessen) }
    Werkzeug { schmal: leiste.schmal; enabled: steuerung.frei; text: "Messwerte"; icon.name: "document-save"; tipp: steuerung.tipps.messwerte; onClicked: steuerung.messwerteSpeichern() }
    ToolSeparator {}
    Werkzeug { schmal: leiste.schmal; enabled: steuerung.frei; text: "Laden"; icon.name: "document-open"; tipp: steuerung.tipps.laden; onClicked: leiste.laden() }
    Werkzeug {
        schmal: leiste.schmal; text: "Ordner"; icon.name: "folder-open"
        tipp: menue.visible ? "" : steuerung.tipps.ordner + ": " + steuerung.ordner
        onClicked: menue.open()
        Menu {
            id: menue; y: parent.height
            MenuItem { text: "Ordner öffnen"; onTriggered: steuerung.ordnerOeffnen() }
            MenuItem { text: "Anderen Ordner wählen …"; onTriggered: leiste.ordnerWaehlen() }
        }
    }
    Werkzeug { schmal: leiste.schmal; text: "Hilfe"; icon.name: "help-about"; tipp: steuerung.tipps.hilfe; onClicked: leiste.hilfe() }
    ToolSeparator {}
    Switch {
        text: "Dunkel"; font.pixelSize: Stil.normal; checked: Stil.dunkel; focusPolicy: Qt.TabFocus
        onToggled: Application.styleHints.colorScheme = checked ? Qt.Dark : Qt.Light
    }
}
