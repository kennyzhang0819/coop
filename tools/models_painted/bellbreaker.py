"""The Bellbreaker: somebody whom bells will not let sleep. The last one he broke he broke with his head, and it is on him still, cracked from the
lip to the shoulder; his light hangs in it for a clapper. In his fist is the old one, on a beam: with that he goes for the next. Who ever sees him
without the bell finds a small skull with a cloth bound over its ears."""
from blight_bosses import *

J = dict(HIP=V(-0.08, 0.34, 1.00), KNEE=V(0.13, 0.47, 0.56), ANKLE=V(-0.06, 0.52, 0.17), SH=V(0.06, 0.88, 2.04), EL=V(-0.10, 1.20, 1.44), WR=V(0.34, 1.12, 1.00))
HIP, KNEE, ANKLE, SH, EL, WR = (J[k] for k in ("HIP", "KNEE", "ANKLE", "SH", "EL", "WR"))
R_ = V(1, -1, 1)
BEAM = norm(V(1, 0.10, -0.335))                          # where the maul points at rest
GRIP = WR * R_ + V(0.16, 0.02, -0.11)
LONG = 1.62                                              # from the fist to the middle of the clapper's ball
LIP = V(0.40, 0, 2.06)                                   # the middle of the bell's mouth
LEAN = math.radians(13)                                  # its crown leans back
TALL, WIDE = 1.02, 0.66
LAMP = LIP + V(0.22, 0, -0.10)
NECK = V(0.24, 0, 2.18)


def bell_at(p):
    """From the bell's own frame, its mouth at z = 0, into the model's."""
    p = np.asarray(p, float)
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    return np.stack([LIP[0] + x * math.cos(LEAN) - z * math.sin(LEAN), LIP[1] + y, LIP[2] + x * math.sin(LEAN) + z * math.cos(LEAN)], -1)


