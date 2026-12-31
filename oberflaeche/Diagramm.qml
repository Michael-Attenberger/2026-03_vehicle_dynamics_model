import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts
import QtGraphs

// Ein Diagramm mit frei wählbarer Größe. Fahrt A durchgezogen, Fahrt B gestrichelt.
Rectangle {
    id: diagramm
    property string groesse: "Querbeschleunigung"
    property bool bedienbar: true
    property var achsen: ({})
    property var jetzt: [[], []]
    readonly property bool kreis: groesse === "Reibungskreis"
    readonly property bool raeder: jetzt[0].length === 4
    readonly property bool mitB: steuerung.fahrtB.kurz !== undefined
    color: Stil.flaeche

    function auffrischen() {
        achsen = steuerung.fuelleDiagramm(groesse, [a0, a1, a2, a3], [b0, b1, b2, b3])
        ablesen()
    }
    function ablesen() {
        jetzt = steuerung.werteJetzt(groesse)
        if (kreis) punkte.orte = steuerung.reibungspunkte()
    }
    onGroesseChanged: auffrischen()
    Component.onCompleted: auffrischen()
    Connections {
        target: steuerung
        function onFahrtGeaendert() { diagramm.auffrischen() }
        function onDiagrammAuffrischen() { diagramm.auffrischen() }
        function onZeitGeaendert() { if (!steuerung.live) diagramm.ablesen() }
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
        anchors { fill: parent; margins: 6 }
        spacing: 2
        RowLayout {
            Layout.fillWidth: true
            spacing: 10
            ComboBox {
                visible: diagramm.bedienbar
                Layout.preferredWidth: 180; Layout.preferredHeight: 26
                model: steuerung.groessen
                currentIndex: steuerung.groessen.indexOf(diagramm.groesse)
                font.pixelSize: Stil.normal
                focusPolicy: Qt.NoFocus
                onActivated: diagramm.groesse = currentText
                Accessible.name: "Größe im Diagramm"
            }
            Text {
                visible: !diagramm.bedienbar
                text: diagramm.groesse; font.pixelSize: Stil.gross; font.bold: true; color: Stil.text
            }
            Text {
                text: "in " + (steuerung.einheiten[diagramm.groesse] ?? "")
                      + (diagramm.raeder && diagramm.mitB ? "   ·   durchgezogen: Fahrt A, gestrichelt: Fahrt B" : "")
                font.pixelSize: Stil.klein; color: Stil.textLeise
            }
            Item { Layout.fillWidth: true }
        }
        // Legende mit den Werten zum gezeigten Zeitpunkt
        Flow {
            Layout.fillWidth: true
            spacing: 11
            Repeater {
                model: diagramm.raeder ? 4 : diagramm.mitB ? 2 : 1
                Row {
                    id: eintrag
                    required property int index
                    spacing: 5
                    readonly property color farbe: diagramm.raeder ? Stil.raeder[index] : index ? Stil.fahrtB : Stil.fahrtA
                    Row {
                        anchors.verticalCenter: parent.verticalCenter
                        spacing: 3
                        Repeater {
                            model: !diagramm.raeder && eintrag.index ? 2 : 1
                            Rectangle { width: !diagramm.raeder && eintrag.index ? 7 : 16; height: 3; radius: 1; color: eintrag.farbe }
                        }
                    }
                    Text {
                        font.pixelSize: Stil.klein; color: Stil.text
                        text: diagramm.raeder
                              ? steuerung.radnamen[eintrag.index] + " " + (diagramm.jetzt[0][eintrag.index] ?? "").split(" ")[0]
                                + (diagramm.mitB ? " | " + (diagramm.jetzt[1][eintrag.index] ?? "").split(" ")[0] : "")
                              : "Fahrt " + (eintrag.index ? "B " : "A ") + (diagramm.jetzt[eintrag.index][0] ?? "")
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
                    colorScheme: GraphsTheme.ColorScheme.Light
                    backgroundVisible: false
                    plotAreaBackgroundVisible: false
                    labelTextColor: Stil.textLeise
                    axisXLabelFont.pixelSize: Stil.klein; axisYLabelFont.pixelSize: Stil.klein
                    axisX.mainColor: "#a9aeb5"; axisY.mainColor: "#a9aeb5"
                    grid.mainColor: "#e6e8ec"; grid.mainWidth: 1; grid.subColor: "transparent"
                }
                axisX: ValueAxis {
                    min: diagramm.achsen.x0 ?? 0; max: diagramm.achsen.x1 ?? 1
                    tickInterval: diagramm.achsen.xs ?? 1; labelDecimals: diagramm.achsen.xstellen ?? 0
                    subTickCount: 0; lineVisible: true
                    labelDelegate: Achsentext {}
                }
                axisY: ValueAxis {
                    min: diagramm.achsen.y0 ?? 0; max: diagramm.achsen.y1 ?? 1
                    tickInterval: diagramm.achsen.ys ?? 1; labelDecimals: diagramm.achsen.ystellen ?? 0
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
                readonly property real x0: diagramm.achsen.x0 ?? 0
                readonly property real x1: diagramm.achsen.x1 ?? 1
                readonly property real y0: diagramm.achsen.y0 ?? 0
                readonly property real y1: diagramm.achsen.y1 ?? 1
                Rectangle {                          // Zeitpunkt der Animation
                    visible: !diagramm.kreis && !steuerung.live
                    x: Math.round((steuerung.zeit - feld.x0) / Math.max(1e-6, feld.x1 - feld.x0) * feld.width) - 1
                    width: 1.5; height: parent.height; color: "#3c4148"
                }
                Repeater {                           // Kreise für 0,5 g und 1 g
                    model: diagramm.kreis ? [0.5, 1.0] : []
                    Rectangle {
                        required property real modelData
                        width: 2 * modelData / (feld.x1 - feld.x0) * feld.width
                        height: 2 * modelData / (feld.y1 - feld.y0) * feld.height
                        anchors.centerIn: parent
                        radius: width / 2; color: "transparent"; border { color: "#a9aeb5"; width: 1 }
                    }
                }
                Repeater {
                    id: punkte
                    property var orte: [[], []]
                    model: diagramm.kreis ? 2 : 0
                    Rectangle {
                        required property int index
                        readonly property var ort: punkte.orte[index]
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
                    enabled: diagramm.bedienbar && !diagramm.kreis
                    function springen(m) { steuerung.setzeZeit(feld.x0 + m.x / width * (feld.x1 - feld.x0)) }
                    onPressed: (m) => springen(m)
                    onPositionChanged: (m) => springen(m)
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
