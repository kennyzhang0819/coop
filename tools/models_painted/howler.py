"""The Howler: the chapel's dog. It howled with the organ at every burial, and when they buried the organist it stayed on the grave, until the growth
found both. Now the organ is in its back and its ribs are the bellows, and it still calls for one person; everybody else comes. At the end of its
leash there is still a hand."""
from blight_bosses import *

SHO, ELB, WRI, PAW = V(0.34, 0.19, 0.90), V(0.20, 0.215, 0.55), V(0.31, 0.215, 0.22), V(0.34, 0.215, 0.07)
HIP, KNE, HOC, TOE = V(-0.54, 0.15, 0.88), V(-0.36, 0.20, 0.56), V(-0.70, 0.20, 0.31), V(-0.62, 0.20, 0.07)
RIB = V(0.16, 0, 0.88)                                    # the middle of the bellows
NECK = V(0.44, 0, 1.02)
O = V(0.80, 0, 1.33)
LAMP = V(1.20, 0, 1.44)
STALK = [O + V(-0.08, 0, 0.08), O + V(-0.10, 0, 0.30), O + V(0.10, 0, 0.44), O + V(0.32, 0, 0.40), O + V(0.40, 0, 0.26)]
TAIL = [V(-0.70, 0, 0.98), V(-0.90, 0, 0.92), V(-1.02, 0, 0.70), V(-1.06, 0, 0.44)]
COLLAR = V(0.50, 0.10, 0.94)                              # where the leash is tied
HAND = V(-0.40, 0.24, 0.06)                               # and where the other end lies
#        x      y     long   r     back  out
PIPES = ((0.30, 0.00, 1.06, 0.085, 20, 0), (0.14, 0.115, 0.92, 0.074, 27, 13), (0.14, -0.115, 0.98, 0.074, 27, -13), (-0.06, 0.10, 0.74, 0.064, 36, 15),
         (-0.06, -0.10, 0.68, 0.064, 36, -15), (-0.24, 0.07, 0.52, 0.054, 46, 14), (-0.24, -0.07, 0.56, 0.054, 46, -14))


def leash_at(a, h, n=5, sag=0.34):
    """From the collar to the hand: down, and then along the ground."""
    out = []
    for i in range(n):
        t = i / (n - 1)
        q = a + (h - a) * t
        q[2] = max(0.035, q[2] - sag * 4 * t * (1 - t)) if 0 < i < n - 1 else q[2]
        out.append(q)
    return out


LEASH = leash_at(COLLAR, HAND + V(0.15, 0.0, 0.0))


def pipe_way(i):
    b, o = math.radians(PIPES[i][4]), math.radians(PIPES[i][5])
    return norm(V(-math.sin(b), math.sin(o), math.cos(b)))


def pipe_foot(i):
    x, y = PIPES[i][:2]
    return V(x, y, 1.05 + 0.05 * (x > 0) - 0.3 * abs(y))


def fur(c):
    """Shaggy, in big locks that lie backward and down, earth in them."""
    P = c.P
    lock = np.sin(P[:, 0] * 13 + P[:, 2] * 17 + 9.0 * noise(P, 0.22, 2, 31) + 1.6 * np.sin(P[:, 2] * 9 - P[:, 0] * 6))
    a = mix(tile(c, "#3d343a"), tile(c, "#574b4d"), step(-0.95, -0.35, lock))
    a = mix(a, tile(c, "#746764"), step(0.50, 0.85, lock) * step(0.25, 0.6, c.noise(0.4, 2, 5) + 0.3 * c.N[:, 2]))
    a = mix(a, tile(c, "#47402f"), step(0.55, 0.15, P[:, 2]) * 0.45)
    # the bellows: pale ribs and violet leather between them
    k = step(1.10, 0.96, np.abs((P[:, 0] - 0.10) / 0.27) + 0.45 * np.abs((P[:, 2] - 0.86) / 0.22)) * (np.abs(P[:, 1]) > 0.10) * (P[:, 2] > 0.62) * (P[:, 2] < 1.10)
    s = np.sin((P[:, 0] + 0.35 * (P[:, 2] - 0.86)) * 48)
    a = mix(a, mix(tile(c, "#3a2352"), tile(c, "#7a4bb4"), step(-0.2, -0.9, s)), k)
    a = mix(a, tile(c, "#b9ae9a"), k * step(0.25, 0.55, s))
    d = plain(c, a, 0.9, edge="#a5968b", edgy=0.45)
    d["h"] += 0.010 * k * step(0.25, 0.55, s)
    return d


