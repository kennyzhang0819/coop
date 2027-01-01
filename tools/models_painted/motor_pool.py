"""The Motor Pool: a shop of brick and iron under one great cogwheel. The wheel lies flat on the walls and turns, and the crane turns with
it; behind the portcullis stands what is being built, in the light of the forge. What they are proud of: the wheel; what is mended: one
of its teeth."""
from humans_houses import *
from model import Model
from rover import ring
import motor_pool_moves

BRICK, IRONWORK = "#6a4034", "#5c5964"
HUB = V(0.05, 0.12, 1.66)
TEETH = 14
GATE = (-0.28, 0.98, 1.06)                # its middle, width and height


def shop(m):
    m.bone("house", (0, 0, 0.1), "root")
    x0, x1, y0, y1, top = -1.24, 1.24, -0.92, 1.18, 1.46

    def wall(c):
        d = courses(c, BRICK, h=0.085, w=0.20, tone=0.20, gap=0.10)
        u, z = flat(c)
        d = lay(d, stone("#77717a", h=0.15, w=0.28)(c), (z < 0.36).astype(np.float32))
        belt = np.abs(z - 1.32) < 0.085
        d = lay(d, steel(IRONWORK)(c), belt.astype(np.float32))
        d = lay(d, gold()(c), (np.abs(np.abs(z - 1.32) - 0.080) < 0.012).astype(np.float32))
        bolt = belt & (np.hypot((u / 0.16 % 1 - 0.5) * 0.16, z - 1.32) < 0.022)
        d = lay(d, steel("#b5aca0")(c), bolt.astype(np.float32))
        return windows(d, c, [(-0.45, 0.50, (-1, 0)), (0.10, 0.50, (-1, 0)), (0.65, 0.50, (-1, 0)), (-0.45, 0.50, (1, 0)), (0.10, 0.50, (1, 0)), (0.65, 0.50, (1, 0)), (0.80, 0.50, (0, -1))], 0.22, 0.52)
    gx, gw, gh = GATE
    m.bone("glow", (gx, -0.75, 0.35), "house")
    m.bone("spark", (gx, -0.85, 0.72), "house")
    bits = []
    for a, b in ((x0, gx - gw / 2), (gx + gw / 2, x1)):            # left and right of the gate
        bits.append(block([(x, y, z) for x in (a, b) for y in (y0, -0.30) for z in (0.10, top)], 0.014, wall))
    bits.append(block([(x, y, z) for x in (x0, x1) for y in (-0.32, y1) for z in (0.10, top)], 0.014, wall))
    bits.append(block([(x, y, z) for x in (gx - gw / 2 - 0.02, gx + gw / 2 + 0.02) for y in (y0, -0.30) for z in (gh + 0.10, top)], 0.014, wall))
    out = [p.on("house").set(name="walls", dens=0.85) for p in bits]
    # inside: soot and fire
    back = block([(x, y, z) for x in (gx - gw / 2, gx + gw / 2) for y in (-0.345, -0.30) for z in (0.1, gh + 0.12)], 0.0, lambda c: light("#ffe9a8", "#c8430c", by=lambda c: np.clip(1.1 - np.hypot((c.P[:, 0] - gx) / 0.50, (c.P[:, 2] - 0.15) / 0.85), 0, 1) ** 1.5)(c), cut=0)
    out.append(back.on("house").set(name="forge", dens=0.8))
    # the arch over the gate, striped
    def stripes(c):
        k = ((c.q[:, 0] + c.q[:, 1]) / 0.17) % 1 < 0.5
        return lay(steel("#c8962f")(c), steel("#2b2730")(c), k.astype(np.float32))
    lintel = plate([(-0.60, -0.105), (0.60, -0.105), (0.60, 0.105), (-0.60, 0.105)], 0.07, corner=0.012, rim=0.010, lo=0.16, hi=0.013, skin=stripes).face((0, -1, 0.10), (0, 0, 1), (gx, y0 - 0.065, gh + 0.20))
    out.append(lintel.on("house").set(name="lintel"))
    for s in (1, -1):
        p = block([(gx + s * gw / 2 + a, y0 + b, z) for a in (-0.085, 0.085) for b in (-0.09, 0.06) for z in (0.10, gh + 0.10)], 0.016, lambda c: lay(steel(IRONWORK)(c), gold()(c), ((np.abs(c.P[:, 2] - 0.24) < 0.03) | (c.P[:, 2] > gh + 0.03)).astype(np.float32)))
        out.append(p.on("house").set(name="post"))
    apron_ = block([(gx + a, b, z) for a, b in ((-0.50, y0), (0.50, y0), (-0.58, -1.44), (0.58, -1.44)) for z in (0.06, 0.155 if b > -1.2 else 0.15)], 0.010, lambda c: lay(steel(IRONWORK)(c), steel("#3d3a45")(c), (np.abs((c.P[:, 1] / 0.13) % 1 - 0.5) < 0.12).astype(np.float32)))
    out.append(apron_.on("root").set(name="ramp", dens=0.7))
    # buttresses of iron at the corners, each with a cap
    for x in (x0, x1):
        for y in (y0, y1):
            b = block([(x + np.sign(x) * a, y + np.sign(y) * b_, z) for z, k in ((0.10, 1.0), (1.20, 0.72)) for a in (-0.16, 0.15 * k) for b_ in (-0.16, 0.15 * k)] + [(x - np.sign(x) * 0.05, y - np.sign(y) * 0.05, 1.50)], 0.016, steel(IRONWORK, more=lambda c, d: lay(d, gold()(c), (np.abs(c.P[:, 2] - 0.36) < 0.020).astype(np.float32))))
            out.append(b.on("house").set(name="buttress", dens=0.8))
    roof = block([(x, y, z) for x in (x0 - 0.06, x1 + 0.06) for y in (y0 - 0.06, y1 + 0.06) for z in (top - 0.02, top + 0.06)], 0.012, steel("#4c4955"))
    out.append(roof.on("house").set(name="deck", dens=0.6))
    # chimneys at the back
    for i, (x, h, r) in enumerate(((1.02, 1.30, 0.155), (0.64, 1.02, 0.130))):
        m.bone(f"stack{i}", (x, 1.02, top), "house")
        m.bone("smoke" if i == 0 else "smoke2", (x, 1.02, top + h + 0.1), f"stack{i}")
        s = lathe([(-0.1, 0.0), (-0.1, r + 0.03), (0.06, r + 0.03), (0.10, r), (h - 0.12, r * 0.86), (h - 0.10, r + 0.035), (h + 0.04, r + 0.045), (h + 0.04, r - 0.02), (h - 0.1, r - 0.04), (h - 0.1, 0.0)], 12, 64,
                  lambda c, h=h, r=r: lay(lay(courses(c, BRICK, h=0.085, w=0.16, tone=0.2, gap=0.1), steel(IRONWORK)(c), ((c.q[:, 0] > h - 0.11) | (c.q[:, 0] < 0.09)).astype(np.float32)), light(*EMBER, by=lambda c: 0.25 + 0 * c.q[:, 0])(c), ((c.q[:, 2] < r - 0.025) & (c.q[:, 0] > h * 0.5)).astype(np.float32)), 0.008, "z").move(x, 1.02, top)
        out.append(s.on(f"stack{i}").set(name="stack", dens=0.9))
    return out


