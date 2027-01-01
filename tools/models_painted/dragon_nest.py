"""The Blight Den: a giant who went down on his knees here, died, and was never told. His ribs are the hall, his mouth is the gate, a
light beats where the heart was; somebody threw a shroud over his back, which is the roof. He too has a lamp before his eyes: now and
then he tries to get up after it. He looks at the camera (-y)."""
from blight_brush import *
from blight_rails import cane
from model import *

O = V(0, -1.22, 1.16)                                 # the middle of the skull
HEART = V(0, 0.42, 1.34)
SPINE = [V(0, 1.98, 0.42), V(0, 1.90, 1.35), V(0, 1.42, 2.35), V(0, 0.60, 2.92), V(0, -0.25, 2.86), V(0, -0.85, 2.30), V(0, -1.00, 1.70)]
RIBS = [(1.78, 1.28, 0.13), (1.36, 1.72, 0.155), (0.78, 1.98, 0.17), (0.18, 2.00, 0.17), (-0.36, 1.78, 0.15)]      # y, how wide, how thick
TOP, LIGHT = V(0.10, -2.02, 3.12), V(0.10, -2.06, 2.42)
STONES = ((-2.02, 1.42, 0.26, 0.84, "round", 8), (1.98, 1.50, 0.23, 0.74, "peak", -10), (-1.36, 1.90, 0.20, 0.62, "cross", -12), (1.22, 1.94, 0.24, 0.66, "round", 9), (2.12, 0.10, 0.19, 0.50, "broken", 12), (-2.12, -0.10, 0.20, 0.56, "peak", -8))


def L(f, l, u, s=1.0):
    """A place in his skull: forward, to his left, up."""
    return O + V(l * s, -f, u)


def high(x, y):
    """The heap he kneels in."""
    r = np.hypot(x / 1.02, y)
    return np.interp(r, [0, 1.2, 1.9, 2.25, 2.46], [0.16, 0.20, 0.24, 0.16, -0.04])


def spine_at(y):
    """The top of his back over a place, before the neck goes down."""
    t = np.linspace(0, 1, 200)
    P = spline(np.array(SPINE), t)
    P = P[:150]
    return P[np.argmin(np.abs(P[:, 1] - y))]


def mound():
    c = Clay()

    def fn(P):
        return np.maximum((P[:, 2] - sum(high(P[:, 0] * k, P[:, 1] * k) for k in (0.98, 1.0, 1.02)) / 3) * 0.7, -P[:, 2] - 0.02)
    c.field(fn, (-2.5, -2.5, -0.02), (2.5, 2.5, 0.4), "ground")
    c.dent = lambda P: -0.06 * (noise(P, 0.40, 2, 9) - 0.5)

    def skin(c_):
        n = c_.noise(0.34, 2, 31)
        r = np.hypot(c_.P[:, 0], c_.P[:, 1])
        a = mix(tile(c_, "#3a4230"), tile(c_, "#535940"), step(0.48, 0.66, n) * 0.7)
        a = mix(a, tile(c_, "#473832"), step(1.95, 1.80, r + 0.5 * (n - 0.5)))
        a = mix(a, tile(c_, "#2c1c3c"), step(1.35, 1.10, np.hypot(c_.P[:, 0], c_.P[:, 1] - 0.4) + 0.2 * (n - 0.5)))
        return plain(c_, a, 1.0, edge="#8c9268", edgy=0.35)
    out = [mould(c, 900, 0.036, skin, reach=0.10).on("ground").set(name="earth", dens=0.6)]
    for x, y, w, h, kind, side in STONES:
        lean = norm(V(x, y, 0))
        p = headstone(w, h, kind, 0.14).rot("x", -14 * lean[1]).rot("y", 14 * lean[0] + side)
        out.append(p.move(x, y, float(high(x, y)) - 0.04).on("ground").set(dens=0.9))
    return out