def body():
    c = Clay()
    c.ball(RIB, (0.38, 0.235, 0.265), "bellows", 0.08)
    c.ball((0.36, 0, 0.90), (0.20, 0.215, 0.24), "chest", 0.08)
    c.tube([(0.05, 0, 1.03), (-0.25, 0, 1.00), (-0.50, 0, 0.95)], [0.13, 0.12, 0.13], "waist", 0.07)
    c.ball((-0.52, 0, 0.90), (0.23, 0.185, 0.18), "hips", 0.07)
    c.tube([NECK + (-0.06, 0, -0.03), (0.58, 0, 1.16), (0.69, 0, 1.28)], [0.20, 0.165, 0.125], "neck", 0.06)
    c.both("tube", [SHO + (-0.02, -0.03, 0.06), SHO, ELB], [0.135, 0.125, 0.075], "farm.L", 0.05)
    c.both("tube", [ELB, (ELB + WRI) / 2, WRI], [0.075, 0.056, 0.048], "fshin.L", 0.03)
    c.both("tube", [WRI, PAW + (0, 0, 0.03)], [0.050, 0.056], "ffoot.L", 0.02)
    c.both("tube", [HIP + (0, -0.02, 0.04), (HIP + KNE) / 2 + (-0.02, 0.01, 0), KNE], [0.155, 0.145, 0.080], "thigh.L", 0.05)
    c.both("tube", [KNE, KNE * 0.5 + HOC * 0.5, HOC], [0.082, 0.064, 0.044], "shin.L", 0.03)
    c.both("tube", [HOC, TOE + (0, 0, 0.03)], [0.046, 0.050], "hock.L", 0.02)
    c.both("ball", PAW + (0.045, 0, -0.005), (0.110, 0.072, 0.056), "fpaw.L", 0.03)
    c.both("ball", TOE + (0.045, 0, -0.005), (0.110, 0.070, 0.056), "paw.L", 0.03)
    for i in range(3):
        y = -0.042 + 0.042 * i
        c.both("ball", PAW + (0.135, y, -0.020), (0.048, 0.026, 0.036), "fpaw.L", 0.012)
        c.both("ball", TOE + (0.135, y, -0.020), (0.048, 0.025, 0.036), "paw.L", 0.012)
    c.field(lambda P: P[:, 2] - 0.004, (-1.0, -0.6, -0.2), (0.8, 0.6, 0.004), None, 0.01, True)
    c.dent = lambda P: -0.016 * (noise(P, 0.16, 2, 50) - 0.5) + 0.007 * np.sin(P[:, 0] * 17 + P[:, 2] * 24 + 5.0 * noise(P, 0.30, 1, 31))
    out = [mould(c, 3200, 0.014, fur, reach=0.05, bind=0.05).set(name="body", dens=1.15)]
    nail = fang("#8f8472", "#4d4440")
    for at, b in ((PAW, "fpaw.L"), (TOE, "paw.L")):
        for i in range(3):
            y = -0.042 + 0.042 * i
            out += both(spur([at + (0.16, y, -0.01), at + (0.21, y * 1.1, -0.015), at + (0.235, y * 1.1, -0.055)], [0.018, 0.015, 0.003], nail, (4, 2), (10, 8)).on(b).set(name="claw", dens=0.6))
    # locks that stand away from it
    tuft = lambda path, r, b: out.append(spur(path, r, fur, (5, 4), (16, 30), flat=0.55).on(b).set(name="tuft", dens=0.7))
    for s in (1, -1):
        for x, z, l, b in ((0.66, 1.16, 0.26, "neck"), (0.56, 1.02, 0.30, "neck"), (0.44, 0.86, 0.30, "chest"), (0.60, 1.26, 0.22, "neck")):
            tuft([(x, 0.115 * s, z), (x - 0.06, 0.20 * s, z - l * 0.35), (x - 0.13, 0.20 * s, z - l)], [0.055, 0.060, 0.006], b)
        tuft([ELB * (1, s, 1) + (-0.02, 0, 0.08), ELB * (1, s, 1) + (-0.12, 0, 0.0), ELB * (1, s, 1) + (-0.17, 0, -0.12)], [0.050, 0.046, 0.005], f"farm.{'L' if s > 0 else 'R'}")
        tuft([HIP * (1, s, 1) + (-0.10, 0.03 * s, -0.06), HIP * (1, s, 1) + (-0.20, 0.03 * s, -0.20), HIP * (1, s, 1) + (-0.19, 0.03 * s, -0.36)], [0.060, 0.055, 0.005], f"thigh.{'L' if s > 0 else 'R'}")
        tuft([HOC * (1, s, 1) + (0.02, 0, 0.10), HOC * (1, s, 1) + (-0.07, 0, 0.02), HOC * (1, s, 1) + (-0.09, 0, -0.09)], [0.036, 0.034, 0.004], f"shin.{'L' if s > 0 else 'R'}")
    tuft([(0.50, 0, 0.86), (0.50, 0, 0.72), (0.43, 0, 0.55)], [0.09, 0.075, 0.006], "chest")
    # the tail, a feather of it
    pts = np.array(TAIL)

    def who(P):
        t = np.array([np.argmin(np.linalg.norm(spline(pts, np.linspace(0, 1, 31)) - p, axis=1)) / 30 for p in P]) * 3
        w = [np.clip(1 - np.abs(t - i - 0.4), 0, 1) for i in range(3)]
        w[0], w[2] = np.where(t < 0.4, 1, w[0]), np.where(t > 2.4, 1, w[2])
        return {f"tail{i + 1}": w[i] for i in range(3)}
    out.append(limb(pts, [0.075, 0.062, 0.070, 0.010], (7, 9), (30, 90), fur, up=(0, 1, 0)).on(who).set(name="tail", dens=0.9, soft=70))
    for i, l in ((1, 0.22), (2, 0.20)):
        for s in (1, -1):
            a = V(*TAIL[i])
            out.append(spur([a, a + (-0.07, 0.05 * s, -0.09), a + (-0.05, 0.07 * s, -l)], [0.045, 0.042, 0.004], fur, (5, 3), (14, 24), flat=0.5).on(f"tail{i + 1 if i < 3 else 3}").set(name="tail lock", dens=0.6))
    return out


