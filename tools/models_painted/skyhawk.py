"""The Skyhawk, painted: an iron hawk. A hooked beak and lit eyes before the pilot's glass, wings of steel feathers that fan out in
the air and lie folded on the ground, talons. What they are proud of: the gilt beak; what is mended: one feather, of copper.
Its colours are a hawk's: bronze, cream and dark steel; the owner's is on the tail."""
import math

from humans_kit import *
from paint import ink, raw
from shapes import both, smooth, strap
import skyhawk as hd
import skyhawk_moves

Z = hd.Z
IN = -0.10                            # the pods hang nearer than on the HD one
# feathers from the front: (root x, root y, length, width, degrees swept back)
WING = ((0.19, 0.27, 0.83, 0.33, 3), (0.05, 0.28, 0.86, 0.34, 19), (-0.10, 0.28, 0.78, 0.33, 36), (-0.23, 0.26, 0.60, 0.30, 54))
TAIL = ((0.0, 0.58, 0.28), (21.0, 0.50, 0.24))


BRONZE, DARK, CREAM = "#7c4522", "#35323d", "#d9c59a"


def feather(long, wide, tip=0.72, col=BRONZE, mended=False, dyed=False):
    """A broad blade, its shaft a ridge: bronze with two bars of cream and a tip of dark steel, as a hawk's are. dyed: one of the tail,
    which wears its owner's colour from `tip` on. Stands up along y, looks at z."""
    w, l = wide / 2, long
    o = [(-w * 0.6, -0.06), (-w, l * 0.25), (-w, l * 0.74), (w * 0.15, l), (w * 0.95, l * 0.66), (w, l * 0.30), (w * 0.6, -0.06)]

    def more(c, d):
        y, x = c.q[:, 1], c.q[:, 0]
        cut = l * tip - 0.55 * x          # a chevron
        t = step(-0.003, 0.003, y - cut)
        if dyed:
            d["col"] = mix(d["col"], np.tile(np.array((0.58, 0.58, 0.60), np.float32), (c.n, 1)), t)
            d["team"] = np.maximum(d["team"], t)
            d = lay(d, gold()(c), ((np.abs(y - cut) < 0.017)).astype(np.float32))
        elif not mended:
            d = lay(d, steel(DARK)(c), t)
            for at, half in ((tip - 0.055, 0.030), (tip - 0.255, 0.024)):        # the bars, hollow toward the shaft
                d = lay(d, steel(CREAM)(c), step(half * l + 0.004, half * l - 0.004, np.abs(y - (l * at - 0.55 * x + 0.10 * np.abs(x)))))
        d["col"] = d["col"] * mix(np.ones((c.n, 1), np.float32), np.full((c.n, 1), 0.72, np.float32), step(0.30 * l, 0.0, y))
        return d
    p = plate(o, 0.024, keel=0.30, corner=0.010, rim=0.008, lo=0.13, hi=0.013, skin=steel("#7a4a2c" if mended else col, more=more), dz=lambda x, y: -0.10 * (np.maximum(y, 0) / l) ** 2 * l)
    if mended:
        for y in (0.30, 0.50, 0.70):
            for q in (-1, 1):
                p.add(rivet((q * w * 0.55, l * y, -0.022), (0, 0, 1), 0.020, 0.016, steel("#d8cbb4")), lo=False)
    return p


def wings(m):
    out = []
    for i, (x, y, l, w, a) in enumerate(WING):
        r = math.radians(a)
        d = np.array((-math.sin(r), math.cos(r), 0.10))
        at = np.array((x, y, Z + 0.105 - 0.016 * i))
        m.bone(f"f{i}.L", at, "wing.L")
        f = feather(l, w, 0.74, BRONZE if i % 2 == 0 else "#643619").face((0.10, -0.06, 1), d, at).on(f"f{i}.L").set(name="feather", dens=0.85)
        f2 = f.mirror()
        if i == 2:       # the one that was lost
            f2 = feather(l * 0.93, w, 0.72, mended=True).face((0.10, -0.06, 1), d, at).mirror().set(twin=None, name="feather", dens=0.85).on("f2.R")
        out += [f, f2]
    # the wing's shoulder: two plates over the roots
    y2 = lambda *p: [(a, b, Z + c) for a, b, c in p]
    arm_ = block(y2((0.36, 0.20, 0.02), (0.36, 0.20, 0.13), (0.30, 0.44, 0.06), (0.29, 0.44, 0.145), (0.05, 0.53, 0.07), (0.05, 0.53, 0.15), (-0.30, 0.44, 0.06), (-0.30, 0.44, 0.13), (-0.42, 0.20, 0.02), (-0.42, 0.20, 0.15), (0.0, 0.34, 0.19)), 0.022,
                 steel(IRON_PALE, more=lambda c, d: lay(d, gold()(c), (np.abs(c.q[:, 1] + 0.35 * np.abs(c.q[:, 0]) - 0.475) < 0.028).astype(np.float32))))
    out += both(arm_.on("wing.L").set(name="shoulder", dens=1.1))
    return out


def tail(m):
    out = []
    m.bone("tail", (-0.60, 0, Z + 0.17), "body")
    for i, (a, l, w) in enumerate(TAIL):
        r = math.radians(a)
        at = np.array((-0.60, 0.10 * i, Z + 0.185 - 0.02 * i))
        d = np.array((-math.cos(r), math.sin(r), 0.30))
        f = feather(l, w, 0.20, "#4a4852", dyed=True).face((0.30, -0.25 * i, 1), d, at).set(name="tail feather", dens=0.85)
        if i:
            m.bone(f"t{i}.L", at, "tail")
            out += both(f.on(f"t{i}.L"))
        else:
            out.append(f.on("tail"))
    return out


