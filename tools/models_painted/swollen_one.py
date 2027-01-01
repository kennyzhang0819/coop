"""The Swollen One: he went to every funeral for the meal after it. When there was nothing left on the tables he ate on, and those he ate have not
settled: their hands press against him from within. The growth holds its light before his mouth, and he has been after it ever since."""
from blight_bosses import *

J = dict(HIP=V(-0.06, 0.30, 0.66), KNEE=V(0.06, 0.42, 0.40), ANKLE=V(-0.04, 0.44, 0.14), SH=V(-0.06, 0.56, 1.70), EL=V(-0.10, 0.96, 1.34), WR=V(0.30, 1.02, 1.12))
HIP, KNEE, ANKLE, SH, EL, WR = (J[k] for k in ("HIP", "KNEE", "ANKLE", "SH", "EL", "WR"))
BC, BR = V(0.10, 0, 1.12), V(0.74, 0.76, 0.70)           # the belly
O = V(0.34, 0, 2.20)                                     # the middle of his skull
BEAM = norm(V(0.55, 0.10, 0.83))                         # the fork, prongs up
GRIP = WR * V(1, -1, 1) + V(0.12, 0.0, 0.0)
LAMP = V(1.02, 0, 2.10)
STALK = [O + V(-0.16, 0, 0.10), O + V(-0.18, 0, 0.36), O + V(0.06, 0, 0.56), O + V(0.44, 0, 0.52), O + V(0.66, 0, 0.28)]


def round_(az, el, out=0.0):
    """A point of the belly: az from his front toward his left, el up; degrees."""
    a, e = np.radians(az), np.radians(el)
    d = np.stack([np.cos(a) * np.cos(e), np.sin(a) * np.cos(e), np.sin(e)], -1)
    return BC + d * (BR + np.asarray(out, float)[..., None])


def fat(sick=()):
    def f(c):
        n = c.noise(0.5, 2, 12)
        a = mix(tile(c, "#8d767f"), tile(c, "#b59c9a"), step(0.25, 0.60, n * 0.6 + 0.30 * c.N[:, 2] + 0.2))
        a = mix(a, tile(c, "#cdb9ae"), step(0.55, 0.85, n * 0.5 + 0.50 * c.N[:, 2]) * 0.8)
        vein = np.abs(noise(c.P, 0.34, 2, 41) - 0.5)
        a = mix(a, tile(c, "#6a4a8c"), step(0.030, 0.012, vein) * step(0.42, 0.60, c.noise(0.6, 1, 17)) * 0.7)
        for at, r in sick:
            k = step(r, r * 0.4, np.linalg.norm(c.P - V(*at), axis=1) + 0.3 * r * (c.noise(0.15, 2, 21) - 0.5))
            a = mix(a, tile(c, "#5a3590"), k * 0.8)
        return plain(c, a, 0.55, edge="#dccabb", edgy=0.45)
    return f


PRESS = (((2, 28), 10.0, 1.0),)
HANDS = ((58, 20, -25, 1.25), (-52, 24, 20, 1.3), (-78, -12, 60, 1.05), (104, 8, 15, 1.2), (-118, 22, -20, 1.2), (160, 14, 10, 1.2))      # where the cloth shows them: az, el, turn, size


def pressed(P):
    """0 to 1: how far a hand pushes the cloth out at P."""
    P = np.asarray(P, float)
    f = P.reshape(-1, 3)
    k = np.zeros(len(f))
    for az, el, turn_, s in HANDS:
        o = round_(az, el, 0.0)
        n = norm((o - BC) / BR)
        u = norm(V(0, 0, 1) - n * n[2])
        w = np.cross(u, n)
        t = math.radians(turn_)
        u, w = u * math.cos(t) + w * math.sin(t), w * math.cos(t) - u * math.sin(t)
        x, y = (f - o) @ w / s, (f - o) @ u / s
        near = ((f - o) @ n > -0.25)
        d = np.hypot(x, y) - 0.085
        for a, l in ((-0.42, 0.24), (-0.14, 0.28), (0.14, 0.28), (0.42, 0.24), (1.25, 0.19)):
            e = V(math.sin(a), math.cos(a), 0) * l
            q = np.clip((x * e[0] + y * e[1]) / (l * l), 0, 1)
            d = np.minimum(d, np.hypot(x - q * e[0], y - q * e[1]) - 0.030)
        k = np.maximum(k, smooth((0.030 - d) / 0.045) * near)
    return k.reshape(P.shape[:-1])


