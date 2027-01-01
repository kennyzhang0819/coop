"""The Blighted Tavern: the growth has come up its chimney and hangs a light before its windows, and a house too goes after its light.
It has pulled itself out of its footing and crouches there on roots, leaning forward; its two dormers look like eyes. At the table
by the door one guest still sits and drinks. The owner's colour is the inn sign."""
from blight_houses import *
from model import *
from stone_brother import boulder
from tavern_bits import barrel
from blight_rails import brass

FLOOR = 0.46
W, D = 0.98, 0.76                                     # half width and depth of the house
EAVE, RIDGE = 1.44, 2.62
ROOTS = ((-150, 1.38, 0.135, 0.55), (-62, 1.36, 0.145, 0.50), (-22, 1.40, 0.12, 0.60), (40, 1.36, 0.13, 0.55), (98, 1.36, 0.12, 0.50), (160, 1.40, 0.125, 0.60))
TOP, LIGHT = V(-0.10, -1.17, 2.66), V(-0.10, -1.19, 2.12)
SEAT = V(1.14, -1.06, 0.34)                           # where the guest sits, at a table on his right hand (he looks at -x)
MUG = V(0.90, -1.12, 0.66)
SIGN = V(-1.04, -1.20, 1.52)


def walls():
    out = [box(2 * W, 2 * D, EAVE - FLOOR, 0.025, limewash, top=(1.03, 1.03)).move(0, 0, (EAVE + FLOOR) / 2).on("house").set(name="walls", dens=1.0)]
    for s in (1, -1):                                                                # the gables
        o = [(s * (W + 0.005), -D, EAVE), (s * (W + 0.005), D, EAVE), (s * (W - 0.02), 0, RIDGE - 0.16), (s * (W - 0.14), -D, EAVE), (s * (W - 0.14), D, EAVE), (s * (W - 0.14), 0, RIDGE - 0.16)]
        out.append(block(o, 0.012, limewash).on("roof").set(name="gable", dens=0.7))
        out.append(box(0.09, 0.11, RIDGE - EAVE - 0.25, 0.012, beam).move(s * (W + 0.02), 0, (RIDGE + EAVE) / 2 - 0.10).on("roof").set(name="beam", dens=0.5))
        for y in (-0.38, 0.38):
            out.append(box(0.07, 0.09, 0.80, 0.012, beam).rot("x", 34 * np.sign(y)).move(s * (W + 0.02), y * 0.98, EAVE + 0.36).on("roof").set(name="beam", dens=0.5))
    for x in (-W, W):
        for y in (-D, D):
            out.append(box(0.15, 0.15, EAVE - FLOOR + 0.12, 0.018, beam).move(x * 1.005, y * 1.005, (EAVE + FLOOR) / 2 + 0.03).on("house").set(name="beam", dens=0.7))
    for z in (FLOOR + 0.02, EAVE - 0.07):
        for y in (-D - 0.02, D + 0.02):
            out.append(box(2 * W + 0.10, 0.10, 0.13, 0.016, beam).move(0, y, z).on("house").set(name="beam", dens=0.6))
        for x in (-W - 0.02, W + 0.02):
            out.append(box(0.10, 2 * D + 0.10, 0.13, 0.016, beam).move(x, 0, z).on("house").set(name="beam", dens=0.6))
    for x in (-0.16,):
        out.append(box(0.10, 0.08, EAVE - FLOOR, 0.012, beam).move(x, -D - 0.02, (EAVE + FLOOR) / 2).on("house").set(name="beam", dens=0.5))
    for x, s in ((-W - 0.02, -1), (W + 0.02, 1)):                                     # braces on the short walls
        for y in (-1, 1):
            out.append(box(0.07, 0.08, 0.72, 0.012, beam).rot("x", 42 * y).move(x, 0.46 * y, FLOOR + 0.34).on("house").set(name="beam", dens=0.5))
        out += window((x, 0, FLOOR + 0.36), 0.36, 0.40, 0 if s > 0 else 180, "house")
    # the door hangs open on one hinge, light on the sill
    out.append(box(0.46, 0.05, 0.76, 0.0, lit(FLOOR, FLOOR + 0.72), cut=0).move(-0.56, -D - 0.010, FLOOR + 0.42).on("house").set(name="doorway", dens=0.7))
    for x in (-0.82, -0.30):
        out.append(box(0.08, 0.10, 0.84, 0.012, beam).move(x, -D - 0.03, FLOOR + 0.44).on("house").set(name="beam", dens=0.5))
    out.append(box(0.64, 0.11, 0.10, 0.012, beam).move(-0.56, -D - 0.03, FLOOR + 0.86).on("house").set(name="beam", dens=0.5))
    plank = lambda c: plain(c, mix(tile(c, "#4d3a30"), tile(c, "#2e2424"), step(0.10, 0.04, np.abs((c.q[:, 0] / 0.115) % 1 - 0.5) * -1 + 0.5)), 0.9, edge="#8f7860", edgy=0.7)
    door = box(0.46, 0.05, 0.78, 0.012, plank)
    for g in (door.lo, door.hi):
        g.q = g.v.copy()
    out.append(door.move(0.23, 0, 0).rot("z", -62).move(-0.79, -D - 0.06, FLOOR + 0.42).on("door").set(name="door", dens=0.8))
    out.append(box(0.74, 0.34, 0.11, 0.02, rubble).move(-0.56, -D - 0.20, FLOOR - 0.03).on("house").set(name="sill", dens=0.6))
    out += window((0.42, -D - 0.02, FLOOR + 0.30), 0.62, 0.50, -90, "house", 2)
    return out