def wheel(m):
    """Steel, with teeth of gold; five spokes, and the deck shows between them."""
    m.bone("wheel", HUB, "house")
    R = 1.13
    h = 0.085
    rim_ = ring(lathe([(-h, R - 0.25), (-h, R), (h, R), (h, R - 0.25), (-h + 0.001, R - 0.25)], 28, 140, lambda c: lay(steel("#7d7984")(c), gold()(c), ((np.abs(c.q[:, 2] - R + 0.045) < 0.018) | (np.abs(c.q[:, 2] - R + 0.205) < 0.018)).astype(np.float32)), 0.010, "z")).move(*HUB)
    out = [rim_.on("wheel").set(name="rim", ghost=True)]
    for i in range(TEETH):
        a = 360 * i / TEETH
        bad = i == 3
        t = block([(R - 0.03, s * 0.120, z) for s in (1, -1) for z in (-h, h)] + [(R + 0.15, s * 0.072, z * 0.92) for s in (1, -1) for z in (-h, h)], 0.014, steel("#8a5a38") if bad else gold())
        out.append(t.rot("z", a).move(*HUB).on("wheel").set(name="cog2" if bad else "cog", ghost=True, dens=0.9))
    for i in range(5):
        s = limb([(0.20, 0, 0.0), (0.55, 0, 0.0), (R - 0.22, 0, 0.0)], [(0.105, 0.060), (0.075, 0.050), (0.105, 0.060)], (6, 4), (28, 50), steel("#77737e"), power=3)
        out.append(s.rot("z", 72 * i + 18).move(*HUB).on("wheel").set(name="spoke", ghost=True))
    hub = lathe([(-0.12, 0.0), (-0.12, 0.30), (0.10, 0.30), (0.14, 0.26), (0.14, 0.20), (0.24, 0.18), (0.24, 0.0)], 16, 80, lambda c: lay(steel(IRONWORK)(c), gold()(c), ((np.abs(c.q[:, 2] - 0.28) < 0.03) & (c.q[:, 0] > 0.05)).astype(np.float32)), 0.010, "z").move(*HUB)
    out.append(hub.on("wheel").set(name="hub", ghost=True))
    return out


