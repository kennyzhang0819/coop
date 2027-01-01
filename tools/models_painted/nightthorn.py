"""The Nightthorn: a flower that opens only in the dark. Under a hood like a folded leaf a pale moonflower is his face, with one
light in it; he has no feet, but a bell of long night petals and roots that trail; his right arm has grown into a scythe of thorn,
longer than he is tall; two leaves of the owner's stream from his neck. One sees him mostly as a shape, so the shape is all."""
from brush import *
from model import Model
from plants_brush import *
from plants_kit import V, chain

NIGHT, NIGHT_DARK, NIGHT_PALE = "#27353a", "#10161d", "#587278"
MOON, MOON_DARK = "#cfd0c4", "#6f7c98"
TEAL, TEAL_CORE = "#27c9b4", "#d4fff2"
HEAD = V(0.15, 0, 1.24)
ARM, ELBOW, HAND = V(0.05, 0.19, 1.08), V(0.02, 0.40, 0.92), V(0.26, 0.40, 0.84)
FIST = V(0.24, -0.44, 0.84)
SKIRT = [(0, 0.60), (58, 0.66), (118, 0.70), (180, 0.80), (242, 0.72), (302, 0.64)]
ROOTS = [(0.06, 0.09), (-0.10, -0.10), (-0.16, 0.05)]
R = V(1, -1, 1)
BLADE = [V(0.20, -0.47, 0.86), V(0.42, -0.58, 0.88), V(0.66, -0.50, 0.87), V(0.82, -0.26, 0.84), V(0.86, 0.06, 0.80)]


def night(**k):
    return blade(NIGHT, NIGHT_DARK, NIGHT_PALE, **{"veins": 0.35, "rim": 0.6, **k})


def body():
    l = [Limb([(-0.05, 0, 0.60), (-0.04, 0, 0.76), (0.03, 0, 0.96), (0.08, 0, 1.11)], [0.100, 0.082, 0.150, 0.085], 0.012, 1.6, 0.08),
         Limb([(0.07, 0, 1.08), (0.14, 0, 1.24)], [0.078, 0.095], 0.008, 1, 0.07)]
    seg = {"hips": ((-0.05, 0, 0.58), (-0.04, 0, 0.72), 0.08), "chest": ((-0.01, 0, 0.86), (0.07, 0, 1.07), 0.11), "head": ((0.13, 0, 1.22), (0.14, 0, 1.27), 0.07)}
    for q, s, e, h in ((1, "L", ELBOW, HAND), (-1, "R", V(0.00, -0.42, 0.94), FIST)):
        a = ARM * V(1, q, 1)
        thick = 1.0 if q > 0 else 1.35
        l.append(Limb([a + (0, -0.04 * q, 0), a * 0.5 + e * 0.5 + (0, 0.02 * q, 0.02), e], [0.074 * thick, 0.056 * thick, 0.044 * thick], 0.008, 1.5, 0.05))
        l.append(Limb([e, e * 0.5 + h * 0.5 + (0, 0, 0.015), h], [0.044 * thick, 0.052 * thick, 0.040 * thick], 0.008, -1.5, 0.05))
        seg[f"arm.{s}"] = (a + (0, 0.05 * q, 0), e, 0.0)
        seg[f"fore.{s}"] = (e, h, 0.0)
    out = [grown(l, 1300, 0.016, 0.006, wood("#272b31", "#12131a", "#56616a")).on(follow(seg, 0.022)).set(name="body", dens=0.85)]
    for k, (y, z) in enumerate(((0.06, 0.03), (-0.01, 0.0), (-0.075, 0.025))):
        d = norm(V(0.9, y * 5, z * 4 - 0.45))
        out.append(limb([HAND - d * 0.02, HAND + d * 0.12 + (0, 0, 0.02), HAND + d * (0.25 - 0.02 * abs(k - 1))], [0.028, 0.025, 0.0], (5, 3), (24, 32), spike("#a9adb8", "#4b4f66", 0.35)).on("fore.L").set(name="claw"))
    return out


