# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""3D-Szene: zeichnet Autos, Strecke, Kräfte und Diagrammbilder mit Qt und schreibt Videos."""
from .bildprozess import Bildprozess
from .bildspeicher import Bildspeicher
from .diagrammbruecke import DiagrammBruecke
from .netz import Netz
from .szenenbruecke import SzenenBruecke
from .video_schreiber import VideoSchreiber
from .zeichner import Zeichner

__all__ = ["Bildprozess", "Bildspeicher", "DiagrammBruecke", "Netz", "SzenenBruecke", "VideoSchreiber", "Zeichner"]
