import QtQuick
import QtQuick3D

// Ein großes oder vier kleine Bilder. Wie viele, bestimmt die Zahl der gezeigten Kameras.
Item {
    id: wand
    required property Node szene
    required property Node kraefte
    property bool beschriftet: true
    property Component bedienung
    property real teiler: 1
    readonly property bool vier: szenenBruecke.kameras.length > 1
    readonly property int spalt: 4

    Repeater {
        model: 4
        Ansicht {
            required property int index
            readonly property real b: (wand.width - wand.spalt) / 2
            readonly property real h: (wand.height - wand.spalt) / 2
            bild: index
            visible: wand.vier || index === 0
            x: index % 2 ? b + wand.spalt : 0
            y: index > 1 ? h + wand.spalt : 0
            width: wand.vier ? b : wand.width
            height: wand.vier ? h : wand.height
            szene: wand.szene; kraefte: wand.kraefte
            legende: index === 0
            beschriftet: wand.beschriftet
            bedienung: wand.bedienung
            teiler: wand.teiler
        }
    }
}