def crane(m):
    """It stands on the hub. At the end of its arm hangs a gun for somebody."""
    at = HUB + V(0, 0, 0.22)
    m.bone("crane", at, "house")
    m.bone("hook", at + V(1.12, 0, 0.98), "crane")
    post = lathe([(0.0, 0.0), (0.0, 0.19), (0.07, 0.19), (0.10, 0.12), (0.72, 0.085), (0.76, 0.11), (0.84, 0.11), (0.88, 0.0)], 10, 56, lambda c: lay(steel(IRONWORK)(c), gold()(c), ((np.abs(c.q[:, 0] - 0.80) < 0.045) | (np.abs(c.q[:, 0] - 0.06) < 0.02)).astype(np.float32)), 0.006, "z").move(*at)
    arm = block([at + V(x, y, z) for x, w, z0, z1 in ((-0.50, 0.075, 0.66, 0.84), (0.10, 0.085, 0.70, 0.90), (1.16, 0.045, 0.95, 1.04)) for y in (-w, w) for z in (z0, z1)], 0.014, lambda c: lay(boards("#7a5334", 0.4, True)(c), steel("#c8962f")(c), (np.abs(((c.P[:, 0] - at[0]) / 0.34) % 1 - 0.5) < 0.10).astype(np.float32)))
    weight = block([at + V(x, y, z) for x in (-0.72, -0.42) for y in (-0.16, 0.16) for z in (0.52, 0.86)], 0.022, steel(IRONWORK, trim=0.022))
    stay = limb([at + V(-0.50, 0, 0.84), at + V(0.02, 0, 1.22), at + V(1.10, 0, 1.02)], [0.018] * 3, (5, 2), (16, 20), steel("#a9a4ac"))
    mast = limb([at + V(0.02, 0, 0.84), at + V(0.02, 0, 1.24)], [0.040, 0.028], (6, 2), (20, 20), steel(IRONWORK), up=(1, 0, 0))
    wheel_ = lathe([(-0.035, 0.0), (-0.035, 0.085), (-0.012, 0.070), (0.012, 0.070), (0.035, 0.085), (0.035, 0.0)], 10, 44, gold(), 0.004, "y").move(*(at + V(1.12, 0, 0.98)))
    k = at + V(1.12, 0, 0.98)
    rope = limb([k + V(0.03, 0, 0), k + V(0.03, 0, -0.26), k + V(0.02, 0, -0.50)], [0.013] * 3, (4, 2), (12, 14), steel("#2f2c36"), up=(1, 0, 0))
    claw = limb([k + V(0.02, 0, -0.46), k + V(0.02, 0, -0.56), k + V(-0.05, 0, -0.64), k + V(-0.12, 0, -0.58), k + V(-0.11, 0, -0.50)], [0.034, 0.030, 0.034, 0.028, 0.008], (7, 9), (28, 60), gold(), up=(0, 1, 0))
    return [p.on("crane").set(name=n, ghost=True) for p, n in ((post, "crane"), (arm, "jib"), (weight, "weight"), (stay, "stay"), (mast, "mast"), (wheel_, "pulley"))] + [p.on("hook").set(name=n, ghost=True) for p, n in ((rope, "rope"), (claw, "hook"))]