def back():
    """Spine, ribs, shoulders."""
    old = fang("#a49d90", "#6f6862")
    out = []
    t = np.linspace(0.0, 1.0, 12)
    P = spline(np.array(SPINE), t)
    D = norm(np.gradient(P, axis=0))

    def name(y):
        return "neck" if y < -0.55 else ("back" if y < 1.2 else "hips")
    for p, d in zip(P, D):                                                                   # each bone of it, with its thorn
        up = norm(np.cross(d, (1, 0, 0)))
        if up[2] < 0 or p[1] > 1.9:
            up = -up if up[1] < 0 else up
        b = lathe([(-0.17, 0.13), (-0.13, 0.21), (0.0, 0.17), (0.13, 0.21), (0.17, 0.13)], 9, 30, bone_face(None, col="#a49d90", shade="#6f6862"), 0.02).aim(d).move(*p)
        out.append(b.on(name(p[1])).set(name="vertebra", dens=0.8))
        out.append(spur([p + up * 0.10, p + up * 0.30 - d * 0.03, p + up * 0.48 - d * 0.12], [0.11, 0.085, 0.012], old, (5, 3)).on(name(p[1])).set(name="thorn", dens=0.7))
    for i, (y, w, r) in enumerate(RIBS):
        top = spine_at(y)
        h = top[2]
        for q, s in ((1, "L"), (-1, "R")):
            pts = [top - (0, 0, 0.04), V(q * w * 0.45, y - 0.02, h + 0.02), V(q * w * 0.90, y - 0.10, h * 0.76), V(q * w * 1.02, y - 0.20, h * 0.44), V(q * w * 0.94, y - 0.34, 0.14)]
            out.append(spur(pts, [r * 0.95, r * 1.05, r, r * 0.85, r * 0.60], old, (7, 11), (28, 70)).on(f"rib{i}.{s}").set(name="rib", dens=1.0, reach=0.05))
    return out


