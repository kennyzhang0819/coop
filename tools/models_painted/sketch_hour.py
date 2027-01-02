"""A sketch, not a unit: the Lost Hour (docs/roster.md), an hour that fell out of a day. A tall case with nothing in it and, where the dial would be,
a ring of white enamel hours with one missing: the second, which there was twice. It hangs at the end of the pendulum. Behind the case stand the
cases it was a moment ago. Once in a while the pendulum is on the wrong side: then the hour is in its place, all moments fall together, and every
hand says the same. Seen by tools/sketch_shot.gd."""
import math

from blight_brush import *
from model import *

C = V(0, 0, 3.62)                                        # the middle of the dial
IN, OUT = 0.74, 1.12                                     # the ring of hours
MID = (IN + OUT) / 2
LONG = 2.42                                              # from there to the hour on the pendulum
GONE = 2
ECHO = 5
#        length, tail, shape, half width, the hour it shows
HANDS = ((0.62, 0.20, "spade", 0.034, 8), (1.00, 0.24, "ring", 0.030, 4.4), (1.50, 0.34, "sword", 0.036, 11.1), (0.80, 0.16, "ring", 0.028, 6.6), (1.86, 0.42, "needle", 0.016, 1.0),
         (1.22, 0.22, "spade", 0.030, 9.5), (0.50, 0.14, "sword", 0.040, 3.2), (1.62, 0.50, "ring", 0.026, 7.4), (1.34, 0.30, "needle", 0.016, 5.3))
WORDS = ("XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI")
way = lambda deg: V(0, math.sin(math.radians(deg)), math.cos(math.radians(deg)))          # clockwise from twelve, as one sees it from the front


def steel(dark="#0d1014", mid="#232a31", light="#aebcc0", warm="#4a3526", dim=1.0):
    """Oiled: nearly black, with long pale lights in it and a brown film where the oil has dried."""
    def f(c):
        n = c.noise(0.5, 2, 4)
        h = c.N @ norm(V(0.62, -0.62, 0.48)) + 0.22 * (n - 0.5)
        a = mix(tile(c, dark), tile(c, mid), step(0.05, 0.30, h))
        a = mix(a, tile(c, warm), step(0.64, 0.76, c.noise(0.4, 2, 17)) * step(0.5, 0.2, h) * 0.5)
        a = mix(a, tile(c, light), step(0.74, 0.84, h))
        a = mix(a, tile(c, "#6f4a22"), step(-0.35, -0.6, c.N[:, 0]) * 0.35)
        return plain(c, a * dim, 0.3, edge=tuple(np.array(rgb("#dfe7e6")) * dim), edgy=0.9 * dim)
    return f


def enamel(c):
    n = c.noise(0.40, 2, 9)
    a = mix(tile(c, "#e6e3da"), tile(c, "#fbfaf4"), step(0.42, 0.60, n))
    a = mix(a, tile(c, "#bdb8ae"), step(0.34, 0.22, n) * 0.7)
    crack = np.abs(noise(c.P, 0.28, 2, 77) - 0.5)
    a = mix(a, tile(c, "#8c857b"), step(0.008, 0.003, crack) * step(0.5, 0.65, c.noise(0.5, 1, 5)) * 0.8)
    return plain(c, a, 0.25, edge="#ffffff", edgy=0.5)


def amber(heat=1.0):
    def f(c):
        n = c.noise(0.25, 2, 3)
        d = plain(c, mix(tile(c, "#e07a12"), tile(c, "#ffd27a"), step(0.35, 0.65, n)), 0.5, edgy=0.0, dirt=0.0)
        d["emit"] = np.full(c.n, heat, np.float32)
        return d
    return f


def letters(x, y, word, h=0.205):
    """How far a point is from a Roman numeral; x to the right, y up, from its middle."""
    size = {"I": 0.062, "V": 0.150, "X": 0.155}
    wide = sum(size[k] for k in word)
    at, out = -wide / 2, np.full(len(x), 9.0)
    for k in word:
        u = x - at - size[k] / 2
        b = size[k] / 2 - 0.022
        t = np.clip(y / h + 0.5, 0, 1)
        if k == "I":
            l = np.abs(u) - 0.0135
            l = np.minimum(l, np.maximum(np.abs(u) - 0.026, h / 2 - 0.012 - np.abs(y)))
        elif k == "V":
            l = np.minimum(np.abs(u + b * t) - 0.0150, np.abs(u - b * t) - 0.0085)
        else:
            l = np.minimum(np.abs(u - b * (2 * t - 1)) - 0.0085, np.abs(u + b * (2 * t - 1)) - 0.0150)
        out = np.minimum(out, np.maximum(l, np.abs(y) - h / 2))
        at += size[k]
    return out


