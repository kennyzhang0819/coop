"""The Blighted Shop: a grocer's where the growth has taken over the scales. It has come up through the roof and holds the balance out over
the street: on one side hangs its light, on the other the grocer's own head, and the light is always a little heavier. The grocer stands
below without it, his hat ready in one hand, and reaches. The owner's colour is the edge of the awning."""
from blight_houses import *
from blight_rails import brass
from model import *
from stone_brother import boulder

FLOOR = 0.13
W, D0, D1 = 0.95, -0.70, 1.06                          # half width, front and back of the house
EAVE, RIDGE = 1.24, 2.16
GAP = V(0.06, 0.20, 2.10)                              # where it came through the roof
HUB = V(0.05, -1.08, 2.66)                             # it holds the beam here
LEFT, RIGHT = HUB + V(-0.70, 0, -0.02), HUB + V(0.70, 0, -0.02)
PAN = LEFT + V(0, 0, -0.98)
LIGHT = RIGHT + V(0, 0, -0.62)
MAN = V(-1.08, -1.20, FLOOR)                           # he looks along +x
NECK = MAN + V(0.0, 0, 1.03)
SH = MAN + V(0.0, 0.155, 0.93)
EL, WR = SH + V(0.15, 0.03, 0.17), SH + V(0.28, 0.0, 0.40)
HAT = MAN + V(0.27, -0.20, 0.70)
ROOTS = ((-172, 1.30, 0.11, 0.85), (152, 1.38, 0.12, 0.90), (64, 1.34, 0.11, 0.95), (18, 1.36, 0.125, 0.85), (-16, 1.38, 0.10, 0.85))


def painted(across=0, wide=0.17, peel=0.5, wet=None):
    """Boards once painted bottle green, peeled to the grey wood along the grain. across: the axis the boards are counted along; wet(P): 1 where the
    weather gets at it most."""
    def f(c):
        x = c.P[:, across] + 10
        k = np.floor(x / wide)
        tone = 0.84 + 0.30 * (np.abs(np.sin(k * 12.9898 + 1.3) * 43.7) % 1)
        seam = step(0.085, 0.03, np.abs(x / wide - k - 0.5) * -1 + 0.5)
        grain = [0.55, 0.55, 0.55]
        grain[across] = 4.5
        n = noise(c.P * grain + k[:, None] * 1.7, 0.42, 2, 17)
        a = mix(tile(c, "#26352f"), tile(c, "#344a41"), step(0.25, 0.75, c.noise(0.5, 2, 4)))
        off = step(0.72 - 0.20 * peel, 0.75 - 0.20 * peel, n + 0.07 * (np.sin(k * 5.1) > 0.3) + (0 if wet is None else 0.26 * wet(c.P) - 0.10))
        a = mix(a, tile(c, "#625f58"), off) * tone[:, None]
        d = plain(c, mix(a, tile(c, "#161f1f"), seam), 0.85, edge="#7f9186", edgy=0.6)
        d["h"] -= 0.010 * off + 0.02 * seam
        return d
    return f


def cloth(c):
    """The awning: broad stripes gone pale; what hangs over its edge is the owner's."""
    u, v = c.q[:, 0], c.q[:, 1]
    k = step(0.44, 0.50, np.abs(((u * 4.0) % 1) - 0.5) * 2)
    a = mix(tile(c, "#c6b999"), tile(c, "#54685c"), k) * (0.9 + 0.2 * c.noise(0.4, 2, 5))[:, None]
    a = mix(a, tile(c, "#8f7c62"), step(0.60, 0.74, c.noise(0.34, 2, 15)) * 0.6)
    e = step(0.41, 0.42, v)
    d = plain(c, mix(a, tile(c, "#9a9498"), e), 0.95, edgy=0.25)
    d["team"] = e.astype(np.float32)
    return d


def low(P):
    return step(0.75, 0.15, P[:, 2])


