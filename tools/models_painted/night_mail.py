"""The Night Mail: what is still written to the dead, and it is in a hurry. Before a slim boiler runs a horse's skull, and the lamp hangs in
front of it like a carrot. Over its flanks lies a blanket of pale linen with a seal on it; where the freight train carries graves it has sacks
of letters, and a post horn instead of the bell. Bones and clips are those of Night Freight (battle_bus.py)."""
import battle_bus as B
from battle_bus import AXIS, LIGHT, STACK, TOP, WHEELS
from blight_rails import *
from model import *

ROUND = 0.52
BONE, BONE_SHADE = "#cdc5b2", "#8b8272"
PAPER = "#e6dcc2"


def face():
    """A horse's: long, narrow, its jaw a ladder of teeth."""
    c = Clay()
    c.ball((1.74, 0, 1.92), (0.42, 0.36, 0.36), "head", 0.10)
    c.tube([(1.78, 0, 1.96), (2.25, 0, 1.84), (2.70, 0, 1.58), (3.02, 0, 1.38)], [0.28, 0.25, 0.205, 0.205], "head", 0.10)
    c.both("tube", [(1.66, 0.28, 1.78), (1.98, 0.36, 1.70), (2.34, 0.26, 1.60)], [0.10, 0.11, 0.07], "head", 0.06)
    sock = V(2.00, 0.27, 1.93)
    c.both("ball", sock, (0.19, 0.16, 0.15), None, 0.05, cut=True)
    c.both("tube", [(3.12, 0.08, 1.50), (2.80, 0.11, 1.64)], [0.055, 0.075], None, 0.03, cut=True)                     # nostrils
    out = [mould(c, 1100, 0.024, bone_face(sock, (0.21, 0.18, 0.16), BONE, BONE_SHADE), reach=0.08).on("head").set(name="head", dens=1.1)]
    eye = ball(0.115, 8, 20, ember("#fbe6ff", "#a040ff", 1.0, by=lambda c_: step(0.2, 0.9, np.abs(c_.N[:, 1]) * 0.7 + c_.N[:, 2] * 0.5)))
    out += both(eye.scale(1.1, 0.8, 0.85).move(*(sock - (0.02, 0.05, 0))).on("head").set(name="eye", dens=1.0))
    top = [box(0.085, 0.07, 0.17, 0.012, fang("#d8d0bc")).move(x, y, z) for x, y, z in ((3.06, 0.07, 1.16), (3.06, -0.07, 1.16), (2.62, 0.15, 1.30), (2.62, -0.15, 1.30), (2.44, 0.19, 1.36), (2.44, -0.19, 1.36), (2.26, 0.22, 1.42), (2.26, -0.22, 1.42))]
    top[0].add(*top[1:])
    out.append(top[0].on("head").set(name="teeth", dens=0.7))
    j = Clay()
    j.both("tube", [(1.74, 0.26, 1.62), (1.84, 0.27, 1.32), (2.30, 0.18, 1.16), (2.72, 0.10, 1.06), (3.00, 0.05, 1.04)], [0.13, 0.17, 0.11, 0.095, 0.115], "jaw", 0.06, fine=9)
    out.append(mould(j, 420, 0.022, bone_face(None, col=BONE, shade=BONE_SHADE), reach=0.07).on("jaw").set(name="jaw", dens=1.0))
    low = [box(0.085, 0.07, 0.15, 0.012, fang("#d8d0bc")).move(x, y, z) for x, y, z in ((3.03, 0.06, 1.16), (3.03, -0.06, 1.16), (2.56, 0.13, 1.20), (2.56, -0.13, 1.20), (2.36, 0.17, 1.25), (2.36, -0.17, 1.25))]
    low[0].add(*low[1:])
    out.append(low[0].on("jaw").set(name="teeth", dens=0.7))
    # a mane of the growth, blown back, and two of it for ears
    for k, (x, z, l) in enumerate(((1.92, 2.18, 0.62), (1.72, 2.24, 0.80), (1.52, 2.20, 0.88), (1.36, 2.08, 0.74))):
        y = 0.05 * (-1) ** k
        out.append(spur([(x, y, z - 0.06), (x - 0.10, y * 2, z + 0.20), (x - 0.10 - l * 0.45, y * 3, z + 0.32), (x - 0.10 - l, y * 2, z + 0.24)], [0.10, 0.105, 0.070, 0.008], growth(glow=0.5), (5, 6)).on("head").set(name="mane", dens=0.7))
    out += both(spur([(1.80, 0.20, 2.14), (1.80, 0.27, 2.36), (1.90, 0.29, 2.56)], [0.085, 0.075, 0.008], growth(glow=0.3), (5, 4)).on("head").set(name="ear", dens=0.6))
    # the bridle
    out.append(strap([V(2.48 + 0.02 * math.cos(a), 0.31 * math.cos(a), 1.62 + 0.33 * math.sin(a)) for a in np.linspace(0, TAU, 16, endpoint=False)], [V(0, math.cos(a), math.sin(a)) for a in np.linspace(0, TAU, 16, endpoint=False)], 0.085, 0.03, dyed(), closed=True, lo=16, hi=70).on("head").set(name="bridle", dens=0.6))
    return out


