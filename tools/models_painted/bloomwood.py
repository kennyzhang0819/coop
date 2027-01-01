"""The Bloomwood, the hall, painted: an old tree whose two boughs have grown into a heart, and between them hangs its own, of amber,
and beats. Apple blossom stands behind it, never before it. In the foot is a round door where a Root Mole lives; while an Ark grows
up in the crown one sees now and then its tail. The gate looks along -y, toward the camera."""
import importlib.util
import os

from brush import *
from model import Model
from plants_brush import *
from plants_kit import V, blossom, cushion
from shapes import plate

_spec = importlib.util.spec_from_file_location("painted_root_mole", os.path.join(os.path.dirname(os.path.abspath(__file__)), "root_mole.py"))      # by its path: the HD one has the same name
mole = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mole)

OLD, OLD_DARK, OLD_PALE = "#5f4a40", "#2c2027", "#a08774"
HC = V(0, 0.22, 2.30)                                   # the heart: its middle, where it looks, its up
N = norm(V(0, -0.84, 0.54))
X, U = V(1, 0, 0), V(0, 0.54, 0.84)
DC, DN = V(0, -0.80, 0.60), norm(V(0, -0.90, 0.40))      # the door
DU = V(0, 0.406, 0.914)
CROWNS = [("crown0", V(0.04, 1.34, 3.62), 0.98, 0.66), ("crown1", V(-1.42, 1.10, 3.18), 0.86, 0.54), ("crown2", V(1.42, 1.18, 3.34), 0.86, 0.54),
          ("crown3", V(-1.90, 0.12, 2.52), 0.50, 0.32), ("crown4", V(1.92, 0.20, 2.30), 0.48, 0.30)]
PETALS = [("#c9a3a2", "#8a5367", "#e6d2c6"), ("#bd9096", "#7a4560", "#dcc0ba"), ("#c8a6a2", "#8c5a69", "#e6d6c8"), ("#b98890", "#76425c", "#d9bab5"), ("#c2989a", "#804c62", "#dfc6bd")]
GREEN, GREEN_DARK, GREEN_PALE = "#4a7a4e", "#22432f", "#93b377"
FALL = [V(-1.55, 0.05, 2.90), V(1.60, 0.10, 2.95), V(-0.85, -0.30, 3.05), V(0.95, -0.35, 3.10), V(2.10, 0.0, 2.2), V(-2.05, -0.10, 2.3), V(0.35, -0.70, 2.9)]
ARK = V(0.02, 1.10, 3.50)
MOLE, SIZE = V(0, -1.00, 0.34), 1.16


class Old(Limb):
    """A bough so thick that the strands of Limb would run zigzag: here they are few, long and calm."""

    def look(self, x, full=False):
        if not full:
            return super().look(x)
        d, st, off = [], [], []
        for i in range(len(self.p) - 1):        # all segments blended: with the nearest alone the grain jumps at each joint
            a, e = self.p[i], self.p[i + 1] - self.p[i]
            t = np.clip((x - a) @ e / max(e @ e, 1e-12), 0, 1)
            o = x - a - t[:, None] * e
            d.append(np.linalg.norm(o, axis=1) - (self.r[i] + (self.r[i + 1] - self.r[i]) * t))
            st.append(self.s[i] + (self.s[i + 1] - self.s[i]) * t)
            off.append(o)
        d = np.array(d)
        w = np.exp(-(d - d.min(0)) / (0.16 * float(self.r.mean())))
        w /= w.sum(0)
        return d.min(0), (w * np.array(st)).sum(0), (w[..., None] * np.array(off)).sum(0)

    def ridges(self, st, off):
        a = np.arctan2(off @ self.b, off @ self.a) + self.twist * st
        many = max(5, round(TAU * float(self.r.mean()) / 0.24))
        k = many * a + 1.1 * np.sin(1.9 * st + self.seed) + 0.7 * np.sin(2 * a + 1.3 * st)
        rope = np.abs(np.sin(k / 2 + self.seed)) ** 0.7
        ends = step(-0.75, -0.35, np.sin(2.6 * st + 2.1 * np.floor((k / 2 + self.seed) / math.pi)))      # a crack does not run all the way
        return np.clip(1 - (1 - rope) * ends, 0, 1)


