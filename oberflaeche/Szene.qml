import QtQuick
import QtQuick3D
import Fahrdynamik

// Die gemeinsame Welt für alle Kameras.
// NUR HIER werden die Achsen umgerechnet: In der Szene gilt ISO 8855 (z nach oben), in Qt zeigt y nach oben.
Node {
    id: szene
    property bool spurSichtbar: true
    property real verstaerkung: 1
    readonly property var info: steuerung.szene

    eulerRotation.x: -90

    DirectionalLight {
        // schräg von oben, von rechts vorn
        eulerRotation: Qt.vector3d(28, -24, 0)
        brightness: 1.15
        castsShadow: steuerung.guete > 1
        shadowMapQuality: Light.ShadowMapQualityVeryHigh
        shadowMapFar: 90
        shadowFactor: 60
        softShadowQuality: Light.PCF16
        pcfFactor: 0.06
        shadowBias: 0.05
    }

    // Boden folgt dem Auto in ganzen Rasterschritten, so endet die Straße nie
    readonly property real mitX: info.radius > 0 ? 0 : Math.round(steuerung.A.werte[0] / 100) * 100

    // Alle vier Beläge liegen bereit. Ein Wechsel tauscht nur das Bild aus.
    Texture { id: bildTrocken; textureData: Belag { art: "trocken" } generateMipmaps: true; mipFilter: Texture.Linear }
    Texture { id: bildNass; textureData: Belag { art: "nass" } generateMipmaps: true; mipFilter: Texture.Linear }
    Texture { id: bildSchnee; textureData: Belag { art: "Schnee" } generateMipmaps: true; mipFilter: Texture.Linear }
    Texture { id: bildEis; textureData: Belag { art: "Eis" } generateMipmaps: true; mipFilter: Texture.Linear }
    readonly property var belaege: ({ "trocken": bildTrocken, "nass": bildNass, "Schnee": bildSchnee, "Eis": bildEis })

    component Strasse: Model {
        id: strasse
        property string art
        property bool links
        receivesShadows: true
        castsShadows: false
        x: szene.mitX
        geometry: Boden { links: strasse.links; radius: szene.info.radius }
        materials: PrincipledMaterial {
            baseColorMap: szene.belaege[strasse.art] ?? bildTrocken
            roughness: ({ "trocken": 0.95, "nass": 0.28, "Schnee": 1.0, "Eis": 0.12 })[strasse.art] ?? 0.95
            specularAmount: strasse.art === "nass" || strasse.art === "Eis" ? 0.8 : 0.1
        }
    }
    Strasse { art: szene.info.links; links: true }
    Strasse { art: szene.info.rechts; links: false }

    Model {
        z: 0.012
        castsShadows: false
        geometry: Linien { linien: szene.info.linien }
        materials: PrincipledMaterial {
            baseColor: szene.info.links === "Schnee" || szene.info.rechts === "Schnee" ? "#c04a00" : "#ffffff"
            roughness: 0.9; cullMode: PrincipledMaterial.NoCulling
        }
    }

    // Pylonen, berührte fallen um
    Repeater3D {
        model: szene.info.pylonen
        Node {
            id: pylone
            required property var modelData
            required property int index
            readonly property real t: steuerung.pylonenZeiten[index] ?? -1
            readonly property bool um: t >= 0 && steuerung.zeit >= t
            x: modelData[0]; y: modelData[1]; z: um ? 0.13 : 0
            eulerRotation.x: um ? (modelData[1] > steuerung.A.werte[1] ? -86 : 86) : 0
            Model {
                source: "#Cone"; eulerRotation.x: 90
                scale: Qt.vector3d(0.0026, 0.0060, 0.0026)
                materials: PrincipledMaterial { baseColor: pylone.um ? "#d01010" : "#ff6a13"; roughness: 0.7 }
            }
            Model {
                source: "#Cylinder"; eulerRotation.x: 90; z: 0.30
                scale: Qt.vector3d(0.00175, 0.0009, 0.00175)
                materials: PrincipledMaterial { baseColor: "#ffffff" }
            }
        }
    }

    component Reifenspur: Model {
        property string welche
        property var netz: Spur {}
        geometry: netz
        visible: szene.spurSichtbar
        castsShadows: false
        receivesShadows: false
        materials: PrincipledMaterial {
            lighting: PrincipledMaterial.NoLighting
            vertexColorsEnabled: true
            alphaMode: PrincipledMaterial.Blend
            cullMode: PrincipledMaterial.NoCulling
        }
        Component.onCompleted: steuerung.meldeSpur(netz, welche)
    }
    Reifenspur { welche: "A" }
    Reifenspur { welche: "B"; z: 0.004 }

    Auto { zustand: steuerung.A; lack: Stil.fahrtA; verstaerkung: szene.verstaerkung }
    Auto { zustand: steuerung.B; lack: Stil.fahrtB; durchsichtig: true; verstaerkung: szene.verstaerkung }
}