def face():
    """Five pale petals round a dark throat with a light in it; over them the hood."""
    out = []
    F = norm(V(0.80, 0, 0.60))
    X = norm(np.cross(V(0, 1, 0), F))
    Y = np.cross(F, X)
    c = HEAD + F * 0.055
    at = lambda a, r, h: c + (X * math.cos(a) + Y * math.sin(a)) * r + F * h

    def throat(k):
        r = np.hypot((k.P - c) @ X, (k.P - c) @ Y)
        d = plain(k, mix(tile(k, "#171b2a"), tile(k, TEAL), step(0.066, 0.046, r)), 0.6, edgy=0.0)
        d["col"] = mix(d["col"], tile(k, TEAL_CORE), step(0.040, 0.024, r))
        d["emit"] = step(0.066, 0.046, r)
        return d
    out.append(lathe([(-0.05, 0.03), (-0.01, 0.092), (0.02, 0.098, 0.01), (0.03, 0.06), (0.045, 0.0)], 12, 48, throat, bevel=0.006).aim(F, (0, 1, 0), c).on("head").set(name="throat", dens=1.6))

    def petal(k, info):
        d = blade(MOON, MOON_DARK, "#e2e2d6", veins=0.0, rim=0.5, root=0.85)(k, info)
        t, s, w = where_on(k, info)
        d["col"] = mix(d["col"], tile(k, "#4f8c94"), step(0.030, 0.012, s * w) * step(0.75, 0.55, t) * 0.7)
        return d
    for k in range(5):
        a = TAU * k / 5 + math.pi       # one petal points up under the hood
        d = X * math.cos(a) + Y * math.sin(a)
        long = (0.245, 0.235, 0.250, 0.250, 0.235)[k]
        p = [at(a, 0.060, 0.0), at(a, 0.125, 0.055), at(a, 0.19, 0.080), at(a, long + 0.03, 0.055)]
        out.append(leaf(p, 0.088, [norm(F - d * 0.6), norm(F - d * 0.3), F, norm(F + d * 0.5)], cup=0.45, keel=0.12, profile="petal", thick=0.016, lo=(4, 5), puff=0, hi=(40, 50), skin=petal).on("head").set(name="moon", dens=1.7))
    # the hood: one broad leaf folded over from the nape, its point before his brow
    p = [V(-0.10, 0, 1.10), V(-0.13, 0, 1.34), V(0.00, 0, 1.53), V(0.20, 0, 1.535), V(0.42, 0, 1.44)]
    n = [norm(V(-1, 0, 0.1)), norm(V(-0.9, 0, 0.45)), norm(V(-0.25, 0, 1)), norm(V(0.25, 0, 1)), norm(V(0.4, 0, 1))]
    out.append(leaf(p, 0.235, n, cup=1.45, keel=0.16, profile=[0.50, 0.85, 1.0, 1.0, 0.92, 0.72, 0.42, 0.0], thick=0.026, lo=(7, 9), puff=0, veins=5, hi=(80, 110), skin=night(lit=1)).on(chain(["head", "hood"], [p[0], V(0.16, 0, 1.53), p[4]])).set(name="hood", dens=1.2))
    return out


def skirt():
    """Six long petals that hang like a bell, torn at their ends, and three roots that trail out of it."""
    out = []
    for k, (ang, long) in enumerate(SKIRT):
        a = math.radians(ang)
        d = V(math.cos(a), math.sin(a), 0)
        o = V(-0.045, 0, 0.70) + d * 0.060
        drop = 0.60 if ang != 180 else 0.56
        p = [o, o + d * 0.115 * long / 0.6 - (0, 0, 0.14), o + d * 0.215 * long / 0.6 - (0, 0, 0.34), o + d * 0.33 * long / 0.6 - (0, 0, drop - 0.02)]
        up = [norm(d + (0, 0, 0.8)), norm(d + (0, 0, 0.5)), norm(d + (0, 0, 0.35)), norm(d + (0, 0, 0.6))]
        out.append(leaf(p, 0.205, up, cup=0.60, keel=0.12, profile=[0.45, 0.72, 0.95, 1.0, 0.92, 0.66, 0.34, 0.0], thick=0.016, lo=(5, 8), puff=0, veins=6, tooth=0.24, hi=(56, 80), skin=night(lit=1 if k % 2 else -1)).on(chain([f"skirt{k}", f"skirtb{k}"], [p[0], p[2] * 0.7 + p[1] * 0.3, p[3]])).set(name="skirt", dens=0.85))
    for i, (x, y) in enumerate(ROOTS):
        a = V(x - 0.04, y, 0.56)
        out.append(limb([a, a + (-0.01, y * 0.3, -0.26), a + (-0.07, y * 0.6, -0.53)], [0.038, 0.027, 0.006], (5, 5), (24, 50), spike("#5d6178", "#2a2a3c", 0.5)).on(f"root{i}").set(name="root"))
    return out


