"""What the texels look like. A skin is f(c) -> dict(col, rough, metal, h, emit, team, wear, edge); c says where each
texel lies (see bake.Maps). finish() lays light, wear and dirt over all of them alike, which is what holds a unit together.
Colours are sRGB, 0 to 1. h is in cells, and becomes the normal map.
"""
import math

import numpy as np
from scipy import ndimage

from shapes import TAU, norm, rim_distance


def rgb(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    t = np.asarray(t, np.float32)
    if t.ndim == 1:
        t = t[:, None]
    return a + (b - a) * t


# noise lies on a grid; read askew, limbs that stand upright do not show it
_ASKEW = np.linalg.qr(np.random.default_rng(5).normal(size=(3, 3)))[0].astype(np.float32)
_vol = np.random.default_rng(11).random((64, 64, 64)).astype(np.float32)


PAINTED = False    # the painted look (tools/models_painted/): no grain, only broad soft spots


def noise(p, scale, octaves=3, seed=0, stretch=(1, 1, 1)):
    """0 to 1, about 0.5; scale is the size of a spot in cells."""
    if PAINTED:
        x = np.asarray(p, np.float32) / (max(scale, 0.17) * np.array(stretch, np.float32)) + seed * 7.31
        return np.clip((ndimage.map_coordinates(_soft_vol(), x.T, order=3, mode="grid-wrap", prefilter=False) - 0.5) * 1.3 + 0.5, 0, 1)
    out, amp, tot = np.zeros(len(p), np.float32), 1.0, 0.0
    x = np.asarray(p, np.float32) / (scale * np.array(stretch, np.float32)) + seed * 7.31
    for o in range(octaves):
        out += amp * ndimage.map_coordinates(_vol, (x * 2 ** o + o * 3.7).T, order=1, mode="grid-wrap")
        tot += amp
        amp *= 0.5
    return np.clip((out / tot - 0.5) * 1.6 + 0.5, 0, 1)


class Texels:
    """One skin's share of the picture."""

    def __init__(self, m, s, part, slot):
        self.P, self.N, self.q, self.ao, self.sky = m.P[s], m.N[s], m.q[s], m.ao[s], m.sky[s]
        self.F, self.leaf = m.F[s], part.leaf
        self.part, self.n = part, len(s)
        self.out = part.outlines[slot]
        self._rim = None

    def noise(self, scale, octaves=3, seed=0, stretch=(1, 1, 1)):
        return noise(self.P, scale, octaves, seed, stretch)

    def streak(self, scale, length, octaves=2, seed=0):
        """Noise drawn out along the grain, 0 to 1: hair, fibres, bark. scale across, length along, in cells."""
        if (np.abs(self.F).sum(1) > 0.1).mean() < 0.5:     # no flow of its own: along q
            g = self.part.grain
            q = np.column_stack([self.q[:, 1 - g], self.q[:, g] * scale / length, self.P[:, 1] * 0.02])
            return noise(q, scale, octaves, seed)
        n = min(33, max(7, math.ceil(length / scale * 1.6)))      # close enough that no beads show
        x = sum(noise((self.P + self.F * (length * (k / (n - 1) - 0.5))) @ _ASKEW, scale, octaves, seed) for k in range(n)) / n
        lo, hi = np.percentile(x, (2, 98))
        return np.clip((x - lo) / max(hi - lo, 1e-6), 0, 1)

    @property
    def rim(self):
        if self._rim is None:
            self._rim = rim_distance(self.q[:, :2], self.out) if self.out is not None else np.full(self.n, 9, np.float32)
            self._rim[self.q[:, 2] < -0.3] = 9
        return self._rim

    def dots(self, pts, r):
        """How deep in the nearest of some points of q: 1 in the middle, 0 at r."""
        best = np.zeros(self.n, np.float32)
        for p in pts:
            best = np.maximum(best, 1 - np.linalg.norm(self.q[:, :2] - np.array(p, np.float32), axis=1) / r)
        return best


def _full(c, x):
    return np.broadcast_to(np.asarray(x, np.float32), (c.n, 3)).copy() if np.ndim(x) == 1 and len(x) == 3 else x


def plain(c, col, rough=0.6, metal=0.0, wear=0.0, edge=None, **k):
    col = _full(c, rgb(col) if isinstance(col, str) else col)
    f = lambda x: np.full(c.n, x, np.float32) if np.isscalar(x) else np.asarray(x, np.float32)
    d = dict(col=col, rough=f(rough), metal=f(metal), wear=f(wear), h=f(0.0), emit=f(0.0), team=f(0.0),
             edge=_full(c, np.clip(col * 1.35 + 0.1, 0, 1) if edge is None else (rgb(edge) if isinstance(edge, str) else edge)), edgy=f(0.5), dirt=f(1.0), seamy=f(1.0))
    for a, b in k.items():
        d[a] = f(b)
    return d


def lay(a, b, t):
    """Skin b over skin a where t is 1."""
    return {k: mix(a[k], b[k], t) if a[k].ndim > 1 else a[k] + (b[k] - a[k]) * t for k in a}


def _along(loop, inset, every):
    """Points in a row inside an outline."""
    a, b = np.roll(loop, 1, 0), np.roll(loop, -1, 0)
    t = norm(b - a)
    p = loop - np.stack([t[:, 1], -t[:, 0]], 1) * inset
    seg = np.linalg.norm(np.roll(p, -1, 0) - p, axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    n = max(3, round(s[-1] / every))
    q = np.vstack([p, p[:1]])
    at = (np.arange(n) + 0.5) * s[-1] / n
    return [(np.interp(x, s, q[:, 0]), np.interp(x, s, q[:, 1])) for x in at]


def emblem(d, c, at, size, flip=1):
    """The Humans' sign in gold: an arrowhead over a bar."""
    x, y = (c.q[:, 0] - at[0]) / size, (c.q[:, 1] - at[1]) / size * flip
    head = (y < 1 - 1.9 * np.abs(x)) & (y > 0.05 + 0.55 * np.abs(x)) & (np.abs(x) < 0.5)
    shaft = (np.abs(x) < 0.11) & (y <= 0.1) & (y > -0.95)
    bar = (np.abs(y + 0.52) < 0.09) & (np.abs(x) < 0.36)
    k = ((head | shaft | bar) & (c.q[:, 2] > -0.3)).astype(np.float32)
    d = lay(d, gold()(c), k)
    d["h"] += 0.004 * k
    d["team"] *= 1 - k
    return d


# Stuffs. Each gives a skin; the arguments are what differs from place to place.

# Dark and a little warm: pale, blue steel outshone the owner's colour under the game's light.
STEEL, STEEL_PALE, STEEL_DARK, GOLD = "#454348", "#5a544f", "#2d2c32", "#c98d30"


_soft = None


def _soft_vol():
    global _soft
    if _soft is None:
        _soft = ndimage.spline_filter(_vol, order=3, mode="grid-wrap", output=np.float32)
    return _soft


def steel(col=STEEL, trim=0.0, trim_col=GOLD, line=0.0, rivets=None, grooves=None, team=0.0, rough=0.42, more=None, wear=0.5, ribs=None, bolts=0.0):
    if PAINTED:
        trim, line, rivets, bolts, wear = trim * 1.45, 0.0, None, 0.0, 0.0
    """Painted plate. trim: a raised rim so wide; line: an engraved line so far from the edge; rivets: places in q;
    grooves: f(q) -> distance to cut lines; team: where the owner's colour goes, a number or f(c)."""
    def skin(c):
        base = rgb(col) if isinstance(col, str) else col
        n = c.noise(0.16, 3)
        fine = c.noise(0.02, 2, 5)
        t = team(c) if callable(team) else np.full(c.n, float(team), np.float32)
        paint = mix(np.tile(base, (c.n, 1)), np.tile(np.array((0.56, 0.56, 0.57), np.float32), (c.n, 1)), t)
        paint = paint * (0.82 + 0.34 * n + 0.10 * (fine - 0.5))[:, None]
        paint = paint * mix(np.array((1.0, 1.0, 1.0)), np.array((1.03, 0.99, 0.93)), step(0.55, 0.8, c.noise(0.3, 2, 9)))
        d = plain(c, paint, rough + 0.16 * (n - 0.5) + 0.08 * (fine - 0.5), 0.35, wear, edge="#bdb09c" if base.mean() > 0.25 else "#7d7772", edgy=0.55)
        d["team"] = t
        d["metal"] = 0.35 - 0.2 * t
        scratch = step(0.80, 0.86, c.noise(0.05, 1, 21, (0.18, 1.0, 2.2))) * step(0.55, 0.75, c.noise(0.2, 2, 23))
        d["h"] -= 0.0006 * scratch
        d["col"] = mix(d["col"], np.clip(d["col"] * 1.3, 0, 1), scratch * 0.5)
        if ribs is not None:
            r = ribs(c)
            d["h"] += r
        if line:
            g = 1 - step(0.0, 0.0042, np.abs(c.rim - line))
            d["h"] -= 0.004 * g
        if grooves is not None:
            g = 1 - step(0.0008, 0.0042, np.abs(grooves(c.q)))
            d["h"] -= 0.005 * g
        if trim:
            g = gold(trim_col)(c)
            k = 1 - step(trim - 0.002, trim, c.rim)
            d = lay(d, g, k)
            d["h"] += 0.006 * (1 - step(trim - 0.005, trim, c.rim)) - 0.004 * (1 - step(0, 0.005, np.abs(c.rim - trim - 0.004)))
        if bolts and c.out is not None:
            k = c.dots(_along(c.out, max(line, trim) + 0.011, bolts), 0.0062)
            d["h"] += 0.004 * np.sqrt(np.clip(1 - (1 - k) ** 2, 0, 1)) * (k > 0)
            d["h"] -= 0.0012 * (c.dots(_along(c.out, max(line, trim) + 0.011, bolts), 0.0095) > 0) * (k <= 0)
        if rivets is not None:
            k = c.dots(rivets, 0.0105)
            r = np.sqrt(np.clip(1 - (1 - np.clip(k, 0, 1)) ** 2, 0, 1)) * (k > 0)
            d["h"] += 0.006 * r
            ring = c.dots(rivets, 0.016)
            d["h"] -= 0.002 * ((ring > 0) & (k <= 0))
            d["col"] = mix(d["col"], np.tile(rgb("#a7afb9"), (c.n, 1)), (k > 0) * 0.7)
            d["team"] = d["team"] * (k <= 0)
        if more is not None:
            d = more(c, d) or d
        behind = c.q[:, 2] < -0.6 if c.out is not None else np.zeros(c.n, bool)
        if behind.any():
            d = lay(d, plain(c, "#2b2c34", 0.7, 0.2), behind.astype(np.float32))
        return d
    return skin


def gold(col=GOLD, wear=0.35):
    def skin(c):
        n = c.noise(0.08, 3, 3)
        p = mix(np.tile(rgb(col) * 0.74, (c.n, 1)), np.tile(rgb(col) * 1.14, (c.n, 1)), n)
        return plain(c, np.clip(p, 0, 1), 0.36 + 0.2 * n, 0.65, wear, edge="#ffe9a6", edgy=0.85)
    return skin


def raw(col="#6a6f7a", rough=0.34, metal=0.75, wear=0.3, rings=0.0):
    """Bare machined metal; rings: turned lines so far apart along q.x."""
    def skin(c):
        n = c.noise(0.07, 3, 4)
        d = plain(c, np.tile(rgb(col), (c.n, 1)) * (0.8 + 0.4 * n)[:, None], rough + 0.2 * (n - 0.5), metal, wear, edge="#e3e8ec", edgy=0.7)
        if rings:
            d["h"] -= 0.004 * (np.abs((c.q[:, 0] / rings) % 1 - 0.5) > 0.42)
        return d
    return skin


def rubber(col="#24262e", rib=0.022, depth=0.006, axis=0, rough=0.72):
    """The suit under the armour: ribbed along q.x (axis 0) or round (1), quilted with axis 2."""
    def skin(c):
        n = c.noise(0.06, 3, 6)
        d = plain(c, np.tile(rgb(col), (c.n, 1)) * (0.8 + 0.4 * n)[:, None], rough, 0.05, 0.0, edge="#596070", edgy=0.45, dirt=0.6)
        if axis == 2:
            a, b = (c.q[:, 0] + c.q[:, 1]) / rib, (c.q[:, 0] - c.q[:, 1]) / rib
            w = np.minimum(np.abs(np.sin(math.pi * a)), np.abs(np.sin(math.pi * b)))
        else:
            w = np.abs(np.sin(math.pi * c.q[:, axis] / rib))
        r = np.sqrt(np.clip(w, 0, 1))
        d["h"] += depth * r
        d["col"] *= (0.55 + 0.6 * r)[:, None]
        return d
    return skin


def cloth(col="#6b6872", team=0.0, more=None, worn=0.5):
    """Old heavy cloth. No weave: at this size it would only flicker."""
    def skin(c):
        n = c.noise(0.14, 4, 8)
        t = team(c) if callable(team) else np.full(c.n, float(team), np.float32)
        a = np.tile(rgb(col), (c.n, 1))
        a = mix(a, np.tile(np.array((0.55, 0.54, 0.55), np.float32), (c.n, 1)), t)
        a *= (0.78 + 0.44 * n)[:, None]
        d = plain(c, a, 0.88, 0.0, 0.0, edgy=0.0 if PAINTED else 0.5, dirt=1.2)
        d["team"] = t
        d["h"] += 0.0009 * (c.noise(0.012, 2, 52) - 0.5)
        # long soft streaks, as old cloth has
        d["col"] *= (0.86 + 0.28 * noise(np.column_stack([c.q[:, 0], c.q[:, 1] * 0.12, c.q[:, 2]]), 0.022, 3, 51))[:, None]
        fray = step(0.62, 0.8, c.noise(0.05, 3, 31, (0.4, 0.4, 2.0)))
        d["col"] = mix(d["col"], d["col"] * 1.22 + 0.02, fray * worn)
        if more is not None:
            d = more(c, d) or d
        return d
    return skin


def leather(col="#7a4a2a", stitch=None, rough=0.55, team=0.0, line=0.0):
    stitch = None if PAINTED else stitch
    """stitch: half the width of the strap; seams run near both edges of q.y."""
    def skin(c):
        n = c.noise(0.09, 4, 12)
        g = c.noise(0.012, 2, 13)
        a = np.tile(rgb(col), (c.n, 1)) * (0.68 + 0.6 * n)[:, None]
        a = mix(a, a * np.array((1.12, 0.95, 0.8)), c.noise(0.2, 2, 14))
        d = plain(c, a, rough + 0.2 * (g - 0.5), 0.0, 0.25, edge=np.clip(rgb(col) * 1.7 + 0.06, 0, 1), edgy=0.5, seamy=0.6)
        d["h"] += 0.0016 * g - 0.0005 * step(0.7, 0.85, c.noise(0.045, 2, 15, (0.4, 1, 1)))
        if team:
            d["team"][:] = team
        if stitch:
            e = np.abs(np.abs(c.q[:, 1]) - stitch + 0.008)
            s = (1 - step(0.0008, 0.0024, e)) * (np.sin(c.q[:, 0] * math.pi / 0.0095) > -0.35)
            d["h"] += 0.0018 * s - 0.002 * (1 - step(0.002, 0.005, e)) * (s < 0.5)
            d["col"] = mix(d["col"], np.tile(rgb("#d9b98a"), (c.n, 1)), s * 0.8)
        return d
    return skin


def light(core="#f2ffff", rim="#26bfe8", heat=1.0, by=None):
    """What shines by itself: by(c) -> 1 in the core, 0 at the rim."""
    def skin(c):
        k = by(c) if by is not None else np.clip(c.ao * 1.3 - 0.2, 0, 1)
        d = plain(c, mix(np.tile(rgb(rim), (c.n, 1)), np.tile(rgb(core), (c.n, 1)), k), 0.4, 0.0, 0.0, edgy=0.0, dirt=0.0)
        d["emit"][:] = heat
        return d
    return skin


# What grows

def _two(c, a, b, t):
    return mix(np.tile(rgb(a), (c.n, 1)), np.tile(rgb(b), (c.n, 1)), t)


def _below(c, below, how=0.55):
    """Bellies are paler: 1 where a face looks down."""
    return 0.0 if below is None else step(0.1, -0.7, c.N[:, 2]) * how


def hide(col="#6b5a55", dark=None, below=None, size=0.05, depth=0.0035, pores=0.0016, rough=0.72, veins=0.0, spots=0.0, spot_col="#3b2f2e", more=None):
    """Bare skin: folds as large as `size`, pores, a paler belly (below: a colour), veins and spots from 0 to 1."""
    def skin(c):
        n, w = c.noise(0.22, 3, 81), np.abs(c.noise(size, 3, 82) - 0.5) * 2
        fold = step(0.0, 0.32, w)
        a = _two(c, dark or _darker(col), col, np.clip(0.55 + 0.22 * fold + 0.9 * (n - 0.4), 0, 1))
        if below is not None:
            a = mix(a, np.tile(rgb(below), (c.n, 1)) * (0.8 + 0.3 * n)[:, None], _below(c, below, 0.75))
        if spots:
            a = mix(a, np.tile(rgb(spot_col), (c.n, 1)), step(0.62, 0.68, c.noise(0.07, 2, 83)) * spots)
        d = plain(c, a, rough + 0.12 * (n - 0.5), 0.0, 0.0, edgy=0.25, dirt=0.8, seamy=0.3)
        p = c.noise(0.011, 2, 84)
        d["h"] += depth * fold - pores * step(0.55, 0.8, p)
        if veins:
            v = 1 - step(0.02, 0.09, np.abs(c.noise(0.12, 2, 85) - 0.5))
            d["h"] += 0.004 * v * veins
            d["col"] = mix(d["col"], d["col"] * np.array((0.75, 0.62, 0.85), np.float32), v * veins)
        return (more(c, d) or d) if more else d
    return skin


def fur(col="#6f6058", tip="#a8968a", root="#332a2a", below=None, length=0.055, fine=0.008, depth=0.006, patch=None, team=0.0, more=None):
    """Hair along the grain, in clumps: dark at the root, light at the tip. patch: f(c) -> 0 to 1 where another colour
    lies, with patch_col; team: 1 for a mane in the owner's colour."""
    def skin(c):
        clump = c.streak(fine * 3.4, length * 1.3, 2, 91)
        hair = c.streak(fine, length, 2, 92)
        n = c.noise(0.25, 3, 93)
        t = np.clip(0.55 * clump + 0.45 * hair, 0, 1)
        a = _two(c, root, col, 0.35 + 0.65 * step(0.05, 0.6, t))
        a = mix(a, np.tile(rgb(tip), (c.n, 1)), step(0.5, 1.0, t) * 0.4)
        a *= (0.72 + 0.56 * n)[:, None]
        if below is not None:
            a = mix(a, np.tile(rgb(below), (c.n, 1)) * (0.62 + 0.55 * t)[:, None], _below(c, below, 0.85))
        k = team(c) if callable(team) else np.full(c.n, float(team), np.float32)
        a = mix(a, np.tile(np.array((0.72, 0.70, 0.72), np.float32), (c.n, 1)) * (0.48 + 0.5 * t)[:, None], k)
        d = plain(c, a, 0.86, 0.0, 0.0, edgy=0.18, dirt=0.7, seamy=0.3)
        d["h"] += depth * (0.6 * clump + 0.4 * hair)
        d["team"] = k
        return (more(c, d) or d) if more else d
    return skin


def bone(col="#cfc0a0", old="#7d674c", cracks=0.6, rough=0.55, team=0.0, glossy=0.0):
    """Bone, tooth, tusk, antler: fine lines along it, darker and browner in hollows and at the root of a horn."""
    def skin(c):
        g = c.streak(0.012, 0.16, 2, 101)
        n = c.noise(0.12, 3, 102)
        a = _two(c, old, col, np.clip(0.35 + 0.5 * n + 0.35 * (g - 0.5) + 0.35 * (c.ao - 0.6), 0, 1))
        d = plain(c, a, rough - 0.2 * glossy + 0.15 * (n - 0.5), 0.0, 0.5, edge=np.clip(rgb(col) * 1.18 + 0.05, 0, 1), edgy=0.55, dirt=1.1, seamy=0.45)
        k = step(0.86, 0.93, c.streak(0.02, 0.22, 1, 103)) * cracks
        d["h"] += 0.0022 * (g - 0.5) - 0.004 * k
        d["col"] *= (1 - 0.5 * k)[:, None]
        if team:
            d["team"][:] = team
        return d
    return skin


def shell(col="#a88a5e", dark="#5b452f", rings=0.03, gloss=0.35, trim=None, team=0.0, more=None):
    """Carapace, scales, beetle: grown from the middle outward in rings, on plates round their outline; worn pale at the rim."""
    def skin(c):
        n = c.noise(0.14, 3, 111)
        away = c.rim if c.out is not None else c.q[:, 0]
        away = np.where(away > 5, 0, away)
        g = np.sin((away + 0.05 * n + 0.012 * c.noise(0.04, 2, 113)) * TAU / rings) * step(0.25, 0.7, c.noise(0.16, 2, 114))
        a = _two(c, dark, col, np.clip(0.55 + 0.7 * (n - 0.5) + 0.07 * g + (0.5 * step(0.09, 0.0, away) - 0.1 if c.out is not None else 0), 0, 1))
        k = team(c) if callable(team) else np.full(c.n, float(team), np.float32)
        a = mix(a, np.tile(np.array((0.7, 0.68, 0.7), np.float32), (c.n, 1)) * (0.72 + 0.4 * n + 0.05 * g)[:, None], k)
        d = plain(c, a, 0.7 - 0.4 * gloss + 0.2 * (n - 0.5), 0.0, 0.6, seamy=0.35, edge=np.clip(rgb(col) * 1.35 + 0.06, 0, 1), edgy=0.5)
        nick = step(0.80, 0.86, c.noise(0.035, 2, 112, (0.35, 1, 2)))
        d["h"] += 0.0009 * g - 0.002 * nick + 0.003 * n
        d["col"] *= (1 - 0.25 * nick)[:, None]
        d["team"] = k
        return (more(c, d) or d) if more else d
    return skin


def bark(col="#7a5638", dark="#33221a", size=0.035, depth=0.014, moss=0.0, moss_col="#66803a", glow=None, more=None):
    """Plates of bark along the grain with deep cracks between; moss from 0 to 1 on what looks up; glow: light in the cracks."""
    def skin(c):
        r = c.streak(size, size * 7, 1, 121)
        crack = np.abs(r - 0.5) * 2
        plate = step(0.04, 0.42, crack)
        n = c.noise(0.2, 3, 122)
        fine = c.streak(0.008, 0.08, 2, 123)
        a = _two(c, dark, col, np.clip(0.18 + 0.82 * plate * (0.55 + 0.6 * n) + 0.2 * (fine - 0.5), 0, 1))
        d = plain(c, a, 0.9, 0.0, 0.0, edgy=0.4, dirt=0.8, seamy=0.3)
        d["h"] += depth * plate + 0.0025 * fine
        if glow is not None:
            k = step(0.09, 0.0, crack) * step(0.45, 0.7, n)
            d = lay(d, light(glow[0], glow[1], 0.9, by=lambda c: step(0.06, 0.0, crack))(c), k)
        if moss:
            k = step(0.35, 0.8, c.N[:, 2] + 0.9 * (c.noise(0.09, 3, 124) - 0.5)) * moss
            d = lay(d, moss_(moss_col)(c), k)
        return (more(c, d) or d) if more else d
    return skin


def moss_(col="#66803a"):
    def skin(c):
        n, f = c.noise(0.1, 3, 131), c.noise(0.014, 2, 132)
        d = plain(c, _two(c, _darker(col), col, np.clip(0.2 + 0.5 * f + 0.6 * n - 0.1, 0, 1)), 0.95, 0.0, 0.0, edgy=0.3, dirt=0.4)
        d["h"] += 0.008 * n + 0.004 * f
        return d
    return skin


def foliage(col="#4f8a42", tip="#a5c65a", rib="#cfe08f", dark="#24472c", veins=7, team=0.0, gloss=0.4):
    """For soft.leaf: a midrib, side veins, a lighter rim and tip, the underside dull. Also petals (foliage as `petal`)."""
    def skin(c):
        L, W = c.leaf or (0.3, 0.15)
        x, y = np.abs(c.q[:, 0]) / (W * 0.5), np.clip(c.q[:, 1] / L, 0, 1)
        n = c.noise(0.05, 3, 141)
        a = _two(c, dark, col, np.clip(0.3 + 0.7 * step(0.0, 0.35, y) + 0.35 * (n - 0.5), 0, 1))
        a = mix(a, np.tile(rgb(tip), (c.n, 1)), np.clip(step(0.55, 1.05, y) * 0.8 + step(0.6, 1.1, x) * 0.35, 0, 1))
        k = team(c) if callable(team) else np.full(c.n, float(team), np.float32)
        a = mix(a, np.tile(np.array((0.72, 0.70, 0.72), np.float32), (c.n, 1)) * (0.62 + 0.5 * y)[:, None], k)
        mid = 1 - step(0.025, 0.07, x)
        side = (1 - step(0.02, 0.12, np.abs(((y - 0.32 * x) * veins) % 1 - 0.5) * 2)) * step(0.05, 0.2, x) * step(1.0, 0.7, x)
        d = plain(c, a, 0.75 - 0.35 * gloss, 0.0, 0.0, edgy=0.35, dirt=0.35, seamy=0.15)
        d["team"] = k * (1 - 0.6 * mid)
        d["col"] = mix(d["col"], np.tile(rgb(rib), (c.n, 1)), np.clip(mid * 0.8 + side * 0.35, 0, 1))
        d["h"] += 0.0025 * mid + 0.0009 * side
        under = c.q[:, 2] < -0.5
        d["col"] = np.where(under[:, None], d["col"] * 0.72 + 0.05, d["col"])
        return d
    return skin


def petal(col="#d06a94", tip="#f6c3d2", heart="#7a2752", team=0.0):
    return foliage(col, tip, tip, heart, 11, team, 0.15)


def flesh(col="#7c8a5a", dark="#3c4630", sore="#8c3a34", rot=0.5, wet=0.5, more=None):
    """The Blight's: sick skin with folds, open sores (rot 0 to 1), wet in the hollows."""
    base = hide(col, dark, None, 0.045, 0.006, 0.002, 0.7, veins=0.7)

    def skin(c):
        d = base(c)
        n = c.noise(0.09, 3, 151)
        k = step(0.74 - 0.25 * rot, 0.80 - 0.25 * rot, n)
        lip = k * (1 - step(0.80 - 0.25 * rot, 0.86 - 0.25 * rot, n))
        raw_ = plain(c, _two(c, "#3d1216", sore, c.noise(0.03, 3, 152)), 0.7 - 0.35 * wet, 0.0, 0.0, edgy=0.4, seamy=0.5)
        d = lay(d, raw_, k)
        d["h"] += -0.006 * k + 0.004 * lip
        d["rough"] -= 0.3 * wet * step(0.6, 0.3, c.ao)
        return (more(c, d) or d) if more else d
    return skin


def wound(at, bone_r=0.017):
    """A severed limb: dark red, wet, with an end of bone at a place (or beyond it). For where nobody looks until it is torn off."""
    at = np.asarray(at, np.float32)
    def skin(c):
        n = c.noise(0.02, 3, 91)
        d = plain(c, mix(np.tile(rgb("#3a0b0d"), (c.n, 1)), np.tile(rgb("#7a1a18"), (c.n, 1)), n), 0.35, 0.0, 0.0, edgy=0.2, dirt=0.3)
        k = step(bone_r * 1.15, bone_r * 0.85, np.linalg.norm(c.P - at, axis=1))
        d["col"] = mix(d["col"], np.tile(rgb("#b3a182"), (c.n, 1)), k)
        d["h"] += 0.004 * (n - 0.5) + 0.003 * k
        return d
    return skin


def torn(radius):
    """Torn metal round a hole, still glowing: on a disc in its own q (along, round, how far out)."""
    def skin(c):
        r = c.q[:, 2]
        n = c.noise(0.05, 3, 92)
        edge = r / radius + 0.45 * (n - 0.5) + 0.05 * np.sin(np.arctan2(c.P[:, 1], c.P[:, 0] + 0.1) * 11)
        hot = np.exp(-((edge - 0.74) / 0.085) ** 2)
        d = plain(c, np.tile(rgb("#171314"), (c.n, 1)) * (0.6 + 0.8 * n)[:, None], 0.8, 0.2, 0.0, dirt=0.5)
        glow = light("#ffa63a", "#d92c04", 0.75, by=lambda c: np.clip(hot * 1.4 - 0.6, 0, 1))(c)
        return lay(d, glow, hot)
    return skin


def _darker(col, k=0.5):
    r = rgb(col) * k
    return "#%02x%02x%02x" % tuple(int(x * 255) for x in r)


def ink(col="#0c0d13", rough=0.8):
    return lambda c: plain(c, col, rough, 0.0, 0.0, edgy=0.1, dirt=0.2)


# Laying it all together

def _nb(m, x, dy, dx, idx):
    """The value one texel further, and whether there is one on the same patch."""
    y, xx = m.at // m.size + dy, m.at % m.size + dx
    ok = (y >= 0) & (y < m.size) & (xx >= 0) & (xx < m.size)
    j = idx[np.clip(y, 0, m.size - 1) * m.size + np.clip(xx, 0, m.size - 1)]
    ok &= j >= 0
    j = np.where(ok, j, np.arange(len(m.at)))
    ok &= m.part[j] == m.part
    return j, ok


def _slopes(m, idx):
    """For both ways over the picture: the next and the last texel, and the step between their places."""
    out = []
    cell = np.median(np.linalg.norm(m.P[1:] - m.P[:-1], axis=1))
    for dy, dx in ((0, 1), (1, 0)):
        a, oka = _nb(m, None, dy, dx, idx)
        b, okb = _nb(m, None, -dy, -dx, idx)
        me = np.arange(len(m.at))
        a = np.where(oka & (np.linalg.norm(m.P[a] - m.P, axis=1) < cell * 5), a, me)
        b = np.where(okb & (np.linalg.norm(m.P[b] - m.P, axis=1) < cell * 5), b, me)
        d = m.P[a] - m.P[b]
        out.append((a, b, d, np.maximum((d * d).sum(1), 1e-12), a != b))
    return out


def finish(low, m, top, floor=0.0):
    """All skins, then light and wear. Gives the three pictures at half the baked size:
    colour + team, normal, and (shade, rough, metal or light that comes through, light)."""
    n = len(m.at)
    keys = dict(col=3, edge=3, rough=1, metal=1, wear=1, h=1, emit=1, team=1, edgy=1, dirt=1, seamy=1)
    a = {k: np.zeros((n, 3) if w == 3 else n, np.float32) for k, w in keys.items()}
    for k, p in enumerate(low.base):
        mine = m.part == k
        for s, skin in enumerate(p.skins):
            at = np.flatnonzero(mine & (m.slot == s))
            if len(at):
                d = skin(Texels(m, at, p, s))
                for key in keys:
                    a[key][at] = d[key]
                a["col"][at] *= p.shade
    idx = np.full(m.size * m.size, -1, np.int64)
    idx[m.at] = np.arange(n)
    ways = _slopes(m, idx)
    # height into the normal
    g = np.zeros((n, 3), np.float32)
    for i, j, d, dd, ok in ways:
        g += ((a["h"][i] - a["h"][j]) / dd * ok)[:, None] * d
    m.Nd = norm(m.N - g)
    # bent outward (edges) or inward (seams), in 1 / cells
    bend = np.zeros(n, np.float32)
    for i, j, d, dd, ok in ways:
        bend += ((m.Nd[i] - m.Nd[j]) * d).sum(1) / dd * ok
    fine = _blur(m, np.clip(bend, -260, 260), 1.0)
    wide = _blur(m, np.clip(bend, -160, 160), 5.0)
    edge = step(14, 90, fine) * 0.85 + step(6, 34, wide) * 0.4
    seam = step(10, 90, -fine) * 0.8 + step(6, 40, -wide) * 0.5
    shine = a["emit"] > 0.02
    grain = noise(m.P, 0.05, 3, 41)
    big = noise(m.P, 0.22, 3, 42)
    col = a["col"]
    # paint goes where things are knocked: on edges that stand out into the open, most where the part is used (Part.use)
    use = np.ones(n, np.float32)
    for k, p in enumerate(low.base):
        at = m.part == k
        if at.any():
            use[at] = p.use(m.P[at]) if callable(p.use) else p.use
    # the ends of the body suffer: far from its axis, low down, in front
    out_ = np.linalg.norm(m.P[:, :2], axis=1)
    out_ = out_ / max(np.percentile(out_, 95), 1e-6)
    open_ = step(0.45, 0.95, m.ao) * (0.25 + 0.75 * step(0.3, 0.95, out_ + 0.25 * m.N[:, 0]))
    spot = step(0.35, 0.75, noise(m.P, 0.4, 2, 45))        # and some places more than others
    knock = np.clip(use * open_ * (0.25 + 1.1 * spot), 0, 1.6)
    rub = np.clip(edge, 0, 1) * step(0.40, 0.62, grain * 0.6 + big * 0.4 + 0.12 * knock) * a["wear"] * knock
    col = mix(col, a["edge"], np.clip(rub * 1.1, 0, 0.9))
    a["team"] *= 1 - np.clip(rub * 1.1, 0, 0.85)
    a["rough"] -= 0.12 * rub
    a["metal"] = np.clip(a["metal"] + 0.4 * rub * (a["metal"] > 0.05), 0, 1)
    # painted light: from above, cool in the shade
    sky = np.clip(m.sky / np.percentile(m.sky, 97), 0, 1.05)
    up = 0.5 + 0.5 * m.Nd[:, 2]
    high = np.clip((m.P[:, 2] - floor) / (top - floor), 0, 1)
    lit = (0.36 + 0.58 * sky + 0.24 * up ** 1.5) * (0.60 + 0.40 * step(0.05, 0.75, m.ao)) * (0.80 + 0.26 * high)
    tint = mix(np.array((0.80, 0.86, 1.10), np.float32), np.array((1.05, 1.01, 0.94), np.float32), step(0.25, 0.95, lit))
    col = col * lit[:, None] * tint
    col = mix(col, np.clip(a["edge"] * (0.45 + 0.6 * lit)[:, None], 0, 1), np.clip(edge, 0, 1) * a["edgy"] * 0.8)
    col = mix(col, col * np.array((0.34, 0.32, 0.36), np.float32), np.clip(seam, 0, 1) * 0.85 * a["seamy"])
    # dirt: in corners, and dust from the ground up
    grime = np.clip(step(0.75, 0.25, m.ao) * (0.35 + 0.8 * big) + 0.0, 0, 1) * a["dirt"] * 0.42
    col = mix(col, np.tile(rgb("#1c1815"), (n, 1)), np.clip(grime, 0, 0.7))
    # rain has run down what stands upright
    runs = step(0.52, 0.78, noise(m.P, 0.014, 2, 43, (1, 1, 14))) * step(0.75, 0.3, np.abs(m.Nd[:, 2])) * (0.3 + 0.7 * big) * a["dirt"] * 0.30
    col = mix(col, np.tile(rgb("#211b17"), (n, 1)), np.clip(runs, 0, 0.5))
    # and the paint has chipped here and there
    chip = step(0.71, 0.73, noise(m.P, 0.016, 2, 44)) * step(0.55, 0.8, big * 0.7 + 0.5 * np.clip(_blur(m, edge, 9.0) * 2.0, 0, 1)) * (a["wear"] > 0.45) * np.clip(knock * 1.3, 0, 1)
    col = mix(col, a["edge"] * lit[:, None] * 0.55, chip * 0.75)
    a["team"] *= 1 - 0.8 * chip
    dust = step(0.34, 0.0, high + 0.25 * (big - 0.5)) * a["dirt"] * 0.38 * (0.5 + 0.5 * grain)
    col = mix(col, np.tile(rgb("#6e5a48") * 0.72, (n, 1)), np.clip(dust, 0, 0.6))
    a["rough"] += 0.25 * np.clip(grime + dust, 0, 1)
    col = np.where(shine[:, None], a["col"], col)
    # tangent space
    T, N0 = m.T0, m.N0
    B = np.cross(N0, T) * m.sign[:, None]
    k = np.stack([(m.Nd * T).sum(1), (m.Nd * B).sum(1), (m.Nd * N0).sum(1)], 1)
    k = norm(np.maximum(k, (-1, -1, 0.05)))
    thru = np.zeros(n, np.float32)
    for i, p in enumerate(low.base):
        if p.through:
            thru[m.part == i] = p.through
    ao = np.clip(0.25 + 0.75 * m.ao, 0, 1) * (1 - 0.35 * np.clip(seam, 0, 1) * a["seamy"])
    one = _picture(m, np.column_stack([np.clip(col, 0, 1), np.clip(a["team"], 0, 1)]))
    two = _picture(m, k * 0.5 + 0.5)
    three = _picture(m, np.column_stack([ao, np.clip(a["rough"], 0.08, 1), 0.5 + 0.5 * np.clip(a["metal"], 0, 1) - 0.5 * np.clip(thru, 0, 1), np.clip(a["emit"], 0, 1)]))
    return one, two, three


def _blur(m, x, sigma):
    g, w = np.zeros(m.size * m.size, np.float32), np.zeros(m.size * m.size, np.float32)
    g[m.at], w[m.at] = x, 1
    g, w = (ndimage.gaussian_filter(y.reshape(m.size, m.size), sigma).ravel()[m.at] for y in (g, w))
    return g / np.maximum(w, 1e-4)


def _picture(m, x):
    """Halved, with the patches' edges drawn out over the gaps."""
    s, k = m.size, x.shape[1]
    g, w = np.zeros((s * s, k), np.float32), np.zeros(s * s, np.float32)
    g[m.at], w[m.at] = x, 1
    g, w = g.reshape(s // 2, 2, s // 2, 2, k).sum((1, 3)), w.reshape(s // 2, 2, s // 2, 2).sum((1, 3))
    have = w > 0
    g = g / np.maximum(w, 1)[..., None]
    _, near = ndimage.distance_transform_edt(~have, return_indices=True)
    return (np.clip(g[near[0], near[1]], 0, 1) * 255 + 0.5).astype(np.uint8)
