"""Night Freight: a whole train of the dead, and it too follows a light. The growth has come up its chimney like smoke and hangs a lamp
before the eyes of the giant's skull it wears for a face; so it runs, biting, the way the lamp goes. On its boiler lies the earth of
the graveyard it was dug out of, with the stones still in it; behind, where the driver stood, a chapel in the owner's colour."""
from blight_rails import *
from model import *

O = V(2.02, 0, 1.52)                                 # the middle of the skull
AXIS, ROUND = 1.50, 0.70                             # the boiler
R1, R2 = 0.62, 0.31
WHEELS = {"A": (-1.42, R1), "B": (0.02, R1), "C": (1.28, R2)}
STACK = V(1.16, 0, 2.95)                             # the chimney's mouth
TOP, LIGHT = V(3.02, 0, 3.10), V(3.06, 0, 2.48)


def face():
    c = Clay()
    o = O
    c.ball(o + (-0.02, 0, 0.10), (0.56, 0.74, 0.70), "head", 0.10)
    c.tube([o + (0.20, -0.56, 0.24), o + (0.56, 0, 0.16), o + (0.20, 0.56, 0.24)], [0.15, 0.20, 0.15], "head", 0.09)
    c.both("tube", [o + (0.50, 0.30, -0.24), o + (0.16, 0.62, -0.24), o + (-0.25, 0.62, -0.10)], [0.12, 0.15, 0.11], "head", 0.07)
    c.ball(o + (0.46, 0, -0.36), (0.25, 0.34, 0.25), "head", 0.08)
    sock = o + (0.50, 0.30, -0.02)
    c.both("ball", sock, (0.27, 0.22, 0.17), None, 0.05, cut=True)
    c.both("tube", [o + (0.80, 0.06, -0.14), o + (0.60, 0.10, -0.26)], [0.05, 0.09], None, 0.03, cut=True)
    out = [mould(c, 1300, 0.026, bone_face(sock, (0.30, 0.24, 0.19), "#a49d90", "#6f6862"), reach=0.08).on("head").set(name="head", dens=1.1)]
    eye = ball(0.15, 8, 20, ember("#fbe6ff", "#a040ff", 1.0, by=lambda c_: step(0.3, 0.95, c_.N[:, 0] * 0.8 + c_.N[:, 2] * 0.5)))
    out += both(eye.scale(0.8, 1.15, 0.72).move(*(sock + (-0.10, 0.01, 0.0))).on("head").set(name="eye", dens=1.0))
    top = [spur([o + (x, y, -0.48), o + (x + 0.04, y * 1.05, -0.48 - l)], [0.085, 0.012], fang("#c6beac"), (5, 2), (12, 10)) for x, y, l in ((0.62, 0.10, 0.20), (0.62, -0.10, 0.20), (0.50, 0.28, 0.27), (0.50, -0.28, 0.27), (0.24, 0.50, 0.20), (0.24, -0.50, 0.20))]
    top[0].add(*top[1:])
    out.append(top[0].on("head").set(name="teeth", dens=0.8))
    out.append(ball(0.42, 7, 14, lambda c_: plain(c_, "#1a0d14", 0.6, edgy=0.1)).scale(1.0, 1.15, 0.75).move(*(o + (0.02, 0, -0.50))).on("head").set(name="maw", dens=0.2))
    # the jaw is the plough: ribs and tusks that comb the track
    j = Clay()
    way = [o + (-0.20, 0.64, -0.36), o + (0.06, 0.70, -0.72), o + (0.42, 0.50, -0.84), o + (0.72, 0.0, -0.84)]
    j.both("tube", way, [0.11, 0.14, 0.14, 0.15], "jaw", 0.06, fine=9)
    out.append(mould(j, 460, 0.024, bone_face(None, col="#a49d90", shade="#6f6862"), reach=0.07).on("jaw").set(name="jaw", dens=1.0))
    for (x, y, z), (dx, dy), l in (((0.72, 0.0, -0.90), (0.38, 0.0), 1.0), ((0.60, 0.25, -0.90), (0.34, 0.12), 0.96), ((0.42, 0.48, -0.90), (0.26, 0.20), 0.92), ((0.18, 0.64, -0.86), (0.16, 0.24), 0.86)):
        a = o + (x, y, z)
        t = spur([a + (0, 0, 0.06), a + V(dx * 0.55, dy * 0.7, -0.20 * l), a + V(dx * 0.95, dy, -0.38 * l), a + V(dx * 1.25, dy, -0.54 * l)], [0.085, 0.080, 0.058, 0.010], fang("#b9b1a0"), (6, 4)).on("jaw").set(name="tusk", dens=0.8)
        out += both(t) if y else [t]
    low = [spur([o + (x, y, -0.76), o + (x - 0.02, y, -0.76 + l)], [0.080, 0.012], fang("#c6beac"), (5, 2), (12, 10)) for x, y, l in ((0.70, 0.0, 0.20), (0.58, 0.22, 0.25), (0.58, -0.22, 0.25), (0.34, 0.52, 0.22), (0.34, -0.52, 0.22))]
    low[0].add(*low[1:])
    out.append(low[0].on("jaw").set(name="teeth", dens=0.8))
    # iron that holds it on
    out.append(lathe([(1.50, 0.74), (1.52, 0.86), (1.72, 0.86), (1.76, 0.76)], 16, 60, brass(), 0.02).move(0, 0, AXIS + 0.03).on("boiler").set(name="collar", dens=0.8))
    out += both(spur([o + (-0.10, 0.60, 0.38), o + (-0.04, 0.96, 0.60), o + (0.18, 1.10, 0.96), o + (0.52, 0.98, 1.22)], [0.19, 0.16, 0.105, 0.010], fang("#a59c88", "#5d5348"), (7, 6)).on("head").set(name="horn", dens=0.8))
    return out