def roof():
    """A shroud as large as a sail, long grey from the weather: moss where the rain stands, wax where they lit candles for him."""
    ys = np.array([b[0] for b in RIBS])[::-1]
    ws = np.array([b[1] for b in RIBS])[::-1]
    hs = np.array([spine_at(y)[2] for y in ys])

    soften = lambda y, xs, zs: sum(np.interp(y + o, xs, zs) for o in (-0.24, -0.12, 0, 0.12, 0.24)) / 5

    def fn(u, v):
        s = (v - 0.5) * 2
        a = np.abs(s)
        y = -0.52 + 1.88 * (1 - u)
        w = soften(y, ys, ws) + 0.22
        h = soften(y, ys, hs) + 0.30
        k = np.interp(a, [0, 0.10, 0.42, 0.80, 1.0], [0, 0.10, 0.50, 0.94, 1.05])
        soft = lambda xs, zs: sum(np.interp(np.abs(s + o), xs, zs) for o in (-0.12, -0.06, 0, 0.06, 0.12)) / 5
        z = soft([0, 0.10, 0.42, 0.80, 1.0], [1.08, 1.06, 1.05, 0.84, 0.56])
        sag = 0.035 * (1 - np.cos((y - 0.18) / 0.58 * TAU)) * np.clip(a * 3, 0, 1)
        torn = 0.16 * np.abs(((u * 4) % 1) * 2 - 1) * (a > 0.95)
        return np.stack([np.sign(s) * k * w * (1 - 0.3 * sag), y - 0.14 * a, h * z - sag + torn], -1)

    def sign(c, d):                                                                          # his own ribs, and the light in them
        y, z = c.P[:, 1] - 0.42, c.P[:, 2] - 2.26
        e = np.hypot(y, z) - 0.10
        for q in (-1, 0, 1):
            bow = np.abs(np.hypot(y, (z - 0.17 * q) * 0.8 + 0.20) - 0.34)
            e = np.minimum(e, np.maximum(bow - 0.030, np.abs(y) - 0.30) + 0.02 * (q == 0))
        k = step(0.014, -0.006, e) * (np.abs(c.P[:, 0]) > 0.9)
        d["col"] = mix(d["col"], tile(c, "#cfc3a4"), k)
        d["team"] = d["team"] * (1 - k)
        return d

    def shroud(c):
        n, x, y, z = c.noise(0.42, 2, 11), np.abs(c.P[:, 0]), c.P[:, 1], c.P[:, 2]
        fold = np.abs(np.sin(y * 9.5 + 1.6 * n + 0.5 * x)) ** 4
        a = mix(tile(c, "#33353e"), tile(c, "#4b4e58"), step(0.30, 0.70, n + 0.20 * (z - 2.3))) * (1 - 0.26 * fold)[:, None]
        a = moss_(c, a, step(1.98, 1.86, z + 0.34 * (c.noise(0.34, 2, 27) - 0.5)) * (x > 1.0))        # moss climbs up from the edge
        run = 0.34 + 0.46 * np.abs(np.sin(y * 7.3 + 0.8)) * np.abs(np.sin(y * 17.1))                  # wax that ran from his spine down both sides
        k = step(0.03, -0.01, x - run * np.abs(np.sin(y * 11.0)) ** 0.5) * step(1.34, 1.30, y)
        a = mix(a, tile(c, "#c9bfa2"), k)
        d = plain(c, a, 0.95, edge="#8f929c", edgy=0.55)
        d["h"] += 0.03 * k
        d["team"] = np.zeros(c.n, np.float32)
        return sign(c, d)
    out = [sheet(fn, (11, 23), (120, 190), 0.07, shroud, bump=lambda u, v: 0.010 * np.sin(u * 30)).on(roof_bones).set(name="roof", dens=1.0)]
    wax = lambda c: plain(c, mix(tile(c, "#a99e82"), tile(c, "#d8cfb4"), step(0.0, 0.16, c.P[:, 2] - c.P[:, 2].min())), 0.7, edge="#f4edd8", edgy=0.7)
    fire = ember("#fff6ff", "#a24cff", 1.0, by=lambda c: step(0.12, 0.02, c.P[:, 2] - c.P[:, 2].min()))
    for x, y, h, r in ((0.20, -0.30, 0.30, 0.075), (-0.22, -0.20, 0.22, 0.070), (0.26, 0.10, 0.20, 0.065), (-0.24, 0.34, 0.34, 0.075), (0.22, 0.62, 0.26, 0.070), (-0.20, 0.86, 0.20, 0.065), (-0.40, 0.06, 0.16, 0.060), (0.42, 0.40, 0.18, 0.060)):
        z = spine_at(y)[2] + 0.27 - 0.10 * abs(x)
        out.append(lathe([(0, 0.0), (0, r * 1.5), (0.05, r * 1.05), (h, r), (h + 0.01, r * 0.5), (h - 0.01, 0.0)], 7, 20, wax, 0.01, "z").move(x, y, z).on(roof_bones).set(name="candle", dens=0.7))
        out.append(spur([(x, y, z + h - 0.02), (x + 0.012, y - 0.012, z + h + 0.07), (x + 0.03, y + 0.01, z + h + 0.17)], [0.022, 0.034, 0.004], fire, (5, 3), (10, 14)).on(roof_bones).set(name="flame", dens=0.6, ghost=True))
    for q, s in ((1, "L"), (-1, "R")):                                                                # his owner's: two pennants by the gate
        def flag(u, v, q=q):
            w = (u - 0.5) * 0.66 * (1 - 0.12 * v)
            cut = 1 - 0.30 * (1 - np.abs(u - 0.5) * 2)
            return np.stack([q * 1.52 + w, -0.84 - 0.05 * np.sin(v * 5), 2.52 - 1.30 * v * cut], -1)
        out.append(sheet(flag, (5, 6), (40, 70), 0.035, dyed(), bump=lambda u, v: 0.008 * np.sin(v * 15)).on(f"roof.{s}").set(name="pennant", dens=1.0))
        out.append(box(0.80, 0.07, 0.07, 0.012, fang("#a49d90", "#6f6862")).move(q * 1.50, -0.78, 2.52).on(f"roof.{s}").set(name="bar", dens=0.5))
    return out


def moss_(c, a, k):
    n = c.noise(0.24, 2, 31)
    return mix(a, mix(tile(c, "#3c4034"), tile(c, "#565a42"), step(0.42, 0.62, n)), k)


def roof_bones(P):
    q = smooth((P[:, 0] + 0.35) / 0.70)
    return {"roof.L": q, "roof.R": 1 - q}


