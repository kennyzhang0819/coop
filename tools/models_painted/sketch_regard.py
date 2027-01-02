"""A sketch, not a unit: the Regard (docs/roster.md), attention with nobody behind it. Lids of ivory lames that turn on two brass hinges like a visor;
behind them no ball and no head, only a hollow and a light that looks. Around it, like a slow collar, a dozen small ones that look elsewhere,
until they do not. Seen by tools/sketch_shot.gd."""
import math

from blight_brush import *
from model import *

C = V(0, 0, 2.66)                                        # the middle of the eye
WIDE = 1.34                                              # how much broader than high
R = 0.80
TEAL, PALE = "#0f8f8c", "#c9fff4"
UP, LOW = 6, 4                                           # lames of the upper and the lower lid
EYES = 12


def ivory(base="#d6caae", dark="#9a8a70", light="#f3ecd8", line=14.0, teal=0.0, root=None):
    """Worn: broad warm tones, hair cracks along the grain, brown where hands or rain have gone. teal: how near it is to the light."""
    def f(c):
        n = c.noise(0.5, 2, 12)
        g = c.streak(0.02, 0.5, 2, 31)
        a = mix(tile(c, base), tile(c, light), step(0.52, 0.72, n * 0.6 + 0.4 * g))
        a = mix(a, tile(c, dark), step(0.36, 0.16, n * 0.7 + 0.3 * g) * 0.75)
        if root is not None:
            a = mix(a, tile(c, root[0]), step(root[2], root[1], np.linalg.norm((c.P - C) * (1, 1 / WIDE, 1), axis=1) + 0.10 * (n - 0.5)))
        crack = np.abs(noise(c.P * (1, 1, 1), 0.33, 2, 77) - 0.5)
        a = mix(a, tile(c, "#54473b"), step(0.010, 0.003, crack) * step(0.45, 0.6, c.noise(0.7, 1, 5)))
        if teal:
            near = step(0.95, 0.35, np.linalg.norm(c.P - (C + V(0.42, 0, 0)), axis=1)) * teal
            a = mix(a, tile(c, "#3fa9a0"), near * np.clip(-(c.N @ norm(V(0.3, 0, 0))) * 0 + 0.55, 0, 1))
        return plain(c, a, 0.75, edge="#fbf4e0", edgy=0.7)
    return f


def brass(c):
    n = c.noise(0.16, 2, 4)
    a = mix(tile(c, "#6e4f2a"), tile(c, "#a67c3e"), step(0.30, 0.55, n + 0.25 * c.N[:, 2]))
    a = mix(a, tile(c, "#e0bd74"), step(0.66, 0.85, n + 0.35 * c.N[:, 2]))
    return plain(c, a, 0.4, edge="#f2d796", edgy=0.8)


def on_eye(a, f, r):
    """a from corner to corner, f up from the front, radians."""
    return np.stack([r * np.cos(a) * np.cos(f), r * WIDE * np.sin(a), r * np.cos(a) * np.sin(f)], -1) + C


