"""The Old Bell: two stone keepers have carried it on one yoke since the first day, and one of them is always awake. The Day is of warm
sandstone with the sun for a hat, the Night of grey-green slate with a crescent; each holds a small light in the lap. They take turns; when
the bell rings, both open their eyes. People have tied bibs round their necks, so that they are not cold: these take the owner's colour,
and as the bell is nobody's, they are grey. A white bird roosts on the yoke."""
from blight_brush import *
from model import *
from stone_brother import boulder

F = 0.46                                               # the floor they kneel on
X0 = 1.66
YOKE = V(0, 0.30, 2.66)
HANG = V(0, 0.12, 2.52)
TOP, LIP = 2.36, 0.92                                  # the bell, from shoulder to mouth
JADE = ("#f0fff6", "#35b292")
DAY, NIGHT = ("#8d7358", "#bb9f7c", "#e6d3b0"), ("#454b4a", "#6f7875", "#b4beb8")
HEAD = V(0, -0.16, 3.02)                               # of a keeper, seen from his own middle
EYE = V(0.155, -0.395, 0.03)
NEST = V(-0.52, 0.28, 2.86)


def rocky(tones, edgy=0.7):
    """Hewn stone: two broad tones, moss low down and where the rain stays."""
    dark, mid, edge = tones

    def f(c):
        n = c.noise(0.5, 2, 5)
        a = mix(tile(c, dark), tile(c, mid), step(0.22, 0.62, n + 0.34 * c.N[:, 2]))
        m = step(0.10, 0.02, c.P[:, 2] - F - 0.04 - 0.28 * c.noise(0.40, 2, 31)) * (c.P[:, 2] > F - 0.02) * (edgy > 0.5)   # moss, only where they touch the floor
        a = mix(a, mix(tile(c, "#4a4f3a"), tile(c, "#64684a"), step(0.4, 0.6, c.noise(0.2, 2, 9))), m)
        d = plain(c, a, 0.95, edge=edge, edgy=edgy)
        d["h"] += 0.02 * m
        return d
    return f


def folds(tones, x0):
    """The robe: the same stone with few deep folds cut into it, falling from the shoulders and round the knees."""
    base = rocky(tones)

    def f(c):
        d = base(c)
        x, y, z = c.P[:, 0] - x0, c.P[:, 1], c.P[:, 2]
        a = np.arctan2(x, -(y - 0.1))
        k = np.abs(np.sin(a * 4.5 + 0.9 * np.sin(z * 2.2)))
        cut = step(0.17, 0.05, k) * step(2.35, 2.1, z) * step(F + 0.02, F + 0.16, z)
        hem = step(0.030, 0.012, np.abs(z - F - 0.13 - 0.02 * np.sin(a * 9)))
        cut = np.maximum(cut, hem)
        d["col"] = d["col"] * (1 - 0.42 * cut)[:, None]
        d["h"] -= 0.03 * cut
        d["edgy"] = d["edgy"] * (1 - 0.6 * cut)
        return d
    return f


def gilt(c):
    n = c.noise(0.3, 2, 41)
    d = plain(c, mix(tile(c, "#76583a"), tile(c, "#ad8a50"), step(0.3, 0.65, n + 0.2 * c.N[:, 2])), 0.45, 0.25, edge="#ecd6a0", edgy=0.9)
    return d


jade = lambda by=None: ember(*JADE, 1.0, by=by or (lambda c: 0.55 + 0.4 * c.N[:, 2]))