def roof():
    c = Clay()
    run = D + 0.28

    def fn(P):
        x, y, z = P[:, 0], np.abs(P[:, 1]), P[:, 2]
        sag = 0.09 * np.cos(np.clip(x / (W + 0.2), -1, 1) * math.pi / 2)                  # its back is bent
        top = RIDGE - sag - (RIDGE - EAVE + 0.01) * (y / run) ** 0.92
        under = top - 0.31
        d = np.maximum(z - top, under - z) * 0.62
        return np.maximum.reduce([d, y - run, np.abs(x) - (W + 0.20 + 0.03 * np.sin(y * 9))])
    c.field(fn, (-W - 0.3, -run - 0.05, EAVE - 0.5), (W + 0.3, run + 0.05, RIDGE + 0.05), "roof")
    for x in (-0.46, 0.40):                                                          # two dormers
        c.tube([(x, -0.30, 2.14), (x, -0.74, 2.06), (x, -0.86, 2.02)], [0.24, 0.25, 0.24], "roof", 0.10)
        c.ball((x, -0.96, 2.00), (0.155, 0.16, 0.145), None, 0.02, cut=True)
    c.tube([(-W - 0.16, 0, RIDGE - 0.03), (0, 0, RIDGE - 0.10), (W + 0.16, 0, RIDGE - 0.02)], [0.10, 0.11, 0.10], "roof", 0.06)
    c.dent = lambda P: -0.045 * (noise(P, 0.14, 2, 9) - 0.5)
    out = [mould(c, 1700, 0.022, thatch, reach=0.07).on("roof").set(name="thatch", dens=1.0)]
    for x in (-0.46, 0.40):
        out.append(ball(0.150, 8, 20, ember("#fbe8ff", "#8a35ee", 1.0, by=lambda c_, x=x: step(0.15, 0.03, np.hypot(c_.P[:, 0] - x, c_.P[:, 2] - 1.99)))).scale(1, 0.35, 0.95).move(x, -0.845, 1.995).on("roof").set(name="dormer light", dens=0.9))
        out.append(box(0.022, 0.05, 0.28, 0.0, beam, cut=0).move(x, -0.895, 1.995).on("roof").set(name="bar", dens=0.4))
    # the chimney, and crystals where the growth has come through
    cx, cy = 0.62, 0.30
    out.append(box(0.40, 0.38, 1.20, 0.03, rubble, top=(0.9, 0.9)).move(cx, cy, 2.50).on("chimney").set(name="chimney", dens=0.9))
    out.append(box(0.48, 0.46, 0.12, 0.025, rubble).move(cx, cy, 3.02).on("chimney").set(name="cap", dens=0.7))
    for at, d, l, r in (((-0.62, 0.22, 2.30), (-0.35, 0.35, 1), 0.66, 0.145), ((-0.80, 0.06, 2.36), (-0.7, -0.1, 1), 0.44, 0.11), ((-0.44, 0.36, 2.16), (0.1, 0.6, 1), 0.46, 0.115)):
        out.append(crystal(at, d, l, r, 6, 5, skin=growth(glow=0.6)).on("roof").set(name="crystal", dens=0.8))
    P = [V(cx, cy, 2.70), V(cx, cy, 3.10), V(0.50, 0.12, 3.34), V(0.24, -0.36, 3.44), V(0.02, -0.92, 3.18), TOP]
    out += stalk(P, [0.15, 0.15, 0.125, 0.100, 0.072, 0.045], LIGHT, 0.24, -0.30)
    for a, l in ((60, 0.26), (200, 0.32), (310, 0.24)):
        d = V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0)
        b = V(cx, cy, 3.02)
        out.append(spur([b + d * 0.08, b + d * 0.17 + (0, 0, 0.10), b + d * (0.18 + l * 0.5) + (0, 0, l)], [0.065, 0.055, 0.006], growth(glow=0.5), (5, 4)).on("chimney").set(name="sprout", dens=0.6))
    return out


