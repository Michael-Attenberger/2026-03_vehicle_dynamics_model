// SPDX-FileCopyrightText: 2027 Michael Attenberger
// SPDX-License-Identifier: GPL-3.0-only
import QtQuick
import QtQuick.Shapes

// Rundes Zeigerinstrument mit einer Skala über 240 Grad
Item {
    id: uhr
    property real von: 0
    property real bis: 1
    property real strich: 1              // Abstand der Striche
    property real zahl: 2                // Abstand der Zahlen
    property real teiler: 1              // Zahlen auf der Skala durch diesen Wert teilen
    property real wert: 0
    property string text                 // der Wert als Zahl
    property string einheit
    property string zusatz               // kleiner Text über der Zahl
    property color farbe: "white"        // Farbe der Fahrt
    property real rotAb: Infinity
    property real gruenBis: -Infinity
    readonly property real r: width / 2
    readonly property bool gross: width >= 130
    height: width

    function winkel(w) { return -120 + 240 * (Math.max(von, Math.min(bis, w)) - von) / (bis - von) }

    component Bogen: Shape {
        id: bogen
        property real a: 0               // Anfang und Ende in Grad, 0 ist oben
        property real b: 0
        property color ton
        anchors.fill: parent
        visible: b > a
        preferredRendererType: Shape.CurveRenderer
        ShapePath {
            strokeColor: bogen.ton; strokeWidth: uhr.gross ? 5 : 4; fillColor: "transparent"; capStyle: ShapePath.FlatCap
            PathAngleArc {
                centerX: uhr.r; centerY: uhr.r; radiusX: uhr.r - 6; radiusY: uhr.r - 6
                startAngle: bogen.a - 90; sweepAngle: bogen.b - bogen.a
            }
        }
    }

    Rectangle { anchors.fill: parent; radius: uhr.r; color: "#e0191c20"; border { color: uhr.farbe; width: 2 } }
    Bogen { a: uhr.winkel(uhr.rotAb); b: uhr.rotAb < uhr.bis ? 120 : a; ton: "#ff6b5e" }
    Bogen { a: -120; b: uhr.gruenBis > uhr.von ? uhr.winkel(uhr.gruenBis) : a; ton: "#3ddc97" }
    Repeater {
        model: Math.round((uhr.bis - uhr.von) / uhr.strich) + 1
        Item {
            id: teil
            required property int index
            readonly property real w: uhr.von + index * uhr.strich
            readonly property bool dick: Math.abs(w / uhr.zahl - Math.round(w / uhr.zahl)) < 1e-6
            x: uhr.r; y: uhr.r; rotation: uhr.winkel(w)
            Rectangle {
                x: -width / 2; y: 5 - uhr.r
                width: teil.dick ? 2 : 1; height: teil.dick ? 7 : 5
                color: teil.dick ? "white" : "#b9c0c8"; antialiasing: true
            }
        }
    }
    Repeater {
        model: Math.floor(uhr.bis / uhr.zahl) - Math.ceil(uhr.von / uhr.zahl) + 1
        Text {
            required property int index
            readonly property real w: (Math.ceil(uhr.von / uhr.zahl) + index) * uhr.zahl
            readonly property real a: uhr.winkel(w) * Math.PI / 180
            // Breite Zahlen rücken weiter nach innen, damit sie die Striche nicht berühren
            readonly property real weit: uhr.r - 14 - (Math.abs(Math.sin(a)) * width + Math.abs(Math.cos(a)) * height) / 2
            x: uhr.r + Math.sin(a) * weit - width / 2; y: uhr.r - Math.cos(a) * weit - height / 2
            text: String(Math.round(w / uhr.teiler)).replace("-", "−")
            color: "white"; font.pixelSize: uhr.gross ? 12 : Stil.klein
        }
    }
    Item {
        x: uhr.r; y: uhr.r; rotation: uhr.winkel(uhr.wert)
        Rectangle { x: -1.5; y: 10 - uhr.r; width: 3; height: uhr.r - 10; radius: 1.5; color: "white"; antialiasing: true }
    }
    Rectangle { anchors.centerIn: parent; width: uhr.gross ? 16 : 10; height: width; radius: width / 2; color: uhr.farbe }
    Column {
        anchors { horizontalCenter: parent.horizontalCenter; bottom: parent.bottom; bottomMargin: uhr.gross ? 8 : 4 }
        Text { visible: uhr.gross; anchors.horizontalCenter: parent.horizontalCenter; text: uhr.zusatz; color: "#d5dade"; font.pixelSize: Stil.klein }
        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text: uhr.text; color: "white"
            font { pixelSize: uhr.gross ? 20 : 13; weight: Font.DemiBold; features: { "tnum": 1 } }
        }
        Text { anchors.horizontalCenter: parent.horizontalCenter; text: uhr.einheit; color: "#d5dade"; font.pixelSize: Stil.klein }
    }
}
