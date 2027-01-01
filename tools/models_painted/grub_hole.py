"""The Grub Hole: a well, and what has grown in it. A grub has swallowed the bucket, and the light that was in it: it shines through its belly,
and the rope still runs out of its mouth to the windlass. Nobody turns the crank but the growth; every time it is drawn up a little, clutches
the rope, and slides back, for it has long been too fat for the shaft. The owner's colour is the rag on the rope."""
from blight_houses import *
from model import *
from stone_brother import boulder

RIM = 0.44                                             # how high the ring of stones stands
DRUM = V(0, 0.46, 1.92)
MOUTH = V(0, -0.10, 1.24)
SPINE = np.array([V(0, 0.02, -0.05), V(0, 0.05, 0.28), V(0, 0.06, 0.55), V(0, 0.03, 0.82), V(0, -0.03, 1.04)])
WIDE = (0.50, 0.53, 0.50, 0.43, 0.33)
BONES = ("seg0", "seg1", "seg2", "seg3")
AT = (0.05, 0.34, 0.62, 0.86)                          # where its bones sit
KNOT = V(0, 0.10, 1.53)                                # where the rag is tied
SMALL = ((-0.62, -0.42, 0.50, 40), (0.70, -0.16, 0.52, 160), (0.30, -0.92, 0.10, 205))
OUT = norm(DRUM + V(0, -0.11, 0) - MOUTH)


def who(P):
    """The bones of its back share it, each a ring."""
    z = P[:, 2]
    at = np.array(AT)
    w = np.stack([np.clip(1 - np.abs(z - a) / 0.26, 0, 1) for a in at], 1) + 1e-4
    w[z < at[0], 1:] = 0
    w[z > at[-1], :-1] = 0
    w /= w.sum(1, keepdims=True)
    return {b: w[:, i].astype(np.float32) for i, b in enumerate(BONES)}


def wet(c):
    """Stones that never dry: cold blue grey, a green foot, a bright edge where the water stands."""
    n = c.noise(0.20, 2, 8)
    a = mix(tile(c, "#3d464f"), tile(c, "#66717a"), step(0.25, 0.65, n + 0.25 * c.N[:, 2]))
    a = mix(a, tile(c, "#414a38"), step(0.20, 0.06, c.P[:, 2] + 0.14 * (c.noise(0.2, 2, 12) - 0.5)))
    return plain(c, a, 0.45, edge="#b6c4cc", edgy=0.8)


def skin_of(glow=True, size=1.0):
    def f(c):
        n = c.noise(0.3 * size, 2, 7)
        a = mix(tile(c, "#a79a88"), tile(c, "#d3c7b0"), step(0.25, 0.70, n + 0.25 * c.N[:, 2]))
        a = mix(a, tile(c, "#85696a"), step(-0.004, -0.030 * size, c.q[:, 0]))             # in the folds
        d = plain(c, a, 0.45, edge="#f4ecd8", edgy=0.45)
        if glow:
            q = (c.P - V(0, -0.34, 0.66)) / (0.33, 0.5, 0.30)
            k = step(1.15, 0.25, np.linalg.norm(q, axis=1)) * step(0.1, -0.3, c.N[:, 1])
            hoop = np.minimum(np.abs(q[:, 2] - 0.42), np.abs(q[:, 2] + 0.42)) * (np.abs(q[:, 0]) < 0.62) + (np.abs(q[:, 0]) >= 0.62)
            d["col"] = mix(d["col"], tile(c, "#b06cf4"), np.clip(k * 1.5, 0, 1))
            d["col"] = mix(d["col"], tile(c, "#f8e6ff"), step(0.45, 0.95, k))
            shade = step(0.12, 0.05, hoop) * step(0.2, 0.5, k)                              # the bucket stands out dark against its light
            d["col"] = mix(d["col"], tile(c, "#7a3ec4"), shade * 0.8)
            d["emit"] = np.maximum(d["emit"], k * (0.95 - 0.5 * shade))
        return d
    return f