def gate(m):
    gx, gw, gh = GATE
    m.bone("grate", (gx, -0.96, gh), "house")
    out = []
    bars = []
    for i in range(6):
        x = gx - gw / 2 + 0.11 + i * (gw - 0.22) / 5
        bars.append(block([(x + a, -0.955 + b, z) for a in (-0.021, 0.021) for b in (-0.02, 0.02) for z in (0.20, gh + 0.06)] + [(x, -0.955, 0.13)], 0.005, steel("#6b6872")))
    for z in (0.40, 0.68, 0.96):
        bars.append(block([(x, -0.962 + b, z + h) for x in (gx - gw / 2 + 0.07, gx + gw / 2 - 0.07) for b in (-0.022, 0.022) for h in (-0.024, 0.024)], 0.005, steel("#6b6872")))
    out += [b.on("grate").set(name="bar", ghost=True, dens=0.6) for b in bars]
    # inside: the hull of a Howitzer, its barrel already in
    m.bone("job", (gx, -0.62, 0.15), "house")
    job = [block([(gx + x, -0.62 + y, z) for x, y, z in ((-0.30, -0.24, 0.16), (0.30, -0.24, 0.16), (-0.30, 0.28, 0.16), (0.30, 0.28, 0.16), (-0.26, -0.18, 0.44), (0.26, -0.18, 0.44), (-0.26, 0.28, 0.48), (0.26, 0.28, 0.48))], 0.02, steel("#77737e", trim=0.018)),
           lathe([(-0.05, 0.0), (-0.05, 0.18), (0.10, 0.17), (0.16, 0.11), (0.16, 0.0)], 12, 56, steel("#8e8a94"), 0.01, "z").move(gx, -0.56, 0.50),
           limb([(gx, -0.60, 0.58), (gx, -0.80, 0.60), (gx, -0.90, 0.61)], [0.060, 0.052, 0.062], (8, 4), (32, 40), lambda c: lay(steel("#5c5964")(c), gold()(c), (c.q[:, 0] > 0.10).astype(np.float32)))]
    return out + [j.on("job").set(name="job", ghost=True) for j in job]


def motor_pool(textures=True):
    m = Model("motor_pool", "humans")
    m.zoom = 1.0
    m.add(footing(), shop(m), wheel(m), crane(m), gate(m))
    m.add(banner((-1.045, -0.985, 1.24), 0.26, 0.86).on("house"), banner((0.47, -0.985, 1.24), 0.26, 0.86).on("house"))
    at = (-1.24, 1.14, 2.95)           # the wind is the same in the whole town, and nothing may fly over the edge of the plot
    pole = limb([(-1.24, 1.14, 1.3), (-1.24, 1.14, 2.1), at], [0.034, 0.030, 0.022], (6, 3), (24, 60), steel(IRONWORK), up=(1, 0, 0))
    tip_ = lathe([(-0.02, 0.0), (0.0, 0.045), (0.06, 0.040), (0.20, 0.0)], 7, 28, gold(), 0.004, "z").move(*at)
    flag, chain = pennant(m, at, "house", 0.95, 0.27)
    m.add(pole.on("house").set(name="pole"), tip_.on("house").set(name="tip"), flag)
    motor_pool_moves.clips(m, chain, TEETH)
    m.build(textures)
    return m
