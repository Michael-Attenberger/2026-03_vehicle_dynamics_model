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
    property real schilderAb: 44                     // Höhe der Schilder in der Mitte, wenn oben kein Platz ist
    property real teiler: 1                          // Bildpunkte je Punkt, wenn ohne Fenster gezeichnet wird
    property Component bedienung                     // Bedienelemente der Oberfläche über dem Bild
    readonly property var kamera: szenenBruecke.kameras[bild] ?? { name: "", stellung: [0, 0, 1, 0, -10, 0, 9, 40], pfeile: false }
    readonly property bool pfeile: kamera.pfeile && (szenenBruecke.kraefte || szenenBruecke.schwimmwinkel)
    readonly property bool polachse: kamera.pfeile && szenenBruecke.momentanpolachse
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

    View3D {
        // Eigene Ebene ganz oben, sonst verdecken die Pfeile am Boden das vordere Ende der Achse
        visible: ansicht.polachse
        anchors.fill: parent
        explicitTextureWidth: ansicht.teiler > 1 ? Math.round(width * ansicht.teiler) : 0
        explicitTextureHeight: ansicht.teiler > 1 ? Math.round(height * ansicht.teiler) : 0
        camera: rig3.kamera
        environment: SceneEnvironment {
            backgroundMode: SceneEnvironment.Transparent
            antialiasingMode: szenenBruecke.guete > 0 ? SceneEnvironment.MSAA : SceneEnvironment.NoAA
            antialiasingQuality: SceneEnvironment.High
        }
        KameraRig { id: rig3; stellung: ansicht.kamera.stellung }
        Momentanpolachse {}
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
        // Oben stehen links die Kamera und rechts die Legende. Ist dazwischen zu wenig Platz, rücken die Schilder darunter.
        // Im kleinen Bild mit Legende würden sie dort Auto oder Instrumente verdecken. Dann zeigen sie nur die anderen Bilder.
        readonly property real mitte: (ansicht.width - width) / 2
        readonly property real grenze: legende.visible ? legende.x - 4 : ansicht.width
        readonly property bool daneben: mitte > 160 && mitte + width <= grenze
        x: Math.min(mitte, grenze - width)
        y: daneben ? 8 : ansicht.schilderAb
        opacity: daneben || !legende.visible || ansicht.height > 260 ? 1 : 0
        spacing: 4
        Schild {
            visible: szenenBruecke.verstaerkung > 1
            anchors.horizontalCenter: parent.horizontalCenter
            color: "#e6a33b00"; schrift.font.bold: true
            text: "Neigung " + szenenBruecke.verstaerkung + "-fach verstärkt"
        }
        Schild {
            anchors.horizontalCenter: parent.horizontalCenter
            readonly property bool raupe: szenenBruecke.A.masse.raupe ?? false
            function sammeln(lage) {
                const namen = szenenBruecke.buehne.radnamen ?? [], raeder = szenenBruecke.A.raeder
                const treffer = namen.filter((n, i) => raeder[i] !== undefined && raeder[i][7] === lage)
                if (raupe && lage === 1)             // ein Band blockiert immer als Ganzes
                    return [["L", "links"], ["R", "rechts"]].filter(seite => treffer.some(n => n.endsWith(seite[0])))
                                                            .map(seite => seite[1]).join(" und ")
                const alle = { 4: "alle vier", 6: "alle sechs", 8: "alle acht" }
                return treffer.length > 0 && treffer.length === namen.length ? alle[namen.length] : treffer.join(", ")
            }
            readonly property string fest: sammeln(1)
            readonly property string hoch: sammeln(2)
            visible: fest !== "" || hoch !== ""
            color: "#e6a81414"
            text: (fest ? (raupe ? "Band blockiert: " : "Räder blockiert: ") + fest : "") + (fest && hoch ? "  ·  " : "")
                  + (hoch ? (raupe ? "Ohne Last: " : "Räder heben ab: ") + hoch : "")
        }
    }

    // Legende der Pfeile und der Momentanpolachse, immer hell, weil auch das 3D-Bild immer hell ist
    Rectangle {
        id: legende
        objectName: "legende"
        visible: ansicht.legende && (ansicht.pfeile || ansicht.polachse)
        anchors { right: parent.right; top: parent.top; margins: ansicht.rand }
        width: spalte.implicitWidth + (ansicht.knapp ? 10 : 16); height: spalte.implicitHeight + (ansicht.knapp ? 4 : 12)
        radius: 4; color: "#e8ffffff"
        component Zeile: Row {
            property color farbe
            property string name
            spacing: 6
            Rectangle { width: 16; height: 4; radius: 2; color: parent.farbe; anchors.verticalCenter: parent.verticalCenter }
            Text { text: parent.name; font.pixelSize: Stil.klein; color: Stil.hell.text }
        }
        Column {
            id: spalte
            anchors.centerIn: parent
            spacing: ansicht.knapp ? 0 : 2
            Grid {
                visible: ansicht.pfeile
                columns: ansicht.height < 500 ? 2 : 1     // in niedrigen Bildern nebeneinander
                columnSpacing: ansicht.knapp ? 6 : 12; rowSpacing: spalte.spacing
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
            // Eigene Zeile: Der lange Name würde sonst die erste Spalte verbreitern
            Zeile { visible: szenenBruecke.momentanpolachse; farbe: Stil.momentanpolachse; name: "Momentanpolachse" }
        }
    }

    Loader {
        readonly property int bild: ansicht.bild
        anchors.fill: parent
        sourceComponent: ansicht.bedienung
    }
}