def body():
    c = Clay()
    c.ball((-0.08, 0, 1.08), (0.33, 0.46, 0.25), "hips", 0.10)
    c.ball((0.02, 0, 1.38), (0.36, 0.46, 0.32), "hips", 0.12)
    c.ball((0.04, 0, 1.86), (0.48, 0.76, 0.40), "chest", 0.12)
    c.ball((-0.24, 0, 2.08), (0.46, 0.70, 0.36), "chest", 0.14)
    c.both("ball", (0.30, 0.34, 1.90), (0.24, 0.36, 0.21), "chest", 0.06)
    c.both("tube", [(0.0, 0.2, 2.24), (-0.06, 0.56, 2.28), SH + (0, 0, 0.06)], [0.22, 0.25, 0.24], "chest", 0.08)
    for k, z in enumerate((1.66, 1.53, 1.41)):
        w = 0.56 - 0.05 * k
        c.both("tube", [(-0.22, w, z + 0.10), (0.08, w + 0.02, z + 0.03), (0.33, w - 0.20, z - 0.05), (0.42 - 0.03 * k, 0.12, z - 0.08)], [0.03, 0.045, 0.045, 0.034], "chest" if k < 2 else "hips", 0.03, fine=12)
    for q, s in ((1, "L"), (-1, "R")):
        m = V(1, q, 1)
        g = 1.0 if q > 0 else 1.14
        c.ball((SH + (0, 0.02, 0.04)) * m, V(0.29, 0.28, 0.30) * g, f"arm.{s}", 0.07)
        c.tube([SH * m, (SH * 0.5 + EL * 0.5 + (0.04, 0.03, 0)) * m, EL * m], [0.235 * g, 0.225 * g, 0.155 * g], f"arm.{s}", 0.05)
        c.tube([(SH + (0.10, 0.08, -0.05)) * m, (SH * 0.45 + EL * 0.55 + (0.11, 0.06, 0.02)) * m, (EL + (0.05, 0.03, 0.10)) * m], [0.10, 0.13 * g, 0.05], f"arm.{s}", 0.022)
        c.ball(EL * m, 0.165 * g, f"fore.{s}", 0.04)
        c.tube([EL * m, (EL * 0.60 + WR * 0.40 + (0, 0.03, 0.02)) * m, WR * m], [0.165 * g, 0.245 * g, 0.135 * g], f"fore.{s}", 0.05)
        c.tube([(EL + (0, -0.07, 0.05)) * m, (EL * 0.5 + WR * 0.5 + (0.02, -0.10, 0.11)) * m, (WR + (0.02, -0.03, 0.07)) * m], [0.08, 0.11, 0.05], f"fore.{s}", 0.03)
    palm = WR + V(0.15, 0, -0.09)
    c.tube([WR, palm], [0.13, 0.165], "hand.L", 0.05, flat=((0.45, 0, 0.9), 0.66))
    c.tube([WR * R_, GRIP + V(-0.02, 0, 0.10)], [0.14, 0.13], "hand.R", 0.05)
    fist(c, "hand.R", GRIP, BEAM, 0.155)
    c.both("tube", [HIP + (0, -0.02, 0.06), (HIP + KNEE) / 2 + (0.02, 0.02, 0), KNEE], [0.30, 0.27, 0.18], "thigh.L", 0.08)
    c.both("ball", KNEE + (0.03, 0, 0), 0.175, "shin.L", 0.05)
    c.both("tube", [KNEE, (KNEE + ANKLE) / 2 + (-0.05, 0.01, 0.02), ANKLE], [0.165, 0.20, 0.135], "shin.L", 0.05)
    c.both("tube", [ANKLE, (0.12, 0.53, 0.11), (0.27, 0.54, 0.09)], [0.155, 0.150, 0.115], "foot.L", 0.05, flat=((0, 0, 1), 0.8))
    for y, x in ((0.43, 0.36), (0.54, 0.40), (0.65, 0.34)):
        c.both("tube", [(0.16, 0.54 + (y - 0.54) * 0.7, 0.09), (x, y, 0.07)], [0.09, 0.07], "foot.L", 0.02)
    c.field(lambda P: P[:, 2] - 0.004, (-0.5, -1.0, -0.2), (0.7, 1.0, 0.004), None, 0.01, True)
    c.dent = lambda P: -0.030 * (noise(P, 0.24, 2, 51) - 0.5) + 0.014 * np.sin(P[:, 2] * 19 + 3 * noise(P, 0.4, 1, 53)) * np.exp(-((P[:, 2] - 1.35) / 0.25) ** 2)
    return c


def flesh(c):
    skin = leathery(sick=[((-0.44, 0.30, 2.22), 0.46), ((-0.30, -0.55, 2.20), 0.34), ((SH * R_)[0:3] + (0, -0.1, 0.1), 0.26)])
    out = []
    for name, bones, tris in (("trunk", ("chest", "hips", None), 2400), ("legs", ("thigh.L", "shin.L", "foot.L", "thigh.R", "shin.R", "foot.R", None), 1700), ("arm.L", ("arm.L", "fore.L", "hand.L"), 1100), ("arm.R", ("arm.R", "fore.R", "hand.R"), 1700)):
        k = Clay()
        k.vols, k.dent = [v for v in c.vols if v.bone in bones], c.dent
        out.append(mould(k, tris, 0.016, skin, reach=0.05, bind=0.05).set(name="flesh " + name, dens=0.85))
    palm = WR + V(0.15, 0, -0.09)
    for y, l in ((0.125, 0.94), (0.045, 1.10), (-0.045, 1.10), (-0.125, 0.96)):
        out.append(limb([palm + (-0.02, y, 0), palm + V(0.14, y * 1.25, 0.0) * l, palm + V(0.24, y * 1.35, -0.09) * l, palm + V(0.27, y * 1.3, -0.20) * l], [0.072, 0.066, 0.056, 0.040], (7, 6), (24, 40), leathery()).on("fingers.L").set(name="finger", dens=0.9))
        e = palm + V(0.27, y * 1.3, -0.19) * l
        out.append(spur([e + (-0.02, 0, 0.03), e + (0.02, 0, -0.06), e + (-0.01, 0, -0.14)], [0.042, 0.034, 0.005], fang(), (5, 3)).on("fingers.L").set(name="claw", dens=0.8))
    out.append(limb([palm + (-0.08, -0.10, 0), palm + (0.02, -0.23, -0.03), palm + (0.12, -0.25, -0.13)], [0.075, 0.066, 0.045], (7, 4), (24, 30), leathery()).on("hand.L").set(name="thumb", dens=0.9))
    for y, x in ((0.43, 0.36), (0.54, 0.40), (0.65, 0.34)):
        out += both(spur([(x + 0.01, y, 0.095), (x + 0.10, y, 0.085), (x + 0.16, y, 0.02)], [0.062, 0.050, 0.006], fang(), (6, 3)).on("foot.L").set(name="toe", dens=0.8))
    return out


