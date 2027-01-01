"""What stands together on the moor's islands: large things of moor_large.py among props. No Blender here, plan scripts read it.
Smaller scenes are in scenes.py. Sizes of pieces: props.json, large.json; the abbey keeps the sizes of its old set."""
import math

P, B, A = "painted/props/", "painted/large/", "painted/abbey/"
# (wide, deep) in cells, and (piece, x, y, turn, size[, height]) from the middle; y is AWAY from the camera (on the map: minus), turn to the left
GROUPS = {
    "mill": ((13, 9), ((B + "mill", 0, 0.9, 0, 1.0), (B + "mill_wheel", 3.55, 0.9, 0, 1.0, 1.45), (P + "handcart", -5.05, -0.5, 60, 1.0), (P + "logs", -4.9, 2.6, 80, 1.0), (P + "sacks", -2.9, -2.35, 0, 1.0), (P + "stump", 5.2, -2.3, 0, 1.0),
                         (P + "planks", 3.1, -3.35, 18, 1.0), (P + "fence_b", -1.6, -3.5, 4, 1.0), (P + "low_tools", -5.0, -3.0, 0, 0.9))),
    "ruin": ((17, 8), ((A + "tower", -5.6, 0.8, 0, 1.0), (A + "arch", -0.5, 1.4, 0, 1.0), (A + "arch_b", 4.7, 1.4, 0, 1.0), (A + "low_b", 7.3, -1.2, 74, 1.0), (P + "grave_a", 2.4, -1.5, 4, 1.0), (P + "grave_b", 4.0, -1.9, -6, 1.0),
                        (P + "grave_c", 5.5, -1.5, 8, 1.0), (P + "drums", -1.7, -1.9, 15, 0.95), (P + "low_face", 0.9, -2.5, 10, 0.9), (P + "milestone", -7.6, -2.6, 12, 1.0))),
    "well": ((10, 7), ((P + "well", 0, 0.3, 0, 1.0), (P + "handcart", 2.7, -0.3, -18, 1.0), (P + "bench", -2.7, -0.9, 14, 1.0), (P + "pots", 1.3, -1.9, 0, 0.95), (P + "signpost", -1.9, 1.7, 0, 1.0), (P + "low_picnic", -1.5, -2.4, -8, 0.9))),
    "shepherd": ((11, 8), ((B + "hut", 0.0, 1.2, 0, 1.0), (P + "trough", -3.6, -0.9, 8, 1.0), (P + "hay", 3.9, 1.9, 0, 1.0), (P + "line", -3.5, 2.6, 8, 0.9), (P + "cloth_line", -3.5, 2.6, 8, 0.9), (P + "campfire", 2.6, -1.3, 0, 1.0),
                            (P + "bench", 4.3, -0.9, 62, 0.95), (P + "fence_a", -2.9, -3.1, 3, 1.0), (P + "fence_b", 0.2, -3.2, -3, 1.0), (P + "barrels", -4.7, 0.9, 0, 0.9))),
    "wreck": ((10, 7), ((B + "wreck", 0.1, 0.9, 0, 1.0), (B + "cloth_sail", 0.1, 0.9, 0, 1.0), (P + "net", 3.0, -2.1, -8, 1.0), (P + "traps", -3.1, -2.1, 0, 1.0), (P + "barrel_lies", 1.0, -2.2, 24, 1.0), (P + "low_rope", -1.0, -2.6, 0, 0.9))),
    "graves": ((7, 6), ((B + "cairn", 0.2, 1.0, 0, 1.0), (P + "grave_a", -2.9, -0.7, 8, 1.0), (P + "grave_b", -1.0, -1.7, -5, 1.0), (P + "grave_c", 1.6, -1.6, 5, 1.0), (P + "lamp_post", 2.9, -0.4, 0, 1.0))),
}
# places on a piece of size 1, turn 0: x, y away from the camera, height
FIRES = {P + "campfire": (0, 0, 0.12), P + "lamp_post": (0, 0, 2.28)}  # painted/lit/wick
TURNS = (B + "mill_wheel",)  # about x, its origin is its axle
SMOKE = {B + "hut": (-0.95, 0.25, 3.3)}
TREES = {"well": ((-3.4, 2.4), (3.0, 2.6)), "graves": ((-2.6, 2.0),)}  # where one may stand over the group


def placed(name, x, y, turn=0, size=1.0):
    """A group as the map has it, y to the south: [(piece, x, y, turn, size, height)]."""
    out = []
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    for piece, a, b, t, k, *up in GROUPS[name][1]:
        u, v = (a * c - b * s) * size, (a * s + b * c) * size
        out.append((piece, round(x + u, 3), round(y - v, 3), (t + turn) % 360, round(k * size, 3), round((up[0] if up else 0.0) * size, 3)))
    return out