def organ():
    """Seven pipes, the longest over the shoulders; the growth has made the wind chest."""
    out = []
    for i, (x, y, l, r, _, _) in enumerate(PIPES):
        d = pipe_way(i)
        a_ = norm(np.cross(V(0, 1, 0), d))                                               # toward his head
        M = np.stack([d, np.cross(a_, d), a_], 1)
        o = pipe_foot(i)

        def put(p, M=M, o=o):
            for g in (p.lo, p.hi):
                g.v = g.v @ M.T + o
            return p

        def tin(c, M=M, o=o, l=l, r=r):
            q = (c.P - o) @ M
            out_ = np.hypot(q[:, 1], q[:, 2])
            n = c.noise(0.20, 2, 4)
            a = mix(tile(c, "#26232d"), tile(c, "#403c49"), step(0.30, 0.55, n + 0.25 * np.sin(np.arctan2(q[:, 2], q[:, 1]) * 2)))
            a = mix(a, tile(c, "#6f6a78"), step(0.78, 0.90, n + 0.22 * np.sin(np.arctan2(q[:, 2], q[:, 1]) * 2 + 0.6)))
            a = mix(a, tile(c, "#5b7a66"), step(0.62, 0.72, c.noise(0.22, 2, 17)) * step(0.5 * l, 0.1, q[:, 0]) * 0.7)
            band = np.abs(q[:, 0] - 0.88 * l)
            a = mix(a, tile(c, "#1f1c27"), step(0.030, 0.022, band))
            # the mouth: a dark slit under a shield, looking forward
            f = np.abs(np.arctan2(q[:, 1], q[:, 2]))
            lip = step(0.90, 0.80, f) * step(0.060, 0.048, np.abs(q[:, 0] - 0.19 * l - 0.03))
            a = mix(a, tile(c, "#1c1222"), lip)
            shield = step(0.90, 0.80, f + np.clip((q[:, 0] - 0.19 * l - 0.09) / 0.17, 0, 1)) * (q[:, 0] > 0.19 * l + 0.08) * (q[:, 0] < 0.19 * l + 0.25)
            a = mix(a, tile(c, "#a9a5ae"), shield * 0.8)
            within = (out_ < r * 0.90) & (q[:, 0] > 0.5 * l)
            a = np.where(within[:, None], mix(tile(c, "#e9c8ff"), tile(c, "#5a26a8"), step(0.74 * l, 0.98 * l, q[:, 0])), a)
            dd = plain(c, a, 0.45, edge="#8a8594", edgy=0.55)
            dd["emit"] = np.where(within, 0.8 * step(l, 0.72 * l, q[:, 0]), 0.0)
            return dd
        p = lathe([(-0.06, 0.0), (-0.05, r * 0.45), (0.09 * l, r * 0.97), (0.095 * l, r), (l - 0.035, r * 1.02), (l - 0.025, r * 1.20), (l, r * 1.20), (l, r * 0.84), (0.72 * l, r * 0.78), (0.72 * l, 0.0)], 12, 56, tin, 0.008)
        out.append(put(p).on(f"pipe{i}").set(name="pipe", dens=1.0))
    k = Clay()
    k.tube([(0.36, 0, 1.06), (0.14, 0, 1.07), (-0.10, 0, 1.03), (-0.34, 0, 0.99)], [0.10, 0.15, 0.13, 0.07], "chest", 0.05)
    for i in range(7):
        k.ball(pipe_foot(i) + pipe_way(i) * 0.03, PIPES[i][3] * 1.15, "chest" if PIPES[i][0] > 0 else "waist", 0.04)

    def knot(c_):
        n = c_.noise(0.2, 2, 21)
        return plain(c_, mix(tile(c_, "#3a1d78"), tile(c_, "#6a36b8"), step(0.3, 0.7, n)), 0.5, edge="#b08af0", edgy=0.6)
    out.append(mould(k, 800, 0.012, knot, reach=0.05, bind=0.05).set(name="wind chest", dens=0.9))
    for s in (1, -1):                                                                    # its roots run down between the ribs
        for x, l in ((0.30, 0.28), (0.10, 0.36), (-0.12, 0.26)):
            out.append(spur([(x, 0.10 * s, 1.06), (x - 0.03, 0.225 * s, 0.97), (x - 0.02, 0.255 * s, 0.97 - l * 0.6), (x + 0.04, 0.22 * s, 0.97 - l)], [0.045, 0.040, 0.030, 0.005], growth(glow=0.3), (5, 6)).on("bellows").set(name="root", dens=0.7))
    return out