def terrace():
    out = []
    flag = rocky(("#6f665c", "#978b7c", "#cfc3ae"), 0.45)

    def paved(c):
        """Slabs laid in rings, with wide dark joints."""
        d = flag(c)
        r, a = np.hypot(c.P[:, 0], c.P[:, 1]), np.arctan2(c.P[:, 1], c.P[:, 0])
        up = step(0.6, 0.8, c.N[:, 2])
        k = np.floor((r + 0.02) / 0.62)
        n = np.array([5.0, 8.0, 13.0, 18.0, 22.0])[np.clip(k, 0, 4).astype(int)]
        seam = np.minimum(np.abs((r + 0.02) / 0.62 - np.round((r + 0.02) / 0.62)) * 0.62, np.abs(((a / TAU * n + k * 0.37) % 1) - 0.5) * -TAU * r / n + TAU * r / n * 0.5)
        side = np.abs(((a / TAU * 18) % 1) - 0.5) * -TAU * r / 18 + TAU * r / 36
        g = np.maximum(step(0.030, 0.012, seam) * up, step(0.030, 0.012, side) * (1 - up))
        d["col"] = mix(d["col"] * (0.82 + 0.32 * np.abs(np.sin(np.floor(a / TAU * n + k * 0.37) * 12.9 + k * 4.1)))[:, None], mix(tile(c, "#3a3733"), tile(c, "#59603f"), step(0.45, 0.55, c.noise(0.5, 2, 3))), g)
        d["h"] -= 0.02 * g
        return d
    for i, (z0, z1, r) in enumerate(((-0.03, 0.17, 2.46), (0.15, 0.32, 2.34), (0.30, F, 2.20))):
        out.append(lathe([(z0, 0.0), (z0, r), (z1, r - 0.015), (z1, 0.0)], 30, 110, paved, 0.022, "z", turn=6.0 * i).on("ground").set(name="step", dens=0.55))
    for i, (x, y, r) in enumerate(((-2.18, -0.95, 0.14), (2.15, 1.0, 0.16), (-1.35, 2.0, 0.15), (1.1, -2.13, 0.10))):
        out.append(boulder(V(x, y, 0.12), (r * 1.2, r, r * 0.8), 20 + i, 12, flag, square=0.5, bevel=0.02).on("ground").set(name="rubble", dens=0.5))
    # a ring of letters round the bell, under the floor until it sounds
    def letters(c):
        a = np.arctan2(c.P[:, 1], c.P[:, 0]) / TAU * 24
        u, v = (a % 1 - 0.5) * 0.32, np.hypot(c.P[:, 0], c.P[:, 1]) - 1.13
        k = np.floor(a)
        up = np.abs(u - 0.05 * np.sin(k * 2.1)) - 0.020
        bar = np.maximum(np.abs(v - 0.05 * np.sin(k * 3.7)) - 0.018, np.abs(u) - 0.075)
        e = np.maximum(np.minimum(up, bar), np.abs(v) - 0.085)
        rim = np.abs(np.abs(v) - 0.125) - 0.012
        on = step(0.006, -0.006, np.minimum(e, rim))
        d = plain(c, mix(tile(c, "#41534c"), tile(c, "#c8ffe8"), on), 0.6, edgy=0.0)
        d["emit"][:] = on
        return d
    a = np.linspace(0, TAU, 40, endpoint=False)
    o = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
    up = np.tile(V(0, 0, 1), (40, 1))
    out.append(strap(o * 1.13 + (0, YOKE[1] * 0.0, F - 0.04), up, 0.30, 0.02, letters, closed=True, lo=40, hi=130).on("letters").set(name="letters", dens=0.9))
    out.append(strap(o * 0.97 + (0, YOKE[1], 1.35), o, 0.07, 0.03, jade(lambda c: 0.7), closed=True, lo=40, hi=100).on("sound").set(name="sound", dens=0.3, ghost=True))
    # what people bring: candles and a bowl on the steps
    for x, y, z, h in ((-0.42, -2.22, 0.17, 0.20), (-0.28, -2.29, 0.17, 0.13), (-0.55, -2.10, 0.32, 0.15), (0.50, -2.12, 0.32, 0.19), (0.64, -2.07, 0.32, 0.12)):
        out.append(lathe([(0, 0), (0, 0.055), (h, 0.045), (h + 0.01, 0.0)], 8, 24, lambda c: plain(c, "#d9cdb0", 0.6, edge="#fff4d8", edgy=0.6), 0.006, "z").move(x, y, z).on("ground").set(name="candle", dens=0.6))
        out.append(lathe([(0, 0.0), (0.02, 0.022), (0.05, 0.024), (0.12, 0.0)], 6, 16, ember("#fff3c8", "#ff9a3c", 1.0, by=lambda c: 0.8), 0.0, "z").move(x, y, z + h).on("ground").set(name="flame", dens=0.5))
    return out