def hour(i, at=None, far=MID, bone="all", lit=1.0, full=0.0):
    """A plate of the ring. far: how far out its middle stands."""
    deg = 30 * i if at is None else at
    o, t = way(deg), way(deg + 90)
    half = math.radians(13.9)
    mid = C + o * far

    def fn(u, v):
        a = (u - 0.5) * 2 * half
        r = (OUT - 0.012) - (OUT - IN - 0.024) * v
        x = 0.022 * (1 - np.abs((u - 0.5) * 2) ** 4) * (1 - np.abs((v - 0.5) * 2) ** 4)
        return C + o * (far - MID) + np.stack([0.02 + x, 0 * a, 0 * a], -1) + np.cos(a)[..., None] * r[..., None] * o + np.sin(a)[..., None] * r[..., None] * t

    def skin(c):
        d = enamel(c)
        q = c.P - mid
        front = c.N[:, 0] > 0.1
        e = letters(q @ t, q @ o, WORDS[i])
        d["col"] = mix(d["col"], tile(c, "#4a2c12"), step(0.014, 0.006, e) * front)
        k = step(0.004, -0.002, e) * front * lit
        d["col"] = mix(d["col"], mix(tile(c, "#f08a1c"), tile(c, "#ffe09a"), step(-0.002, -0.010, e)), k)
        d["emit"] = k
        if full:                                                            # lit through and through
            g = np.linalg.norm(q / (1, 1, 1), axis=1)
            d["col"] = mix(mix(tile(c, "#ffb648"), tile(c, "#fff3cf"), step(0.24, 0.06, g)), tile(c, "#6b2f08"), step(0.004, -0.002, e) * front)
            d["emit"] = np.full(c.n, 1.0, np.float32)
        return d
    out = [sheet(lambda u, v: fn(u, v), (10, 5), (110, 90), 0.06, skin).on(bone).set(name="hour", dens=2.6)]
    for s in (1, -1):                                                       # a screw in two corners, each stopped as it came
        p = mid + o * (OUT - IN) * 0.36 * s + t * 0.155 * s + V(0.055, 0, 0)
        cut = math.radians(37 * i + 80 * (s > 0))

        def head(c, p=p, cut=cut):
            d = steel("#4a5058", "#79838a", "#d5dcdc")(c)
            q = c.P - p
            d["col"] = mix(d["col"], tile(c, "#15171a"), step(0.008, 0.004, np.abs(q[:, 1] * math.cos(cut) + q[:, 2] * math.sin(cut))) * (c.N[:, 0] > 0.5))
            return d
        out.append(lathe([(-0.02, 0.0), (-0.02, 0.032), (0.008, 0.032), (0.016, 0.022), (0.016, 0.0)], 9, 30, head, 0.004).move(*p).on(bone).set(name="screw", dens=1.0))
    return out


def hoop(r, wide, thick, skin, bone, x, at=C):
    a = TAU * np.arange(64) / 64
    n = np.stack([0 * a, np.sin(a), np.cos(a)], 1)
    return [strap(at + V(x, 0, 0) + n * r, n, wide, thick, skin, closed=True, lo=56, hi=200, bevel=0.25).on(bone).set(name="hoop", dens=1.0)]


def corridor():
    """Through the empty dial one sees the dials of before, smaller and smaller, and at the end a light, if it is the hour."""
    out = []
    for k in range(8):
        r = (IN - 0.03) * (1 - 0.095 * (k + 1))
        f = 1 - k / 10
        base = steel("#0e1115", "#262d34", "#8c9aa0", dim=0.45 + 0.55 * f)

        def skin(c, r=r, k=k, base=base):
            d = base(c)
            q = c.P - C
            inner = (c.N[:, 1] * q[:, 1] + c.N[:, 2] * q[:, 2]) < 0
            d["col"] = mix(d["col"], mix(tile(c, "#4a250c"), tile(c, "#e88a22"), np.full(c.n, k / 7.0)), inner * 1.0)
            notch = np.abs(((np.arctan2(q[:, 2], q[:, 1]) / TAU * 12) % 1) - 0.5) * r
            d["col"] = mix(d["col"], tile(c, "#c98a3e"), step(0.075 * r + 0.006, 0.05 * r, notch) * (c.N[:, 0] > 0.5) * 0.9)
            return d
        out += hoop(r, 0.07, 0.075 * (1 - 0.07 * k), skin, "all", -0.34 - 0.30 * k)

    def end(u, v):
        a = TAU * u
        return C + np.stack([-2.75 + 0 * a, 0.30 * v * np.sin(a), 0.30 * v * np.cos(a)], -1)
    out.append(sheet(end, (28, 2), (80, 10), 0.02, amber(1.0)).on("far").set(name="far light", dens=0.8))
    return out


