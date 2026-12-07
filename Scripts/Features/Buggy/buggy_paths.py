"""Buggy locations: art sources on disk and assets in the content browser."""
import os
from Features import project

ART = os.path.join(project.ART, "Buggy")
EXPORT = os.path.join(ART, "Export")
CONTENT = "/Game/Features/Buggy"
MESHES = CONTENT + "/Meshes"
SURFACES = CONTENT + "/Surfaces"
MATERIALS = CONTENT + "/Materials"
RIG = CONTENT + "/DA_BuggyRig"