def skull():
    c, o = Clay(), O
    c.ball(o + (-0.03, 0, 0.02), (0.145, 0.118, 0.115), "head", 0.04)
    c.tube([o + (0.05, 0, -0.01), o + (0.20, 0, -0.045), o + (0.36, 0, -0.070)], [0.088, 0.064, 0.056], "head", 0.04)
    c.ball(o + (0.385, 0, -0.050), (0.034, 0.044, 0.032), "head", 0.02)
    c.tube([o + (0.065, -0.095, 0.060), o + (0.115, 0, 0.055), o + (0.065, 0.095, 0.060)], [0.030, 0.034, 0.030], "head", 0.02)
    c.both("tube", [o + (0.15, 0.058, -0.055), o + (0.04, 0.110, -0.050), o + (-0.08, 0.100, -0.02)], [0.022, 0.028, 0.020], "head", 0.016)
    sock = o + V(0.095, 0.066, 0.016)
    c.both("ball", sock, (0.052, 0.036, 0.032), None, 0.012, cut=True)
    bare = bone_face(sock, (0.060, 0.042, 0.038), "#bdb29f", "#75695e")

    def face(c_):
        a, b = bare(c_), fur(c_)
        k = step(-0.02, -0.08, c_.P[:, 0] - o[0] + 0.05 * np.sin(c_.P[:, 1] * 50))
        for n in ("col",):
            a[n] = mix(a[n], b[n], k)
        nose = step(0.055, 0.045, np.linalg.norm(c_.P - (o + V(0.395, 0, -0.045)), axis=1))
        a["col"] = mix(a["col"], tile(c_, "#2a2028"), nose)
        return a
    out = [mould(c, 1000, 0.008, face, reach=0.03).on("head").set(name="head", dens=1.5)]
    eye = ball(0.024, 8, 20, ember("#fff0ff", "#b04cff", 1.0))
    out += both(eye.scale(0.9, 1.1, 0.8).move(*(sock + (-0.008, 0, 0.0))).on("head").set(name="eye", dens=1.6))
    for s, n in ((1, "L"), (-1, "R")):
        out.append(spur([o + (-0.05, 0.085 * s, 0.09), o + (-0.12, 0.16 * s, 0.17), o + (-0.22, 0.215 * s, 0.13), o + (-0.27, 0.225 * s, 0.02)], [0.046, 0.062, 0.050, 0.006], fur, (5, 6), flat=0.4).on(f"ear.{n}").set(name="ear", dens=0.9))
    j = Clay()
    j.both("tube", [o + (-0.03, 0.090, -0.070), o + (0.06, 0.072, -0.125), o + (0.20, 0.042, -0.135), o + (0.34, 0.0, -0.140)], [0.028, 0.034, 0.028, 0.032], "jaw", 0.02, fine=9)
    out.append(mould(j, 360, 0.008, bone_face(None, col="#bdb29f", shade="#75695e"), reach=0.03).on("jaw").set(name="jaw", dens=1.1))
    ivory = fang("#e0d7c2")
    for b, rows in (("head", ((0.355, 0.034, -0.105, -0.095, 0.022), (0.29, 0.048, -0.095, -0.045, 0.016), (0.235, 0.054, -0.090, -0.045, 0.016), (0.175, 0.060, -0.085, -0.045, 0.017))),
                    ("jaw", ((0.325, 0.026, -0.130, 0.080, 0.018), (0.26, 0.036, -0.125, 0.042, 0.015), (0.205, 0.046, -0.120, 0.042, 0.015), (0.145, 0.056, -0.110, 0.042, 0.016)))):
        g = [spur([o + (x, y * s, z), o + (x + 0.006, y * s * 1.06, z + l)], [r, 0.003], ivory, (4, 2), (10, 8)) for x, y, z, l, r in rows for s in (1, -1)]
        p = g[0]
        p.add(*g[1:])
        out.append(p.on(b).set(name="teeth", dens=1.0))
    tongue = lambda c_: plain(c_, mix(tile(c_, "#4d2a78"), tile(c_, "#8a55c8"), step(0.3, 0.7, c_.noise(0.1, 2, 4))), 0.4, edge="#c09af0", edgy=0.5)
    out.append(limb([o + (0.02, 0, -0.10), o + (0.16, 0, -0.105), o + (0.30, 0, -0.110)], [0.045, 0.042, 0.020], (6, 4), (24, 40), tongue).on("jaw").set(name="tongue", dens=0.7))
    pts = np.array(STALK)

    def who(P):
        b = smooth((P[:, 0] - (O[0] - 0.06)) / 0.18)
        return {"stalk1": 1 - b, "stalk2": b}

    def cane(c_):
        ringed = step(0.30, 0.0, np.abs(np.sin(c_.q[:, 0] * 18)))
        return plain(c_, mix(tile(c_, "#3a1d78"), tile(c_, "#7540c4"), step(0.05, 0.8, c_.q[:, 0])) * (1 - 0.3 * ringed)[:, None], 0.5, edge="#b890f4", edgy=0.6)
    out.append(limb(pts, [0.066, 0.056, 0.042, 0.030, 0.018], (7, 11), (30, 110), cane, up=(0, 1, 0)).on(who).set(name="stalk", dens=1.0, soft=70))
    out.append(tight(pts[-1] + (0, 0, 0.01), LAMP + (0, 0, 0.07), 0.013, lambda c_: plain(c_, "#7a46c8", 0.5, edgy=0.4)).on("bud").set(name="thread", dens=0.4, ghost=True))
    out += lamp(LAMP, 0.095, "bud")
    return out