def boiler():
    out = [lathe([(-1.05, ROUND), (1.55, ROUND)], 18, 72, iron(rusty=0.45), 0.0).move(0, 0, AXIS).on("boiler").set(name="boiler", soft=60, dens=0.9, reach=0.05)]
    for x in (-0.62, 0.66):
        out.append(lathe([(x - 0.07, ROUND), (x - 0.06, ROUND + 0.055), (x + 0.06, ROUND + 0.055), (x + 0.07, ROUND)], 18, 60, brass(), 0.015).move(0, 0, AXIS).on("boiler").set(name="band", dens=0.7))
    # the churchyard on its back
    c = Clay()
    c.ball((0.02, 0, 2.10), (0.68, 0.50, 0.28), "boiler", 0.05)
    c.ball((0.42, 0.06, 2.10), (0.34, 0.44, 0.24), "boiler", 0.08)
    c.dent = lambda P: -0.05 * (noise(P, 0.28, 2, 9) - 0.5)

    def earth(c_):
        n = c_.noise(0.26, 2, 31)
        a = mix(tile(c_, "#3a4230"), tile(c_, "#535940"), step(0.48, 0.66, n) * 0.7)
        a = mix(a, tile(c_, "#473832"), np.maximum(step(2.20, 2.13, c_.P[:, 2] + 0.10 * (n - 0.5)), step(0.30, 0.10, c_.N[:, 2])))
        return plain(c_, a, 1.0, edge="#8c9268", edgy=0.35)
    out.append(mould(c, 380, 0.024, earth, reach=0.07).on("boiler").set(name="turf", dens=0.8))
    for i, (at, lean, turn_, w, h, kind) in enumerate((((-0.34, 0.16), (-6, 10), 12, 0.21, 0.66, "round"), ((0.02, -0.20), (8, -14), -14, 0.19, 0.58, "peak"), ((0.40, 0.18), (-8, 16), 20, 0.18, 0.56, "cross"))):
        out.append(stand(headstone(w, h, kind, 0.11), c, at, lean, turn_).on(f"stone{i}").set(dens=0.9))
    # the chimney, and what comes out of it
    out.append(lathe([(2.05, 0.30), (2.22, 0.23), (2.55, 0.22), (2.72, 0.30), (2.92, 0.38), (2.98, 0.38), (2.98, 0.28), (2.80, 0.20)], 12, 50, iron(rusty=0.3), 0.014, "z").move(STACK[0], 0, 0).on("boiler").set(name="chimney", dens=0.9))
    out.append(lathe([(2.64, 0.28), (2.66, 0.34), (2.76, 0.36), (2.78, 0.31)], 12, 40, brass(), 0.01, "z").move(STACK[0], 0, 0).on("boiler").set(name="ring", dens=0.6))

    def who(P):
        b = smooth((P[:, 0] - 1.85) / 0.50)
        return {"stalk1": 1 - b, "stalk2": b}                                       # no root in the boiler: it is torn out whole
    out.append(limb([STACK + (0, 0, -0.25), STACK + (-0.03, 0, 0.18), STACK + (0.18, 0, 0.62), STACK + (0.80, 0, 0.98), STACK + (1.50, 0, 0.72), TOP], [0.21, 0.20, 0.165, 0.130, 0.095, 0.055], (9, 15), (40, 150), cane(), up=(0, 1, 0)).on(who).set(name="stalk", soft=75, reach=0.05, dens=1.0))
    for a, l in ((70, 0.42), (165, 0.55), (250, 0.46), (335, 0.36)):
        d = V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0)
        out.append(spur([STACK + d * 0.10 - (0, 0, 0.12), STACK + d * 0.24 + (0, 0, 0.18 * l + 0.03), STACK + d * (0.30 + 0.3 * l) + (0, 0, 0.62 * l)], [0.09, 0.075, 0.008], growth(glow=0.5), (5, 4)).on("boiler").set(name="sprout", dens=0.7))
    out.append(tight(TOP + (0, 0, 0.02), LIGHT + (0, 0, 0.20), 0.032, lambda c_: plain(c_, "#7a46c8", 0.5, edgy=0.4)).on("bud").set(name="thread", dens=0.4, ghost=True))
    out += lamp(LIGHT, 0.27, "bud")
    # roots that have burst through the plates and hold them shut
    for q, pts in ((1, [(-0.15, 150), (0.16, 118), (0.36, 86), (0.34, 52), (0.52, 18), (0.44, -14)]), (-1, [(-0.25, 60), (-0.46, 30), (-0.34, 2), (-0.44, -24)]), (1, [(1.30, 120), (1.10, 84), (0.92, 50), (1.00, 14), (0.86, -18)]), (-1, [(1.24, 100), (1.04, 62), (1.10, 30), (0.92, -4), (0.98, -28)])):
        P = [V(x, q * math.cos(math.radians(a)) * (ROUND + 0.04), AXIS + math.sin(math.radians(a)) * (ROUND + 0.04)) for x, a in pts if a <= 90] or None
        n = len(P)
        out.append(spur(P, [0.085 - 0.07 * (k / (n - 1)) ** 1.5 for k in range(n)], growth(glow=0.45), (5, 3 * n)).on("boiler").set(name="root", dens=0.7))
    out += plates()
    # his colours over both flanks
    def flank(u, v):
        a = np.radians(66 - 92 * v * (1 - 0.14 * np.abs(((u * 3) % 1) * 2 - 1)))
        r = ROUND + 0.075 + 0.05 * v
        return np.stack([-0.52 + 1.02 * u, r * np.cos(a), AXIS + r * np.sin(a)], -1)

    def sign(c_, d):
        x, z = c_.P[:, 0] + 0.01, c_.P[:, 2] - 1.60
        e = np.minimum(np.hypot(x, z - 0.10) - 0.15, np.maximum(np.abs(x) - 0.085, np.abs(z + 0.07) - 0.07))
        e = np.maximum(e, -(np.hypot(np.abs(x) - 0.065, z - 0.09) - 0.045))
        k = step(0.012, -0.006, e)
        d["col"] = mix(d["col"], tile(c_, "#cfc3a4"), k)
        d["team"] = d["team"] * (1 - k)
        return d
    hem = lambda c_: step(1.36, 1.28, c_.P[:, 2] + 0.05 * np.sin(c_.P[:, 0] * 15))
    out += both(sheet(flank, (8, 8), (90, 90), 0.03, dyed(hem, sign), bump=lambda u, v: 0.012 * np.sin(u * 25) * v).on("boiler").set(name="cloth", dens=1.0))
    return out