def flesh():
    """Belly with what is in it, legs, arms, neck in folds."""
    c = Clay()
    c.ball(BC, BR, "belly", 0.10)
    c.ball((-0.08, 0, 1.64), (0.40, 0.54, 0.32), "chest", 0.14)
    c.both("tube", [HIP + (0.04, -0.02, 0.10), HIP, KNEE], [0.30, 0.27, 0.19], "thigh.L", 0.08)
    c.both("tube", [KNEE, ANKLE + (0, 0, 0.05)], [0.19, 0.155], "shin.L", 0.05)
    c.ball((0.10, 0, 1.90), (0.26, 0.27, 0.14), "chest", 0.08)
    c.ball((0.18, 0, 1.97), (0.20, 0.21, 0.10), "head", 0.05)
    bulk = Clay()
    bulk.vols = list(c.vols)
    for (az, el), turn_, s in PRESS:                                                     # a hand against the skin, from within
        o = round_(az, el, 0.0)
        n = norm((o - BC) / BR)
        up_ = norm(V(0, 0, 1) - n * n[2])
        side = np.cross(up_, n)
        t = math.radians(turn_)
        up_, side = up_ * math.cos(t) + side * math.sin(t), side * math.cos(t) - up_ * math.sin(t)
        c.ball(o - n * 0.02, 0.105 * s, "belly", 0.03)
        for k in (-0.50, -0.17, 0.17, 0.50):
            d = norm(up_ + side * k)
            tip = norm((o + d * 0.27 * s - BC) / BR) * BR + BC
            c.tube([o + d * 0.06 * s, tip * 0.5 + o * 0.5 + d * 0.03 + n * 0.02, tip + n * 0.01], [0.044 * s, 0.040 * s, 0.032 * s], "belly", 0.022)
        d = norm(side * 1.0 + up_ * 0.25)
        tip = norm((o + d * 0.20 * s - BC) / BR) * BR + BC
        c.tube([o, tip + n * 0.01], [0.050 * s, 0.034 * s], "belly", 0.025)
    c.dent = lambda P: -0.010 * (noise(P, 0.25, 2, 50) - 0.5)
    sick = [(round_(0, -30), 0.22), ((-0.30, 0, 1.95), 0.3)] + [(round_(a, e), 0.17 * s) for (a, e), _, s in PRESS]
    skin = fat(sick)

    def dressed(c_):
        d = skin(c_)
        P = c_.P
        leg = step(0.90, 0.86, P[:, 2]) * step(0.95, 1.05, np.linalg.norm((P - BC) / BR, axis=1) + 0.0)
        line = step(0.1, 0.4, np.sin(np.arctan2(np.abs(P[:, 1]) - 0.42, P[:, 0]) * 7))
        cloth = mix(mix(tile(c_, "#4a4540"), tile(c_, "#7d7364"), line), tile(c_, "#35302f"), step(0.30, 0.20, P[:, 2]) * 0.6)
        d["col"] = mix(d["col"], cloth, leg)
        seam = step(0.016, 0.008, np.abs(P[:, 1] + 0.02 * np.sin(P[:, 2] * 9))) * (P[:, 0] > 0.3) * (P[:, 2] < 1.75)
        across = step(0.10, 0.08, np.abs(P[:, 1])) * (P[:, 0] > 0.3) * step(0.80, 0.9, np.sin(P[:, 2] * 46)) * (P[:, 2] < 1.72)
        d["col"] = mix(d["col"], tile(c_, "#3c2340"), np.maximum(seam, across) * (1 - leg))                                 # sewn up once already
        glow = step(0.07, 0.01, np.abs(P[:, 1] + 0.02 * np.sin(P[:, 2] * 9))) * (P[:, 0] > 0.3) * (P[:, 2] < 1.6) * (P[:, 2] > 0.7)
        d["col"] = mix(d["col"], tile(c_, "#8a50d0"), glow * (1 - seam) * (1 - across) * 0.55)
        return d
    out = [mould(c, 3000, 0.019, dressed, reach=0.07, bind=0.07).set(name="body", dens=1.15)]
    shirt = linen("#b5aa94", "#8a806c", "#d6ccb4", 0.05, along=1)
    for q, s in ((1, "L"), (-1, "R")):
        m = V(1, q, 1)
        k = Clay()
        k.ball(SH * m, 0.235, f"arm.{s}", 0.08)
        k.tube([SH * m, (SH + EL) / 2 * m, EL * m], [0.225, 0.205, 0.165], f"arm.{s}", 0.06)
        k.tube([EL * m, EL * 0.5 * m + WR * 0.5 * m, WR * m], [0.165, 0.165, 0.105], f"fore.{s}", 0.05)
        if s == "L":
            pal = WR + V(0.09, 0.0, -0.02)
            k.ball(pal, (0.125, 0.10, 0.085), "hand.L", 0.04)
            for y, l in ((0.085, 0.9), (0.030, 1.05), (-0.028, 1.05), (-0.080, 0.9)):
                k.tube([pal + V(0.06, y, 0.0), pal + V(0.06, y, 0) + V(0.10, 0.01, -0.02) * l, pal + V(0.06, y, 0) + V(0.15, 0.01, -0.09) * l], [0.046, 0.045, 0.030], "fingers.L", 0.014)
            k.tube([pal + V(-0.01, -0.06, 0.03), pal + V(0.06, -0.15, 0.03), pal + V(0.11, -0.16, -0.02)], [0.046, 0.044, 0.030], "hand.L", 0.02)
        else:
            k.ball(GRIP + V(-0.06, 0, 0), 0.105, "hand.R", 0.04)
            fist(k, "hand.R", GRIP, BEAM, 0.105)
        sk = fat()

        def sleeve(c_, m=m):
            a, b = sk(c_), shirt(c_)
            t = ((c_.P - SH * m) @ norm((EL - SH) * m)) / np.linalg.norm(EL - SH)
            fore = (c_.P - EL * m) @ norm((WR - EL) * m)
            k_ = step(0.02, -0.03, fore + 0.02 * np.sin(np.arctan2(c_.P[:, 2] - EL[2], c_.P[:, 0] - EL[0]) * 9)) * (t < 1.4)
            a["col"] = mix(a["col"], b["col"], k_)
            return a
        out.append(mould(k, 950, 0.013, sleeve, reach=0.05, bind=0.05).set(name="arm", dens=1.0))
    shoe = lambda c_: plain(c_, mix(tile(c_, "#2b2322"), tile(c_, "#5f4a40"), step(0.2, 0.7, c_.N[:, 2])), 0.45, edge="#a08672", edgy=0.7)
    for s in (1, -1):
        k = Clay()
        k.tube([(-0.16, 0.44 * s, 0.10), (0.06, 0.45 * s, 0.13), (0.26, 0.47 * s, 0.10)], [0.12, 0.145, 0.125], None, 0.04)
        k.tube([(-0.05, 0.44 * s, 0.12), (-0.05, 0.44 * s, 0.25)], [0.15, 0.155], None, 0.04)
        k.field(lambda P: P[:, 2] - 0.004, (-0.5, -0.8, -0.2), (0.6, 0.8, 0.004), None, 0.01, True)
        out.append(mould(k, 260, 0.014, shoe, reach=0.03).on(f"foot.{'L' if s > 0 else 'R'}").set(name="shoe", dens=0.9))
    return out


