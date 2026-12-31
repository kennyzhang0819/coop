"""The Mechanic: a stout man in a leather apron with brass goggles, a wrench as long as he is, a cutter on his left arm and a
bag of tools on his back. His frame is a lifting harness of iron over plain clothes."""
from men import *
from model import *
from soft import Soft, crease, ridge, swell, wrinkles

BLUE = ("#f0ffff", "#22b8ec")
J = dict(hips=(0, 0, 0.50), chest=(0, 0, 0.58), head=(0.03, 0, 0.93))
J["thigh.L"], J["shin.L"], J["foot.L"] = V(0, 0.115, 0.47), V(0.03, 0.14, 0.27), V(-0.01, 0.15, 0.09)
J["arm.L"], J["arm.R"] = V(0, 0.255, 0.85), V(0, -0.255, 0.85)
J["hand.L"], J["hand.R"] = V(0.20, 0.30, 0.56), V(0.20, -0.28, 0.60)
J["fore.L"] = elbow(J["arm.L"], J["hand.L"], 0.215, 0.215, (-1, 0.55, 0))
J["fore.R"] = elbow(J["arm.R"], J["hand.R"], 0.215, 0.215, (-1, -0.55, 0))
SKIN, CLOTH = "#c08561", "#5b575c"


def flesh_():
    """Barrel chest, belly over the belt, a carrier's shoulders and short thick legs."""
    s = Soft(0.05)
    s.egg((-0.005, 0, 0.80), (0.158, 0.20, 0.135), "chest").egg((0.045, 0, 0.655), (0.178, 0.182, 0.15), "chest").egg((0, 0, 0.495), (0.155, 0.165, 0.095), "hips")
    s.tube([(-0.02, 0, 0.88), (0.02, 0, 0.98)], [0.10, 0.075], "chest")
    for side, q in (("L", 1), ("R", -1)):
        S_, E, W, H, K, A = [J[n + "." + (side if n in ("arm", "fore", "hand") else "L")] * ((1, 1, 1) if n in ("arm", "fore", "hand") else (1, q, 1)) for n in ("arm", "fore", "hand", "thigh", "shin", "foot")]
        n = "." + side
        s.egg((-0.03, 0.12 * q, 0.90), (0.075, 0.12, 0.05), "chest", turn=(-16 * q, 0, 0)).egg((0.085, 0.085 * q, 0.81), (0.075, 0.095, 0.075), "chest")
        s.egg(S_ + (0, 0.004 * q, 0.0), (0.095, 0.085, 0.10), "arm" + n)
        s.tube([S_, (S_ + E) / 2 + (0.014, 0, 0), E], [0.075, 0.088, 0.070], "arm" + n)
        s.tube([E, E * 0.66 + W * 0.34, W], [0.066, 0.080, 0.050], "fore" + n, blend=0.02) if side == "R" else s.tube([E, E * 0.8 + W * 0.2], [0.066, 0.06], "fore.L", blend=0.02)
        s.egg((-0.05, 0.085 * q, 0.47), (0.10, 0.09, 0.09), "hips")
        s.tube([H + (0, 0, 0.02), (H + K) / 2 + (0.014, 0, 0), K], [0.105, 0.108, 0.084], "thigh" + n)
        s.tube([K, (K + A) / 2, A + (0, 0, 0.01)], [0.082, 0.082, 0.068], "shin" + n, blend=0.025)
    return s


BODY = flesh_()


def clothes():
    """Shirt with rolled sleeves, baggy trousers stuffed into boots, one bare forearm: all one skin."""
    def along(p, side):
        E, W = J["fore." + side], J["hand." + side]
        f = norm((W - E)[None])[0]
        t = (p - E) @ f
        return t, np.linalg.norm(p - E - t[:, None] * f, axis=1)

    def sculpt(p, n):
        a = np.abs(p[:, 1])
        leg = smooth((0.47 - p[:, 2]) / 0.03) * smooth((p[:, 2] - 0.23) / 0.02)
        boot = smooth((0.225 - p[:, 2]) / 0.02)
        out = wrinkles(p, 0.09, 0.016, (1, 1.6, 0.42), lambda p: leg)
        body = (p[:, 2] > 0.5) * 1.0
        bare = np.zeros(len(p))
        for side in "LR":
            t, d = along(p, side)
            near = smooth((0.13 - d) / 0.03)
            bare = np.maximum(bare, near * smooth((t - 0.045) / 0.01))
            out = out + near * 0.020 * np.exp(-((t - 0.022) / 0.022) ** 4)            # the roll
            out = out - near * 0.007 * np.exp(-((t - 0.024) / 0.004) ** 2)
        out = out + wrinkles(p, 0.12, 0.010, (1.3, 1.3, 0.5), lambda p: body * (1 - bare), 5) + 0.4 * wrinkles(p, 0.06, 0.012, (1, 1, 1), lambda p: boot, 2)
        out = out + 0.014 * np.exp(-((p[:, 2] - 0.215 - 0.008 * np.cos(p[:, 0] * 26)) / 0.013) ** 2) * (a < 0.26)
        return out + bare * 0.004 * (noise(p, 0.05, 2, 12, (1, 1, 2)) - 0.5) * 2

    def skin(c):
        p = c.P / 1.0
        d = cloth(CLOTH, worn=0.7)(c)
        legs_ = (p[:, 2] < 0.485) * (np.abs(p[:, 1]) < 0.33)
        d = lay(d, cloth("#3f3a3c", worn=0.7)(c), legs_.astype(np.float32))
        d = lay(d, leather("#6b4026", rough=0.6)(c), (step(0.213, 0.209, p[:, 2]) * (np.abs(p[:, 1]) < 0.30)).astype(np.float32))
        t, far = along(p, "R")
        return lay(d, lay_skin()(c), (step(0.044, 0.050, t) * (far < 0.13)).astype(np.float32))
    return BODY.part(skin, tris=2300, sculpt=sculpt, cell=0.0075, soft=0.03).set(name="clothes", dens=0.75)