PLATE = (0.78, 1.46, 2.0, 66.0)                       # from, to along the boiler; from, to over the flank in degrees


def plates(r0=ROUND):
    """One riveted plate on either flank. When the boiler bursts they fly, and under them it is torn open."""
    x0, x1, a0, a1 = PLATE
    out = []

    def shell(u, v, q, r):
        a = np.radians(a0 + (a1 - a0) * u)
        return np.stack([x0 + (x1 - x0) * v, q * r * np.cos(a), AXIS + r * np.sin(a)], -1)

    def riveted(c):
        d = iron(rusty=0.6)(c)
        a = np.degrees(np.arctan2(c.P[:, 2] - AXIS, np.abs(c.P[:, 1])))
        u, v = (a - a0) / (a1 - a0), (c.P[:, 0] - x0) / (x1 - x0)
        rim = np.minimum(np.minimum(u, 1 - u) * 0.8, np.minimum(v, 1 - v) * 0.68)
        d["col"] = mix(d["col"], tile(c, "#2a2126"), step(0.035, 0.02, np.abs(rim - 0.115) - 0.0) * 0.5)
        head = np.hypot(((a / 10.6) % 1 - 0.5) * 0.13, ((c.P[:, 0] / 0.17) % 1 - 0.5) * 0.17)
        d["col"] = mix(d["col"], tile(c, "#a89a8c"), step(0.036, 0.026, head) * step(0.11, 0.09, rim) * 0.9)
        return d

    def torn(u, v, q):
        """A star with seven points: fire inside, black at its edge."""
        t, r = TAU * u, v * (0.62 + 0.38 * np.cos(7 * TAU * u))
        return shell(0.5 + 0.47 * r * np.cos(t), 0.5 + 0.46 * r * np.sin(t), q, r0 + 0.022)

    def fire(c, q):
        a = np.degrees(np.arctan2(c.P[:, 2] - AXIS, np.abs(c.P[:, 1])))
        r = np.hypot((a - (a0 + a1) / 2) / (a1 - a0), (c.P[:, 0] - (x0 + x1) / 2) / (x1 - x0)) * 2
        d = plain(c, mix(mix(tile(c, "#f6e2ff"), tile(c, "#a040ff"), step(0.10, 0.42, r)), tile(c, "#241428"), step(0.50, 0.66, r)), 0.7, edgy=0.1)
        d["emit"] = step(0.62, 0.40, r).astype(np.float32)
        return d
    for q, n in ((1, "L"), (-1, "R")):
        f = (lambda u, v, q=q: shell(u, v, q, r0 + 0.062)) if q > 0 else (lambda u, v, q=q: shell(1 - u, v, q, r0 + 0.062))
        out.append(sheet(f, (6, 4), (70, 70), 0.045, riveted).on(f"plate{n}").set(name="plate", dens=0.9))
        g = (lambda u, v, q=q: torn(u, v, q)) if q > 0 else (lambda u, v, q=q: torn(1 - u, v, q))
        out.append(sheet(g, (14, 2), (112, 24), 0.012, lambda c, q=q: fire(c, q)).on("gash").set(name="gash", dens=0.9, ghost=True))
    return out


