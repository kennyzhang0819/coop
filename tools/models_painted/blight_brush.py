"""What the painted Blight shares: gravestones, the turf that came up with them, bronze, lamps."""
import math

import numpy as np

from blight_sculpt import *
from blight_skins import *
from brush import *
from paint import lay, mix, plain, rgb, step
from shapes import *

V = lambda *a: np.array(a, float)
tile = lambda c, h: np.tile(rgb(h), (c.n, 1))


def grave(cut, high, col="#717379", moss="#4a5638"):
    """A headstone: broad pale planes, what was cut into it as one thick dark line, moss from the foot up. q = its own x, y, z."""
    def skin(c):
        n = c.noise(0.3, 2, 5)
        z = c.q[:, 2] / high
        a = tile(c, col) * (0.86 + 0.28 * n)[:, None]
        k = step(0.16, 0.08, z + 0.20 * (n - 0.5) + 0.05 * np.sin(c.q[:, 0] * 21))
        a = mix(a, tile(c, moss), k * 0.9)
        d = plain(c, a, 0.95, edge="#b4b4b6", edgy=0.6)
        if cut is not None:
            line = step(0.008, -0.004, cut(c.q[:, 0], z)) * (c.q[:, 1] < -0.02)
            d["col"] = mix(d["col"], tile(c, "#2a2934"), line)
            d["edgy"] = d["edgy"] * (1 - line)
        return d
    return skin


def _cross(x, z, w, top=0.80, arm=0.62, low=0.36):
    """Distance, in cells, to a cross cut in a stone so wide."""
    t = w * 0.13
    return np.minimum(np.maximum(np.abs(x) - t, np.abs(z - (top + low) / 2) - (top - low) / 2), np.maximum(np.abs(z - arm) - t * 1.0, np.abs(x) - w * 0.48))


def _lines(x, z, w):
    e = 9 + 0 * x
    for k, l in ((0.70, 0.46), (0.54, 0.56), (0.38, 0.36)):
        e = np.minimum(e, np.maximum(np.abs(z - k) - 0.035, np.abs(x + w * (0.56 - l) * 0.6) - w * l))
    return e


def headstone(w, h, kind="round", thick=0.15, **kw):
    """Stands on the ground at the origin, its face to -y; w is half its width. kind: round, peak, cross, broken."""
    arc = lambda k, a: [(w * math.cos(t), h - w * k + w * k * math.sin(t)) for t in np.radians(a)]
    if kind == "round":
        o = [(-w, -0.25), (w, -0.25)] + arc(0.9, (0, 30, 60, 90, 120, 150, 180))
    elif kind == "peak":
        o = [(-w, -0.25), (w, -0.25), (w, h * 0.72), (w * 0.62, h * 0.80), (0, h), (-w * 0.62, h * 0.80), (-w, h * 0.72)]
    elif kind == "broken":
        o = [(-w, -0.25), (w, -0.25), (w, h * 0.55), (w * 0.45, h * 0.66), (w * 0.15, h * 0.58), (-w * 0.35, h * 0.95), (-w, h * 0.84)]
    else:
        t, a = w * 0.40, h * 0.66
        o = [(-t * 1.35, -0.25), (t * 1.35, -0.25), (t, a - t), (w, a - t * 1.1), (w, a + t * 1.1), (t, a + t), (t * 1.1, h), (-t * 1.1, h), (-t, a + t), (-w, a + t * 1.1), (-w, a - t * 1.1), (-t, a - t)]
    cut = {"round": lambda x, z: _cross(x, z, w), "peak": lambda x, z: _lines(x, z, w), "broken": lambda x, z: _lines(x, z, w * 0.8), "cross": None}[kind]
    p = slab(o, thick, 0.022, grave(cut, h, **kw))
    for g in (p.lo, p.hi):
        g.q = g.v.copy()
    return p.set(name="headstone", reach=0.06, soft=35)


def stand(p, clay, at, lean=(0, 0), turn=0.0, sink=0.04):
    """A headstone on the back: its face looks forward (+x), leaned back and to the side by degrees, turned about the upright."""
    q, _ = clay.hit(V(at[0], at[1], 5.0), (0, 0, -1))
    return p.rot("z", 90).rot("y", -lean[0]).rot("x", lean[1]).rot("z", turn).move(*(q - (0, 0, sink)))