def legs():
    H, K, A = J["thigh.L"], J["shin.L"], J["foot.L"]
    out = []
    pad = plate([(-0.065, -0.03), (-0.055, 0.05), (0, 0.07), (0.055, 0.05), (0.065, -0.03), (0.0, -0.07)], 0.02, corner=0.014, lo=0.05, bulge=0.014, skin=steel(STEEL, trim=0.012))
    out.append(BODY.fit(pad.scale(1.0), (1, 0.1, 0.05), (0, 0, 1), (K[0] + 0.09, K[1] + 0.006, K[2] - 0.022), rx=0.095, ry=0.12, lift=0.022).on("shin.L").set(name="knee pad", use=1.4))
    P, O = around(0.165, 0.094, 0.094, 12, -0.004, 0.147)
    out.append(strap(P, O, 0.028, 0.010, leather("#3f2616", stitch=0.014), closed=True, lo=9).on("shin.L").set(name="boot strap", dens=0.8))
    out.append(sabaton(A, 1.0, STEEL, "#7a4a2a").on("foot.L").set(use=1.4))
    # an iron brace down the outside of the leg: the harness that carries what he lifts
    bar = limb([(0.0, 0.235, 0.46), (0.02, 0.25, 0.36), (0.03, 0.245, 0.29)], [(0.014, 0.022)] * 3, (4, 3), (24, 24), steel(STEEL_DARK, wear=0.9), power=4, up=(1, 0, 0))
    out.append(bar.on("thigh.L").set(name="brace", dens=0.7))
    bar2 = limb([(0.03, 0.245, 0.27), (0.015, 0.25, 0.2), (0.0, 0.245, 0.11)], [(0.012, 0.02)] * 3, (4, 3), (24, 24), steel(STEEL_DARK, wear=0.9), power=4, up=(1, 0, 0))
    out.append(bar2.on("shin.L").set(name="brace below", dens=0.7))
    out.append(lathe([(-0.02, 0.0), (-0.02, 0.036), (0.012, 0.036), (0.02, 0.022), (0.02, 0.0)], 9, 40, gold(), 0.004, "y").move(0.03, 0.25, 0.28).on("shin.L").set(name="brace joint"))
    return out


def arms():
    out = []
    for side, q in (("L", 1), ("R", -1)):
        S_, E, W = J["arm." + side], J["fore." + side], J["hand." + side]
        f = norm((W - E)[None])[0]
        if side == "R":      # a strapped bracer
            out.append(limb([E + f * 0.095, E + f * 0.13, W - f * 0.012], [0.092, 0.089, 0.070], (9, 3), (56, 40), leather("#6b4026", rough=0.6)).on("fore.R").set(name="bracer"))
        else:                # the cutter: a drum with three jaws round a blue flame
            drum = lathe([(-0.03, 0.0), (-0.03, 0.075), (0.02, 0.092), (0.13, 0.092), (0.15, 0.105), (0.185, 0.105), (0.20, 0.09), (0.20, 0.05), (0.15, 0.0)], 12, 72,
                         lambda c: lay(steel(STEEL_PALE, wear=1.0, more=lambda c, d: lay(d, gold()(c), ((np.abs(c.q[:, 0] - 0.167) < 0.013) | (np.abs(c.q[:, 0] - 0.015) < 0.01)).astype(np.float32)))(c), light(*BLUE)(c), ((c.q[:, 2] < 0.052) & (c.q[:, 0] > 0.1)).astype(np.float32)), 0.006)
            up = V(0, 0, 1)
            out.append(drum.aim(f, up, E).on("fore.L").set(name="cutter", use=1.4))
            first = None
            for k in range(3):
                a = 90 + 120 * k
                jaw = block([(0.0, -0.018, 0.045), (0.0, 0.018, 0.045), (0.0, -0.018, 0.085), (0.0, 0.018, 0.085), (0.07, -0.02, 0.075), (0.07, 0.02, 0.075), (0.07, -0.018, 0.10), (0.07, 0.018, 0.10), (0.14, 0, 0.025), (0.13, 0.0, 0.055)], 0.005, raw("#a9b0ba", 0.3, 0.8, wear=1.0))
                if first is None:
                    first, plain_ = jaw, jaw.copy()
                else:
                    jaw = plain_.copy().set(twin=first)
                out.append(jaw.rot("x", a - 90).aim(f, up, E + f * 0.19).on(f"jaw{k}").set(name="jaw", ghost=True))
            tongue = lathe([(0.0, 0.0), (0.02, 0.026), (0.07, 0.02), (0.18, 0.0)], 7, 24, light("#ffffff", "#2ec4f4", 1.0, by=lambda c: smooth(1 - c.q[:, 0] / 0.17)), 0.0, cut=0)
            out.append(tongue.aim(f, up, E + f * 0.18).on("flame").set(name="flame", dens=0.5, alone=True, ghost=True))
            hose = limb([E + f * 0.05 + (-0.02, 0.05, 0.08), E + (-0.10, 0.02, 0.10), S_ + (-0.14, 0.0, -0.02), S_ + (-0.16, -0.08, 0.02)], [0.018, 0.02, 0.02, 0.018], (6, 6), (24, 100), rubber("#30333d", 0.013, 0.004))
            out.append(hose.on(lambda v: _toward(v, S_, E)).set(name="hose", dens=0.6))
    return out


