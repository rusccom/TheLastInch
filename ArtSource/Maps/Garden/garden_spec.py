"""Garden map layout shared by the relief generator and the Blender plant kit.

World metres at ant scale (real millimetres x 0.3 = game metres). Map centre is (0, 0);
x runs east, z runs north. Yaw is degrees clockwise from +z, as in Unity.
"""

PLAY = 256.0                      # invisible walls at +-PLAY
SPAWN = (-40.0, -40.0, 12.0)      # x, z, yaw of the exploration rig

CARROTS = [(-150.0, 95.0, 30.0), (-102.0, 128.0, 140.0), (-52.0, 150.0, 250.0)]

ONIONS = [(-75.0, 45.0, 20.0), (-108.0, 72.0, 145.0), (-42.0, 88.0, 265.0)]

POPPIES = [("PoppyA", 60.0, 175.0, 0.0), ("PoppyB", 140.0, 110.0, 70.0),
           ("PoppyC", 190.0, 30.0, 200.0), ("PoppyA", 40.0, 60.0, 120.0),
           ("PoppyB", -200.0, -20.0, 300.0)]

MELON = (40.0, -120.0, 0.0)       # root crown x, z, yaw
# Fruits relative to the melon root before yaw: local x, local z, radius.
MELON_FRUITS = [(38.0, 22.0, 27.0), (-12.0, 52.0, 30.0), (62.0, -32.0, 24.0)]
MELON_REACH = 112.0               # vines and leaves stay inside this radius

# Normalised rock scans: (height, footprint half-width) for a max dimension of 1 m.
ROCKS = {"FlatPebble": (0.228, 0.5), "Cobble": (0.449, 0.5),
         "Granite": (0.395, 0.5), "Boulder": (0.548, 0.5)}
