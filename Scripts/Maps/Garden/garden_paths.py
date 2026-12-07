"""Garden locations: relief on disk, assets in the content browser, capture output."""
import os
from Features import project

RELIEF = os.path.join(project.ART, "Maps", "Garden", "Relief")
CAPTURES = os.path.join(project.CAPTURES, "Garden")
CONTENT = "/Game/Maps/Garden"
LEVEL = CONTENT + "/Garden"
LAYERS = CONTENT + "/Landscape"