def _toward(v, S_, E):
    t = smooth(((v - S_) @ (E - S_)) / ((E - S_) @ (E - S_)) * 1.1 - 0.05)
    return {"fore.L": t, "chest": 1 - t}


def lay_skin(col=SKIN):
    return hide(col, "#8d5238", None, 0.05, 0.0015, 0.0008, 0.62)


def pads():
    at = J["arm.L"]
    p = plate([(-0.125, -0.06), (-0.12, 0.05), (-0.065, 0.105), (0.065, 0.105), (0.12, 0.05), (0.125, -0.06), (0.06, -0.11), (-0.06, -0.11)], 0.024, corner=0.022, lo=0.06, bulge=0.014,
              skin=steel(STEEL, trim=0.015, wear=0.9, team=lambda c: (c.rim > 0.021).astype(np.float32), rivets=[(-0.075, -0.04), (0.075, -0.04)]))
    return [BODY.fit(p.scale(1.12), (0.04, 0.66, 0.78), (0, -0.4, 1), at + (0, 0.05, 0.075), rx=0.115, ry=0.13, lift=0.034).on("pad.L").set(name="shoulder", dens=1.2)]


def body():
    out = [apron()]
    pocket = plate([(-0.06, 0.04), (0.06, 0.04), (0.055, -0.04), (0, -0.052), (-0.055, -0.04)], 0.02, rx=0.21, corner=0.01, rim=0.006, hi=0.008, lo=0.08, back=False, skin=leather("#6b4026"))
    for k, (y, h, c) in enumerate(((-0.03, 0.05, "#9aa3ae"), (0.0, 0.07, "#cf9433"), (0.028, 0.045, "#9aa3ae"))):
        pocket.add(box(0.014, h, 0.01, 0.003, raw(c), cut=0).move(y, 0.045 + h / 2 - 0.01, -0.004), lo=True)
    out.append(pocket.face((1, 0, 0.05), (0, 0, 1), (0.243, 0.0, 0.70)).on("chest").set(name="pocket", dens=1.1))
    P, O = around(0.525, 0.21, 0.20, 18, 0.018)
    belt = strap(P, O, 0.05, 0.016, leather("#4a2c1b", stitch=0.025), closed=True, lo=16, hi=130)
    out.append(belt.on("hips").set(name="belt"))
    bk = plate([(-0.045, -0.03), (-0.045, 0.03), (0.045, 0.03), (0.045, -0.03)], 0.016, corner=0.01, rim=0.005, hi=0.006, lo=0.1, back=False, skin=steel(GOLD, trim=0.011))
    out.append(bk.face((1, 0, 0), (0, 0, 1), (0.238, 0, 0.525)).on("hips").set(name="buckle", dens=1.2))
    for a, bone in ((72, "bag.L"), (-72, "bag.R")):
        r = math.radians(a)
        b = box(0.055, 0.10, 0.085, 0.014, leather("#7a4a2a"), top=(1.05, 1.05))
        b.add(plate([(-0.055, 0.025), (0.055, 0.025), (0.055, -0.02), (0, -0.034), (-0.055, -0.02)], 0.012, corner=0.008, rim=0.004, hi=0.008, lo=0.09, back=False, skin=leather("#54331f")).face((1, 0, 0), (0, 0, 1), (0.034, 0, 0.02)))
        b.add(rivet((0.038, 0, 0.0), (1, 0, 0), 0.009, 0.007, gold()), lo=False)
        if a > 0:
            first, plain_ = b, b.copy()
        else:
            b = plain_.copy().set(twin=first)
        out.append(b.rot("z", a).move(0.225 * math.cos(r), 0.225 * math.sin(r), 0.475).on(bone).set(name="belt bag"))
    # harness: two iron hoops over the shoulders, a bar behind, and the owner's scarf
    for q in (1, -1):
        P = [(0.19, 0.115, 0.76), (0.13, 0.14, 0.90), (0.0, 0.15, 0.955), (-0.12, 0.14, 0.92), (-0.20, 0.12, 0.80)]
        O = [(1, 0, 0.4), (0.6, 0, 0.9), (0, 0, 1), (-0.6, 0, 0.9), (-1, 0, 0.3)]
    s = strap(P, O, 0.045, 0.014, leather("#4a2c1b", stitch=0.0225), lo=7, hi=80)
    s.add(buckle_().move(0.20, 0.115, 0.775), lo=False)
    out += both(s.on("chest").set(name="brace strap"))

    out.append(scarf())
    return out