def grub():
    n = 7                                                                            # rings
    t = np.linspace(0, 1, 60)
    line, r = spline(SPINE, t), np.interp(t, np.linspace(0, 1, 5), WIDE)
    c = Clay()

    def fn(P):
        f = np.interp(P[:, 2], line[:, 2], t)
        mid = np.stack([np.interp(P[:, 2], line[:, 2], line[:, i]) for i in range(3)], 1)
        # the folds lie deep, and the belly hangs over them
        R = np.interp(f, t, r) * (0.90 + 0.115 * np.abs(np.sin(math.pi * f * n)) ** 0.55)
        d = P - mid
        return np.where(P[:, 2] >= line[-1, 2], np.linalg.norm(d / (1, 1, 0.75), axis=1) - R, np.hypot(d[:, 0], d[:, 1] * 1.03) - R) * 0.8
    c.field(fn, (-0.62, -0.62, 0.05), (0.62, 0.66, 1.42), "seg1")
    deep = lambda P: np.stack([_fold(P, line, r, t, n), P[:, 0], P[:, 1]], 1)
    out = [mould(c, 1100, 0.0135, skin_of(False), reach=0.04, q=deep).on(who).set(name="grub", dens=1.3)]
    # the light in it is a skin of its own over the belly (bones lit0 to lit3), which shrinks out of sight when it bursts
    g = Clay()
    g.field(lambda P: np.maximum(fn(P) - 0.012, (np.linalg.norm((P - V(0, -0.34, 0.66)) / (0.33, 0.5, 0.30), axis=1) - 1.22) * 0.30), (-0.62, -0.68, 0.05), (0.62, 0.20, 1.20), "seg1")
    hide_ = lambda P: fn(P) < -0.03
    out.append(mould(g, 260, 0.0125, skin_of(), reach=0.03, q=deep, drop=hide_).on(lambda P: {b.replace("seg", "lit"): w for b, w in who(P).items()}).set(name="belly light", dens=1.3, ghost=True))
    # the head: two plates of horn, a round wet mouth, four hooks that hold the rope
    u = OUT
    x = V(1, 0, 0)
    y = norm(np.cross(u, x))
    horn_ = lambda c_: plain(c_, mix(tile(c_, "#3a2320"), tile(c_, "#633d30"), step(0.3, 0.7, c_.noise(0.16, 2, 4))), 0.4, edge="#b08468", edgy=0.8)
    h = Clay()
    h.tube([MOUTH - u * 0.16, MOUTH - u * 0.04, MOUTH + u * 0.03], [0.26, 0.235, 0.165], "head", 0.03)
    h.ball(MOUTH + u * 0.07, (0.125, 0.125, 0.15), None, 0.03, cut=True)
    for s in (1, -1):
        h.ball(MOUTH - u * 0.02 + x * 0.175 * s + y * -0.10 - u * 0.03, (0.055, 0.055, 0.055), None, 0.012, cut=True)
    out.append(mould(h, 420, 0.011, horn_, reach=0.03).on("head").set(name="head", dens=1.2))
    out.append(ball(0.13, 6, 18, lambda c_: plain(c_, "#1c0d18", 0.5, edgy=0.1)).move(*(MOUTH - u * 0.055)).on("head").set(name="throat", dens=0.5))
    for s in (1, -1):                                                                  # eyes like wet peppercorns, three a side
        for a, b, rr in ((0.175, -0.10, 0.040), (0.218, -0.02, 0.028), (0.120, -0.175, 0.028)):
            out.append(ball(rr, 7, 18, lambda c_: plain(c_, mix(tile(c_, "#17131c"), tile(c_, "#e8dcff"), step(0.93, 0.97, c_.N @ norm(V(-0.3, -0.6, 0.9)))), 0.2, edgy=0.2)).move(*(MOUTH - u * 0.03 + x * a * s + y * b - u * 0.02)).on("head").set(name="eye", dens=1.4))
    for i, a in enumerate((35, 145, 215, 325)):
        o = x * math.cos(math.radians(a)) + y * math.sin(math.radians(a))
        out.append(spur([MOUTH + o * 0.15 - u * 0.03, MOUTH + o * 0.20 + u * 0.08, MOUTH + o * 0.13 + u * 0.17, MOUTH + o * 0.045 + u * 0.175], [0.046, 0.044, 0.030, 0.004], fang("#a0755a", "#4a2c26"), (6, 5)).on(("hookL", "hookR", "hookR", "hookL")[i]).set(name="hook", dens=1.0))
    for s, b in ((1, "L"), (-1, "R")):                                                  # legs far too short for it
        for j, (z, yy, w) in enumerate(((0.98, -0.20, 0.30), (0.78, -0.24, 0.37), (0.56, -0.30, 0.42))):
            a = V(w * s, yy, z)
            out.append(spur([a * (0.9, 0.9, 1), a + V(0.13 * s, -0.10, 0.06), a + V(0.13 * s, -0.20, 0.17), a + V(0.07 * s, -0.22, 0.25)], [0.048, 0.042, 0.030, 0.004], fang("#8a5a42", "#4a2c26"), (6, 5)).on(f"leg{j}.{b}").set(name="leg", dens=0.9))
    for at, d, l, rr in (((0.05, 0.42, 0.90), (0.1, 0.8, 1), 0.34, 0.085), ((-0.22, 0.42, 0.62), (-0.5, 1, 0.8), 0.32, 0.08), ((0.26, 0.42, 0.56), (0.6, 1, 0.7), 0.28, 0.075)):
        out.append(crystal(at, d, l, rr, 6, 7, skin=growth(glow=0.6)).on("seg3" if at[2] > 0.8 else "seg2").set(name="crystal", dens=0.8))
    return out