def keeper(s):
    """s: -1 the Day, on the left as one looks at them, 1 the Night."""
    n = "D" if s < 0 else "N"
    tones = DAY if s < 0 else NIGHT
    o = V(X0 * s, 0.16, 0)
    stone = rocky(tones)
    out = []
    c = Clay()
    b = f"body{n}"
    c.ball(o + (0, -0.16, F + 0.34), (0.68, 0.78, 0.46), b, 0.12)                        # kneeling, in one heavy robe
    for q in (1, -1):
        c.ball(o + (0.31 * q, -0.66, F + 0.28), (0.33, 0.36, 0.32), b, 0.10)
    c.tube([o + (0, 0.06, F + 0.5), o + (0, 0.10, 1.55), o + (0, 0.08, 2.15)], [0.58, 0.56, 0.52], b, 0.12)
    c.tube([o + (-0.42, 0.10, 2.26), o + (0, 0.12, 2.36), o + (0.42, 0.10, 2.26)], [0.26, 0.33, 0.26], b, 0.10)
    c.tube([o + (0, 0.04, 2.35), o + (0, -0.06, 2.72)], [0.27, 0.24], b, 0.06)
    c.dent = lambda P: -0.05 * (noise(P, 0.5, 2, 9) - 0.5)
    out.append(mould(c, 1100, 0.030, folds(tones, o[0]), reach=0.08).on(b).set(name="robe", dens=0.9))
    # the outer arm is up at the yoke, the inner one lies in the lap with the light
    h = Clay()
    sh, el, ha = o + (0.46 * s, 0.06, 2.24), o + (0.62 * s, -0.31, 1.84), o + (0.50 * s, -0.02, 2.56)
    h.tube([sh, (sh + el) / 2, el], [0.24, 0.23, 0.21], b, 0.05)
    h.tube([el, (el + ha) / 2, ha], [0.20, 0.16, 0.13], b, 0.05)
    h.ball(ha + (0, 0.10, 0.08), (0.17, 0.17, 0.17), b, 0.04)
    i1, i2, i3 = o + (-0.46 * s, 0.02, 2.22), o + (-0.54 * s, -0.24, 1.62), o + (-0.12 * s, -0.62, 1.40)
    h.tube([i1, (i1 + i2) / 2, i2], [0.24, 0.22, 0.20], b, 0.05)
    h.tube([i2, (i2 + i3) / 2, i3], [0.20, 0.16, 0.13], b, 0.05)
    h.tube([i3, o + (0.14 * s, -0.68, 1.33)], [0.15, 0.12], b, 0.05)
    out.append(mould(h, 620, 0.026, stone, reach=0.06).on(b).set(name="arms", dens=0.8))
    for k in range(4):                                                                 # fingers over the yoke
        x = ha[0] + (-0.135 + 0.09 * k)
        out.append(spur([(x, 0.03, 2.62), (x, 0.14, 2.82), (x, 0.32, 2.865), (x, 0.47, 2.76)], [0.055, 0.056, 0.052, 0.035], rocky(tones, 0.3), (5, 4)).on(b).set(name="finger", dens=0.6))
    bowl = o + V(0.02 * s, -0.68, 1.46)
    out.append(lathe([(0.0, 0.0), (0.0, 0.10), (0.06, 0.20), (0.13, 0.235), (0.14, 0.20), (0.08, 0.12), (0.07, 0.0)], 12, 40, gilt, 0.006, "z").move(*bowl).on(b).set(name="bowl", dens=0.8))
    out.append(lathe([(0.06, 0.0), (0.08, 0.13), (0.17, 0.145), (0.28, 0.085), (0.42, 0.0)], 9, 30, jade(lambda c: step(bowl[2] + 0.42, bowl[2] + 0.10, c.P[:, 2])), 0.0, "z").move(*bowl).on(f"light{n}").set(name="light", soft=80, dens=0.8, ghost=True))
    out += face(s, n, o, tones)

    def bib(u, v):
        x = (0.5 - u) * 2
        w = 0.34 + 0.13 * np.sin(np.clip(v, 0, 1) * math.pi * 0.62)
        drop = 0.62 * v * (1 - 0.16 * x ** 4)
        return np.stack([o[0] + w * x, o[1] - 0.24 - 0.37 * np.sin(np.clip(v * 1.25, 0, 1) * math.pi / 2) * np.sqrt(np.clip(1 - 0.55 * x * x, 0, 1)) - 0.015 * np.cos(x * 7) * v, 2.44 - drop + 0.10 * np.abs(x) ** 2 * (1 - v)], -1)
    out.append(sheet(bib, (9, 7), (60, 60), 0.022, dyed(hem=lambda c: step(0.56, 0.60, c.q[:, 1] * 0.0 + 0.0) * 0)).on(lambda P: (lambda t: {b: 1 - t, f"bib{n}": t})(smooth((2.34 - P[:, 2]) / 0.25))).set(name="bib", dens=0.9, through=0.3))
    a = np.linspace(0, TAU, 14, endpoint=False)
    oo = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
    out.append(strap(o + V(0, 0.0, 2.48) + oo * (0.31, 0.32, 0) + np.stack([0 * a, 0 * a, 0.07 * np.sin(a)], 1), oo, 0.10, 0.025, dyed(), closed=True, lo=14, hi=70).on(b).set(name="tie", dens=0.7))
    return out