def apron():
    """Thick hide that lies on the belly, is pinched by the belt and hangs in a few stiff folds."""
    s = flesh_()
    s.bell([(0.60, 0.17), (0.50, 0.193), (0.38, 0.205), (0.24, 0.215), (0.16, 0.215)], "apron", (0.0, 0), 1.0, blend=0.02)
    half = lambda z: np.interp(z, [0.24, 0.48, 0.60, 0.72, 0.80, 0.86], [0.20, 0.185, 0.182, 0.165, 0.128, 0.115])

    def edge(p):
        a = np.abs(p[:, 1])
        low = 0.262 + 0.022 * np.cos(p[:, 1] * 24 + 0.6) + 0.012 * np.sin(p[:, 1] * 51)
        return np.maximum(np.maximum(a - half(p[:, 2]), low - p[:, 2]), np.maximum(p[:, 2] - 0.865 + 0.03 * np.cos(p[:, 1] * 12), 0.02 - p[:, 0]))

    def folds(p):
        y, z = p[:, 1], p[:, 2]
        n1 = noise(p, 0.18, 2, 401) - 0.5
        v = lambda x: 1 - 2 * np.abs(np.sin(x)) ** 0.75
        low = smooth((0.51 - z) / 0.16)
        d = low * 0.020 * v(y * 17 + 2.6 * n1 + 0.9)
        d = d - 0.014 * np.exp(-((z - 0.525) / 0.026) ** 2)
        d = d + 0.010 * np.exp(-((z - 0.585) / 0.03) ** 2) * v(y * 27 + 2 * n1)      # what bulges over the belt
        for q in (1, -1):                                                    # drawn from the shoulder straps
            t = np.arctan2(y - 0.115 * q, 0.90 - z) * q
            d = d + 0.006 * v(t * 7 + 2 * n1) * smooth((z - 0.66) / 0.1)
        return d + 0.006 * np.exp(-((edge(p) + 0.012) / 0.007) ** 2)
    skin_ = leather("#7d5031", rough=0.62)

    def skin(c):
        d = skin_(c)
        e = -edge(c.q)
        k = (1 - step(0.0015, 0.003, np.abs(e - 0.022))) * (np.sin((c.q[:, 1] + c.q[:, 2]) * math.pi / 0.011) > -0.2)
        d["h"] += 0.002 * k
        d["col"] = mix(d["col"], np.tile(rgb("#d9b98a"), (c.n, 1)), k * 0.6)
        soot = step(0.52, 0.8, c.noise(0.14, 3, 73)) * 0.55
        d["col"] = mix(d["col"], np.tile(rgb("#24180f"), (c.n, 1)), soot)
        return d
    return s.drape(skin, 0.019, edge, 760, 0.0065, folds, bone=lambda v: _apron(v)).set(name="apron", dens=1.0)


def scarf():
    """The owner's: wound round the neck and knotted, its corner on the chest."""
    way = lambda p: np.arctan2(p[:, 1], p[:, 0] - 0.01)
    low = lambda p: 0.875 - 0.065 * smooth(np.cos(way(p))) ** 2 + 0.006 * np.sin(way(p) * 7)
    top = lambda p: 0.972 - 0.03 * np.cos(way(p))

    def folds(p):
        a, z = way(p), p[:, 2]
        n1 = noise(p, 0.14, 2, 411) - 0.5
        t = (z - low(p)) / np.maximum(top(p) - low(p), 0.02)
        return 0.022 * np.sin(math.pi * np.clip(t, 0, 1)) ** 0.7 + 0.014 * (1 - 2 * np.abs(np.sin(t * 6.5 + 1.1 * np.sin(a + 0.6) + 3 * n1 + 0.4)) ** 0.75)
    return BODY.drape(cloth(team=1.0, worn=0.8), 0.018, lambda p: np.maximum(np.maximum(low(p) - p[:, 2], p[:, 2] - top(p)), np.hypot(p[:, 0] * 0.8, p[:, 1]) - 0.168 - 0.008 * np.sin(p[:, 0] * 40)), 640, 0.006, folds, bone="chest").set(name="scarf", dens=1.1)


def buckle_():
    b = box(0.012, 0.055, 0.04, 0.004, gold(), cut=0)
    b.add(box(0.016, 0.028, 0.018, 0.002, ink(), cut=0), lo=False)
    return b


def _apron(v):
    t = smooth((0.50 - v[:, 2]) / 0.1)
    up = smooth((v[:, 2] - 0.5) / 0.1)
    return {"apron": t, "chest": up, "hips": np.maximum(0, 1 - t - up)}


