pragma Singleton
import QtQuick

// Farben und Schriftgrößen an einer Stelle
QtObject {
    readonly property color grund: "#eef0f3"
    readonly property color flaeche: "#ffffff"
    readonly property color rand: "#d5d9df"
    readonly property color text: "#191919"
    readonly property color textLeise: "#5c6066"
    readonly property color fahrtA: "#257de0"
    readonly property color fahrtB: "#f47230"
    readonly property color fehler: "#b3261e"
    // Kräfte
    readonly property color radlast: "#00b894"
    readonly property color laengskraft: "#f2a600"
    readonly property color seitenkraft: "#e0348b"
    readonly property color bewegung: "#6a4ce2"
    // Räder im Diagramm: vorn links, vorn rechts, hinten links, hinten rechts
    readonly property var raeder: ["#257de0", "#f47230", "#00b894", "#f2a600"]
    readonly property int klein: 11
    readonly property int normal: 13
    readonly property int gross: 15
}