def sign_():
    """The one thing that is his owner's: a mug on a board, and the ribbon under it."""
    out = [box(0.78, 0.09, 0.08, 0.012, beam).move(SIGN[0] + 0.10, SIGN[1] + 0.10, SIGN[2] + 0.34).on("house").set(name="bracket", dens=0.5)]
    for x in (-0.15, 0.19):
        out.append(tight(V(SIGN[0] + x, SIGN[1] + 0.10, SIGN[2] + 0.32), V(SIGN[0] + x, SIGN[1] + 0.08, SIGN[2] + 0.16), 0.016, beam).on("sign").set(name="chain", dens=0.3))

    def board(c):
        y, z = (c.P[:, 0] - SIGN[0]) / 1.35, (c.P[:, 2] - SIGN[2]) / 1.35 + 0.12
        mug = np.maximum(np.abs(y + 0.03) - 0.095, np.abs(z) - 0.115)
        ear = np.abs(np.hypot(y - 0.095, z) - 0.060) - 0.020
        foam = np.minimum.reduce([np.hypot(y + 0.09, z - 0.12), np.hypot(y + 0.03, z - 0.14), np.hypot(y - 0.03, z - 0.12)]) - 0.050
        k = step(0.010, -0.006, np.minimum.reduce([mug, ear, foam])) * (np.maximum(np.abs(c.N[:, 0]), np.abs(c.N[:, 1])) > 0.7)
        d = plain(c, mix(tile(c, "#9a9498"), tile(c, "#d8cdb0"), k), 0.7, edge="#ffffff", edgy=0.5)
        d["team"] = 1 - k
        return d
    o = [(-0.30, 0.16), (0.30, 0.16), (0.30, -0.28), (0.18, -0.42), (0.0, -0.47), (-0.18, -0.42), (-0.30, -0.28)]
    out.append(slab([(x * 1.35, z * 1.35) for x, z in o], 0.09, 0.016, board).rot("x", -16).rot("z", 8).move(SIGN[0] + 0.02, SIGN[1] + 0.10, SIGN[2]).on("sign").set(name="sign", dens=1.1))
    return out