def waistcoat():
    """His best one, pinstriped; it has not met in the middle for a long while."""
    def brocade(c):
        x = np.degrees(np.arctan2(c.P[:, 1], c.P[:, 0] - BC[0]))
        k = np.sin(np.radians(x) * 11 + 0.3)
        a = mix(tile(c, "#4a3530"), tile(c, "#64493d"), step(0.35, 0.65, c.noise(0.4, 2, 6)))
        a = mix(a, tile(c, "#b59b78"), step(0.90, 0.95, k) * 0.9)
        a = mix(a, tile(c, "#33242a"), step(-0.90, -0.96, k))
        p = pressed(c.P)
        a = mix(a, tile(c, "#a98a6c"), step(0.55, 0.9, p) * 0.75)
        a = mix(a, tile(c, "#2b1d26"), step(0.05, 0.25, p) * step(0.55, 0.35, p) * 0.7)
        under = (c.N * (c.P - BC)).sum(1) < 0
        a = np.where(under[:, None], tile(c, "#4c3a58"), a)
        rim = c.q[:, 0]
        return plain(c, a, 0.9, edge="#cdb08a", edgy=0.6)
    out = []
    def half(u, v):
        az = 21 + 159 * u + 10 * np.sin(v * math.pi) * (1 - u) ** 3 * -1.0
        torn = 5 * np.abs(((u * 9) % 1) * 2 - 1)
        el = 52 - (52 + 40 - torn) * v
        q = round_(az, el, 0.030 + 0.030 * (1 - u) ** 6)
        return q + 0.055 * pressed(q)[..., None] * (q - BC) / np.linalg.norm(q - BC, axis=-1, keepdims=True)
    out += both(sheet(lambda u, v: half(1 - u, v), (24, 13), (170, 120), 0.032, brocade).on("vest").set(name="waistcoat", dens=1.05))
    # buttons that hold, each with its loop, and where others were
    for i, el in enumerate((40, 16, -12)):
        g = iron("#8d8a86", rusty=0.15)
        o = round_(0.0, el, 0.050)
        n = norm((o - BC) / BR)
        a_ = norm(np.cross(V(0, 0, 1), n))
        out.append(strap([round_(-19, el, 0.045), round_(-9, el, 0.052), round_(0, el, 0.050), round_(9, el, 0.052), round_(19, el, 0.045)], [norm((round_(a, el) - BC)) for a in (-19, -9, 0, 9, 19)], 0.035, 0.020, linen("#5f5547", "#3c342f", "#8a7c66", 0.05), lo=5, hi=40).on("belly").set(name="loop", dens=0.6))
        M = np.stack([n, a_, np.cross(n, a_)], 1)
        p = lathe([(0.0, 0.0), (0.0, 0.085), (0.022, 0.092), (0.040, 0.070), (0.034, 0.040), (0.040, 0.0)], 11, 40, g, 0.006)
        for q in (p.lo, p.hi):
            q.v = q.v @ M.T + o
        out.append(p.on(f"button{i}").set(name="button", dens=0.9))
    # the braces
    brace = linen("#6d5a47", "#4a3b33", "#9a836a", 0.05)
    for s in (1, -1):
        pts = [V(0.48, 0.25 * s, 1.72), V(0.34, 0.33 * s, 1.90), V(0.10, 0.37 * s, 1.985), V(-0.16, 0.36 * s, 1.955), V(-0.40, 0.31 * s, 1.80), V(-0.52, 0.27 * s, 1.62)]
        nn = [norm(V(p[0] + 0.06, p[1] * 0.3, p[2] - 1.50)) for p in pts]
        out.append(strap(pts, nn, 0.085, 0.026, brace, lo=8, hi=70).on("chest").set(name="brace", dens=0.7))
    return out


