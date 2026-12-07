"""Rebuild the buggy assets under /Game/Features/Buggy from ArtSource/Buggy, then quit.
Run: UnrealEditor.exe TheLastInch.uproject -ExecCmds="py <path of this file>"
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

import unreal
from Features.Buggy import buggy_assets
from Features.Editor import ticker

ticker.run([ticker.assets_scanned, 30, buggy_assets.rebuild, unreal.SystemLibrary.quit_editor])
