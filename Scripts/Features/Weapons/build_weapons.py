"""Rebuild all Weapons assets under /Game/Features/Weapons from ArtSource/Features/Weapons, then quit.
Run: UnrealEditor-Cmd.exe TheLastInch.uproject -NullRHI -unattended -nop4 -ExecutePythonScript=<path>
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from Features.Weapons import weapon_library

meshes = weapon_library.build()
print(f"WEAPONS_BUILD_OK ({len(meshes)} weapons)")