def _fold(P, line, r, t, n):
    """Below 0: how deep in a fold between two rings."""
    f = np.interp(P[:, 2], line[:, 2], t)
    return 0.115 * np.interp(f, t, r) * (np.abs(np.sin(math.pi * f * n)) ** 0.55 - 0.62)


def well():
    out = []
    rnd = np.random.default_rng(5)
    for j, (z, n, r) in enumerate(((0.10, 11, 0.73), (0.31, 11, 0.70))):
        for i in range(n):
            a = TAU * (i + 0.5 * j + 0.3) / n
            if j and i in (8,):                                                       # one has been pushed out
                continue
            s = rnd.uniform(0.93, 1.07)
            p = box(0.385 * s, 0.25, 0.225, 0.035, wet, top=(0.92, 0.94)).rot("x", rnd.uniform(-5, 5)).rot("z", math.degrees(a) + 90 + rnd.uniform(-4, 4))
            out.append(p.scale(1, 1, 1).move(r * math.cos(a), r * math.sin(a), z + rnd.uniform(-0.012, 0.014)).on("ground").set(name="stone", dens=0.8))
    out.append(box(0.36, 0.25, 0.21, 0.035, wet, top=(0.93, 0.9)).rot("y", 14).rot("z", 28).move(-0.44, -0.86, 0.11).on("ground").set(name="stone", dens=0.8))
    out.append(lathe([(0.02, 0.0), (0.02, 0.60), (0.34, 0.60), (0.34, 0.62), (0.0, 0.62)], 20, 48, lambda c: plain(c, "#1b1622", 0.5, edgy=0.1), 0.0, "z").on("ground").set(name="shaft", dens=0.4))
    for s in (1, -1):                                                                  # two posts, one sunk
        out.append(box(0.13, 0.13, 1.96, 0.016, beam, top=(0.85, 0.85)).move(0, 0, 0.98).rot("y", 3 * s).rot("x", -2 if s > 0 else 3).move(0.72 * s, 0.50, 0.06).on("frame").set(name="post", dens=0.7))
        out.append(box(0.08, 0.08, 0.50, 0.012, beam).rot("x", 40).move(0.74 * s, 0.68, 0.34).on("frame").set(name="strut", dens=0.5))
    return out