def crack(v):
    """Half the gap in front, as an angle, from the crown (0) to the lip (1)."""
    return np.interp(v, [0, 0.20, 0.30, 0.38, 0.47, 0.56, 0.66, 0.77, 0.87, 1.0], [0.0, 0.0, 0.09, 0.05, 0.17, 0.11, 0.27, 0.20, 0.38, 0.36])


def bell():
    """Old bronze, green where rain ran over it; the crack runs from the lip almost to the crown."""
    V_ = [0, 0.06, 0.14, 0.24, 0.45, 0.68, 0.84, 0.94, 1.0]

    def shape(u, v):
        r = WIDE * np.interp(v, V_, [0.06, 0.34, 0.54, 0.63, 0.66, 0.73, 0.84, 0.95, 1.0])
        z = TALL * np.interp(v, V_, [1.0, 0.99, 0.94, 0.83, 0.58, 0.30, 0.13, 0.05, 0.0])
        lean = 0.10 * np.sin(v * 23) * crack(v)                                                 # the gap wanders
        g = crack(v)
        a = (g + lean) + u * (TAU - 2 * g)
        bent = 1 + 0.05 * np.exp(-(np.minimum(a, TAU - a) / 0.5) ** 2) * v                      # its edges stand out
        return bell_at(np.stack([r * bent * np.cos(a), r * bent * np.sin(a), z], -1))

    def skin(c):
        w = (c.P - LIP)
        z = (w[:, 2] * math.cos(LEAN) - w[:, 0] * math.sin(LEAN)) / TALL
        x, y = w[:, 0] * math.cos(LEAN) + w[:, 2] * math.sin(LEAN), w[:, 1]
        a = np.arctan2(y, x)
        n = c.noise(0.26, 2, 41)
        inside = c.q[:, 2] < -0.5
        col = mix(tile(c, "#553a24"), tile(c, "#805a30"), step(0.36, 0.62, n + 0.12 * c.N[:, 2]))
        ring = np.zeros(c.n)
        for h, w_ in ((0.075, 0.035), (0.20, 0.016), (0.26, 0.012), (0.70, 0.016), (0.78, 0.022)):
            k = step(w_, w_ * 0.7, np.abs(z - h))
            ring = np.maximum(ring, k)
            col = mix(col, tile(c, "#3b2818"), step(w_, w_ * 1.2, h - z) * step(w_ * 2.1, w_ * 1.6, h - z))
        col = mix(col, tile(c, "#a87c40"), ring * 0.9)
        sign = step(0.085, 0.070, np.hypot(np.abs(np.abs(a) - 1.0) * 0.44, (z - 0.47) * TALL))  # a sun on either cheek, half worn away
        ray = step(0.155, 0.140, np.hypot(np.abs(np.abs(a) - 1.0) * 0.44, (z - 0.47) * TALL)) * step(0.2, 0.5, np.cos(np.arctan2((z - 0.47) * TALL, np.abs(np.abs(a) - 1.0) * 0.44 * np.sign(np.abs(a) - 1.0)) * 10)) * (1 - step(0.095, 0.085, np.hypot(np.abs(np.abs(a) - 1.0) * 0.44, (z - 0.47) * TALL)))
        col = mix(col, tile(c, "#a87c40"), np.maximum(sign, ray) * 0.85)
        run = np.sin(a * 7 + 1.1 * np.sin(a * 3)) + 0.9 * (c.noise(0.5, 1, 43) - 0.5)
        long = 0.30 + 0.45 * np.abs(np.sin(a * 2.3 + 0.7))
        green = step(0.25, 0.50, run) * step(0.90 - long - 0.06, 0.90 - long, z) * step(0.97, 0.90, z)
        green = np.maximum(green, step(0.84, 0.90, z + 0.06 * n))
        col = mix(col, mix(tile(c, "#284f44"), tile(c, "#4f7d66"), step(0.45, 0.65, n)), green * 0.88)
        g = crack(np.interp(1 - z, [0, 0.01, 0.06, 0.17, 0.42, 0.70, 0.87, 0.95, 1.0], V_))
        near = np.abs(a) - g
        col = mix(col, tile(c, "#2a1830"), step(0.10, 0.02, near) * (g > 0.01) * 0.9)
        col = mix(col, mix(tile(c, "#1c1220"), tile(c, "#4f2f86"), step(0.7, 0.1, z) * 0.7), inside.astype(np.float32))
        d = plain(c, col, 0.5, 0.25, edge="#ecc983", edgy=0.9)
        d["h"] += 0.020 * ring
        d["emit"] = np.maximum(step(0.045, 0.0, near) * (g > 0.02) * 0.75, inside * 0.25 * step(0.6, 0.0, z)).astype(np.float32)
        d["col"] = mix(d["col"], tile(c, "#b060ff"), step(0.045, 0.0, near) * (g > 0.02))
        return d
    out = [sheet(lambda u, v: shape(1 - u, v), (30, 15), (220, 170), 0.055, skin).on("head").set(name="bell", dens=1.5, soft=50, reach=0.06)]
    for i, (y, t) in enumerate(((0.0, 0), (0.16, 24), (-0.16, -24))):                             # its loops, and what is left of the rope
        p = [bell_at((0.17 * math.cos(a), y + 0.02 * math.sin(a * 2), TALL - 0.04 + 0.21 * math.sin(a))) for a in np.linspace(-0.1, math.pi + 0.1, 8)]
        out.append(limb(p, [0.055] * 8, (6, 8), (20, 60), bronze([], col="#553a24", light="#805a30"), up=(0, 1, 0)).on("head").set(name="loop", dens=0.8))
    e = bell_at((-0.02, 0, TALL + 0.10))
    out.append(limb([e + (0.05, 0.06, 0.0), e + (-0.10, -0.02, 0.10), e + (-0.34, -0.10, 0.03), e + (-0.52, -0.16, -0.24), e + (-0.56, -0.18, -0.58)], [0.045, 0.050, 0.050, 0.048, 0.060], (6, 9), (20, 120), hemp(sally=(0.62, 1.0, "#8a3a30")), up=(0, 1, 0)).on(chain2("head", "cord", -0.16)).set(name="cord", dens=0.8))
    # the light, his new clapper
    top = bell_at((0.14, 0, 0.62))
    out.append(tight(top, LAMP + (0, 0, 0.16), 0.030, lambda c_: plain(c_, "#7a46c8", 0.5, edgy=0.4)).on("clap").set(name="thread", dens=0.4, ghost=True))
    out += lamp(LAMP, 0.20, "clap")
    return out


