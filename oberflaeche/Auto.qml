import QtQuick
import QtQuick3D
import Fahrdynamik

// Ein Auto aus einfachen Körpern. Ursprung: Straße unter dem Schwerpunkt.
Node {
    id: auto
    required property AutoZustand zustand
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

    // Aufbau: federt, nickt und wankt um den Schwerpunkt
    Node {
        z: (auto.masse.schwerpunkt ?? 0.5) + auto.w[2]
        eulerRotation.y: auto.w[4] * auto.verstaerkung
        Node {
            id: aufbau
            eulerRotation.x: auto.w[3] * auto.verstaerkung
            readonly property real sp: auto.masse.schwerpunkt ?? 0.5
            Model {
                geometry: Karosserie { auto: auto.zustand; teil: "blech" }
                materials: Stoff { baseColor: auto.lack; roughness: 0.32; metalness: 0.15; clearcoatAmount: 0.6 }
            }
            Model {
                geometry: Karosserie { auto: auto.zustand; teil: "glas" }
                materials: Stoff { baseColor: "#1b242e"; roughness: 0.12 }
            }
            Model {
                geometry: Karosserie { auto: auto.zustand; teil: "dach" }
                materials: Stoff { baseColor: auto.lack; roughness: 0.32; metalness: 0.15; cullMode: PrincipledMaterial.NoCulling }
            }
            Model {
                visible: !auto.durchsichtig
                geometry: Karosserie { auto: auto.zustand; teil: "innen" }
                materials: Stoff { baseColor: "#23272d"; roughness: 0.9 }
            }
            // Dunkler Unterboden zwischen den Rädern
            Model {
                source: "#Cube"
                x: auto.masse.mitte ?? 0; z: 0.42 - aufbau.sp
                scale: Qt.vector3d((auto.masse.laenge ?? 4) * 0.86 / 100, (auto.masse.breite ?? 1.8) * 0.62 / 100, 0.42 / 100)
                materials: Stoff { baseColor: "#17191c"; roughness: 1 }
            }
            // Leuchten vorn und hinten, damit die Fahrtrichtung klar ist
            Repeater3D {
                model: [[1, 1], [1, -1], [-1, 1], [-1, -1]]
                Model {
                    required property var modelData
                    readonly property bool vorn: modelData[0] > 0
                    readonly property real hoch: auto.masse.form === "suv" ? 0.86 : 0.66
                    source: "#Cube"
                    x: vorn ? (auto.masse.vorn ?? 2) - 0.17 : (auto.masse.vorn ?? 2) - (auto.masse.laenge ?? 4) + 0.03
                    y: modelData[1] * (auto.masse.breite ?? 1.8) * (vorn ? 0.32 : 0.36)
                    z: hoch + (vorn ? 0 : 0.08) - aufbau.sp
                    scale: Qt.vector3d(vorn ? 0.0022 : 0.0010, 0.0030, 0.0011)
                    materials: Stoff {
                        baseColor: vorn ? "#f6f8ff" : "#c01818"
                        emissiveFactor: vorn ? Qt.vector3d(0.7, 0.7, 0.7) : Qt.vector3d(0.35, 0.02, 0.02)
                    }
                }
            }
            // Lenkrad, dreht sich mit dem Lenkradwinkel
            Node {
                visible: !auto.durchsichtig
                x: (auto.masse.mitte ?? 0) + 0.42; y: 0.37; z: (auto.masse.form === "suv" ? 1.18 : 0.98) - aufbau.sp
                eulerRotation.y: -68
                Node {
                    eulerRotation.z: auto.w[6] * 15.5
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
    Repeater3D {
        model: 4
        Node {
            id: rad
            required property int index
            readonly property var r: auto.zustand.raeder[index]
            readonly property real radius: auto.masse.radradius ?? 0.32
            readonly property int lage: r[7]
            x: r[0]; y: r[1]; z: radius + r[2]
            eulerRotation.z: index < 2 ? auto.w[6] : 0
            Node {
                eulerRotation.y: rad.r[3]
                Model {
                    source: "#Cylinder"
                    scale: Qt.vector3d(rad.radius * 2 / 100, 0.21 / 100, rad.radius * 2 / 100)
                    materials: Stoff { baseColor: "#1a1b1d"; roughness: 0.95 }
                }
                Model {
                    source: "#Cylinder"
                    scale: Qt.vector3d(rad.radius * 1.30 / 100, 0.222 / 100, rad.radius * 1.30 / 100)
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
                            scale: Qt.vector3d(rad.radius * 0.34 / 100, 0.228 / 100, rad.radius * 0.17 / 100)
                            materials: Stoff { baseColor: "#33373c" }
                        }
                    }
                }
            }
        }
    }
}