def loop(k=0.0):
    """The case as one line: over the dial, out at its hips, and down to where it is narrow. It stands on nothing."""
    r = 1.34 - k
    a = np.radians(np.linspace(0, 118, 9))
    side = [V(0, r * math.sin(t), C[2] + r * math.cos(t)) for t in a]
    for y, z in ((1.03, 2.40), (0.86, 1.60), (0.70, 0.80), (0.56, 0.0), (0.45, -0.75)):
        side.append(V(0, y - k, z))
    return side


def ring():
    out = []
    out += hoop(OUT + 0.058, 0.30, 0.105, steel(), "all", 0) + hoop(IN - 0.035, 0.20, 0.060, steel(), "all", 0)

    def glow(u, v):
        a = TAU * u
        r = IN + (OUT - IN) * v
        return C + np.stack([-0.05 + 0 * a, r * np.sin(a), r * np.cos(a)], -1)
    out.append(sheet(lambda u, v: glow(u, v), (48, 2), (160, 16), 0.02, amber(1.0)).on("all").set(name="light", dens=0.6))
    for i in range(12):
        if i != GONE:
            out += hour(i)
    return out


def hands():
    out = []
    for k, (l, tail, kind, w, _) in enumerate(HANDS):
        b = f"h{k}"
        x = 0.10 + 0.030 * k
        skin = steel("#0d1118", "#1d2836", "#9fb6c8")
        put = lambda p: p.rot("z", 90).move(*(C + V(x, 0, 0))).on(b)
        if kind == "needle":
            o = [(-w * 1.6, -tail), (w * 1.6, -tail), (w, 0), (0.003, l), (-0.003, l), (-w, 0)]
        elif kind == "sword":
            o = [(-w, -tail), (w, -tail), (w * 0.7, 0), (w * 1.5, l * 0.72), (0.0, l), (-w * 1.5, l * 0.72), (-w * 0.7, 0)]
        elif kind == "spade":
            o = [(-w, -tail), (w, -tail), (w * 0.7, 0), (w * 0.5, l * 0.66), (w * 3.0, l * 0.74), (w * 2.4, l * 0.84), (0.0, l), (-w * 2.4, l * 0.84), (-w * 3.0, l * 0.74), (-w * 0.5, l * 0.66), (-w * 0.7, 0)]
        else:
            o = [(-w, -tail), (w, -tail), (w * 0.7, 0), (w * 0.45, l * 0.70), (-w * 0.45, l * 0.70), (-w * 0.7, 0)]
            a = TAU * np.arange(21) / 20
            m = l * 0.70 + 0.062
            out.append(limb(np.stack([0 * a, 0.062 * np.sin(a), m + 0.062 * np.cos(a)], 1), [0.0165] * 21, (6, 20), (16, 90), skin, caps=(False, False)).move(*(C + V(x, 0, 0))).on(b).set(name="hand", dens=0.9))
            out.append(put(slab([(-w * 0.5, m + 0.055), (w * 0.5, m + 0.055), (0.002, l), (-0.002, l)], 0.020, 0.004, skin)).set(name="hand", dens=0.9))
        out.append(put(slab(o, 0.022, 0.005, skin)).set(name="hand", dens=1.0))
    out.append(lathe([(-0.20, 0.0), (-0.20, 0.10), (0.06, 0.12), (0.08, 0.060), (0.40, 0.052), (0.42, 0.075), (0.45, 0.065), (0.46, 0.0)], 18, 70, steel("#4a5058", "#79838a", "#d5dcdc"), 0.008).move(*C).on("all").set(name="arbor", dens=1.0))
    return out


def case(x0, skin, bone, wide=0.20, thick=0.062, k=0.0):
    side = loop(k)
    pts = np.array([p * (1, -1, 1) for p in side[::-1]] + side[1:]) + (x0, 0, 0)
    g = np.gradient(pts, axis=0)
    out_ = np.cross(g, V(1, 0, 0))
    out_ /= np.linalg.norm(out_, axis=1, keepdims=True)
    out_ *= np.sign((out_ * (pts - V(x0, 0, C[2] - 1.0))).sum(1).mean())
    return [strap(pts, out_, wide, thick, skin, lo=56, hi=360, bevel=0.3).on(bone).set(name="case", dens=1.0)]