def heart():
    out = []
    glow = ember("#fff0ff", "#6a22c8", 1.0, by=lambda c: np.clip(0.35 + 0.8 * c.noise(0.5, 2, 5) + 0.35 * c.N[:, 2], 0, 1))
    out.append(ball(0.70, 9, 30, glow).scale(1.0, 1.15, 0.95).move(*HEART).on("heart").set(name="heart", dens=0.7, ghost=True))
    for a, z0 in ((20, 0.9), (95, 1.0), (165, 0.85), (230, 1.0), (300, 0.9)):                     # held by roots from below and above
        d = V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0)
        out.append(spur([HEART * (1, 1, 0) + d * 1.25 + (0, 0, 0.10), HEART + d * 0.98 - (0, 0, 0.60), HEART + d * 0.78 + (0, 0, 0.05), HEART + d * 0.45 + (0, 0, 0.66), HEART + d * 0.12 + (0, 0, 1.15)], [0.19, 0.15, 0.13, 0.10, 0.07], cane(2.4), (6, 9)).on("cage").set(name="root", dens=0.7))
    return out


def skull():
    c = Clay()
    both_ = lambda fn: [fn(q) for q in (1, -1)]
    c.ball(L(-0.10, 0, 0.26), (0.84, 0.72, 0.70), "head", 0.12)
    c.tube([L(0.28, -0.66, 0.40), L(0.70, 0, 0.30), L(0.28, 0.66, 0.40)], [0.17, 0.23, 0.17], "head", 0.10)
    both_(lambda q: c.tube([L(0.62, 0.36 * q, -0.14), L(0.24, 0.74 * q, -0.16), L(-0.28, 0.74 * q, 0.0)], [0.15, 0.18, 0.13], "head", 0.08))
    c.ball(L(0.60, 0, -0.24), (0.42, 0.30, 0.25), "head", 0.10)
    both_(lambda q: c.ball(L(0.62, 0.35 * q, 0.12), (0.27, 0.31, 0.20), None, 0.05, cut=True))
    both_(lambda q: c.tube([L(0.96, 0.07 * q, -0.06), L(0.72, 0.12 * q, -0.18)], [0.06, 0.10], None, 0.03, cut=True))

    def skin(c_):
        n = c_.noise(0.45, 2, 7)
        d = plain(c_, mix(tile(c_, "#6f6862"), tile(c_, "#a49d90"), step(0.2, 0.6, n + 0.5 * c_.N[:, 2])), 0.7, edge="#e6dec9", edgy=0.7)
        s = L(0.62, 0.35, 0.12)
        dd = np.linalg.norm((np.column_stack([np.abs(c_.P[:, 0]), c_.P[:, 1], c_.P[:, 2]]) - s) / (0.30, 0.34, 0.23), axis=1)
        d["col"] = mix(d["col"], tile(c_, "#1a1218"), step(1.20, 0.85, dd))
        crack = np.abs(c_.P[:, 0] + 0.30 + 0.06 * np.sin(c_.P[:, 1] * 9) - 0.22 * (c_.P[:, 2] - O[2] - 0.5))      # what the growth came out of
        k = step(0.045, 0.02, crack) * (c_.P[:, 2] > O[2] + 0.46) * (c_.P[:, 1] < O[1] + 0.35)
        d["col"] = mix(d["col"], tile(c_, "#8a3cf0"), k)
        d["emit"] = np.maximum(d["emit"], 0.7 * k)
        return d
    out = [mould(c, 1500, 0.030, skin, reach=0.09).on("head").set(name="head", dens=1.1)]
    eye = ember("#fbe6ff", "#a040ff", 1.0, by=lambda c_: step(0.3, 0.95, -c_.N[:, 1] * 0.7 + c_.N[:, 2] * 0.6))
    for q in (1, -1):
        out.append(ball(0.155, 8, 20, eye).scale(1.15, 0.8, 0.72).move(*L(0.52, 0.35 * q, 0.12)).on("head").set(name="eye", dens=1.0))
        out.append(spur([L(-0.02, 0.66 * q, 0.50), L(0.10, 1.06 * q, 0.66), L(0.34, 1.26 * q, 1.00), L(0.56, 1.16 * q, 1.38)], [0.22, 0.19, 0.13, 0.014], fang("#a59c88", "#5d5348"), (7, 7)).on("head").set(name="horn", dens=0.8))
    top = [spur([L(f, l, -0.34), L(f + 0.03, l * 1.03, -0.34 - h)], [0.095, 0.014], fang("#c6beac"), (5, 2), (12, 10)) for f, l, h in ((0.90, 0.12, 0.24), (0.90, -0.12, 0.24), (0.72, 0.34, 0.34), (0.72, -0.34, 0.34), (0.40, 0.58, 0.22), (0.40, -0.58, 0.22))]
    top[0].add(*top[1:])
    out.append(top[0].on("head").set(name="teeth", dens=0.8))
    # the gate: a throat full of light, the jaw on the ground with its fence of teeth, his tongue a carpet
    out.append(ball(0.54, 8, 20, ember("#f6dcff", "#3c1470", 0.95, by=lambda c_: np.clip(1.25 - 1.5 * np.hypot(c_.P[:, 0], (c_.P[:, 2] - 0.62)) , 0, 1))).scale(1.05, 0.72, 0.85).move(*L(0.10, 0, -0.56)).on("throat").set(name="throat", dens=0.8, ghost=True))
    j = Clay()
    for q in (1, -1):
        j.tube([L(-0.26, 0.76 * q, -0.44), L(0.12, 0.84 * q, -0.84), L(0.58, 0.66 * q, -0.94), L(0.98, 0.0, -0.96)], [0.12, 0.15, 0.15, 0.16], "jaw", 0.06, fine=9)
    out.append(mould(j, 480, 0.028, bone_face(None, col="#a49d90", shade="#6f6862"), reach=0.07).on("jaw").set(name="jaw", dens=0.9))
    for f, l, h in ((0.74, 0.50, 0.42), (0.74, -0.50, 0.42), (0.44, 0.72, 0.28), (0.44, -0.72, 0.28), (0.14, 0.82, 0.20), (0.14, -0.82, 0.20)):
        out.append(spur([L(f, l, -0.90), L(f + 0.05, l * 1.02, -0.90 + h * 0.6), L(f + 0.02, l * 0.98, -0.90 + h)], [0.095, 0.075, 0.012], fang("#c6beac"), (5, 3)).on("jaw").set(name="fang", dens=0.8))

    def tongue(u, v):
        s = (u - 0.5) * 2
        f = 0.30 + 0.92 * v * (1 - 0.09 * np.abs(((u * 3) % 1) * 2 - 1))
        x, y = -s * (0.38 + 0.08 * v), O[1] - f
        z = np.interp(v, [0, 0.30, 0.50, 0.72, 0.91, 1.0], [0.44, 0.51, 0.54, 0.54, 0.44, 0.22]) + 0.02 * np.cos(s * 6)
        return np.stack([x, y * np.ones_like(x), z], -1)
    out.append(sheet(tongue, (7, 13), (60, 120), 0.07, dyed()).on("jaw").set(name="tongue", dens=1.0))
    return out