def hp(a, b, d=0.0):
    return HC + X * a + U * b + N * d


def dp(a, b, d=0.0):
    return DC + X * a + DU * b + DN * d


def old(moss=0.25):
    return wood(OLD, OLD_DARK, OLD_PALE, moss=moss, foot=0.5)


def trunk():
    l = [Old([(0, 0.34, 0.0), (0, 0.32, 0.50), (0, 0.27, 0.90), (0, 0.26, 1.16)], [1.28, 1.08, 0.94, 0.70], 0.050, 0.5, 0.20)]
    for i in range(8):
        a = math.radians((22.5, 67.5, 112.5, 157.5, 202.5, 238, 302, 337.5)[i])
        d, s = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
        w = (0.20, -0.24, 0.14, -0.18)[i % 4]
        far = (2.28, 2.38)[i % 2]
        o = V(0, 0.15, 0)
        l.append(Old([o + d * 0.60 + (0, 0, 1.00), o + d * 1.05 + s * w * 0.3 + (0, 0, 0.66), d * 1.50 + s * w + (0, 0, 0.34), d * 1.95 + s * w * 1.1 + (0, 0, 0.17), d * far + s * w * 0.2 + (0, 0, 0.03)], [0.30, 0.32, 0.26, 0.18, 0.04], 0.036, 2.5 * (-1) ** i, 0.12))
        if i in (0, 2, 3, 7):
            p = d * 1.45 + s * w + V(0, 0, 0.34)
            l.append(Old([p, p + d * 0.25 + s * 0.34 * np.sign(-w) + (0, 0, -0.10), p + d * 0.42 + s * 0.62 * np.sign(-w) + (0, 0, -0.30)], [0.17, 0.12, 0.03], 0.02, 3, 0.08))
    # a ring of root round the door, its ends curled
    ring = [dp(0.68 * math.sin(a) * (1 + 0.10 * (abs(a) > 2.4)), 0.68 * math.cos(a), 0.06) for a in np.linspace(-2.5, 2.3, 11)]
    l.append(Old(ring, [0.10, 0.13, 0.15, 0.16, 0.17, 0.17, 0.165, 0.16, 0.14, 0.12, 0.07], 0.022, 5, 0.08, n=26))

    def cut(x):
        w = x - DC
        r = np.hypot(w @ X, w @ DU)
        return np.maximum(0.004 - x[:, 2], np.minimum(0.55 - r, w @ DN + 0.62))

    def skin(c, base=old()):
        d = base(c)
        w = c.P - DC
        room = step(0.58, 0.54, np.hypot(w @ X, w @ DU)) * step(0.06, -0.02, w @ DN) * step(-0.72, -0.68, w @ DN)
        deep = step(-0.10, -0.50, w @ DN)
        d["col"] = mix(d["col"], mix(tile(c, "#a04e1c"), tile(c, "#ffc25a"), deep), room)
        d["emit"] = np.maximum(d["emit"], room * (0.25 + 0.6 * deep))
        return d
    return grown(l, 7000, 0.07, 0.0185, skin, cut=cut).on("trunk").set(name="trunk", dens=0.62, reach=0.10)


BOUGH = [(-0.30, -1.42), (-0.62, -0.92), (-1.06, -0.30), (-1.27, 0.34), (-1.05, 0.86), (-0.55, 1.00), (-0.15, 0.72), (-0.13, 0.40)]