def face(s, n, o, tones):
    """A broad quiet face. The eyes shine behind stone lids, each a bone of its own."""
    b = f"head{n}"
    e = o + HEAD
    c = Clay()
    c.ball(e, (0.41, 0.40, 0.44), b, 0.08)
    c.ball(e + (0, -0.16, -0.20), (0.32, 0.27, 0.25), b, 0.08)
    c.tube([e + (-0.28, -0.32, 0.13), e + (0, -0.405, 0.10), e + (0.28, -0.32, 0.13)], [0.065, 0.075, 0.065], b, 0.03)
    c.tube([e + (0, -0.38, 0.10), e + (0, -0.50, -0.10)], [0.055, 0.085], b, 0.03)
    c.tube([e + (-0.12, -0.40, -0.25), e + (0, -0.435, -0.235), e + (0.12, -0.40, -0.25)], [0.035, 0.045, 0.035], b, 0.02)
    for q in (1, -1):
        c.ball(e + EYE * (q, 1, 1), (0.105, 0.10, 0.085), None, 0.015, cut=True)
        c.ball(e + (0.20 * q, -0.30, -0.13), (0.11, 0.09, 0.09), b, 0.05)
        c.tube([e + (0.40 * q, 0.0, 0.10), e + (0.44 * q, -0.02, -0.12), e + (0.42 * q, -0.03, -0.34)], [0.075, 0.075, 0.09], b, 0.03)
    c.dent = lambda P: -0.02 * (noise(P, 0.3, 2, 19) - 0.5)
    stone = rocky(tones)

    def skin(c_):
        d = stone(c_)
        p = (c_.P - e)
        mouth = step(0.022, 0.010, np.abs(p[:, 2] + 0.285 - 0.25 * p[:, 0] ** 2 * (1 if s < 0 else 0.4))) * (np.abs(p[:, 0]) < 0.16) * (p[:, 1] < -0.25)
        d["col"] = mix(d["col"], tile(c_, "#3a342f" if s < 0 else "#262d36"), mouth * 0.85)
        d["h"] -= 0.02 * mouth
        return d
    out = [mould(c, 760, 0.0155, skin, reach=0.05).on(b).set(name="head", dens=1.3)]
    for q, side in ((1, "a"), (-1, "b")):
        at = e + EYE * (q, 1, 1) + (0, 0.045, 0)
        out.append(ball(0.088, 8, 22, jade(lambda c_: 0.62)).move(*at).on(b).set(name="eye", dens=1.2))
        lid = [(0.10 * math.cos(t), 0.10 * math.sin(t)) for t in np.radians((0, 22, 45, 68, 92))]
        out.append(lathe([(-x, r) for x, r in lid] + [(0.0, 0.0)], 12, 36, lambda c_: plain(c_, mix(tile(c_, tones[0]), tile(c_, tones[1]), 0.35), 0.9, edge=tones[2], edgy=0.6), 0.006, "y").scale(1.12, 1.10, 1.0).move(*at).on(f"lid{n}").set(name="lid", dens=0.9))
    if s < 0:      # the Day: a beard in three locks, the sun for a hat
        for x, l in ((-0.17, 0.42), (0.0, 0.58), (0.17, 0.42)):
            out.append(spur([e + (x, -0.34, -0.30), e + (x * 1.1, -0.44, -0.30 - l * 0.45), e + (x * 0.8, -0.42, -0.30 - l)], [0.115, 0.105, 0.012], rocky(("#a08a6c", "#d0b894", "#f2e2c0")), (7, 4), flat=0.7).on(b).set(name="beard", dens=0.8))
        rays = []
        for k in range(24):
            a, r = TAU * k / 24, (0.80 if k % 4 == 0 else 0.68) if k % 2 == 0 else 0.50
            rays.append((r * math.cos(a), r * math.sin(a)))
        p = slab(rays, 0.075, 0.016, gilt)
        out.append(p.rot("x", -90 - 24).move(*(e + (0, 0.10, 0.34))).on(b).set(name="sun", dens=0.9))
        out.append(ball(0.30, 7, 30, gilt).scale(1, 1, 0.55).rot("x", -24).move(*(e + (0, 0.09, 0.36))).on(b).set(name="sun", dens=0.8))
    else:          # the Night: hair parted over the brow, two plaits, the moon on its back
        hair = rocky(("#33393a", "#555e5c", "#98a5a0"))
        for q in (1, -1):
            out.append(limb([e + (0.02 * q, -0.36, 0.30), e + (0.28 * q, -0.24, 0.24), e + (0.44 * q, -0.06, -0.05), e + (0.40 * q, -0.18, -0.50), e + (0.34 * q, -0.30, -0.86)], [0.05, 0.10, 0.10, 0.095, 0.03], (7, 10), (30, 70), hair, up=(0, 1, 0)).on(b).set(name="plait", dens=0.8))
        t = np.radians(np.linspace(-58, 238, 19))                                     # laid in quads: as one outline the hollow would be filled
        w = np.sin(np.linspace(0, math.pi, 19)) ** 0.8
        rows = [np.stack([r * np.cos(t), 0 * t + y, r * np.sin(t)], 1) for r, y in ((0.72 + 0 * t, -0.04), (0.69 - 0.36 * w, -0.04), (0.69 - 0.36 * w, 0.04), (0.72 + 0 * t, 0.04))]
        k = len(t)
        q4 = [(a * k + i, b_ * k + i, b_ * k + i + 1, a * k + i + 1) for a, b_ in ((0, 1), (1, 2), (2, 3), (3, 0)) for i in range(k - 1)] + [(0, 3 * k, 2 * k, k), (k - 1, 2 * k - 1, 3 * k - 1, 4 * k - 1)]
        out.append(poly(np.vstack(rows), q4, 0.012, gilt).rot("y", 125).rot("x", -90 - 20).move(*(e + (0, 0.16, 0.37))).on(b).set(name="moon", dens=0.9))
        out.append(ball(0.36, 7, 30, hair).scale(1, 1, 0.5).move(*(e + (0, 0.05, 0.28))).on(b).set(name="hair", dens=0.7))
    return out