def hands():
    """He has them on the ground still, to push himself up."""
    out = []
    old = fang("#a49d90", "#6f6862")
    for q, s in ((1, "L"), (-1, "R")):
        sh, el, wr = V(q * 1.10, -0.66, 2.20), V(q * 2.02, -0.60, 1.34), V(q * 1.80, -1.44, 0.46)
        for a, b_, r, n in ((V(q * 0.20, -0.55, 2.62), sh, 0.15, f"arm.{s}"), (sh, el, 0.17, f"arm.{s}"), (el, wr + (0.05, 0, 0), 0.115, f"fore.{s}"), (el + (-q * 0.12, 0.02, -0.06), wr - (q * 0.13, 0, 0), 0.085, f"fore.{s}")):
            m_ = (a + b_) / 2
            out.append(limb([a, a * 0.8 + b_ * 0.2, m_, a * 0.2 + b_ * 0.8, b_], [r * 1.35, r * 0.95, r * 0.80, r * 0.95, r * 1.30], (7, 6), (24, 40), bone_face(None, col="#a49d90", shade="#6f6862"), up=(0, 0, 1) if abs(b_[2] - a[2]) < 0.5 else (0, 1, 0)).on(n).set(name="long bone", dens=0.8))
        out.append(ball(0.20, 7, 18, bone_face(None, col="#a49d90", shade="#6f6862")).scale(1.2, 1.2, 0.8).move(*(wr + (0, -0.06, -0.04))).on(f"hand.{s}").set(name="wrist", dens=0.8))
        for k, l in ((-1.5, 0.48), (-0.5, 0.58), (0.5, 0.58), (1.5, 0.48)):
            a = wr + V(0.095 * k, -0.16, -0.02)
            e = a + V(0.06 * k, -l, 0)
            out.append(spur([a, a + V(0.03 * k, -l * 0.42, 0.13), a + V(0.05 * k, -l * 0.80, 0.02), V(e[0], e[1], 0.10)], [0.082, 0.074, 0.060, 0.010], old, (5, 5)).on(f"fingers.{s}").set(name="finger", dens=0.8))
    return out