def house():
    zc, h = (EAVE + FLOOR) / 2, EAVE - FLOOR
    yc, dy = (D0 + D1) / 2, D1 - D0
    out = [box(2 * W, dy, h, 0.02, painted(1, 0.19, 0.5, low)).move(0, yc, zc).on("house").set(name="walls", dens=0.9)]
    for x in (-W, W):
        out.append(box(0.13, 0.13, h + 0.08, 0.016, beam).move(x, D1, zc).on("house").set(name="beam", dens=0.5))
        out += window((x * 1.02, 0.16, FLOOR + 0.42), 0.38, 0.40, 0 if x > 0 else 180, "house")
    o = [(-W, EAVE - 0.05), (W, EAVE - 0.05), (0, RIDGE - 0.10)]
    out.append(slab(o, 0.10, 0.01, painted(0, 0.19, 0.7)).move(0, D1 - 0.06, 0).on("house").set(name="gable", dens=0.5))
    # the porch: planks, two of them sprung
    for i in range(7):
        x = -1.20 + 0.40 * i
        out.append(box(0.385, 0.74, 0.07, 0.012, beam).rot("x", (0, 1.5, -1, 0, 2, 0, -1.5)[i]).move(x, -1.10 - 0.02 * (i % 2), FLOOR - 0.045).on("ground").set(name="plank", dens=0.5))
    # the front, higher than the roof behind it, as shops build
    curve = [(0.62 * math.cos(a), 2.20 + 0.34 * math.sin(a)) for a in np.radians(np.linspace(0, 180, 9))]
    o = [(-W - 0.08, FLOOR), (W + 0.08, FLOOR), (W + 0.08, 1.92), (0.78, 1.92), (0.78, 2.20)] + curve + [(-0.78, 2.20), (-0.78, 1.92), (-W - 0.08, 1.92)]
    out.append(slab(o, 0.12, 0.016, painted(0, 0.19, 0.5, low)).move(0, D0 - 0.02, 0).on("front").set(name="front", dens=1.1))
    for x0, x1, z in ((-W - 0.14, -0.72, 1.95), (0.72, W + 0.14, 1.95)):
        out.append(box(x1 - x0, 0.20, 0.09, 0.014, beam).move((x0 + x1) / 2, D0 - 0.02, z).on("front").set(name="coping", dens=0.5))
    top = [(0.70, 2.235), (0.62, 2.24)] + [(0.66 * math.cos(a), 2.24 + 0.36 * math.sin(a)) for a in np.radians(np.linspace(20, 160, 8))] + [(-0.62, 2.24), (-0.70, 2.235)]
    out.append(limb([(x, D0 - 0.02, z) for x, z in top], [(0.105, 0.05)] * len(top), (18, 6), (60, 24), beam, 3.0, up=(0, 1, 0)).on("front").set(name="coping", dens=0.6))

    def turnip(c):
        x, z = c.P[:, 0], c.P[:, 2] - 2.03
        bulb = np.hypot(x / 0.17, z / 0.13) - 1
        tail = np.maximum(np.abs(x + 0.10 * (z + 0.10)) - 0.045 * np.clip((z + 0.24) / 0.14, 0, 1), np.abs(z + 0.16) - 0.08) * 8
        leaves = np.min([np.hypot((x * math.cos(a) + (z - 0.10) * math.sin(a)) / 0.040, ((z - 0.10) * math.cos(a) - x * math.sin(a) - 0.085) / 0.095) for a in (-0.75, 0.0, 0.75)], axis=0) - 1
        on = c.N[:, 1] < -0.7
        a = mix(tile(c, "#31363a"), tile(c, "#42474a"), step(0.4, 0.6, c.noise(0.3, 2, 2)))
        a = mix(a, tile(c, "#8d9a78"), step(0.06, -0.06, leaves) * on)
        a = mix(a, mix(tile(c, "#d2c8ae"), tile(c, "#8d5f72"), step(0.0, 0.03, z)), step(0.05, -0.05, np.minimum(bulb, tail)) * on)
        return plain(c, a, 0.8, edge="#8f8f88", edgy=0.6)
    oval = [(0.40 * math.cos(a), 2.07 + 0.30 * math.sin(a)) for a in np.linspace(0, TAU, 20, endpoint=False)]
    out.append(slab(oval, 0.07, 0.014, turnip).move(0, D0 - 0.10, 0).on("front").set(name="board", dens=1.3))
    # door on his side, the window on the other, light in both
    out.append(box(0.42, 0.05, 0.84, 0.0, lit(FLOOR, FLOOR + 0.8), cut=0).move(-0.60, D0 - 0.075, FLOOR + 0.42).on("front").set(name="doorway", dens=0.7))
    for x in (-0.84, -0.36):
        out.append(box(0.08, 0.10, 0.92, 0.012, beam).move(x, D0 - 0.09, FLOOR + 0.46).on("front").set(name="beam", dens=0.5))
    out.append(box(0.62, 0.12, 0.09, 0.012, beam).move(-0.60, D0 - 0.09, FLOOR + 0.93).on("front").set(name="beam", dens=0.5))
    out += window((0.40, D0 - 0.07, FLOOR + 0.34), 0.84, 0.56, -90, "front", 3)
    return out