def lame(i, upper):
    """One blade of the visor as it stands half shut; its edge toward the opening lies over the next."""
    s = 1 if upper else -1
    r = R + 0.05 - 0.030 * i * (1 if upper else 1) + (0.012 if upper else 0)
    w = math.radians(27 if i else 25)

    def fn(u, v, r=r):
        a = np.radians(-86 + 172 * u)
        f = s * w * v
        lip = 0.035 * np.exp(-(v / 0.10) ** 2)                              # the rim toward the opening stands up
        return on_eye(a, f, r + lip - 0.02 * v)
    f = fn if not upper else (lambda u, v: fn(1 - u, v))
    skin0 = ivory(teal=0.8 if i == 0 else 0.3)

    def skin(c):
        d = skin0(c)
        q = (c.P - C) / (1, WIDE, 1)
        el = np.degrees(np.arctan2(q[:, 2], q[:, 0])) * s
        a = np.degrees(np.arcsin(np.clip(q[:, 1] / np.maximum(np.linalg.norm(q, axis=1), 1e-6), -1, 1)))
        out_ = (c.N * q).sum(1) > 0
        rim = step(2.6, 1.9, el) * out_
        b = brass(c)
        d = lay(d, b, rim)
        # engraved: three fine lines along it, and rays toward the corners
        for at in (7.0, 9.0):
            d["col"] = mix(d["col"], tile(c, "#6d5c48"), step(0.55, 0.25, np.abs(el - at)) * out_ * 0.8)
        ray = np.abs(((a / 8.0) % 1) - 0.5) * 8
        d["col"] = mix(d["col"], tile(c, "#7d6b54"), step(0.55, 0.20, ray) * step(10.0, 10.6, el) * step(19, 17, el) * out_ * 0.7)
        inner = ~out_
        glow = step(0.9, 0.35, np.linalg.norm(c.P - (C + V(0.45, 0, 0)), axis=1))
        d["col"] = np.where(inner[:, None], mix(tile(c, "#1a2426"), tile(c, "#2f8f88"), glow), d["col"])
        return d
    out = [sheet(f, (26, 5), (200, 50), 0.030, skin).on(f"{'u' if upper else 'l'}{i}").set(name="lame", dens=1.0)]
    if i == 0:                                                              # the lashes: fine rods of brass
        n = 15 if upper else 9
        for k in range(n):
            a = math.radians(-66 + 132 * k / (n - 1))
            p = on_eye(np.array(a), np.array(s * 0.02), r + 0.03)
            o = norm(V(math.cos(a) * 1.0, WIDE * math.sin(a) * 0.9, 0))
            l = (0.34 if upper else 0.20) * (0.75 + 0.45 * abs(math.sin(a)) + 0.10 * (k % 2))
            out.append(spur([p, p + o * l * 0.5 + V(0, 0, s * l * 0.10), p + o * l * 0.85 + V(0, 0, s * l * 0.42), p + o * l * 0.95 + V(0, 0, s * l * 0.80)], [0.014, 0.012, 0.009, 0.002], brass, (4, 5), (10, 24)).on(f"{'u' if upper else 'l'}{i}").set(name="lash", dens=0.7))
    return out


