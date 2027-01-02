// SPDX-FileCopyrightText: 2027 Michael Attenberger
// SPDX-License-Identifier: GPL-3.0-only
import QtQuick
import QtQuick3D

// Eine Kamera nach der Beschreibung in steuerung/kamera.py: Ziel, Drehung, Neigung, Rollen, Abstand, Bildwinkel
Node {
    id: rig
    property var stellung: [0, 0, 1, 0, 0, 0, 8, 40]
    property alias kamera: kamera
    eulerRotation.x: -90                             // wie in Szene.qml: z nach oben
    Node {
        x: rig.stellung[0]; y: rig.stellung[1]; z: rig.stellung[2]
        eulerRotation.z: rig.stellung[3] - 90
        Node {
            eulerRotation.x: 90 + rig.stellung[4]
            Node {
                eulerRotation.z: -rig.stellung[5]
                PerspectiveCamera {
                    id: kamera
                    z: rig.stellung[6]
                    fieldOfView: rig.stellung[7]
                    clipNear: 0.2; clipFar: 1600
                }
            }
        }
    }
}