def roof():
    c = Clay()
    run = W + 0.17

    def fn(P):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
        k = np.floor((y + 10) / 0.235)
        sag = 0.05 * np.cos(np.clip((y - 0.2) / 1.0, -1, 1) * math.pi / 2)
        lift = 0.030 * ((np.sin(k * 7.7) * 21.3) % 1)
        top = RIDGE + 0.06 - sag + lift - (RIDGE - EAVE + 0.04) * x / run
        d = np.maximum(z - top, top - 0.16 - z) * 0.77
        short = 0.10 * ((np.sin(k * 3.3) * 17.1) % 1)
        return np.maximum.reduce([d, (x - run + short), y - D1 - 0.16, D0 + 0.04 - y])
    c.field(fn, (-run - 0.05, D0, EAVE - 0.35), (run + 0.05, D1 + 0.2, RIDGE + 0.15), "roof")
    c.ball(GAP + (0, 0, -0.02), (0.40, 0.36, 0.42), None, 0.03, cut=True)
    for x, y, r in ((0.40, -0.06, 0.15), (-0.34, 0.50, 0.13)):
        c.ball((x, y, 1.90), (r, r * 0.75, 0.3), None, 0.02, cut=True)
    who = lambda P: (lambda t: {"roofL": t, "roofR": 1 - t})((P[:, 0] < 0).astype(float))
    out = [mould(c, 1500, 0.020, painted(1, 0.235, 0.5, lambda P: step(0.55, 1.1, np.abs(P[:, 0])) + step(0.62, 0.40, np.hypot(P[:, 0], P[:, 1] - 0.2))), reach=0.05, soft=40).on(who).set(name="roof", dens=1.0)]
    out.append(ball(0.5, 7, 20, lambda c_: plain(c_, "#1d1228", 0.9, edgy=0.1)).scale(1.5, 1.3, 0.35).move(0.04, 0.22, 1.42).on("house").set(name="dark", dens=0.3))
    # what came through: a knot, splinters round it, the arm
    k = Clay()
    k.ball(GAP + (0, 0.02, -0.20), (0.32, 0.29, 0.30), "knot", 0.06)
    k.ball(GAP + (0.16, 0.12, -0.02), (0.15, 0.15, 0.15), "knot", 0.06)
    k.ball(GAP + (-0.17, 0.08, -0.06), (0.14, 0.15, 0.15), "knot", 0.06)
    knot = lambda c_: plain(c_, mix(tile(c_, "#341a6c"), tile(c_, "#6a36b8"), step(0.3, 0.7, c_.noise(0.3, 2, 21))), 0.5, edge="#b08af0", edgy=0.6)
    out.append(mould(k, 420, 0.016, knot, reach=0.05).on("knot").set(name="knot", dens=0.8))
    for at, d, l, r in (((0.20, 0.18, -0.06), (0.75, 0.5, 1), 0.62, 0.125), ((-0.20, 0.12, -0.08), (-0.9, 0.3, 1), 0.54, 0.115), ((0.02, 0.26, -0.05), (0.0, 1.0, 1), 0.50, 0.11), ((-0.12, 0.24, -0.04), (-0.5, 0.9, 1.1), 0.36, 0.09)):
        out.append(crystal(GAP + at, d, l, r, 6, 5, skin=growth(glow=0.6)).on("knot").set(name="crystal", dens=0.8))
    for a, l in ((200, 0.30), (-20, 0.26), (75, 0.30), (130, 0.24)):                  # boards it broke, standing on end
        q = V(math.cos(math.radians(a)) * 0.40, math.sin(math.radians(a)) * 0.36, 0)
        out.append(box(0.17, 0.035, l, 0.008, painted(0, 0.5, 0.9), top=(0.5, 1)).rot("x", -38).rot("z", a - 90).move(*(GAP * (1, 1, 0) + q + (0, 0, 2.06 - 0.80 * abs(q[0]) + l * 0.25))).on("roofL" if q[0] < 0 else "roofR").set(name="broken", dens=0.6))
    P = [GAP + (0, 0, -0.10), GAP + (0.0, 0.05, 0.36), V(0.07, -0.10, 2.92), V(0.06, -0.62, 3.06), HUB + (0, 0.05, 0.16)]

    def bend(Q):
        t = smooth((0.12 - Q[:, 1]) / 0.34)
        b = smooth((Q[:, 2] - GAP[2] - 0.0) / 0.30)
        return {"knot": (1 - b), "arm": b * (1 - t), "fore": b * t}
    out.append(limb(P, [0.19, 0.165, 0.135, 0.105, 0.085], (9, 12), (36, 120), cane(2.0), up=(1, 0, 0)).on(bend).set(name="arm", soft=75, reach=0.05, dens=1.0))
    h = HUB + (0, 0.03, 0.14)
    for x, y in ((-0.16, -1), (0.0, -1), (0.16, -1), (0.06, 1)):                       # its fingers, round the beam
        out.append(spur([h + (x * 0.3, 0.02 * y, 0.0), h + (x * 0.9, 0.13 * y, -0.03), h + (x, 0.14 * y, -0.17), h + (x * 0.95, 0.02 * y, -0.24)], [0.052, 0.046, 0.036, 0.008], cane(0.5), (6, 6)).on("fore").set(name="finger", dens=0.8))
    return out


