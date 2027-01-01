"""Plants: bark plates and bent roots, leaves and petals laid in layers, one light of sap or dew. Nothing straight, no face."""
import math

from kit import *

SAP, HOT = "#ffa51e", "#fffbd0"
DEW, FOAM = "#2ab4e8", "#eaffff"
ramp("ivory", "#6a5440 #a08a68 #d2bd92 #ecdcb6 #fffae4")


def limb(a, b, ra, rb, ramp="bark", n=7, bow=(0, 0, 0), knot=0.12):
    """A root or branch from a to b, thick at both ends, bowed in the middle."""
    a, b = np.array(a, float), np.array(b, float)
    path = [a + (b - a) * t + np.array(bow) * math.sin(math.pi * t) for t in (0, 0.22, 0.5, 0.8, 1)]
    m = (ra + rb) / 2
    return tube(path, [ra * 0.92, ra * (1 + knot), m, rb * (1 + knot), rb * 0.85], n, ramp, ridge=(3, 0.07), smooth=50)


def toes(at, size, bone, spread=(-38, 0, 38), back=True, ramp="bark_dark", tip="bone", drop=None):
    """A foot of roots that grip the ground, each ending in a pale claw."""
    x, y, z = at
    out = []
    for a in list(spread) + ([180] if back else []):
        s = size * (0.7 if a == 180 else 1.0)
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        p = [(x, y, z), (x + c * s * 0.45, y + q * s * 0.45, z * 0.95), (x + c * s * 0.85, y + q * s * 0.85, size * 0.13)]
        out.append(tube(p, [size * 0.24, size * 0.2, size * 0.13], 6, ramp, smooth=50).on(bone))
        out.append(tube([p[2], (x + c * s * 1.02, y + q * s * 1.02, size * 0.1), (x + c * s * 1.25, y + q * s * 1.25, 0.0)], [size * 0.12, size * 0.1, 0], 5, tip).on(bone))
    return out


def gem_of(at, r, hot=HOT, cold=SAP):
    """A bead of sap."""
    return lathe([(-r, 0), (-r * 0.6, r * 0.8), (r * 0.2, r), (r, 0)], 6, axis="x").move(*at).glow(hot, cold, (at[0] + r, at[1], at[2]), r * 2.2)


def flower(at, d, r, heart=True, count=6, bend=-30):
    """An open flower in the team's colour with a bead of sap in it."""
    d = Vector(d).normalized()
    s = d.orthogonal().normalized()
    t = d.cross(s)
    out = []
    for i in range(count):
        a = 2 * math.pi * i / count
        o = s * math.cos(a) + t * math.sin(a)
        out.append(tuft(Vector(at) + o * r * 0.12, o + d * 0.45, r, r * 0.8, "white", bend * -1, d, r * 0.09, 0.7).team())
    if heart:
        out.append(lathe([(-r * 0.05, r * 0.26), (r * 0.22, r * 0.2), (r * 0.3, 0)], 6).aim(d).move(*at).glow(HOT, SAP, Vector(at) + d * r * 0.3, r * 0.4))
    return out