def chapel():
    """The driver's stand."""
    out = []
    stone = lambda c: plain(c, mix(tile(c, "#55565f"), tile(c, "#3f404a"), step(0.06, 0.03, np.abs((c.P[:, 2] / 0.30) % 1 - 0.5) * -1 + 0.5) * 0.9) * (0.88 + 0.24 * c.noise(0.3, 2, 5))[:, None], 0.95, edge="#b4b4b6", edgy=0.7)
    out.append(box(1.46, 1.52, 1.44, 0.03, stone).move(-1.82, 0, 1.56).on("cab").set(name="walls", dens=0.9))
    for x in (-2.50, -1.14):
        out += both(box(0.20, 0.20, 1.50, 0.02, stone, top=(0.8, 0.6), shift=(0, -0.03)).move(x, 0.80, 1.55).on("cab").set(name="buttress", dens=0.7))
    lit = ember("#ffe9ff", "#8c36f0", 0.95, by=lambda c: step(2.05, 1.35, c.P[:, 2]))

    def window(w, h):
        o = [(-w, 0), (w, 0), (w, h * 0.62), (w * 0.62, h * 0.86), (0, h * 1.05), (-w * 0.62, h * 0.86), (-w, h * 0.62)]
        k = 1.32
        return [slab([(x * k, z * 1.10 - 0.05) for x, z in o], 0.10, 0.014, brass()).set(name="frame", dens=0.7), slab(o, 0.16, 0.0, lit, cut=0).set(name="pane", dens=0.7)] + [box(0.035, 0.20, h * 0.95, 0.0, lambda c: plain(c, "#1c1a24", 0.8, edgy=0.2), cut=0).move(0, 0, h * 0.47).set(name="bar", dens=0.3)]
    for p in window(0.23, 0.72):
        out += both(p.rot("z", 180).move(-1.82, 0.77, 1.30).on("cab"))
    for p in window(0.26, 0.74):
        out.append(p.rot("z", -90).move(-2.56, 0, 1.28).on("cab"))

    # a steep roof, shingles in the owner's colour
    def tiles(c):
        down = np.abs(c.P[:, 1]) * 1.3
        row = np.floor(down / 0.21)
        line = step(0.16, 0.05, (down / 0.21) % 1)
        col = np.floor(c.P[:, 0] / 0.24 + 0.5 * (row % 2))
        tone = 0.86 + 0.26 * np.abs(np.sin(row * 7.1 + col * 3.7))
        d = plain(c, tile(c, "#9a9498") * (tone * (1 - 0.45 * line))[:, None], 0.8, edge="#ffffff", edgy=0.5)
        d["team"] = np.where(np.abs(c.N[:, 0]) > 0.7, 0, 1).astype(np.float32)
        d["h"] -= 0.02 * line
        return d
    a, b = -2.72, -0.94
    r = [(a, -1.02, 2.18), (b, -1.02, 2.18), (b, 0, 3.14), (a, 0, 3.14), (a, 1.02, 2.18), (b, 1.02, 2.18)]
    out.append(poly(np.array(r, float), [(0, 1, 2, 3), (4, 3, 2, 5), (0, 4, 5, 1), (0, 3, 4), (1, 5, 2)], 0.03, tiles).on("cab").set(name="roof", dens=1.0))
    out.append(box(1.92, 0.15, 0.12, 0.02, iron(rusty=0.4)).move(-1.83, 0, 3.15).on("cab").set(name="ridge", dens=0.6))
    for x, q in ((a + 0.02, -1), (b - 0.02, 1)):
        out.append(spur([(x, 0, 3.12), (x + 0.10 * q, 0, 3.36), (x + 0.26 * q, 0, 3.52)], [0.10, 0.075, 0.008], fang(), (5, 4)).on("cab").set(name="ridge horn", dens=0.6))
        out += both(spur([(x, 0.96, 2.20), (x + 0.12 * q, 1.12, 2.28), (x + 0.20 * q, 1.18, 2.48)], [0.085, 0.065, 0.008], fang(), (5, 3)).on("cab").set(name="eave horn", dens=0.6))
    # a bell before the gable
    out += both(box(0.11, 0.09, 0.62, 0.012, iron(rusty=0.4)).move(-0.80, 0.27, 2.42).on("cab").set(name="post", dens=0.5))
    out.append(box(0.14, 0.72, 0.10, 0.012, iron(rusty=0.4)).move(-0.80, 0, 2.74).on("cab").set(name="yoke", dens=0.5))
    out.append(lathe([(2.34, 0.235), (2.37, 0.240), (2.46, 0.175), (2.60, 0.135), (2.68, 0.0)], 12, 50, bronze([(2.40, 0.03)]), 0.008, "z").move(-0.80, 0, 0).on("bell").set(name="bell", dens=0.9))
    return out


