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


SHADE, WARM, COOL = np.array((0.47, 0.44, 0.66), np.float32), np.array((1.20, 1.12, 0.94), np.float32), np.array((0.27, 0.24, 0.40), np.float32)


def _hand(P, size, seed):
    """Where a brush wavers."""
    was, paint.PAINTED = paint.PAINTED, True
    try:
        return paint.noise(P, size, 1, seed) - 0.5
    finally:
        paint.PAINTED = was


def finish(low, m, top, floor=0.0):
    """Skins, then the light of a picture: three soft tones, warm above and cool below, a bright edge, calm feet.
    Gives (colour + team, nothing, shade + rough + thin + light)."""
    n = len(m.at)
    keys = dict(col=3, edge=3, rough=1, metal=1, h=1, emit=1, team=1, edgy=1, seamy=1)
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
    S = norm(np.stack([_blur(m, N[:, i], 3.5 * k) for i in range(3)], 1))      # the forms, without what lies on them
    ao, sky = _blur(m, m.ao, 3.0 * k), _blur(m, np.clip(m.sky / np.percentile(m.sky, 97), 0, 1.05), 3.0 * k)
    high = np.clip((m.P[:, 2] - floor) / (top - floor), 0, 1)
    hand = _hand(m.P, 0.17, 5) * 0.16 + _hand(m.P, 0.42, 6) * 0.12
    # from above and a little from ahead; what lies in a fold or under something gets less
    light = (0.5 + 0.5 * (0.84 * S[:, 2] + 0.30 * S[:, 0] + 0.10 * np.abs(S[:, 1]))) * (0.45 + 0.55 * sky) * (0.55 + 0.45 * step(0.1, 0.8, ao)) + hand
    mid, up = step(0.20, 0.38, light), step(0.60, 0.76, light)
    col = a["col"] * 1.12
    grey = col.mean(1, keepdims=True)
    col = np.clip(grey + (col - grey) * 1.28, 0.02, 0.86)
    dark = col * SHADE + grey * COOL * 0.35 + 0.012
    out = mix(dark, col * 0.94, mid)
    lift = (1.0 - 0.45 * step(0.45, 0.85, grey[:, 0])) * (1 - 0.55 * np.clip(a["team"], 0, 1))      # what is pale is not bleached, and dye stays dye
    out = mix(out, np.clip(col * (1 + (WARM * 1.12 - 1) * lift[:, None]) + 0.03 * lift[:, None], 0, 0.93), up)
    # within a tone it still turns a little
    out = out * (0.90 + 0.22 * np.clip(light, 0, 1))[:, None]
    # metal: a bright band where the sky would stand in it, a dark one under it
    metal = np.clip(a["metal"] * 2.6, 0, 1)
    v = S[:, 2] * 0.9 + 0.25 * S[:, 0] + hand * 0.7
    band = np.exp(-((v - 0.60) / 0.13) ** 2) * step(0.25, 0.7, sky)
    under = np.exp(-((v - 0.16) / 0.16) ** 2)
    out = mix(out, np.clip(out * 1.5 + 0.13, 0, 1), band * metal * 0.75)
    out = mix(out, out * np.array((0.62, 0.62, 0.78), np.float32), under * metal * 0.7)
    # one clean bright edge above, one dark line in the seams
    bright = np.clip(a["edge"] * 0.55 + col * 0.75 + 0.10, 0, 1)
    out = mix(out, bright, edge * step(0.28, 0.62, light) * np.clip(0.10 + 1.2 * a["edgy"], 0, 1) * (0.25 + 0.65 * step(0.1, 0.5, high)))
    out = mix(out, out * np.array((0.42, 0.38, 0.55), np.float32), seam * a["seamy"] * 0.75)
    # calm and cooler toward the feet
    low_ = step(0.62, 0.0, high)
    g2 = out.mean(1, keepdims=True)
    out = mix(out, (g2 + (out - g2) * 0.75) * np.array((0.62, 0.60, 0.68), np.float32), low_ * 0.8)
    bright = out.max(1, keepdims=True)                         # the head and the weapon may be loud, not white
    out = out * np.where(bright > 0.66, (0.66 + (bright - 0.66) * 0.45) / np.maximum(bright, 1e-3), 1)
    shine = a["emit"] > 0.02
    out = np.where(shine[:, None], a["col"], out)
    thru = np.zeros(n, np.float32)
    for i, p in enumerate(low.base):
        if p.through:
            thru[m.part == i] = p.through
    one = _picture(m, np.column_stack([np.clip(out, 0, 1), np.clip(a["team"], 0, 1)]))
    three = _picture(m, np.column_stack([np.clip(0.4 + 0.6 * ao, 0, 1), np.full(n, 0.95, np.float32), 0.5 - 0.5 * np.clip(thru, 0, 1), np.clip(a["emit"], 0, 1)]))
    return one, None, three
