"""The painted look (docs/painted.md): the HD units' scripts with fewer, larger shapes, and light painted into their colour.
A unit here takes its HD self unbuilt (take), leaves small things out (without), makes others bigger (swell) and builds."""
import importlib
import importlib.util
import os

import numpy as np
from scipy.spatial import cKDTree

import model
import paint
from paint import _blur, _picture, _slopes, mix, rgb, step
from shapes import norm

HERE = os.path.dirname(os.path.abspath(__file__))
TONES = [0.22, 0.82]     # the darkest and the brightest a base colour may be


def on():
    paint.PAINTED = True
    model.Model.finish = staticmethod(finish)


def find(name):
    """tools/models_painted/<name>.py, under a name of its own: its HD self keeps the plain one."""
    spec = importlib.util.spec_from_file_location("painted_" + name, os.path.join(HERE, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return getattr(mod, name)


def take(name):
    """The HD unit with all its parts, bones and clips, before it is baked."""
    got = []
    build = model.Model.build
    model.Model.build = lambda self, *a, **k: got.append(self)
    try:
        out = getattr(importlib.import_module(name), name)()
    finally:
        model.Model.build = build
    return got[0] if got else out


def without(m, *names):
    """Leaves parts out. A twin whose pattern goes with them takes over the pattern."""
    gone = [p for p in m.parts if p.name in names]
    m.parts = [p for p in m.parts if p.name not in names]
    for p in m.parts:
        assert p.twin is None or p.twin not in gone, p.name
    return m


def _weights(p, v):
    if isinstance(p.bone, str):
        return {p.bone: np.ones(len(v))}
    return {k: np.broadcast_to(w, len(v)) for k, w in p.bone(v).items()}


def swell(m, sizes):
    """Makes what hangs on bones bigger, soft over the joints: {bone: how much} or {bone: (how much, bone it grows from)}."""
    rest = {k: np.array(at, float) for k, (at, _) in m.bones.items()}
    how = {b: (s, b) if np.isscalar(s) else s for b, s in sizes.items()}
    for b in rest:
        if b.startswith("foot"):
            rest[b] = rest[b] * (1, 1, 0)      # feet stay on the ground

    def moved(p, v):
        out = v.copy()
        W = _weights(p, v)
        for b, (k, root) in how.items():
            if b in W:
                out += np.asarray(W[b])[:, None] * (k - 1) * (v - rest[root])
        return out
    for p in m.parts:
        if isinstance(p.bone, str):
            if p.bone in how:
                p.warp(lambda v: moved(p, v))
            continue
        W = {k: np.array(w) for k, w in _weights(p, p.lo.v).items()}
        p.warp(lambda v: moved(p, v))
        tree = cKDTree(p.lo.v)
        p.bone = lambda v, W=W, tree=tree: (lambda i: {k: w[i] for k, w in W.items()})(tree.query(v)[1])
    for b, (k, root) in how.items():
        if b != root:
            m.bones[b] = (tuple(float(x) for x in rest[root] + (rest[b] - rest[root]) * k), m.bones[b][1])
    return m


def grow(m, sizes):
    """Makes parts bigger about their own middle: {name: k or (x, y, z)}."""
    for p in m.parts:
        if p.name in sizes:
            k = sizes[p.name]
            c = (p.lo.v.min(0) + p.lo.v.max(0)) / 2
            p.move(*-c).scale(*((k,) if np.isscalar(k) else k)).move(*c)
    return m


def hair(col, tip=1.35, root=0.55, team=0.0, vary=0.16):
    """For big locks (beasts_kit.lock) and blades: dark at the root, one clean step to the body, a light point, each blade a tone
    of its own. q = (the blade's number, across -1 .. 1, root 0 to tip 1)."""
    def skin(c):
        a = col(c.P) if callable(col) else np.tile(rgb(col) if isinstance(col, str) else np.asarray(col, np.float32), (c.n, 1))
        a = mix(a, np.tile(np.array((0.58, 0.57, 0.59), np.float32), (c.n, 1)), np.full(c.n, team, np.float32))
        s, x = c.q[:, 2], c.q[:, 1]
        t = s + 0.10 * (1 - np.abs(x)) - 0.05
        k = root + (1 - root) * step(0.16, 0.30, t) + (tip - 1) * step(0.66, 0.80, t)
        k = k * (1 + vary * (c.q[:, 0] - 0.5)) * (1 - 0.16 * step(0.10, 0.0, np.abs(x)))        # a parting down the middle
        d = paint.plain(c, np.clip(a * k[:, None], 0, 1), 0.9, 0.0, 0.0, edgy=0.35)
        d["team"][:] = team
        return d
    return skin


def blades(rows, skin, name, thick=0.34, bow=0.03, lo=(4, 5), root=0.8):
    """Hair, mane, ruff, quills, feathers: few broad pointed blades that lie over each other like tiles, in place of many thin
    ones. Melted into one shape they look like bubble gum. rows: (root, way, length, width, where the flat side looks, bone);
    a root with y above 0 stands on both sides."""
    from beasts_kit import lock
    from shapes import both
    out = []
    for i, (p, d, l, w, o, bone) in enumerate(rows):
        p, d, o = np.array(p, float), norm(np.array(d, float)[None])[0], norm(np.array(o, float)[None])[0]
        q = lock([p - d * 0.04 - o * 0.02, p + d * l * 0.35 + o * bow * 1.1, p + d * l * 0.70 + o * bow, p + d * l], w, o, thick, skin, lo, strands=2, seed=i, root=root).on(bone).set(name=name)
        out += [q] if p[1] == 0 else both(q)
    return out


def _hand(P, size, seed):
    """Where a brush wavers."""
    was, paint.PAINTED = paint.PAINTED, True
    try:
        return paint.noise(P, size, 1, seed) - 0.5
    finally:
        paint.PAINTED = was


def finish(low, m, top, floor=0.0):
    """Skins, and of the light only what does not turn with the unit: soft hollows, edge strokes, calm feet. Sun and shade are the
    map's (view/shaders3d/painted_light.gdshaderinc). Gives (colour + team, the larger forms as normals, hollows + metal + thin + light)."""
    n = len(m.at)
    keys = dict(col=3, edge=3, metal=1, h=1, emit=1, team=1, edgy=1, seamy=1)
    a = {k: np.zeros((n, 3) if w == 3 else n, np.float32) for k, w in keys.items()}
    for k, p in enumerate(low.base):
        mine = m.part == k
        for s, skin in enumerate(p.skins):
            at = np.flatnonzero(mine & (m.slot == s))
            if len(at):
                d = skin(paint.Texels(m, at, p, s))
                for key in keys:
                    a[key][at] = d[key]
    idx = np.full(m.size * m.size, -1, np.int64)
    idx[m.at] = np.arange(n)
    ways = _slopes(m, idx)
    g = np.zeros((n, 3), np.float32)
    for i, j, d, dd, ok in ways:
        g += ((a["h"][i] - a["h"][j]) / dd * ok)[:, None] * d
    N = norm(m.N - 0.8 * g)
    bend = np.zeros(n, np.float32)
    for i, j, d, dd, ok in ways:
        bend += ((N[i] - N[j]) * d).sum(1) / dd * ok
    bend = np.clip(bend, -200, 200)
    k = m.size / 2048
    fine, wide = _blur(m, bend, 2.2 * k), _blur(m, bend, 6.0 * k)
    edge = np.clip(step(9, 34, fine) * 0.9 + step(6, 22, wide) * 0.5, 0, 1)
    seam = np.clip(step(9, 40, -fine) * 0.8 + step(5, 24, -wide) * 0.6, 0, 1)
    S = norm(np.stack([_blur(m, N[:, i], 6.0 * k) for i in range(3)], 1))      # the forms, without what lies on them
    ao, sky = _blur(m, m.ao, 4.0 * k), _blur(m, np.clip(m.sky / np.percentile(m.sky, 97), 0, 1.05), 5.0 * k)
    high = np.clip((m.P[:, 2] - floor) / (top - floor), 0, 1)
    hand = _hand(m.P, 0.20, 5) * 0.20 + _hand(m.P, 0.45, 6) * 0.14
    team = np.clip(a["team"], 0, 1)
    col = a["col"] * 1.06
    grey = col.mean(1, keepdims=True)
    col = np.clip(grey + (col - grey) * 1.25, 0.0, 1)
    # no base colour is black, none is white: into 0.22 .. 0.82, the brightness alone
    v = np.maximum(col.max(1, keepdims=True), 1e-3)
    v2 = TONES[0] + np.clip(v, 0, 1) * (TONES[1] - TONES[0])
    col = col * (v2 / v) * (1 - 0.35 * step(0.16, 0.0, v[:, 0]))[:, None] + np.array((0.055, 0.052, 0.075), np.float32) * (TONES[0] / 0.22) * step(0.16, 0.0, v[:, 0])[:, None]
    # broad strokes a little lighter and darker, and deep places in a deeper tone of the same colour
    out = col * (1.0 + 0.55 * hand)[:, None]
    hollow = np.clip(0.55 * step(0.15, 0.85, ao) + 0.45 * sky + 0.5 * hand, 0, 1)
    out = mix(out * np.array((0.74, 0.70, 0.80), np.float32), out, step(0.12, 0.52, hollow))
    bright = np.clip(a["edge"] * 0.35 + col * 0.95 + 0.07, 0, 0.86)
    out = mix(out, bright, edge * np.clip(0.10 + 1.2 * a["edgy"], 0, 1) * (0.25 + 0.60 * step(0.1, 0.5, high)))
    out = mix(out, out * np.array((0.58, 0.54, 0.66), np.float32), seam * a["seamy"] * 0.75)
    low_ = step(0.55, 0.0, high)
    g2 = out.mean(1, keepdims=True)
    out = mix(out, (g2 + (out - g2) * 0.78) * np.array((0.76, 0.76, 0.84), np.float32), low_ * 0.8)
    shine = a["emit"] > 0.02
    out = np.where(shine[:, None], a["col"], out)
    thru = np.zeros(n, np.float32)
    for i, p in enumerate(low.base):
        if p.through:
            thru[m.part == i] = p.through
    T, N0 = m.T0, m.N0
    B = np.cross(N0, T) * m.sign[:, None]
    t = np.stack([(S * T).sum(1), (S * B).sum(1), (S * N0).sum(1)], 1)
    t = norm(np.maximum(t, (-1, -1, 0.25)) * (0.9, 0.9, 1.0))
    one = _picture(m, np.column_stack([np.clip(out, 0, 1), team]))
    two = _picture(m, t * 0.5 + 0.5)
    three = _picture(m, np.column_stack([hollow, np.clip(a["metal"] * 1.8, 0, 1), 0.5 - 0.5 * np.clip(thru, 0, 1), np.clip(a["emit"], 0, 1)]))
    h = two.shape[0]
    two = two.reshape(h // 2, 2, h // 2, 2, -1).mean((1, 3)).astype(np.uint8)
    return one, two, three