def cloth():
    """The altar cloth they laid over the two of them, and the collar."""
    def fn(u, v):
        s = (u - 0.5) * 2
        a = s * math.radians(118)
        x = -0.16 - 0.52 * v - 0.03 * np.cos(s * 9) * np.abs(s)
        r = np.interp(x, [-0.70, -0.50, -0.30, -0.14], [0.205, 0.235, 0.20, 0.19])
        down = np.clip(np.abs(a) - 1.35, 0, None)
        y = r * np.sin(np.clip(a, -1.35, 1.35)) * 1.02 + np.sign(s) * 0.05 * down
        z = 0.925 + 0.045 * smooth((x + 0.5) / 0.3) + r * np.cos(np.clip(a, -1.35, 1.35)) * 0.96 - 0.50 * down * (1 - 0.10 * np.abs(((v * 5) % 1) * 2 - 1))
        return np.stack([x, y, z], -1)

    def altar(c):
        d = linen("#b9ae97", "#8d8069", "#ddd3bb", 0.06, along=1)(c)
        u, v = c.q[:, 0], c.q[:, 1]
        x = c.P[:, 0]
        edge = np.minimum(np.abs(x + 0.24), np.abs(x + 0.60))
        d["col"] = mix(d["col"], tile(c, "#6d5578"), step(0.026, 0.020, edge))
        cross = np.minimum(np.maximum(np.abs(c.P[:, 1]) - 0.022, np.abs(x + 0.42) - 0.11), np.maximum(np.abs(x + 0.385) - 0.022, np.abs(c.P[:, 1]) - 0.075)) 
        d["col"] = mix(d["col"], tile(c, "#6d5578"), step(0.004, -0.004, cross) * (c.N[:, 2] > 0.2))
        d["col"] = mix(d["col"], tile(c, "#6a5a42"), step(0.66, 0.56, c.P[:, 2] + 0.06 * (c.noise(0.1, 2, 7) - 0.5)) * 0.8)
        return d
    who = lambda P: (lambda t, d: {"waist": (1 - t) * (1 - d), "hips": t * (1 - d), "pall.L": d * (P[:, 1] > 0), "pall.R": d * (P[:, 1] <= 0)})(smooth((-0.22 - P[:, 0]) / 0.25), smooth((0.86 - P[:, 2]) / 0.15))
    out = [sheet(lambda u, v: fn(1 - u, v), (16, 6), (140, 70), 0.020, altar).on(who).set(name="altar cloth", dens=1.0)]
    d = norm(V(0.60, 0, 0.80))
    b_ = V(0, 1, 0)
    a_ = np.cross(b_, d)
    t = TAU * np.arange(16) / 16
    n = np.cos(t)[:, None] * a_ + np.sin(t)[:, None] * b_
    at = V(0.505, 0, 1.085)
    out.append(strap(at + n * np.array([0.205]), n, 0.090, 0.034, lambda c: plain(c, mix(tile(c, "#2c2226"), tile(c, "#463735"), step(0.3, 0.7, c.noise(0.15, 2, 3))), 0.7, edge="#75605a", edgy=0.6), closed=True, lo=16, hi=80).on("neck").set(name="collar", dens=0.9))
    tag = at + a_ * 0.222 * (1 if a_[2] < 0 else -1)
    out.append(lathe([(-0.012, 0.0), (-0.012, 0.050), (0.012, 0.050), (0.012, 0.0)], 10, 40, iron("#8d8a86", rusty=0.15), 0.005).move(*(tag + V(0.012, 0, -0.030))).on("neck").set(name="tag", dens=0.7))
    return out