def turf(col="#3f4230", earth="#41332d", top="#57593a"):
    """Grass over earth. q.x: how far from the edge (below 0, in cells)."""
    def skin(c):
        n = c.noise(0.26, 2, 31)
        a = mix(tile(c, col), tile(c, top), step(0.48, 0.66, n) * 0.7)
        rim = step(-0.10, -0.05, c.q[:, 0] + 0.10 * (c.noise(0.17, 1, 33) - 0.5))
        a = mix(a, tile(c, earth), np.maximum(rim, step(0.35, 0.10, c.N[:, 2])))
        return plain(c, a, 1.0, edge="#7d8259", edgy=0.35)
    return skin


def bronze(rings, patina=None, col="#8c6434", light="#c79c50", green="#3f7a68"):
    """An old bell: two tones, raised rings with a bright edge, green only where the rain ran from them. rings: (height, width)."""
    def skin(c):
        z = c.P[:, 2]
        n = c.noise(0.24, 2, 41)
        d = plain(c, mix(tile(c, col), tile(c, light), step(0.42, 0.62, n) * 0.35), 0.5, 0.25, edge="#e0c07c", edgy=0.9)
        for h, w in rings:
            k = step(w, w * 0.75, np.abs(z - h))
            d["col"] = mix(d["col"], tile(c, light), k)
            d["h"] += 0.022 * k
            d["col"] = mix(d["col"], tile(c, "#5b3a1c"), step(w * 0.9, w * 1.05, h - z) * step(w * 1.7, w * 1.4, h - z))
        if patina is not None:
            d["col"] = mix(d["col"], tile(c, green), patina(c))
        return d
    return skin


def pale(old):
    """Bone as the camera likes it: a cool beige, darker to the root, without the yellow that saturation brings out."""
    def f(c):
        d = old(c)
        g = d["col"].mean(1, keepdims=True)
        bony = step(0.36, 0.50, g[:, 0])
        d["col"] = mix(d["col"], np.clip(g * np.array((1.02, 0.96, 0.87), np.float32) * 1.05, 0, 1), np.maximum(bony, step(0.05, 0.12, d["col"][:, 0] - d["col"][:, 1]) * (g[:, 0] > 0.25)))
        return d
    return f