def chain2(a, b, x):
    """Weights that go over from one bone to the next behind x."""
    return lambda P: (lambda t: {a: 1 - t, b: t})(smooth((LIP[0] - 0.24 + x - P[:, 0]) / 0.16))


def skull():
    """What is under the bell: small, and bound up against the noise."""
    c = Clay()
    o = V(0.36, 0, 2.42)
    c.ball(o, (0.17, 0.145, 0.155), "skull", 0.04)
    c.ball(o + (0.11, 0, -0.10), (0.075, 0.085, 0.07), "skull", 0.03)
    c.tube([(0.16, 0, 2.16), (0.26, 0, 2.28), o + (-0.05, 0, -0.08)], [0.13, 0.085, 0.075], "chest", 0.03)
    sock = o + V(0.135, 0.062, 0.01)
    c.both("ball", sock, (0.07, 0.048, 0.045), None, 0.015, cut=True)
    out = [mould(c, 560, 0.011, bone_face(sock, (0.075, 0.052, 0.050), "#b3a890", "#6d6152"), reach=0.03).set(name="skull", dens=1.0)]
    out += both(ball(0.026, 7, 18, ember("#fff0ff", "#b04cff", 1.0)).move(*(sock + (-0.01, 0, 0))).on("skull").set(name="eye", dens=1.2))
    a = np.linspace(0, TAU, 18, endpoint=False)
    band = [o + V(0.01 + 0.02 * math.cos(t), 0.172 * math.sin(t), 0.02 + 0.185 * math.cos(t) - 0.03) for t in a]
    out.append(strap(band, [V(0, math.sin(t), math.cos(t)) for t in a], 0.13, 0.035, linen("#b9ab8d", "#7d7059", "#d9cdb0", 0.03), closed=True, lo=14, hi=80).on("skull").set(name="band", dens=0.9))
    for y in (0.05, -0.05):                                                                       # its knot on top
        out.append(leaf_(o + V(0.0, 0, 0.18), V(-0.02, y * 2.4, 0.13), 0.045).on("skull").set(name="knot", dens=0.8))
    return out