def leash():
    pts = np.array(LEASH)

    def who(P):
        d = np.stack([np.linalg.norm(P - (pts[i] + pts[i + 1]) / 2, axis=1) for i in range(4)], 1)
        w = np.exp(-(d / 0.16) ** 2) + 1e-6
        w /= w.sum(1, keepdims=True)
        return {f"leash{i + 1}": w[:, i] for i in range(4)}
    out = [limb(pts, [0.021] * 5, (5, 16), (16, 130), hemp(turns=40)).on(who).set(name="leash", dens=0.7)]
    h = HAND
    a = TAU * np.arange(12) / 12
    loop = np.stack([h[0] - 0.02 + 0.13 * np.cos(a), h[1] + 0.075 * np.sin(a), h[2] + 0.0 * a], 1)
    out.append(limb(np.vstack([loop, loop[:1]]), [0.019] * 13, (5, 12), (14, 60), hemp(turns=30), caps=(False, False)).on("mhand").set(name="loop", dens=0.6))
    bone = lambda c_: plain(c_, mix(tile(c_, "#8f8472"), tile(c_, "#d0c6b0"), step(0.1, 0.5, c_.noise(0.08, 2, 4) + 0.3 * c_.N[:, 2])), 0.7, edge="#ece4d0", edgy=0.7)
    k = Clay()
    k.tube([h + (-0.30, 0, 0.0), h + (-0.17, 0, 0.01), h + (-0.10, 0, 0.02)], [0.042, 0.032, 0.040], "mhand", 0.02)
    k.ball(h + (-0.03, 0, 0.03), (0.085, 0.078, 0.034), "mhand", 0.02)
    out.append(mould(k, 260, 0.008, bone, reach=0.03).on("mhand").set(name="palm", dens=1.0))
    for y, l in ((0.062, 0.9), (0.022, 1.05), (-0.020, 1.05), (-0.060, 0.92)):
        o = h + V(0.04, y, 0.035)
        out.append(spur([o, o + V(0.085, y * 0.15, 0.022) * l, o + V(0.150, y * 0.2, -0.005) * l, o + V(0.175, y * 0.2, -0.055) * l], [0.022, 0.021, 0.018, 0.006], bone, (5, 5)).on("mfingers").set(name="finger", dens=0.9))
    o = h + V(-0.04, -0.06, 0.03)
    out.append(spur([o, o + V(0.05, -0.065, 0.01), o + V(0.11, -0.075, -0.03)], [0.023, 0.021, 0.006], bone, (5, 4)).on("mhand").set(name="thumb", dens=0.9))
    cuff = linen("#4f4a5c", "#2e2a39", "#756f82", 0.03)
    ring = np.stack([0 * a, np.cos(a), np.sin(a)], 1)
    out.append(strap(h + V(-0.27, 0, 0.005) + ring * 0.052, ring, 0.12, 0.018, cuff, closed=True, lo=10, hi=40).on("mhand").set(name="cuff", dens=0.8))
    for p in out[1:]:
        for g in (p.lo, p.hi):
            g.v = (g.v - h) * 1.4 + h
            g.v[:, 2] += 0.015
    return out


