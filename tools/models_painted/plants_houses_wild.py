"""What First Light, the Sundial and their neighbours stand on and wear: a cushion of moss and earth, roots that run out of it, small things
that flutter. They look at -y and nobody has built them; they have grown. Bark, leaf and wood are those of plants_brush.py."""
from blight_sculpt import Clay, mould
from plants_brush import *

MOSS, MOSS_DARK, MOSS_LIT = "#4a573c", "#3a4836", "#6f7b52"
EARTH, EARTH_DARK = "#5c4a36", "#3a2e24"


def mound(r=1.40, high=0.20, seed=3, lobes=5, hollow=0.0):
    """A flat cushion with a ragged edge; its middle is at the origin."""
    c = Clay()

    def fn(P):
        a = np.arctan2(P[:, 1], P[:, 0])
        q = np.hypot(P[:, 0], P[:, 1]) / (r * (1 + 0.035 * np.sin(lobes * a + seed) + 0.025 * np.sin((lobes + 4) * a + 2 * seed)))
        top = np.interp(q, [0, 0.30, 0.62, 0.84, 0.96, 1.0, 1.05], [high - hollow, high - hollow * 0.6, high * 0.95, high * 0.66, high * 0.34, 0.0, -0.08])
        return np.maximum((P[:, 2] - top) * 0.6, -P[:, 2] - 0.03)
    c.field(fn, (-r * 1.09, -r * 1.09, -0.03), (r * 1.09, r * 1.09, high + 0.08), "ground")
    c.dent = lambda P: -0.05 * (noise(P, 0.28, 2, seed) - 0.5)

    def skin(c_):
        q = np.hypot(c_.P[:, 0], c_.P[:, 1]) / r
        h = hand(c_.P, 0.34, 11)
        a = mix(tile(c_, MOSS_DARK), tile(c_, MOSS), step(-0.35, 0.0, h + 0.3 * c_.N[:, 2] - 0.1))
        a = mix(a, tile(c_, MOSS_LIT), step(0.1, 0.9, h + 0.25 * c_.N[:, 2]) * 0.6)
        a = mix(a, mix(tile(c_, EARTH_DARK), tile(c_, EARTH), step(-0.2, 0.2, hand(c_.P, 0.2, 5))), step(0.90, 0.94, q + 0.05 * hand(c_.P, 0.2, 8)))
        return plain(c_, a, 1.0, edge=MOSS_LIT, edgy=0.3)
    return [mould(c, 420, 0.022, skin, reach=0.07).on("ground").set(name="mound", dens=0.55)]


def runner(angle, r0, r1, w, z=0.16, bend=0.18, skin=None):
    """A root that leaves the foot of something and goes down into the moss."""
    d, s = V(math.cos(math.radians(angle)), math.sin(math.radians(angle)), 0), V(-math.sin(math.radians(angle)), math.cos(math.radians(angle)), 0)
    m = (r0 + r1) / 2
    return limb([d * r0 + V(0, 0, z + w * 1.6), d * (r0 + 0.16) + V(0, 0, z + w * 0.9), d * m + s * bend * 0.5 + V(0, 0, z * 0.75 + w * 0.35), d * r1 + s * bend + V(0, 0, 0.02)], [w, w * 0.92, w * 0.66, w * 0.18], (8, 7), (28, 60), skin or root_skin()).on("ground").set(name="root", dens=0.8)


def root_skin(col=WOOD, pale=WOOD_PALE):
    def skin(c):
        k = np.sin(np.arctan2(c.q[:, 2], c.q[:, 1]) * 5 + 3 * hand(c.P, 0.3, 4))
        a = mix(tile(c, WOOD_DARK), tile(c, col), step(-0.7, -0.3, k))
        a = mix(a, tile(c, pale), step(0.55, 0.8, k + 0.4 * c.N[:, 2]) * 0.8)
        return plain(c, a, 0.9, edge=pale, edgy=0.4)
    return skin


def moth(m, name, at, k=1.0, wing="#d8cbb0", dark="#6a5348", up="ground"):
    """Two broad wings on one small body; it looks along +x. Bones: name, name + l, name + r."""
    o = V(*at)
    m.bone(name, o, up)
    out = [limb([o + V(0.09, 0, 0.005) * k, o, o + V(-0.12, 0, -0.015) * k], [0.022 * k, 0.034 * k, 0.012 * k], (6, 4), (20, 24), lambda c: plain(c, mix(tile(c, dark), tile(c, wing), step(0.3, 0.7, np.sin(c.q[:, 0] * 90 / k) * 0.5 + 0.5)), 0.9, edgy=0.3)).on(name).set(name="moth", ghost=True, dens=0.7)]
    for s, n in ((1, "l"), (-1, "r")):
        b = name + n
        m.bone(b, o + V(0, 0.02 * s, 0.01) * k, name)

        def fn(u, v, s=s):
            a = (u - 0.42) * 2.1
            r = (0.05 + 0.30 * v) * (1 - 0.22 * np.cos(a * 3.2 + 0.4) * v)
            return np.stack([o[0] + k * (r * np.sin(-a) * 0.95 + 0.01), o[1] + s * k * (0.02 + r * np.cos(a)), o[2] + 0.012 * k + 0 * r], -1)

        def skin(c):
            x, y = (c.P[:, 0] - o[0]) / k, np.abs(c.P[:, 1] - o[1]) / k
            r = np.hypot(x, y)
            a = mix(tile(c, dark), tile(c, wing), step(0.05, 0.16, r))
            a = mix(a, tile(c, dark), step(0.285, 0.305, r + 0.02 * np.sin(y * 60)))
            eye = np.hypot(x - 0.045, y - 0.185)
            a = mix(a, tile(c, dark), step(0.055, 0.045, eye))
            a = mix(a, tile(c, "#f6ead0"), step(0.030, 0.022, eye))
            return plain(c, a, 0.9, edgy=0.2)
        out.append(sheet(fn if s < 0 else (lambda u, v, f=fn: f(1 - u, v)), (10, 5), (40, 30), 0.008 * k, skin).on(b).set(name="moth wing", ghost=True, dens=1.0))
    return out