def napkin():
    def fn(u, v):
        s = (u - 0.5) * 2
        w = 0.20 + 0.24 * np.sin(np.clip(v, 0, 1) * math.pi * 0.62) * 1.0 - 0.34 * np.clip((v - 0.55) / 0.45, 0, 1)
        x = 0.42 + 0.36 * v - 0.16 * s * s * (0.6 + 0.4 * v) + 0.02 * np.sin(s * 5 + v * 3)
        z = 1.985 - 0.50 * v ** 1.15 - 0.03 * s * s
        return np.stack([x, s * w, z], -1)

    def cloth(c):
        d = linen("#cfc4ab", "#9c8f78", "#eae1cb", 0.06)(c)
        for (y, z, r), col in (((0.10, 1.72, 0.085), "#6a3f6e"), ((-0.13, 1.82, 0.06), "#7a5a3c"), ((-0.04, 1.60, 0.055), "#6a3f6e")):
            d["col"] = mix(d["col"], tile(c, col), step(r, r * 0.75, np.hypot(c.P[:, 1] - y, c.P[:, 2] - z) + 0.05 * (c.noise(0.08, 2, 8) - 0.5)) * 0.85)
        return d
    out = [sheet(lambda u, v: fn(u, v), (8, 7), (70, 80), 0.022, cloth).on(lambda P: (lambda t: {"collar": 1 - t, "bib": t})(smooth((1.90 - P[:, 2]) / 0.14))).set(name="napkin", dens=1.1)]
    a = np.linspace(0, TAU, 14, endpoint=False)
    n = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
    out.append(strap(V(0.20, 0, 1.99) + n * (0.245, 0.255, 0) + np.stack([0 * a, 0 * a, -0.05 * np.cos(a)], 1), n, 0.085, 0.040, cloth, closed=True, lo=14, hi=70).on("collar").set(name="knot", dens=0.9))
    for s in (1, -1):
        out.append(spur([(-0.05, 0.02 * s, 1.99), (-0.15, 0.10 * s, 2.06), (-0.27, 0.19 * s, 2.02)], [0.045, 0.060, 0.012], cloth, (5, 4), flat=0.5).on("collar").set(name="ear of the knot", dens=0.7))
    return out