def guest():
    out = [p.scale(1, 1, 0.72).move(SEAT[0] + 0.02, SEAT[1], 0.08).on("ground") for p in barrel(0.145)]
    tx, ty = SEAT[0] - 0.34, SEAT[1] - 0.06
    out.append(lathe([(0.49, 0.0), (0.49, 0.235), (0.545, 0.235), (0.545, 0.0)], 9, 36, lambda c: plain(c, mix(tile(c, "#4d3a30"), tile(c, "#6b5340"), step(0.3, 0.7, c.noise(0.2, 2, 3))), 0.9, edge="#a98d6c", edgy=0.8), 0.008, "z").move(tx, ty, 0).on("ground").set(name="table", dens=0.8))
    out.append(lathe([(0.06, 0.12), (0.12, 0.05), (0.49, 0.045)], 7, 24, beam, 0.006, "z").move(tx, ty, 0).on("ground").set(name="leg", dens=0.5))
    old = bone_face(None, col="#a49d90", shade="#6f6862")
    c = Clay()                                                                        # ribs under what is left of a coat
    c.ball(SEAT + (0.0, 0, 0.19), (0.085, 0.105, 0.125), "guest", 0.03)
    c.ball(SEAT + (0.02, 0, 0.05), (0.085, 0.10, 0.07), "guest", 0.03)
    c.tube([SEAT + (0.0, 0, 0.28), SEAT + (-0.03, 0, 0.35)], [0.030, 0.026], "guest", 0.02)
    coat = lambda c_: plain(c_, mix(tile(c_, "#574a38"), tile(c_, "#7d6a4e"), step(0.3, 0.7, c_.noise(0.12, 2, 3))) * (1 - 0.5 * step(0.20, 0.06, np.abs(((c_.P[:, 2] - SEAT[2]) / 0.052) % 1 - 0.5)) * (c_.P[:, 0] < SEAT[0] - 0.03))[:, None], 0.9, edge="#b59f78", edgy=0.6)
    out.append(mould(c, 260, 0.010, coat, reach=0.03).on("guest").set(name="coat", dens=1.0))
    o = SEAT + V(-0.075, 0, 0.425)
    h = Clay()
    h.ball(o, (0.095, 0.085, 0.085), "ghead", 0.02)
    h.ball(o + (-0.06, 0, -0.055), (0.045, 0.05, 0.045), "ghead", 0.02)
    sock = o + V(-0.083, 0.036, -0.004)
    h.both("ball", sock * (1, 0, 1) + (0, 0.036, 0), (0.03, 0.022, 0.022), None, 0.006, cut=True)
    for v, s in zip(h.vols[-2:], (1, -1)):
        q = o + V(-0.083, 0.036 * s, -0.004)
        v.d = lambda P, q=q: (np.linalg.norm((P - q) / (0.030, 0.022, 0.022), axis=1) - 1) * 0.022
        v.lo, v.hi = q - 0.05, q + 0.05

    def face(c_):
        d = bone_face(None, col="#aaa294", shade="#77706a")(c_)
        e = np.linalg.norm(np.column_stack([c_.P[:, 0] - sock[0], np.abs(c_.P[:, 1] - o[1]) - 0.036, c_.P[:, 2] - sock[2]]) / (0.040, 0.028, 0.027), axis=1)
        d["col"] = mix(d["col"], tile(c_, "#1a1218"), step(1.2, 0.85, e))
        return d
    out.append(mould(h, 300, 0.0075, face, reach=0.02).on("ghead").set(name="skull", dens=1.3))
    felt = lambda c_: plain(c_, "#2e2a30", 0.9, edge="#7d7680", edgy=0.7)
    out.append(lathe([(0.0, 0.0), (0.0, 0.135), (0.016, 0.130), (0.026, 0.075), (0.105, 0.066), (0.115, 0.0)], 10, 32, felt, 0.006, "z").rot("y", 10).move(*(o + (0.01, 0, 0.055))).on("ghead").set(name="hat", dens=1.0))
    sh = SEAT + V(-0.02, -0.11, 0.27)
    out.append(spur([sh, sh + (-0.07, -0.07, -0.07), MUG + (0.02, 0.0, 0.0)], [0.030, 0.024, 0.020], old, (5, 5)).on("garm").set(name="arm", dens=0.7))
    s2 = SEAT + V(-0.02, 0.11, 0.27)
    out.append(spur([s2, s2 + (-0.05, 0.07, -0.13), s2 + (-0.19, 0.01, -0.13)], [0.030, 0.024, 0.014], old, (5, 5)).on("guest").set(name="arm", dens=0.7))
    for q in (1, -1):
        out.append(spur([SEAT + (0.0, 0.05 * q, 0.03), SEAT + (-0.15, 0.06 * q, 0.03), SEAT + (-0.15, 0.06 * q, -0.24)], [0.036, 0.030, 0.022], old, (5, 5)).on("guest").set(name="leg bone", dens=0.6))
    out.append(lathe([(-0.055, 0.0), (-0.055, 0.046), (0.055, 0.042), (0.050, 0.034), (0.030, 0.0)], 8, 24, brass(), 0.006, "z").move(*MUG).on("mug").set(name="mug", dens=1.0))
    return out


def yard():
    out = torn_ground(1.42, 1.0)
    for x, y in ((1.28, -0.44),):
        out += [p.move(x, y, 0.10).on("ground") for p in barrel(0.19 if y < -0.7 else 0.16)]
    for i, (x, y, r) in enumerate(((-1.18, -0.62, 0.15), (-0.92, 0.98, 0.16), (0.30, 1.22, 0.14), (1.22, 0.62, 0.15), (0.10, -1.22, 0.12), (-1.28, 0.34, 0.13))):
        out.append(boulder(V(x, y, 0.12), (r, r * 0.9, r * 0.75), 60 + i, 12, rubble, square=0.4, bevel=0.02).on("ground").set(name="footing", dens=0.5))
    return out


def tavern(textures=True):
    m = Model("tavern", "blight")
    b = m.bone
    b("ground", (0, 0, 0))
    b("house", (0, 0.10, FLOOR))
    b("roof", (0, 0, EAVE), "house")
    b("chimney", (0.62, 0.30, 2.0), "roof")
    b("door", (-0.79, -D - 0.06, FLOOR + 0.42), "house")
    b("sign", tuple(SIGN + (0.02, 0.10, 0.33)), "house")
    b("guest", tuple(SEAT + (0, 0, 0.02)))
    b("ghead", tuple(SEAT + (-0.05, 0, 0.35)), "guest")
    b("garm", tuple(SEAT + (-0.02, -0.11, 0.27)), "guest")
    b("mug", tuple(MUG), "garm")
    b("stalk1", (0.62, 0.30, 3.05), "chimney")
    b("stalk2", (0.26, -0.30, 3.42), "stalk1")
    b("bud", tuple(TOP), "stalk2")
    for i, (a, r, w, r0) in enumerate(ROOTS):
        b(f"root{i}", (r0 * math.cos(math.radians(a)), r0 * math.sin(math.radians(a)), FLOOR + 0.10))
    m.add(yard(), guest(), roots(ROOTS, FLOOR), walls(), roof(), sign_())
    import tavern_moves
    tavern_moves.clips(m)
    m.build(textures)
    return m