def leaf_(at, way, w):
    return spur([at, at + way * 0.5 + V(0.02, 0, 0), at + way], [w * 0.5, w, w * 0.4], linen("#b9ab8d", "#7d7059", "#d9cdb0", 0.03), (6, 4), flat=0.45)


def maul():
    """The clapper of the bell he wears, as long as he is tall, lashed to a beam."""
    at = lambda p: [GRIP + X * p[0] + Y * p[1] + Z * p[2] for X, Y, Z in [axes()]][0]
    out = []

    def put(p):
        X, Y, Z = axes()
        M = np.stack([X, Y, Z], 1)
        for g in (p.lo, p.hi):
            g.v = g.v @ M.T + GRIP
        return p.on("maul")
    timber_ = lambda c: plain(c, mix(tile(c, "#3d2a22"), tile(c, "#6d503a"), step(-0.3, 0.2, np.sin(np.arctan2(c.q[:, 2], c.q[:, 1]) * 5 + 3 * c.noise(0.5, 1, 7) + c.q[:, 0] * 0.8))), 0.9, edge="#a07e5c", edgy=0.6)
    out.append(put(limb([(-0.62, 0, 0), (0.0, 0, 0), (0.7, 0.01, 0), (1.34, 0, 0)], [0.082, 0.096, 0.100, 0.115], (8, 6), (36, 110), timber_)).set(name="beam", dens=0.9))
    out.append(put(lathe([(-0.76, 0.0), (-0.74, 0.10), (-0.60, 0.125), (-0.54, 0.10)], 9, 36, iron(rusty=0.4))).set(name="butt", dens=0.7))
    metal = lambda c: bronze([], col="#5a3f28", light="#8a6436")(c)
    out.append(put(lathe([(1.06, 0.105), (1.12, 0.17), (1.26, 0.19), (1.34, 0.28), (1.46, 0.385), (1.62, 0.43), (1.78, 0.385), (1.90, 0.26), (1.97, 0.17), (2.07, 0.15), (2.12, 0.0)], 16, 80, lambda c: ball_skin(c, metal), 0.015)).set(name="clapper", dens=1.2))
    for x, r in ((1.17, 0.205), (0.62, 0.135), (0.50, 0.135)):
        out.append(put(lathe([(x - 0.045, r - 0.03), (x - 0.04, r), (x + 0.04, r), (x + 0.045, r - 0.03)], 12, 50, iron(rusty=0.35), 0.008)).set(name="band", dens=0.7))
    for k in range(5):                                                                           # lashed with the rope of the same bell
        t = np.linspace(0, TAU, 10)
        out.append(put(limb([(0.78 + 0.055 * k + 0.055 * a / TAU, 0.122 * math.cos(a), 0.122 * math.sin(a)) for a in t], [0.030] * 10, (5, 10), (14, 60), hemp(), caps=(False, False))).set(name="lashing", dens=0.5))
    # the growth goes along it and sits on the ball
    w = [(-0.30, 0.10, 0.02), (-0.05, 0.05, 0.13), (0.28, -0.10, 0.10), (0.44, -0.14, -0.04), (0.95, 0.02, 0.15), (1.18, 0.16, 0.16), (1.44, 0.30, 0.25)]
    out.append(put(limb(w, [0.050, 0.062, 0.058, 0.055, 0.052, 0.050, 0.020], (6, 13), (22, 130), cane_())).set(name="vine", dens=0.7))
    for p, d, l, r in (((1.52, 0.22, 0.30), (0.2, 0.5, 1), 0.40, 0.085), ((1.70, 0.02, 0.40), (0.35, 0.0, 1), 0.34, 0.075), ((1.50, 0.38, 0.10), (-0.1, 1, 0.4), 0.28, 0.065)):
        out.append(put(crystal(p, d, l, r, 5, int(l * 100), 0.32, growth(glow=0.5))).set(name="crystal", dens=0.8))
    return out


