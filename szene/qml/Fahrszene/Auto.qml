// SPDX-FileCopyrightText: 2027 Michael Attenberger
// SPDX-License-Identifier: GPL-3.0-only
import QtQuick
import QtQuick3D
import Fahrformen

// Ein Auto aus einfachen Körpern. Ursprung: Straße unter dem Schwerpunkt.
Node {
    id: auto
    required property QtObject zustand
    property color lack: "#257de0"
    property bool durchsichtig: false
    property real verstaerkung: 1
    readonly property var w: zustand.werte
    readonly property var masse: zustand.masse
    readonly property real sicht: durchsichtig ? 0.38 : 1

    visible: zustand.da
    x: w[0]; y: w[1]
    eulerRotation.z: w[5]

    component Stoff: PrincipledMaterial {
        opacity: auto.sicht
        alphaMode: auto.durchsichtig ? PrincipledMaterial.Blend : PrincipledMaterial.Opaque
        roughness: 0.6
    }

    // Aufbau: federt, nickt um den Schwerpunkt und wankt um die Momentanpolachse.
    // Der Schwerpunkt liegt über ihr und rückt deshalb beim Wanken zur Seite.
    Node {
        readonly property real ueber: (auto.masse.schwerpunkt ?? 0.5) - (auto.masse.drehpunkt ?? 0.5)
        y: -ueber * Math.sin(auto.w[3] * auto.verstaerkung * Math.PI / 180)
        // Wird das Nicken verstärkt gezeigt, bleibt eine Hinterachse ohne Federn trotzdem auf der Straße
        z: (auto.masse.schwerpunkt ?? 0.5) + auto.w[2]
           - (auto.verstaerkung - 1) * (auto.masse.nickpunkt ?? 0) * Math.sin(auto.w[4] * Math.PI / 180)
        eulerRotation.y: auto.w[4] * auto.verstaerkung
        Node {
            id: aufbau
            eulerRotation.x: auto.w[3] * auto.verstaerkung
            readonly property real sp: auto.masse.schwerpunkt ?? 0.5
            // Jeder Teil gehört zu einem Pkw, einem Nutzfahrzeug oder einem Traktor, die anderen Netze bleiben leer
            component Teil: Node {
                id: stueck
                property string teil
                property Material stoff
                readonly property QtObject wagen: auto.zustand
                Model { geometry: Karosserie { auto: stueck.wagen; teil: stueck.teil } materials: stueck.stoff }
                Model { geometry: Nutzfahrzeug { auto: stueck.wagen; teil: stueck.teil } materials: stueck.stoff }
                Model { geometry: Traktorform { auto: stueck.wagen; teil: stueck.teil } materials: stueck.stoff }
            }
            Teil { teil: "blech"; stoff: Stoff { baseColor: auto.lack; roughness: 0.32; metalness: 0.15; clearcoatAmount: 0.6 } }
            Teil { teil: "glas"; stoff: Stoff { baseColor: "#1b242e"; roughness: 0.12 } }
            Teil {
                teil: "dach"
                stoff: Stoff { baseColor: auto.lack; roughness: 0.32; metalness: 0.15; cullMode: PrincipledMaterial.NoCulling }
            }
            Teil { teil: "innen"; visible: !auto.durchsichtig; stoff: Stoff { baseColor: "#23272d"; roughness: 0.9 } }
            Teil { teil: "aufbau"; stoff: Stoff { baseColor: Qt.tint(auto.lack, "#73ffffff"); roughness: 0.5 } }
            Teil { teil: "rahmen"; stoff: Stoff { baseColor: "#17191c"; roughness: 1 } }
            // Leuchten vorn und hinten, damit die Fahrtrichtung klar ist
            Repeater3D {
                model: auto.masse.leuchten
                Model {
                    required property var modelData
                    required property int index
                    readonly property bool vorn: index < 2
                    source: "#Cube"
                    x: modelData[0]; y: modelData[1]; z: modelData[2] - aufbau.sp
                    scale: Qt.vector3d(modelData[3] / 100, modelData[4] / 100, modelData[5] / 100)
                    materials: Stoff {
                        baseColor: vorn ? "#f6f8ff" : "#c01818"
                        emissiveFactor: vorn ? Qt.vector3d(0.7, 0.7, 0.7) : Qt.vector3d(0.35, 0.02, 0.02)
                    }
                }
            }
            // Räder ohne Federn neigen sich mit dem Aufbau, hinten beim Radtraktor
            Repeater3D { model: auto.masse.raeder.filter(r => r.amAufbau); Rad { strasse: -aufbau.sp } }
            // Lenkrad, dreht sich mit dem Lenkradwinkel
            Node {
                readonly property var ort: auto.masse.lenkrad ?? [0, 0, 1, 1]
                visible: !auto.durchsichtig
                x: ort[0]; y: ort[1]; z: ort[2] - aufbau.sp
                scale: Qt.vector3d(ort[3], ort[3], ort[3])
                eulerRotation.y: -68
                Node {
                    eulerRotation.z: auto.w[6] * (auto.masse.lenkuebersetzung ?? 15.5)
                    Repeater3D {
                        model: 20
                        Model {
                            required property int index
                            source: "#Cylinder"
                            readonly property real a: index / 20 * 2 * Math.PI
                            x: 0.18 * Math.cos(a); y: 0.18 * Math.sin(a)
                            eulerRotation.z: index * 18
                            scale: Qt.vector3d(0.00028, 0.00060, 0.00028)
                            materials: Stoff { baseColor: "#101214" }
                        }
                    }
                    Model {
                        source: "#Cube"; scale: Qt.vector3d(0.0035, 0.00035, 0.0002)
                        materials: Stoff { baseColor: "#101214" }
                    }
                }
            }
        }
    }

    // Räder: lenken, drehen und federn unabhängig vom Aufbau
    component Rad: Node {
        id: rad
        required property var modelData
        property real strasse: 0                     // Höhe der Straße im Koordinatensystem darüber
        readonly property var r: auto.zustand.raeder[modelData.nummer] ?? [0, 0, 0, 0, 0, 0, 0, 0]
        readonly property real radius: modelData.radius
        readonly property real reifen: modelData.breite
        readonly property real abstand: modelData.zwilling ? reifen + 0.035 : 0       // zwischen den beiden Reifen
        readonly property real breite: abstand + reifen
        readonly property real felge: modelData.stollen ? 0.84 * reifen : breite + 0.012
        readonly property int lage: r[7]
        x: r[0]; y: r[1]; z: strasse + modelData.hoehe + (modelData.amAufbau || modelData.imBand ? 0 : r[2])
        eulerRotation.z: modelData.lenkt * auto.w[6]
        Node {
            // Rollen im Gummiband drehen sich so schnell, wie das Band läuft
            eulerRotation.y: rad.modelData.imBand
                ? (auto.zustand.baender[rad.modelData.nummer % 2] / rad.modelData.hoehe * 180 / Math.PI) % 360 : rad.r[3]
            Repeater3D {
                model: rad.modelData.stollen ? [] : rad.modelData.zwilling ? [-0.5, 0.5] : [0]
                Model {
                    required property real modelData
                    source: "#Cylinder"
                    y: modelData * rad.abstand
                    scale: Qt.vector3d(rad.radius * 2 / 100, rad.reifen / 100, rad.radius * 2 / 100)
                    materials: Stoff { baseColor: "#1a1b1d"; roughness: 0.95 }
                }
            }
            Repeater3D {
                model: rad.modelData.stollen ? 1 : 0
                Model {
                    geometry: Stollenreifen { radius: rad.radius; breite: rad.reifen }
                    materials: Stoff { baseColor: "#1a1b1d"; roughness: 0.95 }
                }
            }
            Model {
                source: "#Cylinder"
                scale: Qt.vector3d(rad.radius * 1.30 / 100, rad.felge / 100, rad.radius * 1.30 / 100)
                materials: Stoff {
                    baseColor: rad.lage === 1 ? "#e02020" : rad.lage === 2 ? "#ff9d00" : "#b9bec5"
                    roughness: 0.35; metalness: rad.lage ? 0 : 0.5
                }
            }
            Repeater3D {
                model: 5
                Node {
                    required property int index
                    eulerRotation.y: index * 72
                    Model {
                        source: "#Cube"
                        x: rad.radius * 0.40
                        scale: Qt.vector3d(rad.radius * 0.34 / 100, (rad.felge + 0.006) / 100, rad.radius * 0.17 / 100)
                        materials: Stoff { baseColor: "#33373c" }
                    }
                }
            }
        }
    }
    Repeater3D { model: auto.masse.raeder.filter(r => !r.amAufbau); Rad {} }

    // Gummibänder, links und rechts. Ohne Raupen sind sie leer.
    Repeater3D {
        model: 2
        Model {
            id: band
            required property int index
            readonly property var wagen: auto.zustand
            visible: auto.masse.raupe ?? false
            y: (index ? -0.5 : 0.5) * (auto.masse.spur ?? 0)
            geometry: Raupenband { auto: band.wagen; weg: band.wagen.baender[band.index] }
            materials: Stoff { baseColor: "#1f2022"; roughness: 0.95 }
        }
    }
}
