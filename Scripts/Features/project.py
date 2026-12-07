"""Project folders shared by every build script."""
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ART = os.path.join(ROOT, "ArtSource")
CAPTURES = os.path.join(ROOT, "Saved", "Captures")