def sack(at, r, h, tilt, turn_):
    """Linen, tied at the neck, full."""
    def skin(c):
        n = c.noise(0.16, 2, 5)
        d = plain(c, mix(tile(c, "#b3a88c"), tile(c, "#8a7f68"), step(0.42, 0.62, n)), 0.95, edge="#e4dac0", edgy=0.5)
        return d
    parts = [lathe([(0, 0.0), (0.0, r * 0.80), (h * 0.22, r * 1.05), (h * 0.55, r * 0.92), (h * 0.76, r * 0.36), (h * 0.80, r * 0.30), (h, r * 0.52), (h * 0.97, 0.0)], 10, 40, skin, 0.02, "z").set(name="sack", dens=0.9),
             lathe([(h * 0.74, r * 0.34), (h * 0.76, r * 0.42), (h * 0.82, r * 0.40), (h * 0.84, r * 0.32)], 9, 30, lambda c: plain(c, "#6a5040", 0.9, edgy=0.5), 0.006, "z").set(name="cord", dens=0.5)]
    return [p.rot("x", tilt[0]).rot("y", tilt[1]).rot("z", turn_).move(*at) for p in parts]


def letter(at, yaw, pitch, roll, k=1.0):
    def skin(c):
        x, y = c.q[:, 0], c.q[:, 1]
        w, h = 0.15 * k, 0.10 * k
        fold = np.abs(np.abs(x) / w + y / h * 0.9 - 0.1) < 0.09
        a = mix(tile(c, PAPER), tile(c, "#a79a7e"), (fold & (y > -h * 0.2)) * 0.8)
        a = mix(a, tile(c, "#7a46c8"), step(0.034 * k, 0.026 * k, np.hypot(x, y + 0.01)))
        return plain(c, a, 0.9, edge="#fff6dc", edgy=0.4)
    p = box(0.30 * k, 0.20 * k, 0.022, 0.004, skin)
    for g in (p.lo, p.hi):
        g.q = g.v.copy()
    return p.rot("x", roll).rot("y", pitch).rot("z", yaw).move(*at).set(name="letter", dens=0.8)


def gold(parts):
    """This lamp alone among the Blight's burns yellow: one sees from afar that it is the mail."""
    def warm(f):
        def skin(*a):
            d = f(*a)
            c = d["col"]
            light = c.max(1, keepdims=True)
            low = c.min(1, keepdims=True) / np.maximum(light, 1e-4)
            d["col"] = (light * (np.array([[1.0, 0.72, 0.26]]) * (1 - low) + np.array([[1.0, 0.95, 0.80]]) * low)).astype(np.float32)
            return d
        return skin
    for p in parts:
        p.skins = [None if f is None else warm(f) for f in p.skins]
    return parts


