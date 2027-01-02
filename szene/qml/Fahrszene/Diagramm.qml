// SPDX-FileCopyrightText: 2027 Michael Attenberger
// SPDX-License-Identifier: GPL-3.0-only
import QtQuick
import QtQuick.Layouts
import QtGraphs

// Ein Diagramm. Fahrt A durchgezogen, Fahrt B gestrichelt.
Rectangle {
    id: diagramm
    required property QtObject quelle                // eine DiagrammBruecke
    property string groesse: "Querbeschleunigung"
    property Component auswahl                       // ersetzt die Überschrift durch ein Bedienelement
    property var info: ({})                          // Einheit, Achsen und Art, siehe DiagrammBruecke.fuelle
    property var jetzt: ({ texte: [[], []], punkte: [[], []] })
    readonly property bool kreis: info.kreis ?? false
    readonly property var radnamen: info.raeder ?? []
    readonly property bool raeder: radnamen.length > 0       // eine Linie je Rad
    readonly property bool mitB: info.mitB ?? false
    signal springen(real zeit)
    color: Stil.flaeche

    function auffrischen() {
        info = quelle.fuelle(groesse, [a0, a1, a2, a3], [b0, b1, b2, b3])
        groesse = info.groesse                       // Achse 3 und 4 gibt es nicht bei jedem Fahrzeug
        ablesen()
    }
    function ablesen() { jetzt = quelle.ablesen(groesse) }
    function zahl(welche, i) { return (jetzt.texte[welche][i] ?? "").split(" ")[0] }
    onGroesseChanged: auffrischen()
    Component.onCompleted: auffrischen()
    Connections {
        target: diagramm.quelle
        function onDatenGeaendert() { diagramm.auffrischen() }
        function onZeitGeaendert() { if (!diagramm.quelle.live) diagramm.ablesen() }
    }

    // Achsenbeschriftung mit deutschem Dezimalkomma
    component Achsentext: Item {
        property string text
        Text {
            anchors.centerIn: parent
            text: parent.text.replace(".", ",").replace("-", "−")
            font.pixelSize: Stil.klein; color: Stil.textLeise
        }
    }
    component Linie: LineSeries {
        property int nummer: 0
        property bool zweite: false
        width: 2
        color: diagramm.raeder ? Stil.raeder[nummer] : zweite ? Stil.fahrtB : Stil.fahrtA
        strokeStyle: zweite ? LineSeries.StrokeStyle.DashLine : LineSeries.StrokeStyle.SolidLine
        dashPattern: [4, 3]
    }

    ColumnLayout {
        anchors { fill: parent; margins: 8 }
        spacing: 2
        RowLayout {
            Layout.fillWidth: true
            spacing: 12
            Loader { visible: active; active: diagramm.auswahl !== null; sourceComponent: diagramm.auswahl }
            Text {
                visible: diagramm.auswahl === null
                text: diagramm.info.titel ?? ""; font { pixelSize: Stil.gross; bold: true } color: Stil.text
            }
            Text {
                Layout.fillWidth: true; elide: Text.ElideRight
                text: "in " + (diagramm.info.einheit ?? "")
                      + (diagramm.raeder && diagramm.mitB ? "   ·   gestrichelt: Fahrt B" : "")
                font.pixelSize: Stil.klein; color: Stil.textLeise
            }
        }
        // Legende mit den Werten zum gezeigten Zeitpunkt
        Flow {
            Layout.fillWidth: true
            Repeater {
                model: diagramm.raeder ? diagramm.radnamen.length : diagramm.mitB ? 2 : 1
                Row {
                    id: eintrag
                    required property int index
                    readonly property bool gestrichelt: !diagramm.raeder && index > 0
                    readonly property color farbe: diagramm.raeder ? Stil.raeder[index] : index ? Stil.fahrtB : Stil.fahrtA
                    spacing: 5; rightPadding: 12
                    Row {
                        anchors.verticalCenter: parent.verticalCenter
                        spacing: 3
                        Repeater {
                            model: eintrag.gestrichelt ? 2 : 1
                            Rectangle { width: eintrag.gestrichelt ? 7 : 16; height: 3; radius: 1; color: eintrag.farbe }
                        }
                    }
                    Text {
                        font.pixelSize: Stil.klein; color: Stil.text
                        text: diagramm.raeder
                              ? (diagramm.radnamen[eintrag.index] ?? "") + " " + diagramm.zahl(0, eintrag.index)
                                + (diagramm.mitB ? " | " + diagramm.zahl(1, eintrag.index) : "")
                              : "Fahrt " + (eintrag.index ? "B " : "A ") + (diagramm.jetzt.texte[eintrag.index][0] ?? "")
                    }
                }
            }
        }
        Item {
            id: rahmen
            Layout.fillWidth: true; Layout.fillHeight: true
            GraphsView {
                id: bild
                // Beim Reibungskreis gleiche Teilung in beide Richtungen
                readonly property real seite: Math.min(rahmen.width, rahmen.height + 26)
                anchors.centerIn: parent
                width: diagramm.kreis ? seite : rahmen.width
                height: rahmen.height
                marginLeft: 2; marginRight: 12; marginTop: 6; marginBottom: 0
                theme: GraphsTheme {
                    colorScheme: GraphsTheme.ColorScheme.Light      // fest, sonst setzt Qt beim Wechsel die Farben zurück
                    backgroundVisible: false
                    plotAreaBackgroundVisible: false
                    labelTextColor: Stil.textLeise
                    axisXLabelFont.pixelSize: Stil.klein; axisYLabelFont.pixelSize: Stil.klein
                    axisX.mainColor: Stil.fahrzeugachse; axisY.mainColor: Stil.fahrzeugachse
                    grid.mainColor: Stil.gitter; grid.mainWidth: 1; grid.subColor: "transparent"
                }
                axisX: ValueAxis {
                    min: diagramm.info.x0 ?? 0; max: diagramm.info.x1 ?? 1
                    tickInterval: diagramm.info.xs ?? 1; labelDecimals: diagramm.info.xstellen ?? 0
                    subTickCount: 0; lineVisible: true
                    labelDelegate: Achsentext {}
                }
                axisY: ValueAxis {
                    min: diagramm.info.y0 ?? 0; max: diagramm.info.y1 ?? 1
                    tickInterval: diagramm.info.ys ?? 1; labelDecimals: diagramm.info.ystellen ?? 0
                    subTickCount: 0; lineVisible: false
                    labelDelegate: Achsentext {}
                }
                Linie { id: a0 }
                Linie { id: a1; nummer: 1 }
                Linie { id: a2; nummer: 2 }
                Linie { id: a3; nummer: 3 }
                Linie { id: b0; zweite: true }
                Linie { id: b1; zweite: true; nummer: 1 }
                Linie { id: b2; zweite: true; nummer: 2 }
                Linie { id: b3; zweite: true; nummer: 3 }
            }
            Item {
                // Fläche des Diagramms ohne Achsen
                id: feld
                x: bild.x + bild.plotArea.x; y: bild.y + bild.plotArea.y
                width: bild.plotArea.width; height: bild.plotArea.height
                readonly property real x0: diagramm.info.x0 ?? 0
                readonly property real x1: diagramm.info.x1 ?? 1
                readonly property real y0: diagramm.info.y0 ?? 0
                readonly property real y1: diagramm.info.y1 ?? 1
                Rectangle {                          // Zeitpunkt der Animation
                    visible: !diagramm.kreis && !diagramm.quelle.live
                    x: Math.round((diagramm.quelle.zeit - feld.x0) / Math.max(1e-6, feld.x1 - feld.x0) * feld.width) - 1
                    width: 1.5; height: parent.height; color: Stil.text
                }
                Repeater {                           // Kreise für 0,5 g und 1 g
                    model: diagramm.kreis ? [0.5, 1.0] : []
                    Rectangle {
                        required property real modelData
                        width: 2 * modelData / (feld.x1 - feld.x0) * feld.width
                        height: 2 * modelData / (feld.y1 - feld.y0) * feld.height
                        anchors.centerIn: parent
                        radius: width / 2; color: "transparent"; border { color: Stil.fahrzeugachse; width: 1 }
                    }
                }
                Repeater {                           // aktueller Punkt beider Fahrten
                    model: diagramm.kreis ? 2 : 0
                    Rectangle {
                        required property int index
                        readonly property var ort: diagramm.jetzt.punkte[index]
                        visible: ort.length === 2
                        width: 12; height: 12; radius: 6
                        x: visible ? (ort[0] - feld.x0) / (feld.x1 - feld.x0) * feld.width - 6 : 0
                        y: visible ? (feld.y1 - ort[1]) / (feld.y1 - feld.y0) * feld.height - 6 : 0
                        color: index ? Stil.fahrtB : Stil.fahrtA
                        border { color: "white"; width: 2 }
                    }
                }
                MouseArea {                          // Klicken und Ziehen wählt den Zeitpunkt
                    anchors.fill: parent
                    enabled: !diagramm.kreis
                    function waehlen(m) { diagramm.springen(feld.x0 + m.x / width * (feld.x1 - feld.x0)) }
                    onPressed: (m) => waehlen(m)
                    onPositionChanged: (m) => waehlen(m)
                }
            }
            Text {
                visible: diagramm.kreis
                anchors { left: parent.left; bottom: parent.bottom; bottomMargin: 24 }
                width: Math.max(60, bild.x - 10); wrapMode: Text.WordWrap
                font.pixelSize: Stil.klein; color: Stil.textLeise
                text: "waagerecht: quer\nsenkrecht: längs\nKreise: 0,5 g und 1 g"
            }
            Text {
                visible: !diagramm.kreis
                anchors { right: parent.right; bottom: parent.bottom }
                font.pixelSize: Stil.klein; color: Stil.textLeise; text: "s"
            }
        }
    }
}
