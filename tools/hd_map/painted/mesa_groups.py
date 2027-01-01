"""What stands together on the mesa's islands, made by mesa_props.py. As foundry_groups.py: no Blender here, plan scripts read it.
A piece is painted_props_mesa/things/<name>; what glows on it is painted_props_mesa/lit/<name>, if there is one. Sizes: mesa_props.json."""
import foundry_groups

# cells of a side, and (piece, x, y, turn, size[, height]) from the middle; y is AWAY from the camera (on the map: minus), turn to the left
GROUPS = {
    "camp": (5, (("tent", -0.35, 0.35, 0, 0.90), ("brazier", 1.80, -0.85, 0, 0.80), ("low_tea", 0.95, -1.88, 6, 0.75), ("jars", -1.85, -1.55, 0, 0.68))),
    "market": (5, (("cart", 0.0, 1.30, 0, 0.95), ("awning", -1.05, -0.95, 0, 0.90), ("jars", 1.45, -0.50, 0, 0.90), ("low_baskets", 1.25, -1.80, 0, 1.0))),
    "giant": (5, (("skull", -0.65, 0.68, 0, 1.0), ("cactus", 1.70, 0.10, 0, 0.78), ("low_bones", -1.55, -1.75, 0, 1.0), ("low_sherds", 1.15, -1.75, 0, 1.0))),
    "ribs": (5, (("ribs", 0.0, 0.70, 0, 1.0), ("brazier", -1.55, -1.60, 0, 0.72), ("low_bones", 1.50, -1.65, 20, 0.9))),
    "idol": (5, (("idol", -0.08, 0.35, 0, 1.0), ("low_baskets", -1.50, -2.00, 0, 0.78), ("low_sherds", 0.90, -1.86, 0, 0.85))),
    "well": (3, (("well", -0.05, 0.42, 0, 0.95), ("jars", -0.92, -0.84, 0, 0.58), ("low_baskets", 0.72, -1.08, 0, 0.70))),
    "weaver": (3, (("loom", 0.0, 0.42, 0, 1.0), ("low_tea", -0.1, -1.02, 0, 0.66))),
    "totem": (3, (("totem", 0.0, 0.52, 0, 1.0), ("brazier", 0.98, -0.95, 0, 0.70), ("low_bones", -0.75, -0.95, 0, 0.85))),
    "rugs": (3, (("line", 0.0, 0.85, 0, 0.86), ("cloth_rugs", 0.0, 0.85, 0, 0.86), ("saddles", 0.0, -0.75, 0, 0.90))),
    "axe": (3, (("axe", 0.10, 0.42, 0, 0.84), ("cactus", 0.92, -0.85, 0, 0.55), ("low_bones", -0.75, -0.80, -10, 0.85))),
}
LOW = ("low_tea", "low_baskets", "low_bones", "low_sherds")  # under 0.35: they may lie where one walks

# places on a piece of size 1, turn 0: x, y away from the camera, height
HANGS = {}
LAMPS = {"cart": ((-1.46, -0.72, 1.72),), "brazier": ((0.0, 0.0, 1.25),)}  # a brazier may bear a flame too
STEAM = {}


def placed(name, x, y, turn=0, size=1.0):
    """A group as the map has it, y to the south: [(piece, x, y, turn, size, height)]."""
    return foundry_groups.placed(name, x, y, turn, size, GROUPS)