def head():
    """A broad weathered face, a nose broken twice, a beard like a bush, a leather cap with its ears down."""
    s = Soft(0.03)
    s.egg((0.01, 0, 1.065), (0.118, 0.110, 0.125), "head").egg((0.055, 0, 0.985), (0.088, 0.090, 0.062), "head", blend=0.05)
    s.tube([(0.118, 0, 1.075), (0.142, 0.004, 1.045), (0.150, 0.0, 1.022)], [0.014, 0.017, 0.024], "head", blend=0.02)
    s.both(lambda s, q: s.egg((0.140, 0.020 * q, 1.020), (0.016, 0.013, 0.012), "head", blend=0.012).egg((0.0, 0.113 * q, 1.04), (0.028, 0.014, 0.036), "head", blend=0.01)
           .egg((0.100, 0.056 * q, 1.030), (0.034, 0.034, 0.026), "head", blend=0.02).tube([(0.125, 0.012 * q, 1.112), (0.105, 0.075 * q, 1.112)], [0.016, 0.014], "head", blend=0.02))

    def sculpt(p, n):
        h = wrinkles(p, 0.035, 0.0025, (1, 2.5, 0.8))
        for q in (1, -1):
            h = h + crease(p, [(0.142, 0.030 * q, 1.030), (0.128, 0.055 * q, 1.005), (0.105, 0.072 * q, 0.985)], 0.012, 0.009)
        return h
    face = s.part(lay_skin(), tris=520, sculpt=sculpt, cell=0.004)
    out = [face.set(name="face", dens=1.3)]
    from soft import coat, lock, scatter
    hair = lambda: fur("#7d4520", "#c07a3a", "#3a1c0d")
    b = Soft(0.035).egg((0.075, 0, 0.965), (0.078, 0.098, 0.055), "head", flow=(0.3, 0, -1)).egg((0.105, 0, 0.915), (0.062, 0.082, 0.062), "head", flow=(0.4, 0, -1)).egg((0.125, 0, 0.865), (0.040, 0.050, 0.045), "head", flow=(0.2, 0, -1))
    strands = lambda p, n: 0.007 * (1 - 2 * np.abs(np.sin(p[:, 1] * 62 + 2.5 * np.sin(p[:, 2] * 30) + 2 * (noise(p, 0.06, 2, 9) - 0.5))) ** 0.7)
    beard = b.part(hair(), tris=420, sculpt=strands, cell=0.0045)
    out.append(beard.set(name="beard", dens=1.0))
    spots = scatter(beard, 26, lambda p, n: (p[:, 0] > 0.06) & (p[:, 2] < 0.985) & (n[:, 0] > -0.1), seed=3)
    spots = [(p, n, norm(V(0.25, 1.8 * p[1], -1.0)[None])[0], w) for p, n, f, w in spots]
    out += coat(beard, spots, lock(0.085, 0.052, -16, hair(), 0.45, (4, 3)), 15, turn=0.18)
    for q in (1, -1):
        t = limb([(0.150, 0.003 * q, 1.004), (0.158, 0.032 * q, 0.998), (0.142, 0.070 * q, 0.975), (0.118, 0.098 * q, 0.962)], [(0.014, 0.014), (0.021, 0.021), (0.016, 0.015), (0.001, 0.001)], (6, 5), (32, 40), fur("#99562a", "#d9924c", "#4a2410"))
        out.append(t.set(name="moustache"))
    # the cap lies on the skull, with flaps over the ears and down the neck
    c_ = Soft(0.03).egg((0.0, 0, 1.075), (0.130, 0.122, 0.125), "head").egg((-0.035, 0, 1.00), (0.095, 0.108, 0.08), "head", blend=0.05)

    def low(p):
        a = np.arctan2(np.abs(p[:, 1]), p[:, 0])
        return 1.118 - 0.13 * smooth((a - 0.85) / 0.45) + 0.035 * smooth((a - 1.95) / 0.3) - 0.055 * smooth((a - 2.4) / 0.5)

    def seams(p):
        a = np.arctan2(p[:, 1], p[:, 0])
        up = smooth((p[:, 2] - 1.12) / 0.02)
        d = 0.006 * np.exp(-(p[:, 1] / 0.012) ** 2) * up - 0.004 * np.exp(-((np.abs(p[:, 1]) - 0.018) / 0.003) ** 2) * up
        return d + 0.007 * np.exp(-((p[:, 2] - low(p) - 0.010) / 0.008) ** 2) + wrinkles(p, 0.10, 0.003, (1.5, 1.5, 0.6), None, 6)
    out.append(c_.drape(leather("#6b4026", rough=0.5), 0.014, lambda p: low(p) - p[:, 2], 520, 0.0055, seams, bone="head").set(name="cap", dens=1.1))
    P, O = around(1.112, 0.150, 0.141, 18, 0.0)
    out.append(strap(P, O, 0.032, 0.008, leather("#3a2418"), closed=True, lo=14, hi=100).set(name="goggle strap"))
    g = lathe([(-0.02, 0.0), (-0.02, 0.046), (0.018, 0.046), (0.028, 0.040), (0.028, 0.030), (0.014, 0.028), (0.014, 0.0)], 11, 56, lambda c: lay(gold()(c), light("#c8f8ff", "#1585b0", 0.75, by=lambda c: smooth(1.1 - c.q[:, 2] / 0.026) * 0.8)(c), ((c.q[:, 2] < 0.029) & (c.q[:, 0] > 0)).astype(np.float32)), 0.004)
    out += both(g.scale(1, 1.06, 1.06).aim((1, 0.20, 0.10), (0, 0, 1), (0.140, 0.053, 1.088)).set(name="goggle", dens=1.4))
    return [p.on("head") for p in out]