def scythe():
    """His arm's end: a hook of thorn, dark wood at its back, a lit edge within."""
    def skin(c, info):
        t, s, w = where_on(c, info)
        x = -c.q[:, 0] / np.maximum(w, 1e-3)         # the edge is on the inner side
        d = plain(c, mix(tile(c, "#1d242b"), tile(c, "#4c5f66"), step(-0.55, -0.35, x)), 0.7, edge="#aeb9cc", edgy=0.5)
        d["col"] = mix(d["col"], tile(c, "#8d9ab2"), step(-0.05, 0.02, x) * 0.8)
        lit = step(0.22, 0.32, x) * step(0.04, 0.12, t)
        d["emit"] = lit
        d["col"] = mix(d["col"], mix(tile(c, TEAL), tile(c, TEAL_CORE), step(0.52, 0.70, x)), lit)
        return d
    out = [leaf(BLADE, 0.138, [norm(V(0.1, 0.15, 1))] * 5, cup=0.30, keel=0.14, profile=[0.50, 0.85, 1.0, 0.96, 0.84, 0.68, 0.46, 0.22, 0.0], thick=0.040, lo=(4, 10), puff=0, hi=(48, 150), skin=skin).on("blade").set(name="blade", dens=1.3, ghost=True)]
    # thorns on the back of the forearm and the blade's heel
    for p, d, l in ((V(0.10, -0.48, 0.92), V(-0.55, -0.5, 0.45), 0.20), (V(0.30, -0.60, 0.89), V(-0.10, -1, 0.15), 0.17)):
        d = norm(d)
        out.append(limb([p, p + d * l * 0.6, p + d * l + (0, 0, 0.02)], [0.042, 0.030, 0.0], (5, 3), (24, 30), spike("#a9adb8", "#4b4f66", 0.3)).on("fore.R" if l > 0.18 else "blade").set(name="thorn"))
    return out


def scarf():
    out = []
    for k, q in enumerate((1, -1)):
        o = V(-0.04, q * 0.085, 1.14)
        p = [o, o + V(-0.20, q * 0.10, 0.05), o + V(-0.44, q * 0.21, -0.06), o + V(-0.66, q * 0.27, -0.30)]
        out.append(leaf(p, 0.120, [norm(V(0, q * 0.1, 1)), norm(V(-0.1, q * 0.1, 1)), norm(V(-0.5, 0, 1)), norm(V(-0.9, 0, 0.8))], cup=0.5, keel=0.12, profile=[0.45, 0.80, 0.95, 1.0, 1.0, 0.92, 0.66, 0.0], thick=0.016, lo=(4, 8), puff=0, veins=7, skin=blade(team=1.0, lit=q)).on(chain([f"scarf{k}", f"scarfb{k}"], [p[0], p[2] * 0.6 + p[1] * 0.4, p[3]])).set(name="scarf", dens=1.0))
        # and over each shoulder a shorter one
        out += fronds([((0.02, q * 0.07, 1.185), (-0.14, q * 1.0, 0.16), 0.42, 0.165, (0, q * 0.3, 1), blade(team=1.0, lit=-q), "chest", 0.12)], "shoulder", lo=(4, 5), thick=0.018)
    return out


def nightthorn(textures=True):
    m = Model("nightthorn", "plants")
    m.zoom = 0.9
    m.bone("hips", (-0.045, 0, 0.66))
    m.bone("chest", (-0.02, 0, 0.82), "hips")
    m.bone("head", (0.10, 0, 1.18), "chest")
    m.bone("hood", (0.16, 0, 1.53), "head")
    for k, (ang, long) in enumerate(SKIRT):
        d = V(math.cos(math.radians(ang)), math.sin(math.radians(ang)), 0)
        m.bone(f"skirt{k}", V(-0.045, 0, 0.70) + d * 0.060, "hips")
        m.bone(f"skirtb{k}", V(-0.045, 0, 0.42) + d * (0.060 + 0.185 * long / 0.6), f"skirt{k}")
    for i, (x, y) in enumerate(ROOTS):
        m.bone(f"root{i}", (x - 0.04, y, 0.56), "hips")
    for k, q in enumerate((1, -1)):
        m.bone(f"scarf{k}", (-0.04, q * 0.085, 1.14), "chest")
        m.bone(f"scarfb{k}", (-0.39, q * 0.25, 1.12), f"scarf{k}")
    m.bone("arm.L", ARM, "chest")
    m.bone("fore.L", ELBOW, "arm.L")
    m.bones["fore.R"] = ((0.00, -0.42, 0.94), "arm.R")
    m.bone("hand.L", HAND, "fore.L")
    m.bones["hand.R"] = (tuple(FIST), "fore.R")
    m.bone("blade", FIST, "chest")
    m.bone("tip", BLADE[-1], "blade")
    m.add(body(), face(), skirt(), scythe(), scarf())
    import nightthorn_motion
    nightthorn_motion.clips(m)
    m.build(textures)
    return m
