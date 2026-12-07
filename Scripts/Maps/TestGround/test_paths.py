"""TestGround locations: relief on disk, assets in the content browser, capture output."""
import os
from Features import project

RELIEF = os.path.join(project.ART, "Maps", "TestGround", "Relief")
CAPTURES = os.path.join(project.CAPTURES, "TestGround")
CONTENT = "/Game/Maps/TestGround"
LEVEL = CONTENT + "/TestGround"
LAYERS = CONTENT + "/Landscape"