def bag():
    """On his back: a canvas sack under a rolled blanket, a crate's worth of tools sticking out."""
    out = []
    s = Soft(0.06).egg((-0.27, 0, 0.72), (0.12, 0.165, 0.17), "sack").egg((-0.28, 0, 0.62), (0.115, 0.155, 0.10), "sack")
    from soft import wrinkles
    out.append(s.part(cloth("#8a7350", worn=1.0), tris=420, sculpt=lambda p, n: wrinkles(p, 0.09, 0.012, (1, 1, 2)), cell=0.007).set(name="sack", dens=0.7))
    roll = limb([(-0.27, -0.21, 0.90), (-0.28, -0.08, 0.91), (-0.28, 0.08, 0.91), (-0.27, 0.21, 0.90)], [0.05, 0.062, 0.062, 0.05], (9, 4), (56, 72), cloth(team=1.0), bump=lambda u, v: 0.005 * np.sin(v * 34 + 2 * np.sin(TAU * u)))
    for y in (-0.10, 0.10):
        a = TAU * np.arange(12) / 12
        O = np.stack([np.cos(a), 0 * a, np.sin(a)], 1)
        roll.add(strap(V(-0.28, y, 0.91) + O * 0.063, O, 0.024, 0.008, leather("#4a2c1b"), closed=True, lo=9), lo=True)
    out.append(roll.set(name="blanket"))
    flap = plate([(-0.10, 0.09), (0.10, 0.09), (0.105, -0.05), (0, -0.09), (-0.105, -0.05)], 0.014, rx=0.17, ry=0.2, corner=0.02, lo=0.08, hi=0.011, back=False, skin=leather("#6b4026", rough=0.6))
    flap.add(buckle_().rot("z", 0).face((0, 0, 1), (0, 1, 0), (0, -0.055, 0.004)) if False else rivet((0, -0.055, 0.0), (0, 0, 1), 0.016, 0.012, gold()), lo=False)
    out.append(flap.face((-1, 0, 0.15), (0, 0, 1), (-0.392, 0, 0.74)).set(name="flap"))
    for y, h, a in ((0.13, 0.16, 12), (-0.14, 0.13, -14)):
        t = lathe([(0, 0.012), (h, 0.012), (h, 0.03), (h + 0.05, 0.034), (h + 0.055, 0.0)], 7, 32, raw("#8d939e"), 0.003, "z").rot("x", -a)
        out.append(t.move(-0.22, y, 0.84).set(name="tool", dens=0.6))
    return [p.on("sack") for p in out]


WRENCH_AT = V(0.262, -0.268, 0.585)


def wrench():
    """As long as he is: held near its lower third. Built upright through the right fist."""
    w = []
    shaft = lathe([(-0.30, 0.0), (-0.30, 0.03), (-0.26, 0.034), (-0.25, 0.024), (-0.12, 0.022), (-0.11, 0.026), (0.12, 0.026), (0.13, 0.021), (0.52, 0.025), (0.52, 0.0)], 8, 48,
                  lambda c: lay(steel(STEEL_DARK, wear=1.0)(c), leather("#6b4026")(c), (np.abs(c.q[:, 0]) < 0.115).astype(np.float32)), 0.004, "z")
    w.append(shaft.set(name="shaft", use=1.3))
    headp = slab([(-0.045, 0.48), (0.05, 0.48), (0.085, 0.56), (0.17, 0.60), (0.19, 0.67), (0.13, 0.70), (0.06, 0.665), (0.0, 0.70), (-0.02, 0.77), (0.05, 0.84), (0.13, 0.835), (0.14, 0.885), (0.04, 0.93), (-0.08, 0.88), (-0.125, 0.77), (-0.10, 0.60)], 0.085, 0.014,
                 steel(STEEL_PALE, wear=1.0, grooves=lambda q: np.abs(np.hypot(q[:, 0] + 0.035, q[:, 2] - 0.655) - 0.036)))
    w.append(headp.set(name="wrench head", use=1.6, dens=1.1))
    collar = lathe([(0.455, 0.0), (0.455, 0.05), (0.50, 0.056), (0.52, 0.05), (0.52, 0.0)], 10, 48, gold(), 0.005, "z")
    w.append(collar.set(name="collar"))
    gem = block([(-0.035, -0.055, 0.63), (-0.035, 0.055, 0.63), (-0.035, -0.055, 0.68), (-0.035, 0.055, 0.68), (-0.06, -0.055, 0.655), (-0.06, 0.055, 0.655), (-0.01, -0.055, 0.655), (-0.01, 0.055, 0.655)], 0.004, light(*BLUE, by=lambda c: np.full(c.n, 0.5)), cut=0)
    w.append(gem.set(name="light"))
    return [p.move(*WRENCH_AT).on("wrench") for p in w]