def body():
    out = case(0.16, steel(), "all", 0.26, 0.075) + case(-0.46, steel("#0b0d10", "#1a2026", "#5c6a71"), "all", 0.14, 0.06)
    k = steel("#0b0d10", "#1a2026", "#5c6a71")
    for i in (4, 9, 11, 13):                                                   # what holds the two apart
        q = loop()[min(i, 12)]
        for s in (1, -1):
            out.append(limb([(-0.46, q[1] * s, q[2]), (0.20, q[1] * s, q[2])], [0.040, 0.040], (7, 3), (24, 20), k).on("all").set(name="rung", dens=0.7))
    # what ticks: the wheel with teeth like thorns, and the anchor that lets one go at a time
    W = C + V(-0.22, 0, 1.42)
    n = 24
    pts = []
    for i in range(n):
        for a, r in ((0.0, 0.47), (0.16, 0.335), (0.80, 0.315)):
            g = TAU * (i + a) / n
            pts.append((r * math.sin(g), r * math.cos(g)))
    hole = steel()

    def wheel(c):
        d = hole(c)
        q = c.P - W
        r = np.hypot(q[:, 1], q[:, 2])
        return d
    a = TAU * np.arange(41) / 40
    for i in range(n):
        g0, g1, g2 = (TAU * (i + e) / n for e in (0.0, 0.20, 0.95))
        tri = [(0.50 * math.sin(g0), 0.50 * math.cos(g0)), (0.345 * math.sin(g1), 0.345 * math.cos(g1)), (0.345 * math.sin(g0 - 0.10), 0.345 * math.cos(g0 - 0.10))]
        out.append(slab(tri[::-1], 0.05, 0.004, hole).rot("z", 90).move(*W).on("wheel").set(name="tooth", dens=0.7))
    out.append(lathe([(-0.03, 0.285), (-0.03, 0.360), (0.03, 0.360), (0.03, 0.285), (-0.03, 0.285)], 40, 140, hole, 0.006).move(*W).on("wheel").set(name="wheel", dens=0.9))
    for i in range(5):
        g = TAU * i / 5
        out.append(limb([W, W + V(0, math.sin(g), math.cos(g)) * 0.30], [0.022, 0.016], (6, 2), (14, 20), hole).on("wheel").set(name="spoke", dens=0.6))
    out.append(lathe([(-0.30, 0.0), (-0.30, 0.050), (0.07, 0.055), (0.09, 0.0)], 12, 40, steel("#4a5058", "#79838a", "#d5dcdc"), 0.006).move(*W).on("all").set(name="axle", dens=0.8))
    arc = [W + V(0.02, 0.60 * math.sin(t), 0.60 * math.cos(t)) for t in np.radians(np.linspace(-52, 52, 13))]
    dark_ = steel()
    out.append(limb(arc, [0.012, 0.030] + [0.040] * 9 + [0.030, 0.012], (7, 14), (24, 90), dark_, up=(1, 0, 0)).on("anchor").set(name="anchor", dens=0.9))
    for e, q in ((arc[0], 1), (arc[-1], -1)):
        out.append(spur([e, e + V(0, 0.02 * q, -0.06), e + V(0, 0.09 * q, -0.13)], [0.032, 0.028, 0.003], steel("#4a5058", "#79838a", "#d5dcdc"), (6, 3)).on("anchor").set(name="pallet", dens=0.9))
    for s in (1, -1):                                                       # the bridge that carries both
        out.append(limb([C + V(-0.24, 0.66 * s, 1.16), C + V(-0.26, 0.60 * s, 1.56), C + V(-0.27, 0.40 * s, 1.92), W + V(-0.06, 0.14 * s, 0.66), W + V(-0.06, 0, 0.68)], [0.036, 0.032, 0.030, 0.028, 0.028], (7, 14), (20, 80), steel()).on("all").set(name="bridge", dens=0.8))
    return out