def head(m):
    """A hawk's: flat dark crown, cheeks of cream, a brow of gold over lit eyes, a hooked beak."""
    m.bone("head", (0.40, 0, Z + 0.03), "body")
    y2 = lambda *p: [(a, b, Z + c) for a, b, c in p]
    skull = block(y2((0.34, 0.135, -0.13), (0.34, 0.165, 0.05), (0.33, 0.09, 0.185), (0.58, 0.130, -0.12), (0.60, 0.150, 0.02), (0.56, 0.095, 0.175), (0.78, 0.075, -0.10), (0.80, 0.080, 0.015), (0.76, 0.050, 0.115)), 0.022,
                  lambda c: lay(steel(CREAM)(c), steel("#4a2f22")(c), step(-0.008, 0.008, c.P[:, 2] - (Z + 0.075 + 0.25 * (c.P[:, 0] - 0.6)))), both=True)
    jaw = block(y2((0.60, 0.10, -0.10), (0.60, 0.085, -0.165), (0.84, 0.055, -0.095), (0.84, 0.045, -0.135), (0.90, 0, -0.10), (0.89, 0, -0.13)), 0.01, steel(IRON_MID), both=True)
    bill = block(y2((0.76, 0.082, -0.085), (0.75, 0.088, 0.02), (0.73, 0.055, 0.125), (0.90, 0.060, -0.075), (0.90, 0.060, 0.02), (0.88, 0.035, 0.095), (1.00, 0.030, -0.06), (1.005, 0.028, 0.0), (0.97, 0.018, 0.055)), 0.014, gold(), both=True)
    hook = block(y2((0.96, 0.034, 0.02), (0.95, 0.030, -0.07), (1.02, 0.020, 0.015), (1.045, 0.0, -0.06), (1.035, 0.0, -0.165), (0.995, 0.016, -0.10)), 0.008, gold("#9a6420"), both=True)
    side = np.array((0.34, 0.80, 0.50))
    eye = plate([(-0.075, -0.016), (-0.055, 0.024), (0.055, 0.032), (0.082, -0.004), (0.045, -0.030)], 0.02, corner=0.006, rim=0.004, lo=0.08, hi=0.008, back=False, skin=light("#effeff", "#1fb4ea", by=lambda c: step(0.075, 0.02, np.hypot(c.q[:, 0] + 0.01, c.q[:, 1] * 1.6))))
    eye.face(side, (-0.2, -0.3, 1), (0.655, 0.140, Z + 0.045))
    sock = plate([(-0.105, -0.034), (-0.08, 0.040), (0.07, 0.048), (0.115, -0.006), (0.06, -0.052)], 0.012, corner=0.01, rim=0.004, lo=0.1, hi=0.01, back=False, skin=ink("#14131c")).face(side, (-0.2, -0.3, 1), (0.652, 0.134, Z + 0.042))
    brow = block(y2((0.50, 0.135, 0.105), (0.50, 0.175, 0.075), (0.52, 0.120, 0.150), (0.78, 0.090, 0.060), (0.78, 0.112, 0.040), (0.76, 0.070, 0.105)), 0.008, gold())
    crest = []
    for i, (x, l, w) in enumerate(((0.60, 0.22, 0.12), (0.47, 0.24, 0.14))):
        crest.append(feather(l, w, 0.55, "#5c351f").face((0.55, 0, 1), (-1, 0, 0.55), (x, 0, Z + 0.16)).set(name="crest"))
    ring = block(y2((0.33, 0.150, -0.155), (0.33, 0.190, 0.05), (0.31, 0.110, 0.215), (0.385, 0.145, -0.15), (0.385, 0.182, 0.05), (0.37, 0.105, 0.205)), 0.012, gold(), both=True)
    return [ring.on("body").set(name="collar")] + [p.on("head") for p in [skull.set(name="skull", dens=1.3), jaw.set(name="jaw"), bill.set(name="bill", dens=1.2), hook.set(name="hook", dens=1.2)] + both(eye.set(name="eye", dens=1.8), sock.set(name="socket"), brow.set(name="brow")) + crest]


def skyhawk(textures=True):
    m = take("skyhawk")
    without(m, "nose", "probe", "lamp", "fin", "wing", "outer wing", "wing band", "wing ram", "intake", "flank", "pod plate", "keel")
    # the glass sits behind the head, the pods nearer to the body
    for p in m.parts:
        if p.name in ("canopy", "canopy frame"):
            p.move(-0.27, 0, -0.02)
            p.scale(0.95, 0.95, 1)
        side = p.bone if isinstance(p.bone, str) else ""
        if side.split(".")[0] in ("pod", "rack", "shot", "gun", "jet"):
            p.move(0.02, IN if side.endswith(".L") else -IN, -0.03)
    for b in [k for k in m.bones if k.split(".")[0] in ("pod", "rack", "shot", "gun", "jet", "tip", "tip2")]:
        at, up = m.bones[b]
        m.bones[b] = ((at[0] + 0.02, at[1] + (IN if at[1] > 0 else -IN), at[2] - 0.03), up)
    m.add(wings(m), tail(m), head(m))
    own(m, {"hull": "#453a40", "pod": BRONZE, "thigh": BRONZE})
    dye(m, {"pod": 1.0, "thigh": 0.8, "shin": 0.7, "shin guard": 1.0, "foot": 0.9, "spine": 0.8, "nozzle": 0.75, "pod jet": 0.7})
    swell(m, {"foot.L": 1.30, "foot.R": 1.30, "head": 1.10})
    grow(m, {"gun": (1.0, 1.35, 1.35)})
    skyhawk_moves.more(m, WING, TAIL)
    m.info["look"] = {"head": 0.8}
    m.build(textures)
    return m