def mechanic(textures=True):
    m = Model("mechanic", "humans")
    m.zoom = 1.16
    man = Man(m, J, 0.96)
    m.bone("apron", (0.20, 0, 0.50), "hips")
    m.bone("bag.L", (0.07, 0.21, 0.51), "hips")
    m.bone("sack", (-0.18, 0, 0.88), "chest")
    m.bone("wrench", WRENCH_AT, "chest")
    E, W = J["fore.L"], J["hand.L"]
    f = norm((W - E)[None])[0]
    for k in range(3):
        a = math.radians(90 + 120 * k)
        s = norm(np.cross(V(0, 0, 1), f)[None])[0]
        u = np.cross(f, s)
        m.bone(f"jaw{k}", E + f * 0.19 + (u * math.sin(a) + s * -math.cos(a)) * 0.065, "fore.L")
    m.bone("flame", E + f * 0.18, "fore.L")
    m.bone("tip", E + f * 0.36, "fore.L")
    m.add(clothes(), both(*legs()), arms(), both(*pads()), body(), head(), bag(), wrench())
    m.add(fist("#5a3a26", STEEL_DARK).scale(-1, 1, 1).scale(-1, 1, 1).scale(1.18).scale(1, -1, 1).aim(norm((J["hand.R"] - J["fore.R"])[None])[0] * (1, 1, 0.25), (0, 0, 1), J["hand.R"]).on("hand.R"))
    clips(m, man, f)
    m.build(textures)
    return m