def boiler():
    out = [lathe([(-1.05, ROUND), (1.40, ROUND), (1.52, ROUND * 0.8)], 16, 66, iron("#4b4a52", rusty=0.25), 0.0).move(0, 0, AXIS).on("boiler").set(name="boiler", soft=60, dens=0.9, reach=0.05)]
    for x in (-0.98, 0.66, 1.44):
        r = ROUND if x < 1.4 else ROUND * 0.9
        out.append(lathe([(x - 0.05, r), (x - 0.04, r + 0.05), (x + 0.04, r + 0.05), (x + 0.05, r)], 16, 54, brass(), 0.012).move(0, 0, AXIS).on("boiler").set(name="band", dens=0.6))
    out += B.plates(ROUND)
    for i, (at, r, h, tilt, w) in enumerate((((-0.36, 0.10, 1.98), 0.27, 0.66, (-10, -12), 20), ((0.05, -0.10, 2.00), 0.24, 0.58, (12, 8), 80), ((0.38, 0.12, 1.98), 0.21, 0.50, (-14, 16), 140))):
        out += [p.on(f"stone{i}") for p in sack(at, r, h, tilt, w)]
    # a slim chimney
    out.append(lathe([(1.90, 0.24), (2.10, 0.17), (2.60, 0.155), (2.78, 0.22), (2.94, 0.30), (2.98, 0.30), (2.98, 0.22), (2.80, 0.15)], 11, 46, iron("#4b4a52", rusty=0.2), 0.012, "z").move(STACK[0], 0, 0).on("boiler").set(name="chimney", dens=0.9))
    out.append(lathe([(2.70, 0.20), (2.72, 0.26), (2.80, 0.28), (2.82, 0.24)], 11, 36, brass(), 0.01, "z").move(STACK[0], 0, 0).on("boiler").set(name="ring", dens=0.6))

    def who(P):
        b = smooth((P[:, 0] - 1.85) / 0.50)
        return {"stalk1": 1 - b, "stalk2": b}
    out.append(limb([STACK + (0, 0, -0.25), STACK + (-0.03, 0, 0.18), STACK + (0.18, 0, 0.62), STACK + (0.80, 0, 0.98), STACK + (1.50, 0, 0.72), TOP], [0.15, 0.15, 0.125, 0.100, 0.075, 0.045], (8, 15), (36, 150), cane(), up=(0, 1, 0)).on(who).set(name="stalk", soft=75, reach=0.05, dens=1.0))
    out.append(tight(TOP + (0, 0, 0.02), LIGHT + (0, 0, 0.20), 0.032, lambda c_: plain(c_, "#7a46c8", 0.5, edgy=0.4)).on("bud").set(name="thread", dens=0.4, ghost=True))
    out += gold(lamp(LIGHT, 0.27, "bud"))

    # a horse's blanket, its hem in long points, a sealed letter on it
    def flank(u, v):
        pts = 0.14 * np.abs(((u * 5) % 1) * 2 - 1)
        a = np.radians(84 - 122 * v * (1 - pts))
        r = ROUND + 0.060 + 0.10 * v
        return np.stack([-0.92 + 1.52 * u, r * np.cos(a), AXIS + r * np.sin(a)], -1)

    def sign(c_, d):
        x, z = c_.P[:, 0] + 0.16, c_.P[:, 2] - 1.50
        sheet_ = np.maximum(np.abs(x) - 0.27, np.abs(z) - 0.17)
        k = step(0.010, -0.006, sheet_)
        fold = step(0.030, 0.016, np.abs(np.abs(x) * 0.62 + z - 0.02 - 0.0)) * (z > -0.15) * (z < 0.16) * step(0.01, -0.01, sheet_ + 0.02)
        d["col"] = mix(mix(d["col"], tile(c_, "#f0e6cc"), k), tile(c_, "#6d5f58"), fold * 0.9)
        seal = step(0.072, 0.060, np.hypot(x, z - 0.0))
        d["col"] = mix(d["col"], tile(c_, "#7a35d8"), seal)
        d["team"] = d["team"] * (1 - np.maximum(k, seal))
        return d
    hem = lambda c_: step(1.20, 1.13, c_.P[:, 2] + 0.03 * np.sin(c_.P[:, 0] * 21))
    out += both(sheet(flank, (11, 8), (110, 90), 0.03, dyed(hem, sign), bump=lambda u, v: 0.010 * np.sin(u * 31) * v).on("boiler").set(name="cloth", dens=1.0))
    return out


