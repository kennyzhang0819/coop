"""The wall of the last stand, four cells of it: squared stone, teeth on the outer side, a walk of planks on posts on the inner one. Three looks:
bare, with a banner, with a shield and a lantern. old_wall.py is the inner ring, in the older stone."""
from fort_kit import *

CUTS = (-2.0, -1.02, 0.03, 1.05, 2.0)


def wall(m, look, s=NEW):
    rnd = np.random.default_rng(20 + look + (50 if s is OLD else 0))
    old = s is OLD
    skin = masonry(s, faces="y")
    out = []
    m.bone("low", (0, 0, 0))
    # the foot: two long courses that stay longest
    feet = [jagged(x, 0.0, 0.86, 7 + i, 0.10, 2) if 0 < i < 4 else [(x, 0.0), (x, 0.86)] for i, x in enumerate(CUTS)]
    for i in range(4):
        b = f"low{i}"
        mid = (CUTS[i] + CUTS[i + 1]) / 2
        m.bone(b, (mid, 0, 0.0))
        pts = feet[i] + feet[i + 1][::-1]
        out.append(chunk(pts, -0.96, 0.90, skin).on(b).set(name="foot", dens=0.8))
    # above: four chunks with a cracked line between them
    ups = [jagged(x, 0.84, WALK - 0.08, 17 + i, 0.15, 3) if 0 < i < 4 else [(x, 0.84), (x, WALK - 0.08)] for i, x in enumerate(CUTS)]
    for i in range(4):
        b, mid = f"up{i}", (CUTS[i] + CUTS[i + 1]) / 2
        m.bone(b, (mid, 0, 0.86))
        out.append(chunk(ups[i] + ups[i + 1][::-1], -0.84, 0.66, skin).on(b).set(name="wall", dens=0.9))
        # the parapet on it, and its tooth
        t = f"tooth{i}"
        m.bone(t, (mid, -0.80, WALK + 0.2), b)
        x0, x1 = CUTS[i], CUTS[i + 1]
        w = rnd.uniform(0.60, 0.68) if not old else rnd.uniform(0.5, 0.74)
        h = TEETH if not old else TEETH - rnd.uniform(0.0, 0.25)
        g = WALK + 0.32
        out.append(chunk([(x0, WALK - 0.20), (x1, WALK - 0.20), (x1, g), (mid + w / 2, g), (mid + w / 2, h), (mid - w / 2, h), (mid - w / 2, g), (x0, g)], -1.0, -0.56, masonry(s, faces="xy")).on(t).set(name="tooth", dens=0.8))
        for x in (x0 + 0.26, x1 - 0.26):      # stones that carry it
            out.append(block([(x + a, y, z) for a in (-0.09, 0.09) for y, z in ((-0.98, WALK - 0.20), (-0.80, WALK - 0.20), (-0.80, WALK - 0.46), (-0.90, WALK - 0.40))], 0.012, masonry(s)).on(t).set(name="corbel", dens=0.5))
    # the walk
    for i in range(2):
        x0, x1 = (-2.0, 0.0) if i == 0 else (0.0, 2.0)
        b = f"walk{i}"
        m.bone(b, ((x0 + x1) / 2, 0.5, WALK - 0.1))
        out.append(plank(x0, x1, -0.60, 0.98, WALK, WOOD_PALE if not old else "#6a6152", 0.09).on(b))
        x = x0 + 0.5 if i else x1 - 0.5
        out.append(timber((x, 0.86, 0.0), (x, 0.88, WALK + 0.55), 0.065).on(b))
        out.append(timber((x, 0.84, WALK - 0.75), (x, 0.50, WALK - 0.12), 0.05).on(b))
        out.append(timber((x0, 0.90, WALK + 0.48), (x1, 0.90, WALK + 0.48), 0.045).on(b))
    if look == 1:
        b = "flag"
        m.bone(b, (0.03, -1.02, WALK + 0.15), "tooth1")
        out.append(timber((-0.46, -1.06, WALK + 0.16), (0.52, -1.06, WALK + 0.16), 0.030).on(b))
        out.append(colours((0.03, -1.07, WALK + 0.15), 0.78, 1.65).on(b))
        m.bone("flag2", (-1.0, 1.0, WALK - 0.08), "walk0")
        out.append(timber((-1.42, 1.02, WALK - 0.10), (-0.58, 1.02, WALK - 0.10), 0.030).on("flag2"))
        out.append(colours((-1.0, 1.04, WALK - 0.11), 0.72, 1.35, (0, 1, 0)).on("flag2"))
    if look == 2:
        out.append(plate([(-0.34, 0.36), (0.34, 0.36), (0.36, 0.0), (0.22, -0.32), (0, -0.50), (-0.22, -0.32), (-0.36, 0.0)], 0.07, corner=0.03, rim=0.02, bulge=0.05, lo=0.14, hi=0.02, skin=steel("#8b8792", trim=0.05, team=lambda c: (np.abs(c.q[:, 0]) > 0.11).astype(np.float32))).face((0, -1, 0), (0, 0, 1), (-1.5, -0.90, 1.45)).on("up0").set(name="shield", dens=0.9))
        m.bone("lamp", (1.55, -1.08, 2.0), "up3")
        out.append(timber((1.55, -0.84, 2.06), (1.55, -1.14, 2.10), 0.03).on("up3"))
        out.append(lathe([(-0.30, 0.0), (-0.28, 0.10), (-0.05, 0.13), (0.0, 0.08), (0.06, 0.0)], 6, 30, lambda c: lay(steel(IRON_MID)(c), light(*EMBER, by=lambda c: 0.8 + 0 * c.q[:, 0])(c), ((c.q[:, 0] > -0.25) & (c.q[:, 0] < -0.06)).astype(np.float32)), 0.006, "z").move(1.55, -1.12, 2.0).on("lamp").set(name="lantern", dens=0.8))
    return out