def clips(m, man, cut):
    rest = man.rest
    cut = Vector(cut)
    stand = {"L": (0.05, 0.175, 0, 0, 16), "R": (-0.06, -0.17, 0, 0, -24)}
    R_OUT, L_OUT = (-1, -0.7, 0.0), (-1, 0.6, 0.0)

    def jaws(p, open_, turn_=0.0, fire=0.6):
        for k in range(3):
            a = math.radians(90 + 120 * k)
            s = Vector((0, 0, 1)).cross(cut).normalized()
            u = cut.cross(s)
            out = u * math.sin(a) - s * math.cos(a)
            p.r[f"jaw{k}"] = Matrix.Rotation(math.radians(-open_), 3, out.cross(cut))
        p.size("flame", max(0.01, fire))

    def point(p, to, aim, roll=(0, 0, 1)):
        """The left arm brings the cutter to a place, looking along aim."""
        a = Vector(aim).normalized()
        L = (rest("hand.L") - rest("fore.L")).length
        el = Vector(to) - a * L
        p.reach("arm.L", "fore.L", "hand.L", to, el - p.world("arm.L")[1] + Vector((-0.2, 0.25, -0.1)))
        p.to("fore.L", frame(Vector(to) - p.world("fore.L")[1], Vector(roll)) @ frame(cut, Vector((0, 0, 1))).transposed())

    def hold(p):
        man.grip(p, "R", "wrench", R_OUT)
        man.pads(p, 0.3)

    def trail(loop, wind=(0, 0, 0)):
        def after(poses, s):
            hang(poses, s, [("apron", rest("apron") + Vector((0.03, 0, -0.24)))], loop, stiff=90, damp=7, weight=5, wind=wind, limit=50, floor=0.02)
            hang(poses, s, [(f"bag.{q}", rest(f"bag.{q}") + Vector((0, 0, -0.12))) for q in "LR"], loop, stiff=170, damp=9, weight=4, limit=28)
            hang(poses, s, [("sack", rest("sack") + Vector((-0.1, 0, -0.22)))], loop, stiff=240, damp=9, weight=3, limit=16)
        return after

    def rest_wrench(p, bounce=0.0):
        """Over the right shoulder."""
        p.move("wrench", -0.09, 0.02, 0.10 + 0.01 * bounce)
        p.turn("wrench", x=6, y=-52 + 4 * bounce, z=-6)

    def idle(p, t):
        b, shift = wave(t, 2), wave(t, 1, 0.1)
        look = ease(t, (0, 0), (0.08, 0), (0.18, -26), (0.34, -24), (0.44, 8), (0.8, 6), (1, 0))
        check = ease(t, (0.42, 0), (0.52, 1), (0.74, 1), (0.84, 0))            # looks his cutter over and tries it
        snap = ease(t, (0.56, 0), (0.58, 1), (0.62, 0), (0.64, 1), (0.68, 0))
        p.move("hips", 0, 0.012 * shift, -0.02 - 0.004 * b)
        p.turn("hips", x=1.8 * shift, z=-6).turn("chest", x=-2 * shift, y=2 - 1.5 * b + 4 * check, z=4 + 10 * check)
        p.turn("head", y=2 + b + 16 * check, z=look + 14 * check)
        man.feet(p, stand)
        rest_wrench(p, 0.4 * b)
        hold(p)
        at = p.point("chest", rest("hand.L") + Vector((0.02, 0.02, 0.006 * b)))
        up = p.point("chest", Vector((0.38, 0.15, 0.78)))
        point(p, at.lerp(up, check), Vector((0.35, 0.12, -0.9)).lerp(Vector((0.55, -0.35, 0.75)), check), (0.9, 0, 0.35))
        jaws(p, 4 + 26 * snap, 0, 0.35 + 0.65 * check + 0.1 * wave(t, 21))

    stride = 1.12

    def walk(p, t):
        man.run(p, t, stride, 0.36, 11, 1.1, 0.026, 0.11, 0.045)
        late = math.cos(TAU * (t - 0.09))
        rest_wrench(p, math.cos(2 * TAU * (t - 0.33)))
        hold(p)
        at = p.point("chest", rest("arm.L") + Vector((0.16 - 0.13 * late, 0.09, -0.20 - 0.03 * late)))
        point(p, at, (0.75, 0.05, -0.55 - 0.2 * late), (0.5, 0, 0.8))
        jaws(p, 3, 0, 0.3)

    def work(p, t):
        """Cuts, leans back from the sparks, and knocks it home with the wrench. t goes round once in 1.6 s."""
        s = t * 1.6
        cutting = ease(s, (0, 0.6), (0.12, 1), (0.72, 1), (0.84, 0), (1.42, 0), (1.6, 0.6))
        lift = ease(s, (0.62, 0), (0.90, 1), (1.0, 1.06), (1.10, -0.2, "in"), (1.22, -0.12), (1.5, 0))
        hit = settle(s, 1.10, 1, 5, 9)
        p.move("hips", 0.05 - 0.02 * lift, 0, -0.13 + 0.03 * max(lift, 0) - 0.02 * hit)
        p.turn("hips", y=14 - 6 * lift, z=6 - 14 * lift)
        p.turn("chest", y=12 - 14 * lift + 5 * hit, z=10 - 26 * lift)
        p.turn("head", y=8 + 6 * lift, z=-10 + 26 * max(lift, 0))
        man.feet(p, {"L": (0.17, 0.17, 0, 0, 6), "R": (-0.14, -0.17, 0.03, 14, -20)})
        p.put("wrench", p.point("chest", Vector((0.12, -0.30, 0.60))).lerp(Vector((0.30, -0.22, 0.86)), max(lift, 0)) + Vector((0.12, 0.05, -0.10)) * max(-lift, 0) * 4, turn(x=4, y=52 - 92 * lift - 4 * hit, z=8))
        hold(p)
        j = 0.008 * wave(t, 14) * cutting
        at = Vector((0.42 + j, 0.10 + 0.03 * wave(t, 2), 0.36 + j)).lerp(p.point("chest", Vector((0.25, 0.30, 0.55))), 1 - cutting)
        point(p, at, Vector((0.75, -0.2, -0.65)), (0.5, 0, 0.8))
        jaws(p, 22 * cutting + 3 * wave(t, 16) * cutting, 0, 0.25 + 1.1 * cutting * (1 + 0.25 * wave(t, 21)))

    def attack(p, t):
        """One swing of the wrench from above, the whole man behind it."""
        s = t * 0.8
        back = ease(s, (0, 0), (0.12, 1, "out"), (0.14, 1), (0.21, -1, "in"), (0.42, -0.85), (0.8, 0))
        w, d = max(back, 0), max(-back, 0)
        j = settle(s, 0.20, 1, 6, 10)
        p.move("hips", -0.05 * w + 0.12 * d, 0, -0.03 - 0.10 * d)
        p.turn("hips", y=-6 * w + 14 * d, z=-22 * w + 16 * d - 4)
        p.turn("chest", y=-10 * w + 20 * d - 2 * j, z=-20 * w + 22 * d)
        p.to("head", turn(y=6 + 6 * d, z=0))
        man.feet(p, {"L": (0.09 + 0.12 * d, 0.16, 0.0, 0, 2), "R": (-0.13, -0.17, 0.04 * d, 26 * d, -32)})
        a = Vector((0.02, -0.26, 1.02)) * w + Vector((0.40, -0.10, 0.62)) * d + p.point("chest", rest("wrench") + Vector((0.0, 0, 0.06))) * (1 - w - d)
        p.put("wrench", a, turn(x=0, y=-62 * w + 76 * d - 5 * j - 12 * (1 - w - d), z=-8 * w + 10 * d))
        hold(p)
        point(p, p.point("chest", Vector((0.20, 0.30, 0.64))), (0.7, 0.2, 0.1), (0, 0, 1))
        jaws(p, 5, 0, 0.35)

    def death(p, t):
        s = t * 1.1
        man.fall_back(p, s, 0.5, 0.19)
        jaws(p, 10, 0, max(0.01, 0.5 - s))
        man.drop(p, s, "wrench", 0.12, 0.52, (0.15, -0.48, 0.05), turn(x=88, y=8, z=60))

    def death2(p, t):
        s = t * 1.5
        man.crumple(p, s, 0.22)
        jaws(p, 10, 0, max(0.01, 0.5 - 0.5 * s))
        man.drop(p, s, "wrench", 0.05, 0.36, (0.42, -0.22, 0.05), turn(x=90, y=0, z=-30))
    m.info["stride"] = stride
    m.clip("idle", 5.0, idle, True, trail(True))
    m.clip("walk", 0.4, walk, True, trail(True, (-6, 0, 0)))
    m.clip("work", 1.6, work, True, trail(True))
    m.clip("attack", 0.8, attack, False, trail(False), hit=0.2)
    m.clip("death", 1.1, death, False, trail(False))
    m.clip("death2", 1.5, death2, False, trail(False))