def blades():
    """The crest and the train: long ivory leaves that stand behind it, as rays stand round something holy that has left."""
    out = []
    def leaf(psi, long, wide, back, r0, skin, name, curve=0.25, bend=0.16):
        d = V(0, math.sin(psi), math.cos(psi))
        t = V(0, math.cos(psi), -math.sin(psi))
        o = C + V(-0.16 - back, 0, 0) + d * (r0 * (1 + (WIDE - 1) * abs(math.sin(psi)) ** 1.5))
        bow = -bend * long * math.sin(2 * psi) * (1 if math.cos(psi) > 0 else 1)     # the points lean toward the upright

        def fn(u, v):
            s = (u - 0.5) * 2
            w = wide * np.interp(v, [0, 0.10, 0.28, 0.45, 0.65, 0.85, 1.0], [0.55, 0.80, 1.0, 0.92, 0.62, 0.27, 0.015])
            x = -0.95 * np.abs(s) ** 1.2 * w - curve * long * 0.35 * v ** 2
            return o + d * (long * v)[..., None] + t * (s * w + bow * v ** 2)[..., None] + np.stack([x, 0 * x, 0 * x], -1)

        def painted(c, d=d, t=t, o=o, bow=bow, long=long):
            k = skin(c)
            y = (c.P - o) @ d / long
            x = (c.P - o) @ t - bow * np.clip(y, 0, 1) ** 2
            k["col"] = mix(k["col"], k["col"] * 0.72, step(0.004, -0.004, x * (1 if math.sin(psi) >= 0 else -1)) * 0.8)    # one half of each in its own shade
            rib = step(0.012, 0.007, np.abs(x)) * step(0.80, 0.70, y)
            k = lay(k, brass(c), rib)
            tip = step(0.90, 0.94, y)
            return lay(k, brass(c), tip)
        out.append(sheet(lambda u, v: fn(1 - u, v), (4, 12), (40, 140), 0.026, painted).on(name).set(name="blade", dens=1.0))
    far = ivory("#9c8d76", "#64574a", "#c2b499", root=("#1d1c1d", 0.85, 1.45))
    near = ivory("#d6caae", "#9a8a70", "#f3ecd8", root=("#4a3f36", 0.80, 1.05))
    for k in range(8):                                                      # behind, darker, between the others
        a = math.radians(-70 + 20 * k)
        leaf(a, 0.70 + 1.35 * abs(math.cos(a)) ** 2.2, 0.125, 0.18, 0.66, far, "crest")
    for k in range(9):
        a = math.radians(-80 + 20 * k)
        leaf(a, 0.50 + 1.55 * abs(math.cos(a)) ** 2.4, 0.150, 0.0, 0.70, near, "crest")
    for k in range(6):
        a = math.radians(180 - 50 + 20 * k)
        leaf(a, 0.60 + 1.70 * abs(math.cos(a)) ** 4, 0.120, 0.16, 0.66, far, "train")
    for k in range(7):
        a = math.radians(180 - 60 + 20 * k)
        leaf(a, 0.42 + 2.20 * abs(math.cos(a)) ** 5, 0.145, 0.0, 0.70, near, "train", 0.10)
    # the band they are set in, and the hinges
    t = TAU * np.arange(48) / 48
    ring = np.stack([0 * t, np.sin(t), np.cos(t)], 1)
    out.append(strap(C + V(-0.10, 0, 0) + ring * (1, R * WIDE * 1.02, R * 1.02), ring, 0.10, 0.045, brass, closed=True, lo=40, hi=160).on("crest").set(name="band", dens=0.9))
    for s in (1, -1):
        at = C + V(0, s * (R * WIDE + 0.03), 0)
        out.append(lathe([(-0.16, 0.0), (-0.15, 0.150), (-0.03, 0.165), (0.02, 0.140), (0.035, 0.080), (0.085, 0.070), (0.11, 0.0)], 16, 60, brass, 0.008, "x").rot("z", 90 * s).move(*at).on("crest").set(name="hinge", dens=1.0))
    return out


def look():
    """There is no ball: a dish of fine rays, hung in the dark, and in it the light."""
    out = []
    def dish(u, v):
        a = TAU * u
        r = 0.50 * v + 0.10 * (1 - v)
        return np.stack([0.20 + 0.20 * v ** 2, r * np.cos(a), r * np.sin(a)], -1) + C

    def rays(c):
        q = c.P - C
        r = np.hypot(q[:, 1], q[:, 2])
        a = np.arctan2(q[:, 2], q[:, 1])
        k = np.sin(a * 42 + 2.2 * np.sin(a * 7)) * 0.5 + 0.5
        deep = mix(tile(c, "#0a1f24"), tile(c, "#135a5d"), step(0.2, 0.8, k))
        bright = mix(tile(c, "#17898a"), tile(c, "#7fe9dc"), step(0.3, 0.9, k))
        x = mix(bright, deep, step(0.16, 0.40, r + 0.05 * (k - 0.5)))
        x = mix(x, tile(c, "#071318"), step(0.44, 0.49, r))
        d = plain(c, x, 0.5, edgy=0.0, dirt=0.0)
        d["emit"] = 0.75 * step(0.46, 0.14, r)
        return d
    out.append(sheet(lambda u, v: dish(1 - u, v), (36, 4), (240, 60), 0.016, rays).on("iris").set(name="iris", dens=1.4))
    for r, x, w in ((0.53, 0.42, 0.030), (0.385, 0.40, 0.016)):
        t = TAU * np.arange(40) / 40
        ring = np.stack([0 * t, np.cos(t), np.sin(t)], 1)
        out.append(strap(C + V(x, 0, 0) + ring * r, ring, w * 1.6, w, brass, closed=True, lo=32, hi=120).on("iris").set(name="ring", dens=0.9))
    # the pupil: upright, as in what hunts
    light = lambda c: dict(plain(c, mix(tile(c, "#6ff3e2"), tile(c, "#f2fffb"), step(0.10, 0.02, np.abs(c.P[:, 1] - C[1]) + 0.05 * np.abs(c.P[:, 2] - C[2]))), 0.4, edgy=0.0, dirt=0.0), emit=np.full(c.n, 1.0, np.float32))
    out.append(ball(1.0, 22, 60, light).scale(0.05, 0.080, 0.260).move(*(C + V(0.33, 0, 0))).on("pupil").set(name="pupil", dens=1.2))
    # the hollow: one sees that there is nothing
    def bowl(u, v):
        a = TAU * u
        e = math.pi / 2 * v
        return np.stack([-0.14 - 0.34 * np.cos(e), R * WIDE * 0.97 * np.sin(e) * np.cos(a), R * 0.97 * np.sin(e) * np.sin(a)], -1) + C
    out.append(sheet(lambda u, v: bowl(1 - u, v), (28, 6), (100, 40), 0.02, lambda c: plain(c, mix(tile(c, "#0a1013"), tile(c, "#123238"), step(0.9, 0.3, np.linalg.norm(c.P - C, axis=1))), 0.9, edgy=0.1)).on("crest").set(name="hollow", dens=0.5))
    return out