def scales():
    gilt = brass()
    o = [LEFT + (-0.05, 0, 0.10), LEFT + (-0.09, 0, 0.03), LEFT + (0.02, 0, -0.01), LEFT + (0.30, 0, 0.055), HUB + (0, 0, 0.06), RIGHT + (-0.30, 0, 0.055), RIGHT + (-0.02, 0, -0.01), RIGHT + (0.09, 0, 0.03), RIGHT + (0.05, 0, 0.10)]
    out = [limb(o, [0.022, 0.030, 0.034, 0.042, 0.058, 0.042, 0.034, 0.030, 0.022], (7, 18), (24, 120), gilt, up=(0, 1, 0)).on("beam").set(name="beam of the scales", dens=1.0)]
    out.append(lathe([(-0.06, 0.0), (-0.06, 0.085), (0.06, 0.085), (0.06, 0.0)], 9, 32, gilt, 0.01, "y").move(*(HUB + (0, 0, 0.05))).on("beam").set(name="boss", dens=0.8))
    r = 0.30
    for a in (90, 210, 330):
        q = V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0) * r * 0.96
        out.append(tight(LEFT, PAN + q + (0, 0, 0.02), 0.013, gilt).on("pan").set(name="chain", dens=0.3, ghost=True))
    out.append(lathe([(-0.085, 0.0), (-0.075, 0.13), (-0.03, 0.245), (0.03, r), (0.045, r), (0.035, r - 0.03), (-0.02, 0.215), (-0.05, 0.10), (-0.052, 0.0)], 15, 52, gilt, 0.006, "z").move(*PAN).on("pan").set(name="pan", dens=1.0))
    out.append(tight(RIGHT, LIGHT + (0, 0, 0.20), 0.024, lambda c: plain(c, "#7a46c8", 0.5, edgy=0.4)).on("bud").set(name="thread", dens=0.3, ghost=True))
    return out + lamp(LIGHT, 0.25, "bud")