def clips(m, look):
    """Outwards is -y. What falls lies at the foot, no higher than a knee."""
    down = -(WALK + 0.25)
    loose = {
        "tooth1": [(1, 0.10, 0.55, (0.1, -0.75, down), (105, 10, 20))],
        "tooth2": [(1, 0.28, 0.60, (-0.15, -0.60, down - 0.1), (82, -8, -35))],
        "tooth0": [(2, 0.45, 0.55, (-0.2, -0.65, down), (96, 0, 12))],
        "tooth3": [(3, 0.05, 0.50, (0.1, -0.70, down), (100, 0, -18))],
        "up1": [(2, 0.12, 0.60, (0.10, -0.55, -1.72), (38, 14, 10))],
        "up2": [(2, 0.26, 0.62, (-0.05, 0.45, -1.80), (-34, -12, 24))],
        "up0": [(3, 0.10, 0.70, (-0.05, -0.35, -2.3), (20, -10, -8))],
        "up3": [(3, 0.24, 0.72, (0.05, 0.30, -2.35), (-22, 12, 14))],
        "low0": [(3, 0.55, 0.60, (0.0, 0.06, -0.72), (4, 5, 2))],
        "low1": [(3, 0.40, 0.60, (0.0, -0.05, -0.76), (-5, -4, -3))],
        "low2": [(3, 0.48, 0.60, (0.0, 0.05, -0.74), (6, 4, 4))],
        "low3": [(3, 0.62, 0.60, (0.0, -0.04, -0.72), (-4, -5, 2))],
        "walk0": [(3, 0.05, 0.70, (0.1, 0.10, -2.78), (4, 4, 5))],
        "walk1": [(2, 0.30, 0.55, (-0.1, 0.10, -1.0), (8, -26, 4)), (3, 0.20, 0.50, (0.0, 0.0, -1.80), (-4, 22, 6))]}
    leans = {"up1": {1: (0, -0.05, -0.03, 3, -2, 0), 2: (0, -0.05, -0.03, 3, -2, 0)}, "up2": {1: (0.02, 0.03, -0.05, -3, 2.5, 0), 2: (0.02, 0.03, -0.05, -3, 2.5, 0)},
             "up0": {2: (-0.02, 0, 0, 0, -3.5, 0), 3: (-0.02, 0, 0, 0, -3.5, 0)}, "up3": {2: (0.02, 0, 0, 0, 3.5, 0), 3: (0.02, 0, 0, 0, 3.5, 0)}}

    def idle(p, t):
        if look == 1:
            p.turn("flag", x=-1.5 + 1.5 * wave(t, 2), z=0.8 * wave(t, 1))
            p.turn("flag2", x=1.5 - 1.5 * wave(t, 2, 0.3), z=0.8 * wave(t, 1, 0.2))
        if look == 2:
            p.turn("lamp", x=3 * wave(t, 2), y=3 * wave(t, 1, 0.2))
    m.info["fronts"] = True
    m.info["fires"] = [[0.2, 0.0, 1.0], [-1.3, 0.3, 2.3]]
    m.bone("fire0", (0.2, 0.0, 1.0))
    m.bone("fire1", (-1.3, 0.3, 2.3))
    Fall(m, loose, leans, idle=idle)


def make(name, look, s, textures):
    m = Model(name, "humans", size=512)
    m.add(wall(m, look, s))
    clips(m, look)
    m.build(textures)
    return m


def fort_wall(textures=True):
    return make("fort_wall", 0, NEW, textures)