def axes():
    X = BEAM
    Y = norm(np.cross(V(0, 0, 1), X))
    return X, Y, np.cross(X, Y)


def ball_skin(c, metal):
    d = metal(c)
    w = c.P - GRIP
    x = w @ BEAM
    d["col"] = mix(d["col"], tile(c, "#b8925a"), step(1.62, 1.84, x + 0.10 * c.noise(0.2, 2, 8)) * 0.85)                 # bright where it strikes
    d["col"] = mix(d["col"], tile(c, "#4d7d68"), step(0.56, 0.70, c.noise(0.30, 2, 17)) * step(1.66, 1.45, x) * 0.8)
    return d


def cane_():
    def f(c):
        ringed = step(0.30, 0.0, np.abs(np.sin(c.q[:, 0] * 11)))
        return plain(c, mix(tile(c, "#3a1d78"), tile(c, "#7540c4"), step(0.1, 1.2, c.q[:, 0])) * (1 - 0.3 * ringed)[:, None], 0.5, edge="#b890f4", edgy=0.6)
    return f


def dress(c):
    out = []
    # ropes of every bell he has broken: one round the waist, one over the shoulder, their woollen grips hang down
    P, N_ = around(1.20, 0.40, 0.53, 22, -0.06, 0)
    for k in range(2):
        out.append(limb(np.vstack([P, P[:1]]) + (0, 0, 0.055 - 0.11 * k), [0.066] * 23, (7, 23), (20, 170), hemp(turns=24), caps=(False, False)).on("hips").set(name="girdle", dens=0.6))
    over = c.snap([(0.44, 0.52, 1.52), (0.52, 0.30, 1.84), (0.34, -0.10, 2.10), (0.06, -0.42, 2.36), (-0.36, -0.50, 2.26), (-0.60, -0.16, 1.94), (-0.52, 0.28, 1.56), (-0.16, 0.60, 1.42), (0.28, 0.62, 1.44)])
    over = np.vstack([over, over[:1]]) + 0.0
    nn = np.vstack([c.normal(over[:-1]), c.normal(over[:1])])
    out.append(limb(over + nn * 0.045, [0.062] * 10, (7, 26), (20, 190), hemp(turns=24), caps=(False, False)).on(c.bind(0.08, ("chest", "hips"))).set(name="baldric", dens=0.6))
    for (x, y, l, col, b) in ((0.34, 0.20, 0.66, "#8a3a30", "rope1"), (0.28, -0.34, 0.80, "#4d6b52", "rope2"), (-0.34, 0.38, 0.72, "#8a6a30", "rope3")):
        a = V(x, y, 1.18)
        s = 1 if x > 0 else -1
        out.append(limb([a, a + (0.06 * s, 0.01, -0.14), a + (0.08 * s, 0.02, -0.36), a + (0.06 * s, 0.02, -0.56 * l / 0.7), a + (0.07 * s, 0.03, -l)], [0.045, 0.048, 0.072, 0.072, 0.046], (7, 8), (22, 110), hemp(sally=(l * 0.34, l * 0.90, col))).on(b).set(name="sally", dens=0.8))

    # a winding sheet about the loins, before and behind, and a strip of it round the arm
    def front(u, v):
        s = (u - 0.5) * 2
        torn = 1 - 0.13 * np.abs(((u * 3.5) % 1) * 2 - 1) - 0.06 * np.cos(u * 13)
        return np.stack([0.325 + 0.10 * v - 0.10 * s * s + 0.02 * np.sin(s * 8) * v, -s * 0.34 * (1 + 0.16 * v), 1.20 - 0.86 * v * torn], -1)

    def back(u, v):
        s = (u - 0.5) * 2
        torn = 1 - 0.13 * np.abs(((u * 4.5) % 1) * 2 - 1)
        return np.stack([-0.43 - 0.14 * v + 0.10 * s * s - 0.02 * np.sin(s * 9) * v, s * 0.40 * (1 + 0.12 * v), 1.22 - 0.90 * v * torn], -1)
    dusty = ("#5a4636", lambda c_: step(0.62, 0.42, c_.P[:, 2] + 0.10 * (c_.noise(0.3, 2, 9) - 0.5)) * 0.8)
    hold = lambda b: (lambda P_: (lambda t: {"hips": 1 - t, b: t})(smooth((1.16 - P_[:, 2]) / 0.14)))
    out.append(sheet(front, (8, 8), (90, 90), 0.034, linen(stain=dusty, wide=0.045)).on(hold("flap")).set(name="sheet", dens=1.0))
    out.append(sheet(back, (8, 8), (90, 90), 0.034, linen(stain=dusty, wide=0.05)).on(hold("tail")).set(name="sheet", dens=0.9))
    for s, k0, k1, n in ((1, 0.18, 0.86, 4), (-1, 0.62, 0.96, 2)):
        m = V(1, s, 1)
        d = norm((WR - EL) * m)
        a_ = norm(np.cross(d, V(0, 0, 1)))
        b_ = np.cross(a_, d)
        for i in range(n):
            f = k0 + (k1 - k0) * i / max(n - 1, 1)
            o = (EL * (1 - f) + WR * f) * m + V(0, 0.012 * s, 0.012)
            r = np.interp(f, [0, 0.4, 1], [0.185, 0.262, 0.155]) * (1.0 if s > 0 else 1.13)
            t = TAU * np.arange(14) / 14
            tilt = 0.10 * (-1) ** i
            ring = np.cos(t)[:, None] * a_ + np.sin(t)[:, None] * b_
            out.append(strap(o + ring * r + d * (tilt * np.sin(t))[:, None], ring, 0.115, 0.034, linen("#9c8c70", "#5f5142", "#c4b595", 0.05, 2), closed=True, lo=12, hi=70).on(f"fore.{'L' if s > 0 else 'R'}").set(name="wrapping", dens=0.8))
    # the growth out of his back: a spire behind the bell, and splinters down the spine
    for i, (at, d, l, r, b) in enumerate((((-0.44, 0.34, 2.22), (-0.55, 0.45, 1), 0.98, 0.18, "growth1"), ((-0.50, 0.02, 2.20), (-0.9, 0.05, 1), 0.72, 0.15, "chest"), ((-0.38, -0.40, 2.28), (-0.5, -0.5, 1), 0.80, 0.155, "growth2"), ((-0.62, 0.28, 1.94), (-1, 0.4, 0.45), 0.62, 0.135, "chest"), ((-0.62, -0.20, 1.90), (-1, -0.35, 0.35), 0.54, 0.125, "chest"), ((-0.10, 0.66, 2.32), (-0.1, 0.7, 1), 0.44, 0.10, "chest"), ((0.02, -0.98, 2.28), (0.0, -0.7, 1), 0.52, 0.115, "arm.R"), ((-0.18, -1.06, 2.16), (-0.5, -0.9, 0.7), 0.40, 0.095, "arm.R"))):
        out.append(crystal(at, d, l, r, 6 if r > 0.11 else 5, i + 3, 0.32, growth(), 0.07 * (-1) ** i).on(b).set(name=f"growth {i}", dens=0.85))
    # three stones, seen only while he throws them
    stone = lambda c_: plain(c_, mix(tile(c_, "#6f4a34"), tile(c_, "#a5714a"), step(0.0, 0.5, c_.N[:, 2] + 0.5 * (c_.noise(0.2, 2, 3) - 0.5))), 0.95, edge="#d09a6c", edgy=0.7)
    for i, (y, z, r) in enumerate(((0.0, 0.0, 0.26), (0.24, 0.10, 0.20), (-0.22, 0.12, 0.21))):
        o = WR + V(0.34, y, -0.02 + z)
        k = Clay()
        k.ball(o, (r, r * 0.9, r * 0.8), f"rock{i}", 0.03)
        k.dent = lambda P_: 0.09 * (noise(P_, 0.16, 1, 61) - 0.5)
        out.append(mould(k, 130, 0.02, stone, reach=0.04).on(f"rock{i}").set(name="rock", dens=0.7, ghost=True))
    return out


