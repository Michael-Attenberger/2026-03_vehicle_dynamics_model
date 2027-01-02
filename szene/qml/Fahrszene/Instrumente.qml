// SPDX-FileCopyrightText: 2027 Michael Attenberger
// SPDX-License-Identifier: GPL-3.0-only
import QtQuick

// Tacho und zweites Rundinstrument eines Autos. Ist wenig Platz, steht dort nur eine Zeile mit den Zahlen.
Item {
    id: satz
    required property var werte          // AutoBruecke.instrumente
    property color farbe                 // Farbe der Fahrt
    property real durchmesser: 96
    property bool nurText: false
    readonly property bool gross: durchmesser >= 130
    readonly property string tempo: Math.round(werte.tempo)
    implicitWidth: nurText ? zeile.width : zeiger.width
    implicitHeight: nurText ? zeile.height : durchmesser
    width: implicitWidth; height: implicitHeight

    Row {
        id: zeiger
        visible: !satz.nurText
        spacing: 6
        Rundinstrument {
            width: satz.durchmesser; farbe: satz.farbe
            bis: satz.werte.tachoBis; strich: satz.werte.tachoStrich; zahl: strich * (satz.gross ? 2 : 3)
            wert: satz.werte.tempo; text: satz.tempo; einheit: "km/h"
        }
        Rundinstrument {
            width: satz.durchmesser; farbe: satz.farbe
            von: satz.werte.von; bis: satz.werte.bis; strich: satz.werte.strich; teiler: satz.werte.teiler
            zahl: strich * (satz.gross && 2 * strich / teiler % 1 === 0 ? 2 : 4)         // nur ganze Zahlen
            rotAb: satz.werte.rotAb; gruenBis: satz.werte.gruenBis
            wert: satz.werte.zweiter; text: satz.werte.text
            einheit: satz.werte.einheit; zusatz: satz.werte.zusatz
        }
    }
    Rectangle {
        id: zeile
        visible: satz.nurText
        width: zahlen.implicitWidth + 12; height: zahlen.implicitHeight + 6
        radius: 4; color: "#e0191c20"; border { color: satz.farbe; width: 2 }
        Text {
            id: zahlen
            anchors.centerIn: parent
            text: satz.tempo + " km/h  ·  " + satz.werte.text + " " + satz.werte.einheit
            color: "white"; font { pixelSize: Stil.klein; weight: Font.DemiBold; features: { "tnum": 1 } }
        }
    }
}