def head():
    """His head, in the pan: it lies back and looks up at the light. Built looking along -y, at the origin of the bone."""
    o = PAN + V(0, 0.0, 0.135)
    h = Clay()
    h.ball(o + (0, 0.02, 0.02), (0.150, 0.170, 0.150), "skull", 0.03)
    h.ball(o + (0, -0.095, -0.065), (0.085, 0.085, 0.080), "skull", 0.03)
    h.tube([o + (-0.11, -0.075, -0.015), o + (0, -0.135, 0.030), o + (0.11, -0.075, -0.015)], [0.03, 0.028, 0.03], "skull", 0.02)
    eyes = [o + V(0.062 * s, -0.140, 0.008) for s in (1, -1)]
    for q in eyes:
        h.ball(q, (0.046, 0.055, 0.044), None, 0.010, cut=True)
    h.ball(o + (0, -0.185, -0.048), (0.018, 0.03, 0.026), None, 0.008, cut=True)

    def face(c):
        d = bone_face(None, col="#b3aa9a", shade="#7c746c")(c)
        e = np.min([np.linalg.norm((c.P - q) / (0.056, 0.070, 0.052), axis=1) for q in eyes], axis=0)
        teeth = step(0.3, 0.1, np.abs(((c.P[:, 0] - o[0]) / 0.028) % 1 - 0.5)) * 0 + step(0.012, 0.004, np.abs(c.P[:, 2] - o[2] + 0.108)) * (c.P[:, 1] < o[1] - 0.10)
        d["col"] = mix(d["col"], tile(c, "#1a1218"), np.maximum(step(1.15, 0.85, e), teeth))
        return d
    parts = [mould(h, 420, 0.0095, face, reach=0.03).set(name="skull", dens=1.3)]
    for q in eyes:
        parts.append(ball(0.020, 6, 16, ember("#f4dcff", "#8a35ee", 1.0, by=lambda c: 0.7)).move(*(q + (0, -0.006, 0))).set(name="eye", dens=1.5))
    brow = lambda c: plain(c, mix(tile(c, "#6f665e"), tile(c, "#938a80"), step(0.3, 0.7, c.noise(0.08, 2, 3))), 0.9, edge="#c0b8aa", edgy=0.5)
    for s in (1, -1):                                                                  # a grocer's moustache
        parts.append(spur([o + (0.0, -0.182, -0.078), o + (0.065 * s, -0.172, -0.100), o + (0.125 * s, -0.135, -0.085), o + (0.165 * s, -0.125, -0.040)], [0.022, 0.034, 0.022, 0.003], brow, (5, 5)).set(name="moustache", dens=0.9))
    out = []
    for p in parts:
        out.append(p.move(*(-o)).rot("x", -34).move(*o).on("skull"))
    return out


