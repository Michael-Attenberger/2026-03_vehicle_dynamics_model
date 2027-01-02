// SPDX-FileCopyrightText: 2027 Michael Attenberger
// SPDX-License-Identifier: GPL-3.0-only
import QtQuick
import QtQuick3D
import Fahrformen

// Die gemeinsame Welt für alle Kameras.
// NUR HIER werden die Achsen umgerechnet: In der Szene gilt ISO 8855 (z nach oben), in Qt zeigt y nach oben.
Node {
    id: szene
    readonly property var info: szenenBruecke.buehne
    readonly property string links: info.links ?? "trocken"
    readonly property string rechts: info.rechts ?? "trocken"
    readonly property real radius: info.radius ?? 0

    eulerRotation.x: -90

    DirectionalLight {
        // schräg von oben, von rechts vorn
        eulerRotation: Qt.vector3d(28, -24, 0)
        brightness: 1.15
        castsShadow: szenenBruecke.guete > 1
        shadowMapQuality: Light.ShadowMapQualityVeryHigh
        shadowMapFar: 90
        shadowFactor: 60
        softShadowQuality: Light.PCF16
        pcfFactor: 0.06
        shadowBias: 0.05
    }

    // Boden folgt dem Auto in ganzen Rasterschritten, so endet die Straße nie
    readonly property real mitX: radius > 0 ? 0 : Math.round(szenenBruecke.A.werte[0] / 100) * 100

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
        geometry: Boden { links: strasse.links; radius: szene.radius }
        materials: PrincipledMaterial {
            baseColorMap: szene.belaege[strasse.art] ?? bildTrocken
            roughness: ({ "trocken": 0.95, "nass": 0.28, "Schnee": 1.0, "Eis": 0.12 })[strasse.art] ?? 0.95
            specularAmount: strasse.art === "nass" || strasse.art === "Eis" ? 0.8 : 0.1
        }
    }
    Strasse { art: szene.links; links: true }
    Strasse { art: szene.rechts; links: false }

    Model {
        z: 0.012
        castsShadows: false
        geometry: Linien { linien: szene.info.linien ?? [] }
        materials: PrincipledMaterial {
            baseColor: szene.links === "Schnee" || szene.rechts === "Schnee" ? "#c04a00" : "#ffffff"
            roughness: 0.9; cullMode: PrincipledMaterial.NoCulling
        }
    }

    // Pylonen, berührte fallen um
    Repeater3D {
        model: szene.info.pylonen ?? []
        Node {
            id: pylone
            required property var modelData
            required property int index
            readonly property bool um: szenenBruecke.umgefallen[index] ?? false
            x: modelData[0]; y: modelData[1]; z: um ? 0.13 : 0
            eulerRotation.x: um ? (modelData[1] > szenenBruecke.A.werte[1] ? -86 : 86) : 0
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
        property int welche
        property var netz: Spur {}
        geometry: netz
        visible: szenenBruecke.spur
        castsShadows: false
        receivesShadows: false
        materials: PrincipledMaterial {
            lighting: PrincipledMaterial.NoLighting
            vertexColorsEnabled: true
            alphaMode: PrincipledMaterial.Blend
            cullMode: PrincipledMaterial.NoCulling
        }
        Component.onCompleted: szenenBruecke.meldeSpur(netz, welche)
    }
    Reifenspur { welche: 0 }
    Reifenspur { welche: 1; z: 0.008 }               // über den bis zu acht Spuren von Fahrt A

    Auto { zustand: szenenBruecke.A; lack: Stil.fahrtA; verstaerkung: szenenBruecke.verstaerkung }
    Auto { zustand: szenenBruecke.B; lack: Stil.fahrtB; durchsichtig: true; verstaerkung: szenenBruecke.verstaerkung }
}