def leash():
    out = []
    P = [L(-0.12, -0.30, 0.66), L(-0.10, -0.34, 1.20), L(0.10, -0.26, 1.76), L(0.48, -0.06, 2.10), L(0.74, 0.06, 2.10), TOP]

    def who(Q):
        t = smooth((O[1] - 0.10 - Q[:, 1]) / 0.30)
        return {"stalk1": 1 - t, "stalk2": t}
    out.append(limb(P, [0.19, 0.15, 0.125, 0.095, 0.070, 0.045], (8, 14), (36, 130), cane(2.4), up=(1, 0, 0)).on(who).set(name="stalk", soft=75, reach=0.05, dens=1.0))
    out.append(tight(TOP + (0, 0, 0.02), LIGHT + (0, 0, 0.18), 0.028, lambda c: plain(c, "#7a46c8", 0.5, edgy=0.4)).on("bud").set(name="thread", dens=0.3, ghost=True))
    out += lamp(LIGHT, 0.25, "bud")
    for at, d, l, r in ((L(-0.10, -0.46, 0.80), (-0.5, 0.2, 1), 0.66, 0.15), (L(0.10, -0.22, 0.90), (0.15, -0.4, 1), 0.46, 0.12), (L(-0.36, -0.20, 0.84), (0.1, 0.6, 1), 0.56, 0.13)):
        out.append(crystal(at, d, l, r, 6, 4, skin=growth(glow=0.6)).on("head").set(name="crystal", dens=0.8))
    return out


def dragon_nest(textures=True):
    m = Model("dragon_nest", "blight")
    b = m.bone
    b("ground", (0, 0, 0))
    b("hips", (0, 2.1, 0.3))
    b("back", (0, 1.3, 2.4), "hips")
    b("neck", (0, -0.5, 2.7), "back")
    b("head", tuple(L(-0.50, 0, 0.30)), "neck")
    b("throat", tuple(L(0.10, 0, -0.56)))
    b("jaw", tuple(L(-0.26, 0, -0.44)))
    b("stalk1", tuple(L(-0.12, -0.30, 0.70)), "head")
    b("stalk2", tuple(L(0.28, -0.16, 1.95)), "stalk1")
    b("bud", tuple(TOP), "stalk2")
    b("cage", tuple(HEART))
    b("heart", tuple(HEART))
    for i, (y, w, r) in enumerate(RIBS):
        for q, s in ((1, "L"), (-1, "R")):
            m.bones[f"rib{i}.{s}"] = (tuple(spine_at(y)), "back")
    for q, s in ((1, "L"), (-1, "R")):
        m.bones[f"roof.{s}"] = ((0, 0.5, 3.0), "back")
        m.bones[f"arm.{s}"] = ((q * 0.20, -0.55, 2.62), "back")
        m.bones[f"fore.{s}"] = ((q * 2.02, -0.60, 1.34), f"arm.{s}")
        m.bones[f"hand.{s}"] = ((q * 1.80, -1.44, 0.46), f"fore.{s}")
        m.bones[f"fingers.{s}"] = ((q * 1.80, -1.58, 0.44), f"hand.{s}")
    m.add(mound(), back(), roof(), heart(), skull(), hands(), leash())
    import dragon_nest_moves
    dragon_nest_moves.clips(m)
    m.build(textures)
    return m
