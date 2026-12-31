import QtQuick
import QtQuick.Controls.Basic
import QtQuick3D
import QtQuick3D.Helpers

// Ein 3D-Bild mit frei wählbarer Kamera
Item {
    id: ansicht
    required property Node szene
    required property Node kraefte
    property int modus: 0
    property real verstaerkung: 1
    property bool bedienbar: true
    property bool legende: false
    property real drehung: 35
    property real neigung: -18
    property real abstand: 9
    signal gross()
    signal kameraGewaehlt(int nummer)
    clip: true

    readonly property var stellung: {
        const s = steuerung.A.kameras[modus]
        return modus === 6 ? [s[0], s[1], s[2], drehung, neigung, 0, abstand, s[7]] : s
    }

    View3D {
        anchors.fill: parent
        importScene: ansicht.szene
        camera: rig.kamera
        environment: SceneEnvironment {
            backgroundMode: SceneEnvironment.Color
            clearColor: "#c3d5e6"
            antialiasingMode: steuerung.guete > 0 ? SceneEnvironment.MSAA : SceneEnvironment.NoAA
            antialiasingQuality: SceneEnvironment.High
            lightProbe: himmel
            probeExposure: 0.85
            fog: Fog {
                enabled: true; color: "#c3d5e6"; density: 0.9
                depthEnabled: true; depthNear: 90; depthFar: 620
            }
        }
        KameraRig { id: rig; stellung: ansicht.stellung }
        Texture { id: himmel; textureData: ProceduralSkyTextureData {
                sunLatitude: 50; sunEnergy: 0.4; groundBottomColor: "#8d9196"; groundHorizonColor: "#b9c2cb" } }
    }
    View3D {
        // Im Cockpit wären die Pfeile unter dem Fahrer nur verwirrend
        visible: ansicht.modus !== 1
        anchors.fill: parent
        importScene: ansicht.kraefte
        camera: rig2.kamera
        environment: SceneEnvironment {
            backgroundMode: SceneEnvironment.Transparent
            antialiasingMode: steuerung.guete > 0 ? SceneEnvironment.MSAA : SceneEnvironment.NoAA
            antialiasingQuality: SceneEnvironment.High
        }
        KameraRig { id: rig2; stellung: ansicht.stellung }
    }

    MouseArea {
        anchors.fill: parent
        enabled: ansicht.bedienbar
        property real x0; property real y0
        onDoubleClicked: ansicht.gross()
        onPressed: (m) => { x0 = m.x; y0 = m.y; forceActiveFocus() }
        onPositionChanged: (m) => {
            if (ansicht.modus !== 6) return
            ansicht.drehung -= (m.x - x0) * 0.4
            ansicht.neigung = Math.max(-89, Math.min(-1, ansicht.neigung - (m.y - y0) * 0.3))
            x0 = m.x; y0 = m.y
        }
        onWheel: (r) => {
            if (ansicht.modus === 6)
                ansicht.abstand = Math.max(3.5, Math.min(80, ansicht.abstand * Math.pow(0.999, r.angleDelta.y)))
        }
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

    ComboBox {
        id: wahl
        visible: ansicht.bedienbar
        x: 8; y: 8; width: 138; height: 28
        model: steuerung.kameraNamen
        currentIndex: ansicht.modus
        font.pixelSize: Stil.normal
        focusPolicy: Qt.NoFocus
        onActivated: (i) => ansicht.kameraGewaehlt(i)
        Accessible.name: "Kamera"
    }
    Schild { visible: !ansicht.bedienbar; x: 8; y: 8; text: steuerung.kameraNamen[ansicht.modus] }

    Column {
        // In schmalen Bildern unter die Kamera-Auswahl rücken
        anchors { horizontalCenter: parent.horizontalCenter; top: parent.top; topMargin: ansicht.width < 760 ? 42 : 8 }
        spacing: 4
        Schild {
            visible: ansicht.verstaerkung > 1
            anchors.horizontalCenter: parent.horizontalCenter
            color: "#e6a33b00"; schrift.font.bold: true
            text: "Neigung " + ansicht.verstaerkung + "-fach verstärkt"
        }
        Schild {
            anchors.horizontalCenter: parent.horizontalCenter
            readonly property var namen: ["vorn links", "vorn rechts", "hinten links", "hinten rechts"]
            function sammeln(lage) {
                const treffer = namen.filter((n, i) => steuerung.A.raeder[i][7] === lage)
                return treffer.length === 4 ? "alle vier" : treffer.join(", ")
            }
            readonly property string fest: sammeln(1)
            readonly property string hoch: sammeln(2)
            visible: fest !== "" || hoch !== ""
            color: "#e6a81414"
            text: (fest ? "Räder blockiert: " + fest : "") + (fest && hoch ? "  ·  " : "") + (hoch ? "Räder heben ab: " + hoch : "")
        }
    }

    // Fahrbahn und Tempo
    Schild {
        anchors { left: parent.left; bottom: parent.bottom; margins: 8 }
        visible: ansicht.legende
        text: Math.round(steuerung.A.werte[7]) + " km/h  ·  Schwimmwinkel "
              + (Math.round(steuerung.A.werte[8] * 10) / 10 + 0).toFixed(1).replace(".", ",") + " Grad  ·  "
              + (steuerung.szene.links === steuerung.szene.rechts ? "Fahrbahn " + steuerung.szene.links
                 : (steuerung.szene.radius > 0 ? "innen " : "links ") + steuerung.szene.links
                   + (steuerung.szene.radius > 0 ? ", außen " : ", rechts ") + steuerung.szene.rechts)
    }
    // Legende der Pfeile
    Rectangle {
        visible: ansicht.legende && ansicht.modus !== 1 && (ansicht.kraefte.kraefte || ansicht.kraefte.schwimmwinkel)
        anchors { right: parent.right; top: parent.top; margins: 8 }
        width: spalte.implicitWidth + 16; height: spalte.implicitHeight + 12
        radius: 4; color: "#e8ffffff"
        Column {
            id: spalte
            anchors.centerIn: parent
            spacing: 2
            component Zeile: Row {
                property color farbe
                property string name
                spacing: 6
                Rectangle { width: 16; height: 4; radius: 2; color: parent.farbe; anchors.verticalCenter: parent.verticalCenter }
                Text { text: parent.name; font.pixelSize: Stil.klein; color: Stil.text }
            }
            Zeile { visible: ansicht.kraefte.kraefte; farbe: Stil.radlast; name: "Radlast" }
            Zeile { visible: ansicht.kraefte.kraefte; farbe: Stil.laengskraft; name: "Längskraft" }
            Zeile { visible: ansicht.kraefte.kraefte; farbe: Stil.seitenkraft; name: "Seitenkraft" }
            Text { visible: ansicht.kraefte.kraefte; text: "1 m Pfeil = 5000 N"; font.pixelSize: Stil.klein; color: Stil.textLeise }
            Zeile { visible: ansicht.kraefte.schwimmwinkel; farbe: "#8a9099"; name: "Fahrzeugachse" }
            Zeile { visible: ansicht.kraefte.schwimmwinkel; farbe: Stil.bewegung; name: "Fahrtrichtung" }
        }
    }
}