def boughs():
    out = []
    for q, s, crowns in ((1, "L", (1, 3)), (-1, "R", (2, 4))):
        l = [Old([hp(a * q, b + (0.05 if q < 0 and i > 3 else 0), 0.05 * math.sin(i)) for i, (a, b) in enumerate(BOUGH)], [0.48, 0.42, 0.34, 0.30, 0.27, 0.22, 0.15, 0.05], 0.036, 3 * q, 0.13, n=24)]
        o = hp(-1.00 * q, 0.84)
        c = CROWNS[crowns[0]][1]
        l.append(Old([o, o * 0.5 + c * 0.5 + (0, 0, -0.12), c - (0, 0, 0.1)], [0.24, 0.17, 0.10], 0.024, 3, 0.09))
        o = hp(-1.22 * q, 0.16)
        c = CROWNS[crowns[1]][1]
        l.append(Old([o, o * 0.5 + c * 0.5 + (0, 0, -0.10), c - (0, 0, 0.05)], [0.20, 0.12, 0.07], 0.020, 3, 0.08))
        out.append(grown(l, 2300, 0.05, 0.0165, old(0.35)).on(f"bough.{s}").set(name="bough", dens=0.75, reach=0.08))
    l = [Old([(0, 0.50, 0.95), (0.06, 1.05, 1.80), (-0.03, 1.28, 2.60), (0.04, 1.34, 3.35)], [0.55, 0.40, 0.30, 0.20], 0.036, 2, 0.13)]
    out.append(grown(l, 700, 0.05, 0.018, old(0.35)).on("back").set(name="bough", dens=0.6, reach=0.08))
    return out


def heart():
    """Amber: a dark skin, a clear body, and far in a small heart of light."""
    def inner(a, b, k):
        a, b = np.abs(a) / k, (b + 0.10) / k + 0.10
        return np.sqrt(np.maximum(a * a + (1.15 * b - 0.75 * np.sqrt(a + 1e-4)) ** 2, 0))

    def skin(c):
        w = c.P - hp(0, 0.04)
        a, b = w @ X, w @ U
        face = w @ N
        r = inner(a, b, 1.0) + 0.05 * hand(c.P, 0.30, 5)
        col = mix(tile(c, "#a83a10"), tile(c, "#ee7a14"), step(0.60, 0.53, r) * step(-0.1, 0.02, face))
        col = mix(col, tile(c, "#ffad35"), step(0.45, 0.40, r) * step(-0.1, 0.02, face))
        col = mix(col, tile(c, AMBER_CORE), step(0.27, 0.23, r) * step(0, 0.1, face))
        gleam = step(1.0, 0.8, np.hypot((a + 0.36 + 0.5 * (b - 0.22)) / 0.055, (b - 0.22) / 0.15)) * step(0, 0.1, face)
        col = mix(col, tile(c, "#fffbe8"), gleam)
        d = plain(c, col, 0.3, 0.0, 0.0, edgy=0.0)
        d["emit"] = 0.45 + 0.55 * step(0.50, 0.25, r)
        return d
    l = [Limb([hp(q * 0.29, 0.30), hp(q * 0.27, 0.10), hp(q * 0.14, -0.26), hp(0, -0.70)], [0.27, 0.31, 0.21, 0.02], 0.0, 0, 0.1) for q in (1, -1)]
    out = [grown(l, 1100, 0.022, 0.014, skin).on("heart").set(name="heart", dens=1.1, alone=True)]
    top = hp(0, 0.41, 0.02)
    out.append(limb([hp(0, 0.95), hp(0.05, 0.70, 0.03), top], [0.06, 0.05, 0.06], (6, 6), (24, 50), spike("#8fa35a", "#4f6a3c", 0.3)).on("heart").set(name="stalk"))
    for k in range(5):
        a = TAU * k / 5 + 0.3
        d = X * math.cos(a) + N * math.sin(a)
        p = [top + d * 0.03 + U * 0.02, top + d * 0.19 + U * 0.05, top + d * 0.36 - U * 0.05, top + d * 0.45 - U * 0.24]
        out.append(leaf(p, 0.125, [U, U + d * 0.3, U * 0.5 + d, d], cup=0.5, keel=0.12, profile="broad", thick=0.018, lo=(4, 5), puff=0, veins=5, skin=blade(GREEN, GREEN_DARK, GREEN_PALE, rim=0.5)).on("heart").set(name="calyx"))
    return out


