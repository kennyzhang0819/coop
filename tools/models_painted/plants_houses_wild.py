"""What First Light, the Sundial and their neighbours stand on and wear: roots on bare ground, as the Bloomwood has them, and small things
that flutter. They look at -y and nobody has built them; they have grown. Bark, leaf and wood are those of plants_brush.py."""
import importlib.util
import os

from plants_brush import *

_spec = importlib.util.spec_from_file_location("painted_bloomwood", os.path.join(os.path.dirname(os.path.abspath(__file__)), "bloomwood.py"))      # by its path: the HD one has the same name
_bloom = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_bloom)
Old, OLD, OLD_DARK, OLD_PALE = _bloom.Old, _bloom.OLD, _bloom.OLD_DARK, _bloom.OLD_PALE      # thick boughs, and the bark of the town

MOSS, MOSS_DARK, MOSS_LIT = "#4a573c", "#3a4836", "#6f7b52"




def rootwork(rows, hub=None, bone="ground", tris=1500, k=0.05, moss=0.35, cut=None, more=()):
    """Roots on bare ground. rows: (degrees, where it leaves the foot, how far it runs, radius[, height there, bend]); hub: (path, radii) of what they meet in."""
    l = [] if hub is None else [Limb(*hub, 0.022, 0.5, 0.12)]
    for i, (a, r0, r1, w, *rest) in enumerate(rows):
        h, bend = (*rest, 0.34, 0.14)[:2] if len(rest) < 2 else rest
        a = math.radians(a)
        d, s = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0) * (-1) ** i * bend
        g = r1 - r0
        l.append(Limb([d * r0 + V(0, 0, h), d * (r0 + 0.30 * g) + s * 0.5 + V(0, 0, h * 0.60), d * (r0 + 0.66 * g) + s + V(0, 0, w * 0.75), d * r1 + s * 0.2 + V(0, 0, 0.02)], [w * 0.95, w, w * 0.72, w * 0.16], 0.022, 2.5 * (-1) ** i, 0.10))
    l += list(more)
    f = (lambda x: 0.004 - x[:, 2]) if cut is None else (lambda x: np.maximum(0.004 - x[:, 2], cut(x)))
    return grown(l, tris, k, 0.015, wood(OLD, OLD_DARK, OLD_PALE, moss=moss, foot=0.3), cut=f).on(bone).set(name="roots", dens=0.75, reach=0.07)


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
