"""What stands together on the foundry's islands, made by foundry_props.py. No Blender here: plan scripts read it.
A piece is painted_props/things/<name>; what glows on it is painted_props/lit/<name>, if there is one. Sizes: foundry_props.json."""

# cells of a side, and (piece, x, y, turn, size[, height]) from the middle; y is AWAY from the camera (on the map: minus), turn to the left
GROUPS = {
    "yard": (5, (("jib", -0.35, 0.95, 0, 1.0), ("jib_hook", 0, 0, 0, 1.0), ("covered", -0.65, -1.25, 4, 0.80), ("drum", 1.02, -0.80, 20, 0.80), ("low_lanterns", 0.75, -2.0, 0, 1.0), ("heap", 1.45, 1.55, 200, 0.72))),
    "forge": (5, (("hammer", -0.45, 0.65, 0, 1.0), ("boiler", 1.35, -1.00, 82, 0.85), ("rack", -1.10, -1.45, -6, 0.85), ("low_buckets", 0.25, -1.75, 20, 1.0), ("low_wheels", 1.55, 1.60, 40, 0.80))),
    "siding": (5, (("wagons", -0.80, 0.80, 0, 1.0), ("coalheap", 1.05, -0.35, 0, 0.95), ("low_wheels", -1.25, -1.45, 0, 1.0), ("low_lanterns", 1.75, 1.75, 90, 1.0), ("low_buckets", -0.15, -1.6, -30, 0.9))),
    "founder": (5, (("founder", -0.10, 0.55, 0, 1.0), ("coils", -1.45, -1.35, 15, 0.8), ("low_lunch", 0.45, -1.80, -14, 1.0), ("low_lanterns", 1.85, -1.55, 0, 1.0))),
    "post": (3, (("signalbox", -0.05, 0.25, 0, 0.95), ("low_lanterns", -1.05, -1.15, 0, 0.9), ("low_wheels", 0.95, -1.10, 0, 0.50))),
    "store": (3, (("covered", 0.0, 0.25, 90, 0.68), ("low_lunch", -0.65, -1.15, 8, 0.75), ("low_buckets", 0.72, -1.05, 0, 0.75))),
    "bench": (3, (("rack", 0.0, 0.60, 0, 0.92), ("coils", -0.72, -0.78, 0, 0.70), ("heap", 0.58, -0.80, 20, 0.58))),
    "wash": (3, (("line", 0.0, 0.55, 0, 1.0), ("cloth_line", 0.0, 0.55, 0, 1.0), ("low_buckets", -0.50, -0.70, 30, 1.0), ("coils", 0.85, -0.80, 0, 0.55))),
}
LOW = ("low_lunch", "low_lanterns", "low_buckets", "low_wheels")  # under 0.35: they may lie where one walks

# places on a piece of size 1, turn 0: x, y away from the camera, height
HANGS = {"jib": ("jib_hook", (2.09, -1.11, 2.66))}  # the hook's own origin is where it hangs from
LAMPS = {"low_lanterns": ((-0.22, 0.05, 0.15), (0.24, -0.12, 0.13)), "signalbox": ((0.0, -0.75, 1.5),)}
STEAM = {"boiler": ((-0.86, 0.0, 2.42),), "hammer": ((0.55, 0.1, 3.5),)}


def placed(name, x, y, turn=0, size=1.0, groups=GROUPS):
    """A group as the map has it, y to the south: [(piece, x, y, turn, size, height)]."""
    import math
    out = []

    def spin(a, b, deg):
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        return a * c - b * s, a * s + b * c
    for piece, a, b, t, k, *up in groups[name][1]:
        if piece == "jib_hook":  # hung below, where its crane is
            continue
        u, v = spin(a * size, b * size, turn)
        out.append((piece, round(x + u, 3), round(y - v, 3), (t + turn) % 360, round(k * size, 3), up[0] if up else 0.0))
        if piece in HANGS:
            hook, (hx, hy, hz) = HANGS[piece]
            p, q = spin(hx * k * size, hy * k * size, t + turn)
            out.append((hook, round(x + u + p, 3), round(y - v - q, 3), (t + turn) % 360, round(k * size, 3), round(hz * k * size, 3)))
    return out