def crowns():
    out = []
    green = blade(GREEN, GREEN_DARK, GREEN_PALE, veins=0.3, rim=0.4)
    for i, (n, c, r, h) in enumerate(CROWNS):
        g = PETALS[i]
        skins = [blade(*g, veins=0.15, rim=0.45), blade(*g, veins=0.15, rim=0.45, lit=-1), blade(*PETALS[(i + 1) % 5], veins=0.15, rim=0.45), blade(*g, veins=0.15, rim=0.45), green]
        ps = cushion(c, r, h, int(330 * r * h), rim=int(9 + 11 * r), leaf_=0.30, skins=skins, seed_=i + 21, tilt=(0.16 * c[0], -0.10, 1), lo=(18, 7) if r > 0.6 else (12, 5), under="#85605a")
        for q in ps:
            q.shade = 0.86
        out += [q.on(n).set(dens=0.85) for q in ps]
    for n, c, r, h, spots in ((*CROWNS[0], ((-2.15, 0.72, 0.46), (-0.95, 0.95, 0.33))), (*CROWNS[1], ((-1.75, 0.62, 0.44), (1.9, 0.7, 0.34))), (*CROWNS[2], ((-1.35, 0.70, 0.44), (-0.2, 0.9, 0.30))), (*CROWNS[3], ((-1.9, 0.6, 0.28),)), (*CROWNS[4], ((-1.4, 0.6, 0.27),))):
        for a, b, w in spots:
            d = V(math.cos(a) * math.sin(b), math.sin(a) * math.sin(b), math.cos(b))
            at = c + d * V(r, r, h) * 1.06
            o = d + V(0, -0.35, 0.3)
            for k, (size, many, up) in enumerate(((w, 6, 0.24), (w * 0.60, 5, 0.50))):
                f = blossom(at + norm(o) * w * 0.10 * k, size, o, many, 1.0, turn=a + 0.4 * k, lo=(4, 4), open_=up, heart=k == 1)
                out += [p.on(n).set(name="flower") for p in f]
    return out


def rings(c):
    r = np.hypot(c.q[:, 0], (c.q[:, 1] - 0.3) * 1.5)
    g = step(-0.1, 0.2, np.sin(r * 44 + 2 * hand(c.P, 0.3, 8)))
    a = mix(tile(c, "#7b624c"), tile(c, "#a98d6c"), g)
    a = mix(a, tile(c, "#d3bd97"), step(0.045, 0.038, c.rim))
    return plain(c, a, 0.8, 0.0, 0.0, edge="#e0cca6", edgy=0.5)