def skull():
    c, o = Clay(), O
    c.ball(o + (-0.04, 0, 0.06), (0.200, 0.180, 0.165), "head", 0.05)
    c.ball(o + (0.09, 0, -0.06), (0.115, 0.115, 0.115), "head", 0.05)
    c.tube([o + (0.07, -0.140, 0.065), o + (0.165, 0, 0.055), o + (0.07, 0.140, 0.065)], [0.036, 0.048, 0.036], "head", 0.03)
    c.both("tube", [o + (0.14, 0.085, -0.055), o + (0.03, 0.150, -0.055), o + (-0.09, 0.135, -0.02)], [0.034, 0.040, 0.026], "head", 0.02)
    sock = o + V(0.140, 0.075, 0.008)
    c.both("ball", sock, (0.075, 0.050, 0.048), None, 0.015, cut=True)
    c.both("tube", [o + (0.22, 0.014, -0.045), o + (0.17, 0.022, -0.080)], [0.014, 0.022], None, 0.01, cut=True)
    bare = bone_face(sock, (0.082, 0.056, 0.052), "#bdb29f", "#7b6f62")
    out = [mould(c, 900, 0.009, bare, reach=0.03).on("head").set(name="head", dens=1.5)]
    eye = ball(0.030, 8, 20, ember("#fff0ff", "#b04cff", 1.0))
    out += both(eye.scale(0.8, 1.1, 0.9).move(*(sock + (-0.012, 0, 0.0))).on("head").set(name="eye", dens=1.6))
    j = Clay()
    j.both("tube", [o + (-0.05, 0.135, -0.09), o + (-0.01, 0.135, -0.20), o + (0.11, 0.090, -0.240), o + (0.185, 0.0, -0.235)], [0.038, 0.048, 0.050, 0.060], "jaw", 0.03, fine=9)
    out.append(mould(j, 360, 0.009, bone_face(None, col="#bdb29f", shade="#7b6f62"), reach=0.03).on("jaw").set(name="jaw", dens=1.1))
    fan = lambda z, l, n, r: [spur([o + (0.02 + r * math.cos(a), 0.115 * math.sin(a), z), o + (0.02 + (r + 0.01) * math.cos(a), 0.118 * math.sin(a), z + l)], [0.030, 0.018], fang("#e0d7c2"), (4, 2), (12, 8), flat=0.8) for a in np.radians(np.linspace(-58, 58, n))]
    for b, g in (("head", fan(-0.115, -0.050, 6, 0.165)), ("jaw", fan(-0.215, 0.050, 6, 0.160))):
        p = g[0]
        p.add(*g[1:])
        out.append(p.on(b).set(name="teeth", dens=1.0))
    out.append(ball(0.090, 6, 12, lambda c_: plain(c_, "#1a0d10", 0.6, edgy=0.1)).scale(1.3, 1.1, 0.8).move(*(o + (0.05, 0, -0.14))).on("head").set(name="maw", dens=0.3))
    for s in (1, -1):                                                                     # three hairs, combed over
        out.append(spur([o + (-0.10, 0.05 * s, 0.215), o + (0.02, 0.10 * s, 0.245), o + (0.13, 0.15 * s, 0.17)], [0.018, 0.020, 0.003], lambda c_: plain(c_, "#4a3f42", 0.7, edge="#857478", edgy=0.6), (4, 4)).on("head").set(name="hair", dens=0.5))
    pts = np.array(STALK)

    def who(P):
        b = smooth((P[:, 0] - (O[0] - 0.14)) / 0.25)
        return {"stalk1": 1 - b, "stalk2": b}

    def cane(c_):
        ringed = step(0.30, 0.0, np.abs(np.sin(c_.q[:, 0] * 14)))
        return plain(c_, mix(tile(c_, "#3a1d78"), tile(c_, "#7540c4"), step(0.05, 1.1, c_.q[:, 0])) * (1 - 0.3 * ringed)[:, None], 0.5, edge="#b890f4", edgy=0.6)
    out.append(limb(pts, [0.105, 0.090, 0.066, 0.046, 0.024], (7, 12), (32, 120), cane, up=(0, 1, 0)).on(who).set(name="stalk", dens=1.0, soft=70))
    out.append(tight(pts[-1] + (0, 0, 0.01), LAMP + (0, 0, 0.10), 0.017, lambda c_: plain(c_, "#7a46c8", 0.5, edgy=0.4)).on("thread").set(name="thread", dens=0.4, ghost=True))
    out += lamp(LAMP, 0.135, "bud")
    # the growth on his back, where he cannot reach it
    for at, d, l, r in (((-0.42, 0.0, 1.78), (-0.7, 0.0, 1.0), 0.46, 0.095), ((-0.40, 0.20, 1.74), (-0.7, 0.5, 0.9), 0.36, 0.080), ((-0.40, -0.20, 1.74), (-0.7, -0.5, 0.9), 0.38, 0.080),
                       ((-0.52, 0.09, 1.55), (-1.0, 0.3, 0.5), 0.30, 0.070), ((-0.52, -0.12, 1.52), (-1.0, -0.3, 0.45), 0.26, 0.065)):
        out.append(crystal(at, d, l, r, 5, int(l * 100), 0.4, growth(), 0.05, 0.06).on("hump").set(name="growth", dens=0.8))
    return out