def yoke():
    wood = lambda c: plain(c, mix(tile(c, "#4a3630"), tile(c, "#735646"), step(0.3, 0.7, noise(c.P * (0.3, 1, 1), 0.14, 2, 3))), 0.9, edge="#b08f74", edgy=0.7)
    x = X0 + 0.56
    out = [limb([YOKE + (-x, 0, 0.02), YOKE + (-X0 * 0.5, 0, 0.03), YOKE, YOKE + (X0 * 0.5, 0, 0.03), YOKE + (x, 0, 0.02)], [0.125, 0.135, 0.15, 0.135, 0.125], (10, 12), (40, 120), wood, up=(0, 1, 0)).on("yoke").set(name="yoke", dens=0.9)]
    for q in (1, -1):
        out.append(lathe([(0.0, 0.0), (0.0, 0.165), (0.05, 0.185), (0.12, 0.165), (0.17, 0.09), (0.21, 0.0)], 12, 44, gilt, 0.008, "x").scale(q, 1, 1).move(*(YOKE + (x * q - 0.04 * q, 0, 0.02))).on("yoke").set(name="cap", dens=0.7))
        a = np.linspace(0, TAU, 12, endpoint=False)
        o = np.stack([0 * a, np.cos(a), np.sin(a)], 1)
        out.append(strap(YOKE + V(0.40 * q, 0, 0.02) + o * 0.152, o, 0.11, 0.03, gilt, closed=True, lo=12, hi=60).on("yoke").set(name="band", dens=0.7))
    rope = lambda c: plain(c, mix(tile(c, "#8f8068"), tile(c, "#4f4536"), step(0.30, 0.48, np.abs(((c.q[:, 0] + 0.03 * np.arctan2(c.q[:, 2], c.q[:, 1]) / math.pi) / 0.09) % 1 - 0.5))), 0.95, edge="#c9bb9c", edgy=0.5)
    a = np.linspace(0, TAU, 12, endpoint=False)
    for dx in (-0.14, 0.0, 0.14):                                                      # three turns of rope round the yoke, under the crown of the bell
        out.append(limb([YOKE + (dx + 0.02 * math.sin(t), 0.185 * math.cos(t), 0.185 * math.sin(t) - 0.03) for t in np.linspace(0, TAU, 13)], [0.055] * 13, (6, 14), (20, 80), rope, up=(1, 0, 0)).on("yoke").set(name="rope", dens=0.6))
    return out