def howler(textures=True):
    m = Model("howler", "blight", size=2048)
    m.zoom = 2.0
    b = m.bone
    b("waist", (-0.18, 0, 0.98))
    b("hips", (-0.46, 0, 0.94), "waist")
    b("chest", (0.06, 0, 0.98), "waist")
    b("bellows", tuple(RIB), "chest")
    b("neck", tuple(NECK), "chest")
    b("head", (0.71, 0, 1.30), "neck")
    b("jaw", tuple(O + V(-0.02, 0, -0.08)), "head")
    b("ear.L", tuple(O + V(-0.06, 0.09, 0.10)), "head")
    b("stalk1", tuple(STALK[0]), "head")
    b("stalk2", tuple(STALK[1]), "stalk1")
    b("bud", tuple(STALK[-1]), "stalk2")
    b("tip", tuple(O + V(0.38, 0, -0.11)), "head")
    b("farm.L", tuple(SHO), "chest")
    b("fshin.L", tuple(ELB), "farm.L")
    b("ffoot.L", tuple(WRI), "fshin.L")
    b("fpaw.L", tuple(PAW), "ffoot.L")
    b("thigh.L", tuple(HIP), "hips")
    b("shin.L", tuple(KNE), "thigh.L")
    b("hock.L", tuple(HOC), "shin.L")
    b("paw.L", tuple(TOE), "hock.L")
    for i in range(3):
        b(f"tail{i + 1}", tuple(TAIL[i]), f"tail{i}" if i else "hips")
    b("pall.L", (-0.42, 0.22, 0.88), "hips")
    for i in range(7):
        b(f"pipe{i}", tuple(pipe_foot(i)), "chest" if PIPES[i][0] > 0 else "waist")
    for i in range(4):
        b(f"leash{i + 1}", tuple(LEASH[i]))
    b("mhand", tuple(HAND))
    b("mfingers", tuple(HAND + V(0.056, 0, 0.06)), "mhand")
    m.add(body(), organ(), skull(), cloth(), leash())
    import howler_moves
    howler_moves.clips(m)
    m.build(textures)
    return m