def frame_():
    out = [box(4.30, 1.04, 0.26, 0.02, iron(rusty=0.6)).move(-0.42, 0, 0.74).on("body").set(name="frame", dens=0.6)]
    out += coupling(-2.80)
    out += both(box(0.62, 0.34, 0.40, 0.03, iron(rusty=0.2)).move(1.30, 0.86, 0.92).on("body").set(name="cylinder", dens=0.7))
    # the fire between the wheels
    out.append(box(0.72, 1.30, 0.50, 0.03, iron(rusty=0.35), top=(0.9, 0.9)).move(-0.70, 0, 0.98).on("body").set(name="fire box", dens=0.7))
    out += both(box(0.50, 0.08, 0.22, 0.0, ember("#ffe9ff", "#8c36f0", 1.0, by=lambda c: step(1.10, 0.80, c.P[:, 2])), cut=0).move(-0.70, 0.63, 0.93).on("body").set(name="fire", dens=0.6))
    for n, (x, r) in WHEELS.items():
        out += wheel(x, r, f"wheel{n}", n != "C")
    x0, x1 = WHEELS["A"][0], WHEELS["B"][0]
    out += both(box(x1 - x0 + 0.26, 0.07, 0.13, 0.014, brass()).move((x0 + x1) / 2, GAUGE + 0.24, FLANGE + R1 + 0.25).on("rod").set(name="rod", dens=0.7))
    return out


