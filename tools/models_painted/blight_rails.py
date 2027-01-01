"""What the Blight's trains share: wheels, couplings, planks, coffins. They look along +x and stand with the flanges at z = 0; the
view lifts them onto the rails (RAILS in view/units3d.gd)."""
from blight_brush import *

GAUGE = 0.72                                          # the rails' distance from the middle (view/scenery.gd)
FLANGE = 0.05


def brass():
    """Old brass, browner than the bell's bronze."""
    return bronze([], col="#5f4730", light="#80603c")


def cane(long=2.6):
    """The growth where it is an arm: deep violet, lighter to the end, ringed."""
    def f(c):
        t = np.clip(c.q[:, 0] / long, 0, 1)
        ringed = step(0.34, 0.0, np.abs(np.sin(c.q[:, 0] * 9)))
        return plain(c, mix(tile(c, "#3a1d78"), tile(c, "#7540c4"), step(0.05, 0.9, t)) * (1 - 0.3 * ringed)[:, None], 0.5, edge="#b890f4", edgy=0.6)
    return f


def wood(col="#5a4234", dark="#34262a", wide=0.16, along=0, across=2):
    """Old planks: few broad boards, each a tone of its own, dark seams."""
    def f(c):
        x = c.q[:, across] if across < 3 else c.P[:, across - 3]
        k = np.floor(x / wide)
        tone = 0.82 + 0.34 * np.abs(np.sin(k * 12.9898 + 1.3) * 43.7 % 1)
        seam = step(0.10, 0.04, np.abs(x / wide - k - 0.5) * -1 + 0.5)
        a = tile(c, col) * (tone * (0.92 + 0.18 * c.noise(0.4, 2, 3)))[:, None]
        return plain(c, mix(a, tile(c, dark), seam), 0.9, edge="#a08a72", edgy=0.6)
    return f


def wheel(x, r, bone, hub=True):
    """A pair of wheels on one axle: tread on the rail, flange inside it, six spokes, a hub that burns."""
    z = FLANGE + r
    out = []
    t = TAU * np.arange(20) / 20
    R = np.stack([np.cos(t), 0 * t, np.sin(t)], 1)
    rim = strap(R * r * 0.88 + (0, 0.03, 0), R, 0.18, r * 0.12, iron(rusty=0.2), closed=True, lo=18, hi=72)
    edge = strap(R * (r - 0.02) + (0, -0.075, 0), R, 0.05, FLANGE + 0.02, iron(rusty=0.1), closed=True, lo=18, hi=72)
    disc = lathe([(-0.09, r * 0.86), (-0.05, r * 0.86), (-0.05, 0.0)], 14, 30, lambda c: plain(c, "#1c1a24", 0.9, edgy=0.1), 0.0, "y")
    parts = [(rim, "tyre", 1.0), (edge, "flange", 0.5), (disc, "web", 0.4)]
    for k in range(6):
        parts.append((box(0.10 * r + 0.05, 0.09, r * 0.72, 0.012, iron(rusty=0.5), cut=0).move(0, 0.045, r * 0.42).rot("y", 60 * k), "spoke", 0.7))
    parts.append((lathe([(0.0, r * 0.30), (0.12, r * 0.28), (0.16, r * 0.18), (0.17, 0.0)], 9, 30, ember("#f4dcff", "#8a35ee", 0.9, by=lambda c, w=r: step(w * 0.26, w * 0.10, np.hypot(c.P[:, 0] - x, c.P[:, 2] - z))) if hub else brass(), 0.01, "y"), "hub", 0.8))
    for p, name, d in parts:
        out += both(p.move(x, GAUGE, z).on(bone).set(name=name, dens=d))
    out.append(box(0.11, 2 * GAUGE - 0.1, 0.11, 0.0, iron(rusty=0.6), cut=0).move(x, 0, z).on(bone).set(name="axle", dens=0.3))
    return out


def coupling(x, back=True):
    s = -1 if back else 1
    out = [box(0.34, 0.20, 0.15, 0.02, iron(rusty=0.5)).move(x - s * 0.17, 0, 0.60).on("body").set(name="hook", dens=0.5)]
    for y in (0.46, -0.46):
        b = lathe([(0, 0.07), (0.16, 0.07), (0.17, 0.15), (0.22, 0.15)], 9, 30, iron(rusty=0.3), 0.01)
        if back:
            b = b.rot("z", 180)
        out.append(b.move(x - s * 0.22, y, 0.66).on("body").set(name="buffer", dens=0.6))
    return out


def coffin(long, skin=None, lid=True):
    """Lies along +x, its head at +x, its floor at z = 0: (box, lid). Six-sided, as they are."""
    w, h = long * 0.20, long * 0.19
    o = [(-long * 0.5, w * 0.55), (long * 0.18, w), (long * 0.5, w * 0.62), (long * 0.5, -w * 0.62), (long * 0.18, -w), (-long * 0.5, -w * 0.55)]
    skin = skin or wood(wide=0.13, across=1)

    def prism(z0, z1, k0, k1, sk):
        n = len(o)
        v = [(a * k0, b * k0, z0) for a, b in o] + [(a * k1, b * k1, z1) for a, b in o]
        p = poly(v, [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], 0.014, sk)
        for g in (p.lo, p.hi):
            g.q = g.v.copy()
        return p
    out = [prism(0, h, 0.94, 1.0, skin).set(name="coffin", dens=0.8)]
    if lid:
        out.append(prism(h, h * 1.34, 1.05, 0.86, skin).set(name="lid", dens=0.9))
    return out


def turned(parts, at, yaw=0.0, pitch=0.0, roll=0.0):
    return [p.rot("x", roll).rot("y", pitch).rot("z", yaw).move(*at) for p in parts]