def fork():
    """From the great table: as long as a hayfork."""
    X = BEAM
    Y = norm(np.cross(V(0, 0, 1), X))
    M = np.stack([X, Y, np.cross(X, Y)], 1)

    def put(p):
        for g in (p.lo, p.hi):
            g.v = g.v @ M.T + GRIP
        return p.on("fork")
    silver = lambda c: plain(c, mix(tile(c, "#6f7079"), mix(tile(c, "#a6a8b0"), tile(c, "#dfe0e2"), step(0.70, 0.9, c.noise(0.16, 2, 4) + 0.2 * c.N[:, 2])), step(0.30, 0.52, c.noise(0.16, 2, 4) + 0.18 * c.N[:, 2])), 0.35, edge="#f0efe8", edgy=0.8)
    out = [put(limb([(-0.78, 0, 0), (-0.60, 0, 0), (-0.25, 0, 0), (0.30, 0, 0), (0.62, 0, 0.0)], [0.060, 0.075, 0.046, 0.040, 0.052], (7, 7), (30, 120), silver, caps=(True, True))).set(name="handle", dens=1.0)]
    out.append(put(slab([(0.56, -0.05), (0.66, -0.15), (0.80, -0.165), (0.80, 0.165), (0.66, 0.15), (0.56, 0.05)], 0.050, 0.012, silver)).set(name="neck", dens=0.9))
    for y in (-0.135, -0.045, 0.045, 0.135):
        out.append(put(limb([(0.77, y, 0), (0.95, y, -0.030), (1.12, y, -0.020), (1.24, y, 0.03)], [0.030, 0.030, 0.026, 0.008], (6, 5), (20, 60), silver)).set(name="prong", dens=0.9))
    return out