def bones(m):
    """Shared with the night mail, and so are the clips."""
    b = m.bone
    b("body", (0, 0, 0.74))
    b("boiler", (0.0, 0, 1.0), "body")
    b("head", (1.60, 0, 1.45), "boiler")
    b("jaw", tuple(O + (-0.20, 0, -0.36)), "head")
    b("stalk1", tuple(STACK + (0, 0, 0.05)), "boiler")
    b("stalk2", tuple(STACK + (0.85, 0, 0.95)), "stalk1")
    b("bud", tuple(TOP), "stalk2")
    for i, (x, y) in enumerate(((-0.34, 0.16), (0.02, -0.20), (0.40, 0.18))):
        b(f"stone{i}", (x, y, 2.34), "boiler")
    for q, n in ((1, "L"), (-1, "R")):
        b(f"plate{n}", ((PLATE[0] + PLATE[1]) / 2, q * 0.60, AXIS + 0.40), "boiler")
    b("gash", ((PLATE[0] + PLATE[1]) / 2, 0, AXIS + 0.35), "boiler")
    b("smoke", tuple(STACK), "boiler")
    b("glow", (-0.70, 0, 0.72), "body")
    b("cab", (-1.82, 0, 0.86), "body")
    b("bell", (-0.80, 0, 2.70), "cab")
    for n, (x, r) in WHEELS.items():
        b(f"wheel{n}", (x, 0, FLANGE + r))
    b("rod", ((WHEELS["A"][0] + WHEELS["B"][0]) / 2, 0, FLANGE + R1 + 0.25))


def battle_bus(textures=True):
    m = Model("battle_bus", "blight")
    bones(m)
    m.add(face(), boiler(), chapel(), frame_())
    import battle_bus_moves
    battle_bus_moves.clips(m)
    m.build(textures)
    return m