def dress():
    out = []
    for k in range(3):          # steps, each a shelf of polished wood
        y, z, w = -1.36 - 0.30 * k, 0.27 - 0.10 * k, 0.48 + 0.10 * k
        o = [(w * math.sin(a), -0.32 * math.cos(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 9)] + [(w * 0.9, 0.16), (-w * 0.9, 0.16)]
        out.append(plate(o, 0.12, corner=0.03, rim=0.022, lo=0.24, hi=0.03, skin=rings, back=False).move(0, y, z).on("trunk").set(name="step", dens=0.9))
    for q in (1, -1):           # the owner's: two long leaves hang beside the door, as banners do
        s = "L" if q < 0 else "R"
        t = V(q * 0.80, -0.62, 1.28)
        p = [t + (-q * 0.08, 0.14, 0.05), t + (q * 0.03, -0.12, 0.02), t + (q * 0.18, -0.44, -0.34), t + (q * 0.28, -0.78, -0.88)]
        out.append(leaf(p, 0.38, [(q * 0.2, -0.6, 1), (q * 0.25, -0.8, 1), (q * 0.3, -1, 0.6), (q * 0.3, -1, 0.5)], cup=0.5, keel=0.12, profile="long", thick=0.026, lo=(6, 9), puff=0, veins=8, hi=(60, 110), skin=blade(team=1.0, rim=0.8, lit=q)).on(f"banner.{s}").set(name="banner", dens=1.0))
    for a, l, w in ((15, 0.8, 0.24), (62, 0.7, 0.22), (118, 0.75, 0.24), (165, 0.8, 0.24), (202, 0.72, 0.22), (-22, 0.7, 0.22), (228, 0.6, 0.18), (-47, 0.62, 0.18)):
        a = math.radians(a)             # green between the roots
        d = V(math.cos(a), math.sin(a), 0)
        p = [d * 1.35 + (0, 0, 0.30), d * (1.35 + l * 0.35) + (0, 0, 0.42), d * (1.35 + l * 0.75) + (0, 0, 0.26), d * (1.35 + l) + (0, 0, 0.05)]
        out.append(leaf(p, w, (0, 0, 1), cup=0.45, keel=0.12, profile="broad", thick=0.022, lo=(5, 6), puff=0, veins=6, skin=blade(GREEN, GREEN_DARK, GREEN_PALE, rim=0.5)).on("trunk").set(name="pad", dens=0.8))
    for i, o in enumerate(FALL):
        out.append(leaf([o - (0.085, 0, 0), o, o + (0.085, 0, 0.015)], 0.062, (0, 0, 1), cup=0.7, profile="petal", thick=0.005, puff=0, lo=(3, 3), hi=(16, 16), veins=3, skin=blade(*PETALS[2])).on(f"fall{i}").set(ghost=True, alone=True, name="falling"))
    return out


def dweller():
    """The Root Mole of mole.py, as far as it looks out of its door."""
    ps = mole.body(), *both(*mole.hands()), *mole.face()
    out = []
    for p in ps:
        if p.name in ("toe", "tail"):
            continue
        hand_ = p.name in ("hand", "claw")
        b = "paws" if hand_ else "mole"
        if p.name == "body":
            p = mole.grown([Limb([(-0.20, 0, 0.27), (0.0, 0, 0.295), (0.20, 0, 0.275)], [0.22, 0.255, 0.195], 0.010, 0.4, 0.11)], 420, 0.02, 0.009, wood("#5d4137", "#412c2d", "#7a5d4c")).set(name="body")
        p.scale(SIZE).rot("z", -90).move(*MOLE)
        out.append(p.on(b).set(ghost=True, alone=True))
    return out


def ark():
    """The tail of the Ark that grows up there: seen in `work` alone."""
    o = ARK
    out = [limb([o + (0, 0.05, -0.30), o + (0, 0.02, 0.15), o + (0, -0.05, 0.58), o + (0, -0.16, 0.92)], [0.26, 0.21, 0.14, 0.09], (9, 6), (40, 60), spike("#a79c88", "#4a4240", 0.25))]
    for q in (1, -1):
        t = o + V(0, -0.14, 0.86)
        p = [t, t + (q * 0.34, -0.04, 0.26), t + (q * 0.78, -0.12, 0.38), t + (q * 1.18, -0.22, 0.22)]
        out.append(leaf(p, 0.32, [(0, -1, 0.55)] * 4, cup=0.3, keel=0.12, profile="broad", thick=0.030, lo=(5, 7), puff=0, veins=7, skin=blade("#2b6350", "#163533", "#639a72", lit=q, rim=0.6)))
    return [p.on("ark").set(ghost=True, alone=True, name="ark") for p in out]


def bloomwood(textures=True):
    m = Model("bloomwood", "plants", size=2048)
    m.zoom = 0.965
    m.bone("trunk", (0, 0, 0))
    m.bone("back", (0, 0.60, 1.10), "trunk")
    m.bone("heart", hp(0, 0.80), "trunk")
    m.bone("glow", hp(0, -0.1, 0.35), "heart")
    for q, s in ((-1, "L"), (1, "R")):
        m.bones[f"bough.{s}"] = (tuple(hp(q * 0.40, -1.15)), "trunk")
        m.bones[f"banner.{s}"] = ((q * 0.80, -0.62, 1.28), "trunk")
    up = {"crown0": "back", "crown1": "bough.L", "crown3": "bough.L", "crown2": "bough.R", "crown4": "bough.R"}
    for n, c, r, h in CROWNS:
        m.bone(n, c - V(0.1 * c[0], 0.1, h * 0.8), up[n])
    m.bone("leaf", CROWNS[0][1], "crown0")
    m.bone("ark", ARK - V(0, 0, 0.3), "trunk")
    m.bone("paws", MOLE + V(0, 0, 0.2), "trunk")
    m.bone("mole", MOLE + V(0, 0.15, 0.3), "trunk")
    for i, p in enumerate(FALL):
        m.bone(f"fall{i}", p, "trunk")
    m.add(trunk(), boughs(), heart(), crowns(), dress(), dweller(), ark())
    import bloomwood_motion
    bloomwood_motion.clips(m)
    m.build(textures)
    return m