def coach():
    """A small high coach under a hooped roof of the same linen, full to the door."""
    out = []
    boards = wood("#57433c", "#2c2024", wide=0.24, across=5)
    out.append(box(1.42, 1.18, 0.86, 0.03, boards, top=(1.0, 1.12)).move(-1.82, 0, 1.27).on("cab").set(name="coach", dens=0.9))
    for z, w in ((0.90, 1.24), (1.68, 1.40)):
        out.append(box(1.52, w, 0.09, 0.016, brass()).move(-1.82, 0, z).on("cab").set(name="trim", dens=0.6))
    lit = ember("#ffe9ff", "#8c36f0", 0.95, by=lambda c: step(1.62, 1.20, c.P[:, 2]))
    for x in (-2.14, -1.50):
        out += both(box(0.36, 0.05, 0.44, 0.012, brass(), cut=0).move(x, 0.645, 1.36).on("cab").set(name="frame", dens=0.5))
        out += both(box(0.27, 0.07, 0.35, 0.0, lit, cut=0).move(x, 0.650, 1.36).on("cab").set(name="pane", dens=0.6))

    def hood(u, v):
        a = math.pi * u
        r = 0.72 + 0.03 * np.cos(v * TAU * 3)
        return np.stack([-2.66 + 1.66 * v, r * np.cos(a), 1.70 + 0.62 * np.sin(a) ** 0.85 + 0.03 * np.cos(v * TAU * 3)], -1)
    out.append(sheet(lambda u, v: hood(1 - u, v), (12, 8), (110, 90), 0.05, dyed(lambda c_: step(1.78, 1.72, c_.P[:, 2] + 0.02 * np.sin(c_.P[:, 0] * 23)) * 0.8)).on("cab").set(name="hood", dens=1.0))
    # letters press out behind and before, and lie on the roof
    for i, (at, y, p, r) in enumerate((((-2.64, 0.20, 1.92), 10, -60, 20), ((-2.68, -0.16, 1.80), -14, -72, -12), ((-2.66, 0.02, 2.06), 30, -50, 8), ((-0.96, 0.22, 1.88), 200, -60, 10), ((-0.94, -0.20, 1.96), 170, -52, -14), ((-1.6, 0.34, 2.28), 40, 6, -34), ((-2.1, -0.30, 2.31), -25, 4, 30))):
        out.append(letter(at, y, p, r, 1.35).on("cab"))
    out += [q.on("cab") for q in sack((-2.20, 0.06, 2.26), 0.25, 0.56, (-6, -10), 50)]
    # the post horn, hung over the driver's place
    out += both(box(0.07, 0.07, 1.02, 0.012, iron(rusty=0.3)).move(-0.86, 0.34, 2.18).on("cab").set(name="post", dens=0.5))
    out.append(box(0.10, 0.80, 0.08, 0.012, iron(rusty=0.3)).move(-0.86, 0, 2.70).on("cab").set(name="yoke", dens=0.5))
    a = np.linspace(-0.5 * math.pi, 1.75 * math.pi, 18)
    ring = [V(-0.86 + 0.05 * k / 17, 0.21 * math.cos(t), 2.40 + 0.21 * math.sin(t)) for k, t in enumerate(a)]
    ring += [ring[-1] + V(0.03, 0.15, 0.06), ring[-1] + V(0.05, 0.28, 0.16)]
    horn = bronze([])
    out.append(limb(ring, [0.026 + 0.0012 * k for k in range(18)] + [0.065, 0.13], (7, 20), (22, 130), horn, up=(1, 0, 0)).on("bell").set(name="horn", dens=0.9))
    return out


def under():
    out = [box(4.20, 0.80, 0.20, 0.02, iron("#4b4a52", rusty=0.4)).move(-0.42, 0, 0.76).on("body").set(name="frame", dens=0.6)]
    out += coupling(-2.74)
    out += both(box(0.44, 0.08, 0.16, 0.0, ember("#ffe9ff", "#8c36f0", 1.0, by=lambda c: step(1.05, 0.85, c.P[:, 2])), cut=0).move(-0.70, 0.42, 0.95).on("body").set(name="fire", dens=0.6))
    for n, (x, r) in WHEELS.items():
        out += wheel(x, r, f"wheel{n}", n != "C")
    x0, x1 = WHEELS["A"][0], WHEELS["B"][0]
    out += both(box(x1 - x0 + 0.26, 0.07, 0.11, 0.014, brass()).move((x0 + x1) / 2, GAUGE + 0.24, FLANGE + B.R1 + 0.25).on("rod").set(name="rod", dens=0.7))
    return out


def night_mail(textures=True):
    m = Model("night_mail", "blight")
    B.bones(m)
    m.add(face(), boiler(), coach(), under())
    import battle_bus_moves
    battle_bus_moves.clips(m)
    m.build(textures)
    return m