def grocer():
    out = []
    linen = lambda c: plain(c, mix(tile(c, "#8d8a84"), tile(c, "#bdb7a8"), step(0.3, 0.7, c.noise(0.16, 2, 3))), 0.95, edge="#ddd6c4", edgy=0.4)
    dark = lambda c: plain(c, mix(tile(c, "#2f2c34"), tile(c, "#45404a"), step(0.3, 0.7, c.noise(0.2, 2, 3))), 0.95, edge="#736c78", edgy=0.5)
    old = bone_face(None, col="#a49d90", shade="#6f6862")
    c = Clay()
    c.tube([MAN + (0, 0, 0.52), MAN + (0.02, 0, 0.66), MAN + (0.0, 0, 0.86)], [0.135, 0.145, 0.140], "mchest", 0.05)
    c.tube([MAN + (0, -0.13, 0.915), MAN + (0, 0, 0.94), MAN + (0, 0.13, 0.915)], [0.072, 0.085, 0.072], "mchest", 0.05)
    c.tube([NECK + (0, 0, -0.08), NECK + (0, 0, 0.0)], [0.075, 0.068], "mchest", 0.03)
    c.ball(NECK + (0, 0, 0.03), (0.046, 0.046, 0.05), None, 0.01, cut=True)
    stripes = lambda c_: mix(tile(c_, "#c8bfa8"), tile(c_, "#4c6f62"), step(0.25, 0.32, np.abs(((c_.P[:, 1] - MAN[1]) / 0.105) % 1 - 0.5)))

    def dress(c_):
        d = linen(c_)
        front = step(-0.02, 0.0, c_.P[:, 0] - MAN[0] - 0.02) * step(0.0, 0.01, 0.125 - np.abs(c_.P[:, 1] - MAN[1])) * step(0.90, 0.89, c_.P[:, 2] - MAN[2])
        d["col"] = mix(d["col"], stripes(c_), front)
        d["col"] = mix(d["col"], tile(c_, "#3b3038"), step(0.985, 1.0, c_.P[:, 2] - MAN[2] + 0.04 * (c_.noise(0.1, 2, 9) - 0.5)))
        return d
    out.append(mould(c, 420, 0.011, dress, reach=0.03).on("mchest").set(name="shirt", dens=1.1))

    def apron(u, v):
        s = (u - 0.5) * 2
        a = s * (1.5 + 0.1 * v)
        r = 0.150 + 0.085 * v + 0.016 * np.cos(s * 9) * v
        return np.stack([MAN[0] + r * np.cos(a) + 0.005, MAN[1] + r * np.sin(a) * 1.02, MAN[2] + 0.62 - 0.42 * v], -1)
    out.append(sheet(apron, (9, 5), (70, 50), 0.016, lambda c_: plain(c_, stripes(c_) * (1 - 0.30 * step(0.24, 0.16, c_.P[:, 2] - MAN[2] + 0.1 * c_.noise(0.1, 2, 5)))[:, None], 0.95, edgy=0.3)).on("man").set(name="apron", dens=1.0, through=0.3))
    for q in (1, -1):
        y = 0.075 * q
        out.append(limb([MAN + (0, y, 0.56), MAN + (0.02, y * 1.05, 0.30), MAN + (-0.01, y * 1.1, 0.07)], [0.088, 0.070, 0.056], (7, 5), (24, 30), dark).on("man").set(name="leg", dens=0.7))
        out.append(box(0.20, 0.10, 0.085, 0.02, lambda c_: plain(c_, "#2a2226", 0.7, edge="#756470", edgy=0.7), top=(0.7, 0.8), shift=(-0.02, 0)).move(*(MAN + (0.045, y * 1.15, 0.042))).on("foot").set(name="shoe", dens=0.7))
    # the arm that reaches: sleeve, bones, fingers spread
    out.append(limb([SH, (SH + EL) / 2, EL + (EL - SH) * 0.08], [0.066, 0.060, 0.062], (8, 5), (26, 30), linen).on("reach").set(name="sleeve", dens=0.8))
    out.append(spur([EL, (EL + WR) / 2, WR], [0.036, 0.030, 0.028], old, (6, 4)).on("lower").set(name="arm", dens=0.8))
    f = norm(WR - EL)
    for y, l in ((0.055, 0.85), (0.018, 1.05), (-0.022, 1.0), (-0.065, 0.75)):
        out.append(spur([WR - f * 0.01 + (0, y * 0.3, 0), WR + f * 0.07 * l + (0, y, 0), WR + f * 0.13 * l + (0.035, y * 1.35, 0.0), WR + f * 0.17 * l + (0.075, y * 1.4, -0.01)], [0.022, 0.019, 0.016, 0.004], old, (5, 4)).on("hand").set(name="finger", dens=0.9))
    # the other one holds his hat ready
    s2 = MAN + V(0, -0.155, 0.93)
    e2, w2 = s2 + V(-0.02, -0.07, -0.21), HAT + V(-0.10, 0.02, -0.03)
    out.append(limb([s2, (s2 + e2) / 2, e2], [0.066, 0.060, 0.060], (8, 5), (26, 30), linen).on("mchest").set(name="sleeve", dens=0.8))
    out.append(spur([e2, (e2 + w2) / 2, w2, w2 + (0.06, 0, 0.0)], [0.036, 0.030, 0.028, 0.02], old, (6, 4)).on("mchest").set(name="arm", dens=0.8))

    def straw(c_):
        z = c_.q[:, 0]
        ring = 0.94 + 0.10 * (np.abs(np.sin(np.hypot(c_.q[:, 1], c_.q[:, 2]) * 130)) > 0.5)
        a = mix(tile(c_, "#b09a66"), tile(c_, "#d2bf8a"), step(0.3, 0.7, c_.noise(0.12, 2, 3))) * ring[:, None]
        band = (np.abs(z - 0.045) < 0.026) * (np.hypot(c_.q[:, 1], c_.q[:, 2]) < 0.135)
        return plain(c_, mix(a, tile(c_, "#2f5548"), band.astype(np.float32)), 0.9, edge="#efe2b4", edgy=0.5)
    hat = lathe([(0.0, 0.0), (0.0, 0.215), (0.018, 0.215), (0.022, 0.130), (0.105, 0.125), (0.110, 0.0)], 14, 44, straw, 0.006, "z")
    for g in (hat.lo, hat.hi):
        g.q = g.v[:, [2, 0, 1]].copy()
    out.append(hat.rot("y", 16).rot("x", 24).move(*HAT).on("hat").set(name="hat", dens=1.2))
    return out