def big_piece(p):
    """Leaves of a part only its largest piece: what a torn edge cut off would float."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    for g in (p.lo, p.hi):
        key = np.unique(np.round(g.v, 5), axis=0, return_inverse=True)[1].ravel()
        f = [np.asarray(x) for x in g.f]
        e = np.array([(key[x[i]], key[x[i - 1]]) for x in f for i in range(len(x))])
        _, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (key.max() + 1,) * 2), False)
        of = np.array([lab[key[x[0]]] for x in f])
        keep = np.flatnonzero(of == np.bincount(of).argmax())
        for name in ("f", "uv", "slot"):
            x = getattr(g, name)
            if x is not None and len(x) == len(f):
                setattr(g, name, [x[i] for i in keep])
    return p


def fang(col="#a59c8a", root="#6c6058"):
    """Claws, tusks, spurs: one pale tone with a short dark root. q.x runs along."""
    def f(c):
        t = c.q[:, 0] / max(float(np.percentile(c.q[:, 0], 98)), 1e-6)
        return plain(c, mix(tile(c, root), tile(c, col), step(0.05, 0.30, t)), 0.7, edge="#d8d0bd", edgy=0.6)
    return f


def paws(m, sizes):
    """swell for hands that stand on the ground: they grow from it, as feet do."""
    was = {b: m.bones[b] for b in sizes}
    for b in sizes:
        (x, y, _), up = was[b]
        m.bones[b] = ((x, y, 0.0), up)
    swell(m, sizes)
    m.bones.update(was)


def lamp(at, r, bone_="bud"):
    """The light: violet above, white below, in three hanging sepals."""
    k = r / 0.08
    at = V(*at)
    p = lathe([(-0.105 * k, 0.0), (-0.075 * k, 0.052 * k), (-0.018 * k, r), (0.04 * k, 0.056 * k), (0.075 * k, 0.0)], 7, 30,
              ember("#fff4ff", "#9a3dff", 1.0, by=lambda c: 0.45 + 0.55 * step(at[2] + 0.07 * k, at[2] - 0.05 * k, c.P[:, 2])), 0.0, "z")
    out = [p.move(*at).on(bone_).set(name="lamp", soft=80, ghost=True)]
    for i in range(3):
        a = TAU * i / 3 + 0.4
        o = V(math.cos(a), math.sin(a), 0) * k
        out.append(spur([at + (0, 0, 0.08 * k), at + o * 0.092 + (0, 0, 0.025 * k), at + o * 0.09 + (0, 0, -0.07 * k), at + o * 0.115 + (0, 0, -0.14 * k)], [0.022 * k, 0.027 * k, 0.018 * k, 0.003], growth(glow=0.4), (4, 3), (14, 24)).on(bone_).set(name="sepal", dens=0.7, ghost=True))
    return out


def bone_face(socket, size=(0.05, 0.03, 0.026), col="#9a9282", shade="#6c6558"):
    """A skull: one pale tone, warmer below, black where the eyes lie. socket: the middle of the left one, or None."""
    def f(c):
        n = c.noise(0.2, 2, 7)
        d = plain(c, mix(tile(c, shade), tile(c, col), step(0.2, 0.6, n + 0.5 * c.N[:, 2])), 0.7, edge="#e6dec9", edgy=0.7)
        if socket is not None:
            dd = np.linalg.norm((np.column_stack([c.P[:, 0], np.abs(c.P[:, 1]), c.P[:, 2]]) - socket) / size, axis=1)
            d["col"] = mix(d["col"], tile(c, "#1a1218"), step(1.20, 0.85, dd))
        return d
    return f


def tight(a, b, r, skin):
    """A string from a to b with points at its ends alone: whatever bones hold them, it stays straight."""
    d = norm(V(*b) - V(*a))
    x = norm(np.cross(d, (0.3, 0.1, 1.0)))
    y = np.cross(d, x)
    ring = [x * math.cos(t) * r + y * math.sin(t) * r for t in np.radians((90, 210, 330))]
    v = [V(*a) + q for q in ring] + [V(*b) + q for q in ring]
    return poly(np.array(v), [(0, 2, 1), (3, 4, 5)] + [(i, (i + 1) % 3, 3 + (i + 1) % 3) for i in range(3)] + [(i, 3 + (i + 1) % 3, 3 + i) for i in range(3)], 0.0, skin, cut=0)


IRON = "#3c3d49"


def iron(col=IRON, rusty=0.35, team=None):
    """Dull plate with few large patches of rust. team(c): where it wears the owner's colour."""
    def f(c):
        n = c.noise(0.34, 2, 9)
        a = mix(tile(c, col), tile(c, "#6a4536"), step(0.72 - 0.25 * rusty, 0.80 - 0.25 * rusty, n))
        d = plain(c, a * (0.92 + 0.2 * c.noise(0.5, 1, 3))[:, None], 0.5, 0.2, edge="#a6a8b6", edgy=0.9)
        if team is not None:
            k = team(c).astype(np.float32)
            d["col"] = mix(d["col"], tile(c, "#a29ca0"), k)
            d["team"] = np.maximum(d["team"], k)
        return d
    return f


def dyed(hem=None, more=None):
    """Cloth or paint in the owner's colour. hem(c): where it is worn to grey; more(c, d): what is drawn on it."""
    def f(c):
        n = c.noise(0.4, 2, 11)
        a = tile(c, "#9a9498") * (0.92 + 0.22 * n)[:, None]
        k = np.zeros(c.n, np.float32) if hem is None else hem(c).astype(np.float32)
        d = plain(c, mix(a, tile(c, "#4c444c"), k), 0.95, edgy=0.2)
        d["team"] = 1 - k
        if more is not None:
            d = more(c, d) or d
        return d
    return f
