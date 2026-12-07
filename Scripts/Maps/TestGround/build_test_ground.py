"""Rebuild the TestGround level, capture stills to Saved/Captures/TestGround, then quit.
Run: UnrealEditor.exe TheLastInch.uproject -ExecCmds="py <path of this file>"
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

import unreal
from Features.Editor import ticker
from Maps.TestGround import test_capture, test_level

ticker.run([ticker.assets_scanned, 30, test_level.rebuild, 30, *test_capture.steps(), unreal.SystemLibrary.quit_editor])