def bell():
    H = TOP - LIP
    y = YOKE[1]
    rings = ((LIP + 0.20, 0.035), (LIP + 0.30, 0.018), (LIP + 1.02, 0.03), (LIP + 1.11, 0.016))
    base = bronze(rings, col="#6e5030", light="#b8935a")

    def skin(c):
        d = base(c)
        z = c.P[:, 2] - LIP
        a = np.arctan2(c.P[:, 1] - y, c.P[:, 0])
        n = c.noise(0.2, 2, 23)
        rain = step(0.62, 0.68, noise(np.stack([np.cos(a), np.sin(a), z * 0.22], 1), 0.16, 2, 7) + 0.10 * (n - 0.5)) * step(1.02, 0.95, z) * step(0.24, 0.32, z)
        d["col"] = mix(d["col"], mix(tile(c, "#3f6e62"), tile(c, "#5d8f80"), step(0.4, 0.6, n)), rain * 0.9)
        # a band of suns and moons by turns
        k = np.floor(a / TAU * 10)
        u, v = ((a / TAU * 10) % 1 - 0.5) * 0.40, z - 0.66
        r = np.hypot(u, v)
        sun = r - 0.095 - 0.030 * np.cos(np.arctan2(v, u) * 8)
        moon = np.maximum(r - 0.125, 0.105 - np.hypot(u - 0.055, v - 0.03))
        k = step(0.008, -0.008, np.where(k % 2 == 0, sun, moon))
        d["col"] = mix(d["col"], tile(c, "#e6cf98"), k)
        d["h"] += 0.025 * k
        return d
    prof = [(LIP + 0.03, 0.70), (LIP, 0.80), (LIP + 0.02, 0.87), (LIP + 0.10, 0.865), (LIP + 0.28, 0.76), (LIP + 0.60, 0.645), (LIP + 1.05, 0.575), (LIP + 1.28, 0.49), (LIP + 1.40, 0.32), (LIP + H, 0.12), (LIP + H, 0.0)]
    inside = [(LIP + 1.2, 0.0), (LIP + 1.1, 0.40), (LIP + 0.5, 0.56), (LIP + 0.03, 0.70)]
    out = [lathe(inside[:3] + prof, 30, 130, skin, 0.014, "z").move(0, y, 0).on("bell").set(name="bell", dens=1.4)]
    for q in (1, -1):
        out.append(limb([(0.0, y + 0.02, TOP - 0.06), (0.17 * q, y, TOP + 0.02), (0.20 * q, y, TOP + 0.15), (0.0, y, TOP + 0.235)], [0.07, 0.06, 0.055, 0.06], (7, 8), (24, 50), gilt, up=(0, 1, 0)).on("bell").set(name="crown", dens=0.6))
    out.append(tight(V(0, y, LIP + 1.1), V(0, y, LIP + 0.10), 0.03, iron()).on("clapper").set(name="stem", dens=0.3))
    out.append(ball(0.17, 9, 36, jade(lambda c: 0.5 + 0.5 * step(LIP + 0.2, LIP - 0.15, c.P[:, 2]))).scale(1, 1, 1.15).move(0, y, LIP - 0.02).on("clapper").set(name="clapper", dens=1.0))
    return out