def thin():
    """Who he was before he came to the first table. One sees it at the end only."""
    bone = lambda c_: plain(c_, mix(tile(c_, "#8f8472"), tile(c_, "#cabfaa"), step(0.1, 0.5, c_.noise(0.1, 2, 4) + 0.3 * c_.N[:, 2])), 0.7, edge="#e2d9c4", edgy=0.7)
    out = []
    k = Clay()
    k.tube([(-0.02, 0, 0.20), (-0.06, 0, 0.50), (-0.02, 0, 0.84)], [0.055, 0.042, 0.050], "tchest", 0.03)
    k.ball((-0.02, 0, 0.16), (0.10, 0.16, 0.085), "tchest", 0.04)
    k.both("tube", [(-0.02, 0.0, 0.80), (0.0, 0.14, 0.82), (-0.02, 0.215, 0.80)], [0.032, 0.030, 0.046], "tchest", 0.02)
    k.both("tube", [(-0.02, 0.215, 0.80), (-0.02, 0.27, 0.52)], [0.040, 0.032], "tarm.L", 0.02)
    k.both("tube", [(-0.02, 0.27, 0.52), (0.20, 0.28, 0.34)], [0.034, 0.026], "tfore.L", 0.02)
    k.both("ball", (0.235, 0.28, 0.315), (0.055, 0.040, 0.030), "tfore.L", 0.02)
    k.both("tube", [(0.0, 0.10, 0.14), (0.34, 0.20, 0.30)], [0.046, 0.036], "tchest", 0.02)
    k.both("tube", [(0.34, 0.20, 0.30), (0.62, 0.22, 0.06)], [0.038, 0.028], "tchest", 0.02)
    k.both("tube", [(0.62, 0.22, 0.05), (0.66, 0.24, 0.16)], [0.034, 0.024], "tchest", 0.02)
    out.append(mould(k, 900, 0.009, bone, reach=0.03, bind=0.03).set(name="thin", dens=0.9))
    for i in range(4):
        z, w = 0.74 - 0.085 * i, (0.13, 0.155, 0.15, 0.12)[i]
        out += both(spur([(-0.05, 0.02, z), (-0.01, w, z - 0.01), (0.09, w * 0.75, z - 0.045), (0.12, 0.02, z - 0.055)], [0.022, 0.026, 0.022, 0.018], fang("#cabfaa", "#8f8472"), (5, 5)).on("tchest").set(name="rib", dens=0.7))
    return out


GUESTS = (V(0.35, 0.25, 0.9), V(0.30, -0.30, 1.0), V(-0.30, 0.05, 1.0))


def guests():
    """Three of those he ate; they come out when he does."""
    out = []
    for i, at in enumerate(GUESTS):
        c = Clay()
        c.ball(at + (-0.02, 0, 0.02), (0.125, 0.105, 0.105), None, 0.03)
        c.ball(at + (0.065, 0, -0.05), (0.070, 0.068, 0.075), None, 0.03)
        sock = at + V(0.090, 0.046, 0.002)
        c.both("ball", sock, (0.046, 0.032, 0.032), None, 0.01, cut=True)
        out.append(mould(c, 300, 0.009, bone_face(sock, (0.052, 0.037, 0.037), "#b9b09c", "#6f5f73"), reach=0.02).on(f"guest{i}").set(name="guest", dens=0.9))
    return out


def swollen_one(textures=True):
    m = Model("swollen_one", "blight", size=2048)
    m.zoom = 1.86
    bones_of(m, J, (-0.06, 0, 1.46), (-0.02, 0, 0.90))
    b = m.bone
    b("belly", tuple(BC), "hips")
    b("hump", (-0.36, 0, 1.68), "chest")
    b("head", (0.14, 0, 1.96))                         # head, napkin, waistcoat and buttons outlast him (ride in the moves)
    b("collar", (0.20, 0, 1.99))
    b("vest", tuple(BC))
    b("jaw", tuple(O + V(-0.05, 0, -0.08)), "head")
    b("bib", (0.50, 0, 1.88), "collar")
    b("stalk1", tuple(STALK[0]), "head")
    b("stalk2", tuple(STALK[2]), "stalk1")
    b("thread", tuple(STALK[-1]), "stalk2")
    b("bud", tuple(LAMP), "thread")
    b("fingers.L", tuple(WR + V(0.13, 0, -0.02)), "hand.L")
    b("fork", tuple(GRIP))
    b("tip", tuple(GRIP + BEAM * 1.2), "hand.R")
    for i, el in enumerate((40, 16, -12)):
        b(f"button{i}", tuple(round_(0.0, el, 0.050)))
    for i, at in enumerate(GUESTS):
        b(f"guest{i}", tuple(at))
    b("tchest", (0, 0, 0.20))
    b("tarm.L", (-0.02, 0.215, 0.80), "tchest")
    b("tfore.L", (-0.02, 0.27, 0.52), "tarm.L")
    m.add(flesh(), waistcoat(), napkin(), skull(), fork(), thin(), guests())
    import swollen_one_moves
    swollen_one_moves.clips(m)
    m.build(textures)
    return m