def bellbreaker(textures=True):
    m = Model("bellbreaker", "blight", size=2048)
    m.zoom = 1.98
    bones_of(m, J, (-0.06, 0, 1.52), (-0.06, 0, 1.14))
    b = m.bone
    b("head", tuple(NECK), "chest")
    b("clap", tuple(bell_at((0.14, 0, 0.62))), "head")
    b("cord", tuple(bell_at((-0.40, -0.10, TALL + 0.10))), "head")
    b("skull", (0.28, 0, 2.30), "chest")
    b("fingers.L", tuple(WR + V(0.17, 0, -0.09)), "hand.L")
    b("maul", tuple(GRIP), "hand.R")
    b("tip", tuple(LAMP), "clap")
    b("growth1", (-0.44, 0.34, 2.22), "chest")
    b("growth2", (-0.38, -0.40, 2.28), "chest")
    b("flap", (0.34, 0, 1.18), "hips")
    b("tail", (-0.44, 0, 1.20), "hips")
    for i, (x, y) in enumerate(((0.34, 0.20), (0.28, -0.34), (-0.34, 0.38))):
        b(f"rope{i + 1}", (x, y, 1.18), "hips")
    for i, (y, z) in enumerate(((0.0, 0.0), (0.24, 0.10), (-0.22, 0.12))):
        b(f"rock{i}", tuple(WR + V(0.34, y, -0.02 + z)), "hand.L")
    c = body()
    m.add(flesh(c), bell(), skull(), maul(), dress(c))
    import bellbreaker_moves
    bellbreaker_moves.clips(m)
    m.build(textures)
    return m
