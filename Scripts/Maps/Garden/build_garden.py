"""Rebuild the Garden level, capture look-dev stills to Saved/Captures/Garden, then quit.
Run: UnrealEditor.exe TheLastInch.uproject -ExecCmds="py <path of this file>"
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

import unreal
from Features.Editor import ticker
from Maps.Garden import garden_capture, garden_level

ticker.run([ticker.assets_scanned, 30, garden_level.rebuild, 30, *garden_capture.steps(), unreal.SystemLibrary.quit_editor])