def awning():
    x0, x1 = -0.26, 1.10

    def fn(u, v):
        s = 1 - u
        x = x0 + (x1 - x0) * s
        t = np.clip(v / 0.66, 0, 1)
        w = np.clip((v - 0.66) / 0.34, 0, 1)
        y = D0 - 0.08 - 0.50 * t - 0.02 * w
        z = 1.50 - 0.26 * t - 0.05 * np.sin(math.pi * t) * (0.6 + 0.4 * np.cos(s * TAU * 2)) - 0.03 * np.sin(s * math.pi) * t
        scallop = 0.72 + 0.28 * np.abs(np.sin(s * math.pi * 5)) ** 0.6
        return np.stack([x, y, z - 0.23 * w * scallop], -1)
    p = sheet(fn, (16, 9), (120, 60), 0.016, cloth)
    out = [p.on("awning").set(name="awning", dens=1.2, through=0.4)]
    for x in (x0 + 0.03, x1 - 0.03):
        out.append(tight(V(x, D0 - 0.08, 1.12), V(x, D0 - 0.56, 1.235), 0.022, beam).on("awning").set(name="stay", dens=0.3))
    return out


def crate(w, d, h):
    o = []
    for z in (0.04, h - 0.05):
        for y in (-d / 2, d / 2):
            o.append(box(w, 0.03, h * 0.40, 0.006, old_plank).move(0, y, z + 0.02))
        for x in (-w / 2, w / 2):
            o.append(box(0.03, d, h * 0.40, 0.006, old_plank).move(x, 0, z + 0.02))
    o.append(box(w - 0.02, d - 0.02, h * 0.7, 0.0, lambda c: plain(c, "#2a211f", 0.95, edgy=0.1), cut=0).move(0, 0, h * 0.38))
    return [p.set(name="crate", dens=0.5) for p in o]


def old_plank(c):
    return plain(c, mix(tile(c, "#6d5a47"), tile(c, "#8b7860"), step(0.3, 0.7, c.noise(0.25, 2, 6))), 0.9, edge="#bda88a", edgy=0.7)