def bird():
    white = lambda c: plain(c, mix(tile(c, "#b9b6b4"), tile(c, "#ece8df"), step(0.2, 0.7, c.noise(0.06, 2, 3) + 0.3 * c.N[:, 2])), 0.9, edge="#ffffff", edgy=0.5)
    o = NEST
    c = Clay()
    c.tube([o + (-0.13, 0, 0.09), o + (0, 0, 0.10), o + (0.10, 0, 0.16)], [0.04, 0.085, 0.06], "bird", 0.03)
    c.ball(o + (0.135, 0, 0.235), (0.062, 0.056, 0.058), "bird", 0.02)
    out = [mould(c, 200, 0.010, white, reach=0.03).on("bird").set(name="bird", dens=1.1)]
    out.append(spur([o + (0.185, 0, 0.235), o + (0.245, 0, 0.215)], [0.022, 0.003], fang("#c98a3c", "#7c5426"), (5, 2)).on("bird").set(name="beak"))
    for q in (1, -1):
        out.append(ball(0.012, 5, 12, lambda c_: plain(c_, "#15121a", 0.3, edgy=0.1)).move(*(o + (0.160, 0.048 * q, 0.250))).on("bird").set(name="eye"))

        def wing(u, v, q=q):
            x = 0.10 - 0.34 * u
            return np.stack([o[0] + x - 0.02 * v, o[1] + q * (0.075 + 0.015 * np.sin(u * 3) + 0.02 * v), o[2] + 0.17 - (0.12 - 0.09 * u) * v - 0.05 * u], -1)
        w = sheet(wing if q < 0 else (lambda u, v: wing(1 - u, v)), (5, 4), (30, 20), 0.012, white)
        out.append(w.on("wingl" if q > 0 else "wingr").set(name="wing", dens=0.9))
    out.append(spur([o + (-0.12, 0, 0.09), o + (-0.22, 0, 0.07), o + (-0.30, 0, 0.055)], [0.045, 0.05, 0.03], white, (6, 3), flat=0.35).on("bird").set(name="tail", dens=0.8))
    return out


def last_bell(textures=True):
    m = Model("last_bell", "blight")
    b = m.bone
    b("ground", (0, 0, 0))
    b("letters", (0, 0, F - 0.05))
    b("sound", (0, 0, 1.35))
    for s, n in ((-1, "D"), (1, "N")):
        o = V(X0 * s, 0.16, 0)
        b(f"body{n}", tuple(o + (0, 0.1, F)))
        b(f"head{n}", tuple(o + (0, -0.02, 2.62)), f"body{n}")
        b(f"lid{n}", tuple(o + HEAD + EYE * (0, 1, 1) + (0, 0.045, 0)), f"head{n}")
        b(f"bib{n}", tuple(o + (0, -0.50, 2.30)), f"body{n}")
        b(f"light{n}", tuple(o + (0.02 * s, -0.68, 1.52)), f"body{n}")
    b("yoke", tuple(YOKE))
    b("bell", tuple(YOKE), "yoke")
    b("clapper", (0, YOKE[1], LIP + 1.1), "bell")
    b("bird", tuple(NEST))
    b("wingl", tuple(NEST + (0, 0.075, 0.17)), "bird")
    b("wingr", tuple(NEST + (0, -0.075, 0.17)), "bird")
    m.add(terrace(), keeper(-1), keeper(1), yoke(), bell(), bird())
    import last_bell_moves
    last_bell_moves.clips(m)
    m.build(textures)
    return m