def pendulum(bone, lit, skin, x, thick=0.022):
    out = [box(thick * 1.4, thick * 2, LONG + 0.10, 0.003, skin).move(*(C + V(x, 0, 0.05 - LONG / 2 + 0.05))).on(bone).set(name="rod", dens=0.8)]
    down = C + V(x, 0, -LONG)
    half = math.radians(14.6)

    def rim(u, v):                                                            # the cradle the hour lies in
        a = (u - 0.5) * 2 * half
        r = (OUT + 0.03) - (OUT - IN + 0.06) * v
        return C + V(x - 0.045, 0, -(LONG - MID)) + np.stack([0 * a, -np.sin(a) * r, -np.cos(a) * r], -1)
    out.append(sheet(rim, (7, 4), (60, 50), 0.05, skin).on(bone).set(name="cradle", dens=0.8))
    if lit >= 1:
        h = hour(GONE, at=180, far=LONG, bone=bone)
        for p in h:
            p.move(x, 0, 0)
        out += h
    else:
        def ghost(u, v):
            return rim(u, v) * 1.0 + V(0.05, 0, 0)
        def pale(c):
            d = plain(c, tile(c, "#6e6457") * lit, 0.5, edge="#8a7c68", edgy=0.3)
            q = c.P - down
            e = letters(-q[:, 1], -q[:, 2], WORDS[GONE])
            k = step(0.004, -0.002, e) * (c.N[:, 0] > 0.1)
            d["col"] = mix(d["col"], tile(c, "#d9811f"), k)
            d["emit"] = k * lit
            return d
        out.append(sheet(ghost, (7, 4), (60, 50), 0.02, pale).on(bone).set(name="ghost hour", dens=1.0))
    return out


def sketch_hour(textures=True):
    m = Model("sketch_hour", "neutral", size=2048, ground=False)
    b = m.bone
    b("all", tuple(C))
    b("wheel", tuple(C + V(-0.22, 0, 1.42)), "all")
    b("anchor", tuple(C + V(-0.20, 0, 1.98)), "all")
    for k in range(len(HANDS)):
        b(f"h{k}", tuple(C), "all")
    b("far", tuple(C + V(-2.75, 0, 0)), "all")
    b("pend", tuple(C), "all")
    b("back", tuple(C + way(30 * GONE) * MID), "all")
    for k in range(ECHO):
        b(f"echo{k}", tuple(C))
    for k in range(4):
        b(f"was{k}", tuple(C))
    m.add(body(), ring(), corridor(), hands(), pendulum("pend", 1.0, steel("#4a5058", "#79838a", "#d5dcdc"), 0.30, 0.028))
    for k in range(ECHO):
        f = 1 - (k + 1) / (ECHO + 1.6)
        x = -0.78 - 0.20 * k
        s = steel("#0e1115", "#252c33", "#84939a", dim=0.35 + 0.65 * f)
        m.add(case(x, s, f"echo{k}", 0.13 - 0.012 * k, 0.050 - 0.005 * k, 0.03 * k))
        m.add(hoop(OUT + 0.05, 0.07, 0.05, s, f"echo{k}", x))
    m.add(hour(GONE, bone="back", full=1.0))
    for k in range(4):
        m.add(pendulum(f"was{k}", 0.75 - 0.16 * k, steel("#14181c", "#2b3238", "#77858b", dim=0.9 - 0.16 * k), 0.24 - 0.05 * k, 0.016 - 0.002 * k))
    from mathutils import Vector

    def pose(p, t):
        """0: as it mostly is, all moments beside each other. 1: the one in which the hour is back."""
        swing = 27
        for k, (_, _, _, _, h) in enumerate(HANDS):
            p.turn(f"h{k}", x=-(30 * h * (1 - t) + (30 * GONE + (0, 1.2, -1.4, 0.8, 0, -0.8, 1.6, 0.5, -0.4)[k]) * t))
        p.size("back", 1 if t >= 0.5 else 0.001)
        p.move("back", 0.40, 0, 0)
        p.size("far", 1 if t >= 0.5 else 0.25)
        if t < 0.5:
            p.turn("pend", x=swing)
            for k in range(4):
                p.turn(f"was{k}", x=swing - (11, 24, 38, 50)[k])
        else:
            o = Vector(way(30 * GONE))
            p.turn("pend", x=180 - 30 * GONE)
            p.move("pend", *(-o * (LONG - MID)), )
            p.move("pend", -0.28, 0, 0)
            for k in range(4):
                p.size(f"was{k}", 0.001)
        for k in range(ECHO):
            a = (7, 15, 24, 34, 45)[k] * (1 - t)
            p.turn(f"echo{k}", x=-a)
        p.turn("wheel", x=6 * t)
        p.turn("anchor", x=5 - 10 * t)
    m.clip("idle", 1.0, pose, False)
    m.build(textures)
    return m