def place(i):
    a = TAU * (i + 0.35) / EYES
    wob = (0.06, -0.22, 0.10, 0.34, 0.02, 0.26, -0.20, 0.30, 0.05, 0.28, -0.10, -0.24)[i]
    r = (0.150, 0.098, 0.190, 0.110, 0.140, 0.095, 0.165, 0.105, 0.150, 0.120, 0.175, 0.105)[i]
    return V(1.30 * math.cos(a), 1.72 * math.sin(a), 1.62 - 0.42 * math.cos(a) + wob), r


def small(i):
    """One of the collar: two cups of ivory, a slit between them, the same light, and a tail."""
    at, r = place(i)
    b = f"e{i}"
    out = []
    lid = 0.30 + 0.10 * (i % 3)
    for s in (1, -1):
        def cup(u, v, s=s):
            a = np.radians(-88 + 176 * u)
            f = (lid + (math.pi - 0.55 - lid) * v) * s if s > 0 else -(0.34 + (math.pi * 0.93 - 0.34 - 0.55) * v)
            q = r * (1 + 0.05 * np.exp(-(v / 0.06) ** 2)) * (1.0 if s > 0 else 0.97)
            return np.stack([q * np.cos(a) * np.cos(f), q * 1.22 * np.sin(a), q * np.cos(a) * np.sin(f)], -1) + at
        skin0 = ivory("#c6b797", "#86745c", "#ebe1c8")

        def skin(c, s=s):
            d = skin0(c)
            q = (c.P - at) / (1, 1.22, 1)
            el = np.arctan2(q[:, 2] * s, q[:, 0])
            out_ = (c.N * q).sum(1) > 0
            d = lay(d, brass(c), step((lid if s > 0 else 0.34) + 0.22, (lid if s > 0 else 0.34) + 0.12, el) * out_)
            d["col"] = np.where(out_[:, None], d["col"], tile(c, "#15393c"))
            return d
        f_ = cup if s < 0 else (lambda u, v, g=cup: g(1 - u, v))
        out.append(sheet(f_, (12, 7), (60, 50), r * 0.10, skin).on(b).set(name="small lid", dens=0.9))
    glow = lambda c: dict(plain(c, mix(tile(c, "#149a97"), tile(c, "#eafffa"), step(0.55, 0.15, np.hypot((c.P - at)[:, 1], (c.P - at)[:, 2] * 0.6) / r)), 0.4, edgy=0.0, dirt=0.0), emit=np.full(c.n, 1.0, np.float32))
    dark = lambda c: plain(c, mix(tile(c, "#0d2429"), tile(c, "#1b6e70"), step(0.75, 0.3, np.hypot((c.P - at)[:, 1], (c.P - at)[:, 2]) / r)), 0.5, edgy=0.0)
    out.append(ball(r, 12, 30, dark).scale(0.55, 0.80, 0.80).move(*(at + V(r * 0.12, 0, 0))).on(b).set(name="small dish", dens=1.0))
    out.append(ball(r, 14, 34, glow).scale(0.16, 0.20, 0.52).move(*(at + V(r * 0.64, 0, 0))).on(b).set(name="small light", dens=1.0))
    for up in (1, -1):                                                       # a crest and a train, as the great one has
        for psi, l in (((0, 2.5),) if up > 0 else ((0, 4.6),)):
            d = V(0, math.sin(math.radians(psi)), up * math.cos(math.radians(psi)))
            t = V(0, d[2], -d[1])

            def fn(u, v, d=d, t=t, l=l):
                q = (u - 0.5) * 2
                w = r * 0.36 * np.interp(v, [0, 0.16, 0.5, 1.0], [0.75, 1.0, 0.5, 0.02])
                return at + V(-0.25 * r, 0, 0) + d * (r * (0.80 + l * v))[..., None] + t * (q * w)[..., None] + np.stack([-0.8 * np.abs(q) * w - 0.35 * r * v ** 2, 0 * u, 0 * u], -1)
            sk = ivory()
            out.append(sheet((lambda u, v, f=fn: f(1 - u, v)) if up > 0 else (lambda u, v, f=fn: f(1 - u, v)), (4, 5), (20, 50), r * 0.16, lambda c, d=d, l=l: lay(sk(c), brass(c), step(0.86, 0.92, ((c.P - at) @ d / r - 0.80) / l))).on(b).set(name="small blade", dens=0.9))
    return out


