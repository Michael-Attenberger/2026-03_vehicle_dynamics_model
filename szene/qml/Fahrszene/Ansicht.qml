// SPDX-FileCopyrightText: 2027 Michael Attenberger
// SPDX-License-Identifier: GPL-3.0-only
import QtQuick
import QtQuick3D
import QtQuick3D.Helpers

// Ein 3D-Bild aus einer der gezeigten Kameras
Item {
    id: ansicht
    required property Node szene
    required property Node kraefte
    property int bild: 0                             // welche der gezeigten Kameras
    property bool legende: false
    property bool beschriftet: true                  // Name der Kamera im Bild
    property real teiler: 1                          // Bildpunkte je Punkt, wenn ohne Fenster gezeichnet wird
    property Component bedienung                     // Bedienelemente der Oberfläche über dem Bild
    readonly property var kamera: szenenBruecke.kameras[bild] ?? { name: "", stellung: [0, 0, 1, 0, -10, 0, 9, 40], pfeile: false }
    readonly property bool pfeile: kamera.pfeile && (szenenBruecke.kraefte || szenenBruecke.schwimmwinkel)
    readonly property bool knapp: height < 150        // sehr niedriges Bild: Schilder rücken an den Rand
    readonly property int rand: knapp ? 4 : 8
    clip: true

    View3D {
        anchors.fill: parent
        // Sonst entsteht das 3D-Bild in der Größe der Oberfläche und wird unscharf vergrößert
        explicitTextureWidth: ansicht.teiler > 1 ? Math.round(width * ansicht.teiler) : 0
        explicitTextureHeight: ansicht.teiler > 1 ? Math.round(height * ansicht.teiler) : 0
        importScene: ansicht.szene
        camera: rig.kamera
        environment: SceneEnvironment {
            backgroundMode: SceneEnvironment.Color
            clearColor: "#c3d5e6"
            antialiasingMode: szenenBruecke.guete > 0 ? SceneEnvironment.MSAA : SceneEnvironment.NoAA
            antialiasingQuality: SceneEnvironment.High
            lightProbe: himmel
            probeExposure: 0.85
            fog: Fog {
                enabled: true; color: "#c3d5e6"; density: 0.9
                depthEnabled: true; depthNear: 90; depthFar: 620
            }
        }
        KameraRig { id: rig; stellung: ansicht.kamera.stellung }
        Texture { id: himmel; textureData: ProceduralSkyTextureData {
                sunLatitude: 50; sunEnergy: 0.4; groundBottomColor: "#8d9196"; groundHorizonColor: "#b9c2cb" } }
    }
    View3D {
        // Im Cockpit wären die Pfeile unter dem Fahrer nur verwirrend
        visible: ansicht.pfeile
        anchors.fill: parent
        explicitTextureWidth: ansicht.teiler > 1 ? Math.round(width * ansicht.teiler) : 0
        explicitTextureHeight: ansicht.teiler > 1 ? Math.round(height * ansicht.teiler) : 0
        importScene: ansicht.kraefte
        camera: rig2.kamera
        environment: SceneEnvironment {
            backgroundMode: SceneEnvironment.Transparent
            antialiasingMode: szenenBruecke.guete > 0 ? SceneEnvironment.MSAA : SceneEnvironment.NoAA
            antialiasingQuality: SceneEnvironment.High
        }
        KameraRig { id: rig2; stellung: ansicht.kamera.stellung }
    }

    component Schild: Rectangle {
        property alias text: beschriftung.text
        property alias schrift: beschriftung
        implicitWidth: beschriftung.implicitWidth + 14
        implicitHeight: beschriftung.implicitHeight + 7
        radius: 4
        color: "#d9191c20"
        Text { id: beschriftung; anchors.centerIn: parent; color: "white"; font.pixelSize: Stil.normal }
    }

    Schild { visible: ansicht.beschriftet; x: ansicht.rand; y: ansicht.rand; text: ansicht.kamera.name }

    Column {
        // In schmalen Bildern unter den Namen der Kamera rücken
        anchors { horizontalCenter: parent.horizontalCenter; top: parent.top; topMargin: ansicht.width < 760 ? 44 : 8 }
        spacing: 4
        Schild {
            visible: szenenBruecke.verstaerkung > 1
            anchors.horizontalCenter: parent.horizontalCenter
            color: "#e6a33b00"; schrift.font.bold: true
            text: "Neigung " + szenenBruecke.verstaerkung + "-fach verstärkt"
        }
        Schild {
            anchors.horizontalCenter: parent.horizontalCenter
            function sammeln(lage) {
                const namen = szenenBruecke.buehne.radnamen ?? [], raeder = szenenBruecke.A.raeder
                const treffer = namen.filter((n, i) => raeder[i] !== undefined && raeder[i][7] === lage)
                const alle = { 4: "alle vier", 6: "alle sechs", 8: "alle acht" }
                return treffer.length > 0 && treffer.length === namen.length ? alle[namen.length] : treffer.join(", ")
            }
            readonly property string fest: sammeln(1)
            readonly property string hoch: sammeln(2)
            visible: fest !== "" || hoch !== ""
            color: "#e6a81414"
            text: (fest ? "Räder blockiert: " + fest : "") + (fest && hoch ? "  ·  " : "") + (hoch ? "Räder heben ab: " + hoch : "")
        }
    }

    // Legende der Pfeile, immer hell, weil auch das 3D-Bild immer hell ist
    Rectangle {
        visible: ansicht.legende && ansicht.pfeile
        anchors { right: parent.right; top: parent.top; margins: ansicht.rand }
        width: spalte.implicitWidth + (ansicht.knapp ? 10 : 16); height: spalte.implicitHeight + (ansicht.knapp ? 4 : 12)
        radius: 4; color: "#e8ffffff"
        Grid {
            id: spalte
            anchors.centerIn: parent
            columns: ansicht.height < 500 ? 2 : 1     // in niedrigen Bildern nebeneinander
            columnSpacing: ansicht.knapp ? 6 : 12; rowSpacing: ansicht.knapp ? 0 : 2
            component Zeile: Row {
                property color farbe
                property string name
                spacing: 6
                Rectangle { width: 16; height: 4; radius: 2; color: parent.farbe; anchors.verticalCenter: parent.verticalCenter }
                Text { text: parent.name; font.pixelSize: Stil.klein; color: Stil.hell.text }
            }
            Zeile { visible: szenenBruecke.kraefte; farbe: Stil.radlast; name: "Radlast" }
            Zeile { visible: szenenBruecke.kraefte; farbe: Stil.laengskraft; name: "Längskraft" }
            Zeile { visible: szenenBruecke.kraefte; farbe: Stil.seitenkraft; name: "Seitenkraft" }
            Text {
                readonly property string kraft: szenenBruecke.buehne.kraftJeMeter ?? 5000
                visible: szenenBruecke.kraefte
                text: "1 m Pfeil = " + (kraft.length > 4 ? kraft.slice(0, -3) + " " + kraft.slice(-3) : kraft) + " N"
                font.pixelSize: Stil.klein; color: Stil.hell.text_leise
            }
            Zeile { visible: szenenBruecke.schwimmwinkel; farbe: Stil.fahrzeugachse; name: "Fahrzeugachse" }
            Zeile { visible: szenenBruecke.schwimmwinkel; farbe: Stil.fahrtrichtung; name: "Fahrtrichtung" }
        }
    }

    Loader {
        readonly property int bild: ansicht.bild
        anchors.fill: parent
        sourceComponent: ansicht.bedienung
    }
}