def windlass():
    logs = lambda c: plain(c, mix(tile(c, "#3b3330"), tile(c, "#5d534c"), step(0.3, 0.7, noise(c.P * (0.3, 1, 1), 0.10, 2, 3))), 0.9, edge="#94887a", edgy=0.7)
    out = [lathe([(-0.84, 0.0), (-0.84, 0.05), (-0.56, 0.055), (-0.56, 0.115), (0.56, 0.115), (0.56, 0.055), (0.87, 0.05), (0.87, 0.0)], 11, 40, logs, 0.008, "x").move(*DRUM).on("drum").set(name="drum", dens=0.8)]

    def twist(c):
        a = np.arctan2(c.P[:, 1] - DRUM[1], c.P[:, 2] - DRUM[2])
        k = np.abs(((c.P[:, 0] + a * 0.048 / TAU) / 0.048) % 1 - 0.5)
        return plain(c, mix(tile(c, "#81786a"), tile(c, "#4a4238"), step(0.34, 0.48, k)), 0.95, edge="#c2b8a2", edgy=0.5)
    out.append(lathe([(-0.25, 0.0), (-0.25, 0.135), (-0.16, 0.165), (0.14, 0.165), (0.22, 0.135), (0.22, 0.0)], 12, 44, twist, 0.008, "x").move(*DRUM).on("drum").set(name="rope wound", dens=0.9))
    c_ = DRUM + V(0.85, 0, 0)                                                          # the crank
    out.append(limb([c_, c_ + (0.02, 0, -0.22)], [0.030, 0.028], (6, 3), (20, 20), iron(rusty=0.8), up=(0, 1, 0)).on("drum").set(name="crank", dens=0.6))
    out.append(limb([c_ + (-0.0, 0, -0.21), c_ + (0.10, 0.004, -0.215)], [0.032, 0.032], (6, 3), (20, 20), iron(rusty=0.8)).on("drum").set(name="crank", dens=0.6))
    top, low = DRUM + V(0, -0.155, 0), MOUTH - OUT * 0.05

    def tied(P):
        f = np.clip((top[2] - P[:, 2]) / (top[2] - low[2]), 0, 1)
        return {"frame": 1 - f, "head": f}

    def hemp(c):
        k = np.abs(((c.P[:, 2] + 0.03 * np.arctan2(c.N[:, 1], c.N[:, 0]) / math.pi) / 0.06) % 1 - 0.5)
        return plain(c, mix(tile(c, "#8f8676"), tile(c, "#4a4238"), step(0.34, 0.48, k)), 0.95, edge="#c2b8a2", edgy=0.5)
    out.append(tight(top, low, 0.036, hemp).on(tied).set(name="rope", dens=0.9, ghost=True))
    return out


def rag():
    def cloth(k):
        def fn(u, v):
            s = (0.5 - u) * 2 * k
            w = 0.07 + 0.22 * v ** 0.8
            tip = 1 - 0.22 * np.abs(((u * 2.5) % 1) * 2 - 1)
            return np.stack([KNOT[0] + 0.03 * k + w * s + 0.18 * k * v, KNOT[1] - 0.055 - 0.05 * v - 0.030 * np.cos(s * 5) * v, KNOT[2] - 0.52 * v * tip * (1 if k > 0 else 0.78)], -1)
        return fn
    out = []
    for k, b in ((1, "ragL"), (-1, "ragR")):
        out.append(sheet(cloth(k) if k > 0 else (lambda u, v: cloth(-1)(1 - u, v)), (6, 6), (50, 60), 0.014, dyed()).on(lambda P, b=b: (lambda t: {"rag": 1 - t, b: t})(smooth((KNOT[2] - 0.03 - P[:, 2]) / 0.12))).set(name="rag", dens=1.1, through=0.4))
    out.append(ball(0.062, 7, 18, dyed()).scale(1.5, 1.2, 1.0).move(*(KNOT + (0, -0.03, 0))).on("rag").set(name="knot", dens=0.9))
    return out