def sketch_regard(textures=True):
    m = Model("sketch_regard", "neutral", size=2048, ground=False)
    b = m.bone
    b("all", tuple(C))
    b("crest", tuple(C + V(-0.2, 0, 0.3)), "all")
    b("train", tuple(C + V(-0.2, 0, -0.6)), "all")
    b("iris", tuple(C + V(0.1, 0, 0)), "all")
    b("pupil", tuple(C + V(0.33, 0, 0)), "iris")
    for i in range(UP):
        b(f"u{i}", tuple(C), "all")
    for i in range(LOW):
        b(f"l{i}", tuple(C), "all")
    for i in range(EYES):
        b(f"e{i}", tuple(place(i)[0]))
    m.add(blades(), look())
    for i in range(UP):
        m.add(lame(i, True))
    for i in range(LOW):
        m.add(lame(i, False))
    for i in range(EYES):
        m.add(small(i))
    from mathutils import Matrix, Vector

    ELSE = [(70, -10), (-40, 25), (110, 5), (30, 40), (-95, -15), (160, 10), (-60, 30), (15, -35), (-130, 0), (85, 30), (-25, -25), (50, 12)]

    def pose(p, t):
        """0: half shut, and everybody looks elsewhere. 1: open, and all of them look at you."""
        for i in range(UP):
            f = (9 + 17 * i) * (1 - t) + (47 + 6.5 * i) * t
            p.turn(f"u{i}", y=-f)
        for i in range(LOW):
            f = (23 + 17 * i) * (1 - t) + (41 + 8 * i) * t
            p.turn(f"l{i}", y=f)
        p.turn("iris", z=-16 * (1 - t) - 13 * t, y=12 * (1 - t))
        p.size("pupil", (1, 1.25 * (1 - t) + 0.75 * t, 0.8 * (1 - t) + 1.25 * t))
        p.turn("all", y=3 * (1 - t))
        you = Vector((9.0 * math.cos(math.radians(14)), -9.0 * math.sin(math.radians(14)), 3.0))           # the second picture is taken from there
        for i in range(EYES):
            at = Vector(place(i)[0])
            w = (you - at).normalized()
            yaw, up = math.degrees(math.atan2(w.y, w.x)), -math.degrees(math.asin(w.z))
            p.turn(f"e{i}", y=ELSE[i][1] * (1 - t) + up * t)
            p.turn(f"e{i}", z=ELSE[i][0] * (1 - t) + yaw * t)
    m.clip("idle", 1.0, pose, False)
    m.build(textures)
    return m
