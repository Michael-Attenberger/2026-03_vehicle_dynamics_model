// SPDX-FileCopyrightText: 2027 Michael Attenberger
// SPDX-License-Identifier: GPL-3.0-only
import QtQuick
import Fahrszene

// Ergebnis beider Fahrten in Worten und die letzte Meldung
Rectangle {
    implicitHeight: spalte.implicitHeight + 16
    radius: 8; color: Stil.flaeche; border.color: steuerung.fehler ? Stil.fehler : Stil.rand
    Column {
        id: spalte
        anchors { left: parent.left; right: parent.right; verticalCenter: parent.verticalCenter; margins: 12 }
        spacing: 4
        component Satz: Row {
            id: satz
            property string name
            property color farbe
            property var fahrt
            width: parent.width; spacing: 8
            visible: fahrt.kurz !== undefined
            Rectangle { width: 10; height: 10; radius: 5; color: satz.farbe; y: 4 }
            Text {
                width: satz.width - 20; wrapMode: Text.WordWrap; textFormat: Text.PlainText
                font.pixelSize: Stil.normal; color: Stil.text
                text: "Fahrt " + satz.name + " (" + (satz.fahrt.kurz ?? "") + "): " + (satz.fahrt.ergebnis ?? "")
            }
        }
        Satz { name: "A"; farbe: Stil.fahrtA; fahrt: steuerung.fahrtA }
        Satz { name: "B"; farbe: Stil.fahrtB; fahrt: steuerung.fahrtB }
        Text {
            visible: steuerung.meldung !== ""
            width: parent.width; wrapMode: Text.WordWrap; textFormat: Text.PlainText
            text: (steuerung.fehler ? "⚠ " : "") + steuerung.meldung
            font { pixelSize: Stil.normal; bold: steuerung.fehler } color: steuerung.fehler ? Stil.fehler : Stil.textLeise
        }
    }
}