def grown():
    """The growth: up the post and round the crank; that is who turns it."""
    d = DRUM + V(0.88, 0, -0.21)
    P = [V(0.88, 0.66, 0.02), V(0.94, 0.50, 0.40), V(0.90, 0.36, 0.90), V(0.92, 0.46, 1.36), d + (0.02, -0.02, 0.0)]

    def on(Q):
        t = smooth((Q[:, 2] - 0.25) / 0.6)
        b = smooth((Q[:, 2] - 1.15) / 0.45)
        return {"ground": 1 - t, "vine": t * (1 - b), "grip": b}
    out = [limb(P, [0.105, 0.090, 0.072, 0.058, 0.046], (8, 12), (30, 90), cane(1.7), up=(1, 0, 0)).on(on).set(name="vine", soft=75, dens=0.9, reach=0.05)]
    for a in (0, 120, 240):
        o = V(0, math.cos(math.radians(a)), math.sin(math.radians(a)))
        out.append(spur([d + (-0.03, 0, 0), d + o * 0.06, d + o * 0.065 + (0.06, 0, 0), d + o * 0.02 + (0.10, 0, 0)], [0.030, 0.027, 0.02, 0.003], cane(0.3), (5, 4)).on("grip").set(name="finger", dens=0.7))
    for a, r, w in ((205, 0.95, 0.085), (118, 0.93, 0.08), (-62, 0.90, 0.07)):           # and out between the stones
        e = V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0)
        s = V(-e[1], e[0], 0)
        out.append(spur([e * 0.60 + (0, 0, 0.34), e * 0.76 + (0, 0, 0.46), e * 0.90 + s * 0.04 + (0, 0, 0.24), e * r + s * 0.10 + (0, 0, 0.05), e * r * 0.98 + s * 0.28 + (0, 0, 0.035)], [w, w, w * 0.85, w * 0.6, 0.008], cane(0.9), (7, 8), (24, 50)).on("ground").set(name="root", dens=0.8, reach=0.05))
    return out


def young():
    """Three small ones that want up too."""
    out = []
    for i, (x, y, z, a) in enumerate(SMALL):
        c = Clay()
        for j, r in enumerate((0.062, 0.078, 0.082, 0.072)):
            c.ball((-0.15 + 0.095 * j, 0, 0.07), (0.064, r, r), f"y{i}", 0.012)
        out.append(mould(c, 190, 0.0085, skin_of(False, 0.4), reach=0.03, q=lambda P: np.stack([0.02 * np.cos((P[:, 0] + 0.15) / 0.095 * TAU) + 0.004, P[:, 1], P[:, 2]], 1)).rot("z", a).move(x, y, z).on(f"y{i}").set(name="young", dens=1.0))
        out.append(ball(0.052, 7, 20, lambda c_: plain(c_, mix(tile(c_, "#3a2320"), tile(c_, "#633d30"), step(0.3, 0.7, c_.noise(0.06, 2, 4))), 0.4, edge="#b08468", edgy=0.8)).move(0.205, 0, 0.075).rot("z", a).move(x, y, z).on(f"y{i}").set(name="head", dens=0.9))
    return out


def grub_hole(textures=True):
    m = Model("grub_hole", "blight")
    b = m.bone
    b("ground", (0, 0, 0))
    b("frame", (0, 0.50, 0.05))
    b("drum", tuple(DRUM), "frame")
    at = [spline(SPINE, np.array([np.interp(z, SPINE[:, 2], np.linspace(0, 1, 5))]))[0] for z in AT]
    for i, q in enumerate(at):
        b(f"seg{i}", tuple(q), f"seg{i - 1}" if i else None)
        b(f"lit{i}", tuple(q), f"seg{i}")
    b("head", tuple(MOUTH - OUT * 0.16), "seg3")
    b("hookL", tuple(MOUTH + V(0.15, 0, -0.03)), "head")
    b("hookR", tuple(MOUTH + V(-0.15, 0, -0.03)), "head")
    for s, n in ((1, "L"), (-1, "R")):
        for j, (z, yy, w, up) in enumerate(((0.98, -0.20, 0.30, "seg3"), (0.78, -0.24, 0.37, "seg2"), (0.56, -0.30, 0.42, "seg2"))):
            b(f"leg{j}.{n}", (w * s, yy, z), up)
    b("rag", tuple(KNOT))
    b("ragL", tuple(KNOT + (0.04, -0.055, -0.05)), "rag")
    b("ragR", tuple(KNOT + (-0.04, -0.055, -0.05)), "rag")
    b("vine", (0.94, 0.50, 0.40))
    b("grip", (0.93, 0.40, 1.15), "vine")
    for i, (x, y, z, _) in enumerate(SMALL):
        b(f"y{i}", (x, y, z))
    m.add(torn_ground(0.95, 1.0), well(), grub(), windlass(), rag(), grown(), young())
    import grub_hole_moves
    grub_hole_moves.clips(m)
    m.build(textures)
    return m