def goods():
    def cabbage(at):
        def f(c):
            a = np.arctan2(c.P[:, 1] - at[1], c.P[:, 0] - at[0])
            vein = step(0.25, 0.05, np.abs(np.sin(a * 3.5 + 2 * c.noise(0.1, 2, 4))))
            return plain(c, mix(mix(tile(c, "#5d7a4e"), tile(c, "#8fa873"), step(0.0, 0.8, c.N[:, 2])), tile(c, "#c2cfa0"), vein * 0.8), 0.9, edge="#cdd9ae", edgy=0.5)
        return f

    def gourd(at):
        def f(c):
            a = np.arctan2(c.P[:, 1] - at[1], c.P[:, 0] - at[0])
            return plain(c, mix(tile(c, "#a8642c"), tile(c, "#7a4222"), step(0.35, 0.05, np.abs(np.sin(a * 4)))), 0.8, edge="#d6a064", edgy=0.5)
        return f
    out = [p.move(0.36, -1.33, FLOOR - 0.01).on("ground") for p in crate(0.54, 0.27, 0.22)]
    out += [p.rot("z", -5).move(0.96, -1.31, FLOOR - 0.01).on("ground") for p in crate(0.50, 0.29, 0.20)]
    for x, y, r in ((0.20, -1.34, 0.115), (0.41, -1.32, 0.125), (0.56, -1.36, 0.095)):
        at = V(x, y, FLOOR + 0.22)
        out.append(ball(r, 7, 24, cabbage(V(0, 0, 0))).scale(1, 1, 0.86).move(*at).on("ground").set(name="cabbage", dens=0.9))
    for x, y, r in ((0.84, -1.30, 0.125), (1.07, -1.33, 0.115)):
        out.append(ball(r, 7, 26, gourd(V(0, 0, 0))).scale(1.05, 1, 0.78).move(x, y, FLOOR + 0.21).on("ground").set(name="gourd", dens=0.9))
        out.append(spur([(x, y, FLOOR + 0.27), (x + 0.01, y, FLOOR + 0.34), (x + 0.045, y, FLOOR + 0.38)], [0.025, 0.018, 0.014], old_plank, (5, 3)).on("ground").set(name="stem", dens=0.6))
    return out


def chop_shop(textures=True):
    m = Model("chop_shop", "blight")
    b = m.bone
    b("ground", (0, 0, 0))
    b("house", (0, 0.18, FLOOR))
    b("front", (0, D0, FLOOR), "house")
    b("awning", (0.42, D0 - 0.08, 1.50), "front")
    b("roofL", (-W, 0.2, EAVE), "house")
    b("roofR", (W, 0.2, EAVE), "house")
    b("knot", tuple(GAP + (0, 0, -0.3)))
    b("arm", tuple(GAP + (0, 0, 0.10)), "knot")
    b("fore", (0.07, -0.06, 2.93), "arm")
    b("beam", tuple(HUB + (0, 0, 0.05)), "fore")
    b("pan", tuple(LEFT), "beam")
    b("bud", tuple(RIGHT), "beam")
    b("skull", tuple(PAN + (0, 0, 0.135)))
    b("foot", tuple(MAN))
    b("man", tuple(MAN + (0, 0, 0.50)))
    b("mchest", tuple(MAN + (0, 0, 0.60)), "man")
    b("reach", tuple(SH), "mchest")
    b("lower", tuple(EL), "reach")
    b("hand", tuple(WR), "lower")
    b("hat", tuple(HAT + (-0.10, 0.02, -0.03)), "mchest")
    for i, (a, r, w, r0) in enumerate(ROOTS):
        b(f"root{i}", (r0 * math.cos(math.radians(a)), r0 * math.sin(math.radians(a)), 0.2))
    earth = torn_ground(1.40, 1.02)
    stones = [boulder(V(x, y, 0.10), (r, r * 0.9, r * 0.75), 70 + i, 12, rubble, square=0.4, bevel=0.02).on("ground").set(name="footing", dens=0.5) for i, (x, y, r) in enumerate(((-1.24, 0.30, 0.13), (1.22, 0.60, 0.14), (-0.80, 1.20, 0.13), (0.42, 1.26, 0.12)))]
    m.add(earth, stones, house(), roof(), roots(ROOTS, 0.24), scales(), head(), grocer(), awning(), goods())
    import chop_shop_moves
    chop_shop_moves.clips(m)
    m.build(textures)
    return m
