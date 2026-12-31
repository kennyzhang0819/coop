"""The Archer: a hooded man, plate beaten onto a body of clay, hood and mantle one piece of cloth over it, with a bow of light."""
import math

from model import *
from paint import *
from scipy import ndimage
from shapes import *
from soft import Soft, crease, ridge, swell, wrinkles

V = lambda *a: np.array(a, float)

# Joints at rest
HIP, KNEE, ANKLE = V(0, 0.095, 0.455), V(0.03, 0.12, 0.27), V(-0.012, 0.13, 0.085)
SHOULDER, ELBOW, WRIST = V(0, 0.205, 0.795), V(-0.035, 0.295, 0.64), V(0.085, 0.325, 0.505)
FORE = norm(WRIST - ELBOW)
GRIP = norm(np.cross(V(0, 1, 0), FORE)) * (-1, -1, -1)      # what the fist closes round
GRIP = GRIP * np.sign(GRIP[2])


def hand_frame(p):
    """From a hand's own frame (x along the arm, z up the bow's grip) to the resting model."""
    return p.aim(FORE, GRIP, WRIST)


def in_hand(x, y, z):
    x_, z_ = FORE, norm(GRIP - FORE * (GRIP @ FORE))
    return WRIST + x_ * x + np.cross(z_, x_) * y + z_ * z


def buckle(w, h, t=0.012):
    b = box(t, w, h, 0.003, gold(), cut=0)
    b.add(box(t * 1.3, w * 0.5, h * 0.45, 0.002, ink(), cut=0), lo=False)
    return b


def fist(glove="#4a3226", back=STEEL):
    """In the hand's own frame: palm, four closed fingers, a thumb and a plate on the back."""
    glove = leather(glove, rough=0.6)
    p = block([(-0.005, -0.012, -0.03), (-0.005, 0.02, -0.03), (-0.005, -0.012, 0.03), (-0.005, 0.02, 0.03),
               (0.06, 0.0, -0.038), (0.055, 0.03, -0.036), (0.06, 0.0, 0.038), (0.055, 0.03, 0.036)], 0.009, glove)
    for i, z in enumerate((-0.03, -0.0105, 0.009, 0.0285)):
        s = 1 - 0.1 * abs(i - 1.6)
        f = limb([(0.05, 0.022, z), (0.083 * s, 0.008, z), (0.083 * s, -0.026, z), (0.05, -0.044, z), (0.03, -0.034, z)],
                 [0.0115, 0.0125, 0.0118, 0.011, 0.008], (5, 5), (24, 40), glove, bump=lambda u, v: 0.0014 * np.cos(v * TAU * 3))
        p.add(f)
    p.add(limb([(0.01, -0.005, 0.034), (0.03, -0.034, 0.042), (0.055, -0.05, 0.03), (0.062, -0.05, 0.012)], [0.013, 0.0145, 0.0125, 0.009], (5, 4), (24, 32), glove))
    p.add(plate([(-0.034, -0.03), (0.034, -0.03), (0.04, 0.012), (0.02, 0.036), (-0.02, 0.036), (-0.04, 0.012)], 0.012, rx=0.09, ry=0.09, corner=0.008, rim=0.004, lo=0.08, hi=0.006,
                skin=steel(back, trim=0.007, rivets=[(-0.02, 0), (0.02, 0)]), back=False).face((0.12, 1, 0), (1, 0, 0), (0.026, 0.034, 0)))
    return p.set(dens=1.15, name="fist")


def flesh_(only=None):
    """What everything else lies on: one body from neck to boots. only: just what hangs on these bones."""
    s = Soft(0.04)
    s.egg((0.0, 0, 0.715), (0.125, 0.165, 0.125), "chest").egg((0.012, 0, 0.59), (0.105, 0.132, 0.09), "chest").egg((0, 0, 0.485), (0.118, 0.145, 0.082), "hips")
    s.tube([(-0.01, 0, 0.82), (0.02, 0, 0.93)], [0.07, 0.055], "chest")

    def side(s, q):
        f = lambda v: np.asarray(v) * (1, q, 1)
        n = ".L" if q > 0 else ".R"
        s.egg((0.072, 0.075 * q, 0.752), (0.066, 0.088, 0.058), "chest").egg((-0.055, 0.10 * q, 0.70), (0.075, 0.07, 0.11), "chest")
        s.egg((-0.03, 0.09 * q, 0.825), (0.062, 0.10, 0.042), "chest", turn=(-14 * q, 0, 0))
        s.egg(f(SHOULDER + (0, 0.012, 0.0)), (0.078, 0.074, 0.085), "arm" + n)
        s.tube([f(SHOULDER), f(SHOULDER * 0.5 + ELBOW * 0.5 + (0.012, 0.008, 0)), f(ELBOW)], [0.06, 0.07, 0.054], "arm" + n)
        s.tube([f(ELBOW), f(ELBOW * 0.68 + WRIST * 0.32), f(WRIST)], [0.055, 0.072, 0.048], "fore" + n, blend=0.02)
        s.egg((-0.05, 0.075 * q, 0.46), (0.08, 0.082, 0.085), "hips")
        s.tube([f(HIP + (0, 0, 0.02)), f(HIP * 0.5 + KNEE * 0.5 + (0.016, 0.01, 0)), f(KNEE)], [0.10, 0.10, 0.067], "thigh" + n)
        s.tube([f(KNEE), f((0.0, 0.126, 0.19)), f(ANKLE)], [0.064, 0.066, 0.052], "shin" + n, blend=0.025)
        s.egg((-0.034, 0.128 * q, 0.205), (0.05, 0.055, 0.075), "shin" + n)
    s.both(side)
    if only:
        s.items = [i for i in s.items if i["bone"].split(".")[0] in only and not i["bone"].endswith(".R" if only[0] in ("fore", "shin") else "?")]
    return s


BODY = flesh_()


def low(v):
    """tall() undone."""
    v = np.array(v, float)
    v[..., 2] = np.where(v[..., 2] < 0.46 * 1.13, v[..., 2] / 1.13, v[..., 2] - 0.13 * 0.46)
    return v


def suit():
    """The body as he wears it: a quilted coat, trousers that bag at the knee, boots and long gloves of leather."""
    def sculpt(p, n):
        a = np.abs(p[:, 1])
        arm = smooth((a - 0.20) / 0.03) * smooth((p[:, 2] - 0.52) / 0.03)
        leg = smooth((0.47 - p[:, 2]) / 0.03) * smooth((p[:, 2] - 0.26) / 0.02)
        boot = smooth((0.25 - p[:, 2]) / 0.02)
        out = wrinkles(p, 0.075, 0.012, (1, 1.6, 0.45), lambda p: leg)
        out = out + wrinkles(p, 0.055, 0.010, (1.6, 1.6, 0.5), lambda p: np.maximum(arm, 0.6 * boot), 3)
        cuff = np.exp(-((p[:, 2] - 0.245 - 0.012 * np.cos(p[:, 0] * 30)) / 0.012) ** 2) * (a < 0.22)
        t = (np.column_stack([p[:, 0], a, p[:, 2]]) - ELBOW) @ FORE
        glove = np.exp(-((t - 0.052) / 0.011) ** 2) * (a > 0.22) * (p[:, 2] < 0.66)
        return out + 0.011 * cuff + 0.009 * glove

    def skin(c):
        p = low(c.P)
        a = np.abs(p[:, 1])
        t = (np.column_stack([p[:, 0], a, p[:, 2]]) - ELBOW) @ FORE
        hide_ = np.maximum(step(0.254, 0.250, p[:, 2]) * (a < 0.23), step(0.052, 0.056, t) * (a > 0.2) * (p[:, 2] < 0.68))
        d = plain(c, np.tile(rgb("#34323c"), (c.n, 1)) * (0.75 + 0.5 * c.noise(0.09, 3, 6))[:, None], 0.8, 0.0, 0.0, edge="#6d6870", edgy=0.4, dirt=0.8)
        up = p[:, 2] > 0.47
        w = np.abs(np.sin(math.pi * (p[:, 2] + 0.25 * a) / 0.034)) ** 0.5
        d["h"] += np.where(up, 0.006 * w, 0)
        d["col"] *= np.where(up, 0.6 + 0.5 * w, 1.0)[:, None]
        d = lay(d, leather("#63402a", rough=0.62)(c), hide_.astype(np.float32))
        # both sides of the joints that can part, out of sight in their sockets
        m = np.column_stack([p[:, 0], a, p[:, 2]])
        below = c.part.name in ("glove", "shaft")
        for J_, up, down in ((ELBOW, ELBOW - SHOULDER, FORE), (KNEE, KNEE - HIP, ANKLE - KNEE)):
            way = -norm(down) if below else norm(up)
            t = (m - J_) @ way
            near = np.linalg.norm(m - J_, axis=1) < 0.10
            c_at = np.array(tall(J_ + way * 0.062)) * np.where(c.P[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))
            d = lay(d, wound(c_at)(c), (step(0.026, 0.032, t) * near).astype(np.float32))
        return d
    b = flesh_(("hips", "chest", "arm", "thigh")).part(skin, tris=1200, sculpt=sculpt, cell=0.0065, soft=0.028)
    f = b.bone
    b.bone = lambda v: f(low(v))
    # below elbow and knee pieces of their own, balls in the joint: they can be torn off
    fore = flesh_(("fore",)).part(skin, tris=120, sculpt=sculpt, cell=0.004).on("fore.L").set(name="glove", dens=0.8)
    shin = flesh_(("shin",)).part(skin, tris=170, sculpt=sculpt, cell=0.004).on("shin.L").set(name="shaft", dens=0.75)
    return [b.set(name="suit", dens=0.75), both(fore, shin)]


def leg():
    out = []
    on = lambda p, k, *a, **kw: BODY.fit(p.scale(k), *a, **kw)
    P, O = around(0.118, 0.066, 0.064, 14, -0.012, 0.127)
    s = strap(P, O, 0.02, 0.007, leather("#3a2418", stitch=0.01), closed=True, lo=9)
    out.append(s.on("shin.L").set(name="ankle strap", dens=0.7))
    out.append(on(plate([(-0.05, 0.075), (0, 0.105), (0.05, 0.075), (0.054, -0.02), (0.036, -0.09), (-0.036, -0.09), (-0.054, -0.02)], 0.018, keel=0.22, corner=0.012, lo=0.06, bulge=0.004,
                        skin=steel(STEEL, trim=0.011, line=0.018)), 1.36, (1, 0.06, 0.1), (0, 0, 1), (0.075, 0.13, 0.168), rx=0.08, lift=0.024).on("shin.L").set(name="greave"))
    knee = plate([(-0.052, 0.0), (-0.03, 0.05), (0, 0.066), (0.03, 0.05), (0.052, 0.0), (0.03, -0.042), (0, -0.058), (-0.03, -0.042)], 0.018, keel=0.1, corner=0.01, lo=0.055,
                 bulge=0.012, skin=steel(STEEL_PALE, trim=0.01, line=0.017))
    knee.add(lathe([(0, 0.02), (0.008, 0.02), (0.012, 0.014), (0.012, 0)], 8, 32, gold(), 0.002).rot("y", -90).move(z=0.008), lo=False)
    out.append(on(knee, 1.3, (1, 0.08, 0.15), (0, 0, 1), (0.10, 0.126, 0.270), rx=0.085, ry=0.10, lift=0.027).on("shin.L").set(name="knee"))
    out.append(on(plate([(-0.066, 0.07), (0.062, 0.082), (0.066, -0.03), (0.02, -0.078), (-0.05, -0.062)], 0.018, corner=0.016, lo=0.06, bulge=0.004,
                        skin=steel(STEEL, trim=0.01, rivets=[(-0.036, 0.046), (0.034, 0.056), (0.012, -0.05)])), 1.28, (1, 0.62, 0.05), (0, 0, 1), (0.09, 0.158, 0.39), rx=0.11, lift=0.02).on("thigh.L").set(name="cuisse"))
    # foot
    flat = lambda v: np.column_stack([v[:, 0], v[:, 1], np.maximum(v[:, 2], 0.018)])
    foot = limb([(-0.105, 0.13, 0.05), (-0.07, 0.13, 0.062), (0.0, 0.13, 0.072), (0.07, 0.136, 0.056), (0.135, 0.14, 0.04), (0.175, 0.142, 0.032)],
                [(0.025, 0.03), (0.052, 0.055), (0.057, 0.066), (0.064, 0.052), (0.06, 0.038), (0.03, 0.02)], (8, 5), (72, 72), leather("#63402a"), power=2.5,
                bump=lambda u, v: 0.0035 * np.sin(v * 60) * np.exp(-((v - 0.55) / 0.12) ** 2)).warp(flat)
    sole = [(-0.112, -0.04), (-0.118, 0), (-0.112, 0.04), (0.0, 0.05), (0.08, 0.072), (0.155, 0.062), (0.195, 0.02), (0.195, -0.015), (0.15, -0.055), (0.08, -0.064), (0.0, -0.052)]
    foot.add(slab(sole, 0.026, 0.005, rubber("#1d1b1e", 0.024, 0.006, 0), corner=0.02).rot("x", 90).move(0, 0.13, 0.013))
    cap = lambda k, x, z, w, h, pitch, tone: plate([(-w, -h), (-w * 0.92, h * 0.6), (-w * 0.45, h), (w * 0.45, h), (w * 0.92, h * 0.6), (w, -h), (0, -h * 0.72)], 0.016, rx=0.068, ry=0.1 if k == 0 else 0.22, corner=0.012, rim=0.005, lo=0.085, hi=0.009, back=False,
                                                  skin=steel(tone, trim=0.009, rivets=[(-w * 0.72, -h * 0.35), (w * 0.72, -h * 0.35)])).face((pitch, 0, 1), (1, 0, 0), (x, 0.139, z))
    foot.add(cap(0, 0.130, 0.098, 0.088, 0.062, 0.42, STEEL))
    foot.add(cap(1, 0.058, 0.128, 0.08, 0.036, 0.36, STEEL_DARK))
    out.append(foot.on("foot.L").set(name="boot"))
    return out


def arm():
    out = []
    on = lambda p, k, *a, **kw: BODY.fit(p.scale(k), *a, **kw)
    A, B = ELBOW, WRIST
    side = np.cross(GRIP, FORE)
    side = side * np.sign(side[1])
    s = np.cross(GRIP, FORE)
    a = TAU * np.arange(12) / 12
    O = np.cos(a)[:, None] * s + np.sin(a)[:, None] * GRIP
    out.append(strap(A + (B - A) * 0.93 + O * 0.056, O, 0.018, 0.007, leather("#3a2418", stitch=0.009), closed=True, lo=8).on("fore.L").set(name="wrist strap", dens=0.7))
    out.append(on(plate([(-0.066, -0.07), (-0.074, 0.05), (-0.03, 0.085), (0, 0.11), (0.03, 0.085), (0.074, 0.05), (0.066, -0.07), (0, -0.056)], 0.016, keel=0.08, corner=0.012, lo=0.06, bulge=0.004,
                        skin=steel(STEEL_PALE, trim=0.011, line=0.019, rivets=[(-0.044, -0.045), (0.044, -0.045)], grooves=lambda q: np.minimum(np.abs(q[:, 1] - 0.012 + 0.35 * np.abs(q[:, 0])), np.abs(q[:, 1] + 0.012 + 0.35 * np.abs(q[:, 0]))) + 9 * (np.abs(q[:, 0]) > 0.036))),
                  1.2, side * 1.0 + GRIP * 0.25, -FORE, A * 0.36 + B * 0.64 + side * 0.07, rx=0.075, lift=0.024).on("fore.L").set(name="vambrace", dens=1.1))
    out.append(on(plate([(-0.042, 0), (-0.02, 0.045), (0.02, 0.045), (0.042, 0), (0, -0.05)], 0.014, corner=0.01, rim=0.005, lo=0.05, bulge=0.01, skin=steel(STEEL, trim=0.009)),
                  1.35, (-0.75, 0.6, 0.1), (0.2, 0, 1), ELBOW + (-0.05, 0.034, 0.0), rx=0.07, ry=0.08, lift=0.026).on("fore.L").set(name="elbow"))
    out.append(hand_frame(fist()).on("hand.L"))
    return out


def pauldron():
    """Three lames, the top one in the owner's colour, on a bone of their own."""
    at = SHOULDER + (0.0, 0.035, 0.0)
    crest = lambda c: np.where((c.rim > 0.021) & (np.abs(c.q[:, 0]) < 0.05), 1.0, 0.0)
    out = []
    for k, (w, h, out_, pos, tone) in enumerate(((0.118, 0.105, (0.05, 0.62, 0.8), (0.0, 0.028, 0.052), None), (0.112, 0.062, (0.05, 0.95, 0.32), (0.0, 0.098, -0.022), STEEL), (0.098, 0.05, (0.05, 1, 0.06), (0.0, 0.108, -0.07), STEEL_DARK))):
        o = [(-w, -h * 0.55), (-w * 0.98, h * 0.35), (-w * 0.55, h * 0.95), (w * 0.55, h * 0.95), (w * 0.98, h * 0.35), (w, -h * 0.55), (w * 0.5, -h * 0.95), (0, -h * 1.1), (-w * 0.5, -h * 0.95)]
        if k == 0:
            skin = steel(STEEL_PALE, trim=0.016, line=0.026, team=crest, wear=0.6, rivets=[(-w * 0.85, -h * 0.35), (w * 0.85, -h * 0.35), (-w * 0.55, h * 0.72), (w * 0.55, h * 0.72)])
        else:
            skin = steel(tone, trim=0.011, rivets=[(-w * 0.8, -h * 0.2), (w * 0.8, -h * 0.2)])
        p = plate(o, 0.022, rx=0.118 - 0.006 * k, ry=0.13 if k == 0 else 0.4, corner=0.02, lo=0.07 if k == 0 else 0.085, bulge=0.006, skin=skin)
        if k == 0:   # an arrowhead of gold on it
            head = plate([(0, 0.062), (0.026, -0.006), (0.009, -0.002), (0.009, -0.05), (-0.009, -0.05), (-0.009, -0.002), (-0.026, -0.006)], 0.01, corner=0.002, rim=0.004, hi=0.005, lo=0.1, skin=gold(), back=False,
                         dz=lambda x, y: -(x * x) / 0.236 - (y * y) / 0.26)
            p.add(head.rot("z", 180).move(0, -0.005, 0.0125), lo=False)
        out.append(p.face(out_, (0, -0.3, 1), at + pos).on("pad.L").set(name=f"pauldron {k}", dens=1.25 if k == 0 else 1.0))
    return out[::-1]


def cowl():
    """Hood and mantle, one piece of heavy cloth: drawn over a head, gathered at the neck, spread over the shoulders."""
    s = Soft(0.07).bell([(0.93, 0.095), (0.88, 0.118), (0.845, 0.165), (0.81, 0.212), (0.77, 0.246), (0.70, 0.272), (0.60, 0.29)], "chest", (-0.003, 0), 1.06)
    s.both(lambda s, q: s.egg((0.0, 0.17 * q, 0.775), (0.11, 0.10, 0.056), "chest", blend=0.04))
    s.egg((-0.015, 0, 1.025), (0.135, 0.135, 0.16), "head").egg((0.07, 0, 0.975), (0.122, 0.12, 0.165), "head", blend=0.04).egg((0.02, 0, 0.93), (0.13, 0.122, 0.07), "head")
    s.tube([(-0.05, 0, 1.08), (-0.17, 0, 1.075), (-0.29, 0, 1.035), (-0.47, 0, 0.93)], [0.115, 0.082, 0.040, 0.002], "head", blend=0.08)
    way = lambda p: np.arctan2(p[:, 1], p[:, 0])

    def hem(p):
        a = way(p)
        return 0.735 - 0.055 * np.abs(np.cos(a)) ** 5 - 0.016 * np.sin(a * 9 + 0.8)

    def mouth(p):
        """How deep in the opening of the hood: an almond, wide at the brow, that ends in a slit on the breast."""
        z = (p[:, 2] - 1.0) / np.where(p[:, 2] > 1.0, 0.145, 0.155)
        half = 0.106 * np.sqrt(np.clip(1 - z * z, 0, 1)) ** 1.25
        return np.minimum(np.where(np.abs(z) < 1, half - np.abs(p[:, 1]), -0.05), p[:, 0] - 0.05)

    def folds(p):
        a = way(p)
        n1, n2 = noise(p, 0.16, 2, 301) - 0.5, noise(p, 0.11, 2, 302) - 0.5
        valley = lambda x, k=0.7: 1 - 2 * np.abs(np.sin(x)) ** k
        low_ = smooth((0.865 - p[:, 2]) / 0.13) * (1 - 0.8 * smooth((np.abs(p[:, 1]) - 0.13) / 0.1))
        out = low_ * (0.018 * valley(a * 5.5 + 0.5 * np.sin(a * 2 + 1) + 3.2 * n1) + 0.006 * np.sin(a * 15 + 2))
        # gathered at the neck: folds that run round it, one lying on the other
        neck = np.exp(-((p[:, 2] - 0.885) / 0.04) ** 2) * smooth((0.16 - p[:, 0]) / 0.08)
        out = out + neck * 0.013 * valley((p[:, 2] - 0.02 * np.cos(a)) * 52 + 3 * n1 + 1.2 * np.sin(a * 2), 0.8)
        # from the point of the hood forward and down to the cheeks
        up = smooth((p[:, 2] - 0.90) / 0.06) * smooth((np.abs(p[:, 1]) - 0.03) / 0.05) * smooth((0.15 - p[:, 0]) / 0.1)
        fan = np.arctan2(p[:, 2] - 1.00, p[:, 0] + 0.36)
        out = out + up * (0.016 * valley(fan * 5.2 + 2.2 * n2 + 0.9, 0.8) * smooth((p[:, 0] + 0.36) / 0.2) + 0.003 * valley(fan * 12 + 4 * n1))
        # the point has slumped
        tail = smooth((-0.12 - p[:, 0]) / 0.08) * (p[:, 2] > 0.9)
        out = out + tail * 0.004 * valley(p[:, 0] * 30 + 3 * n1, 0.8)
        rim = np.exp(-(mouth(p) / 0.016) ** 2)
        return out * (1 - 0.8 * rim) + 0.009 * rim
    region = lambda p: np.maximum(hem(p) - p[:, 2], mouth(p))

    def skin(c):
        p = c.q
        seam = 0.868 + 0.010 * np.cos(way(p)) + 0.006 * np.sin(way(p) * 5)
        hood = step(-0.002, 0.002, p[:, 2] - seam)
        y = np.abs(p[:, 1]) - 0.004 * np.sin(p[:, 0] * 40)
        stripe = (y < 0.043) * (p[:, 2] > 1.0) * hood
        team = np.maximum(1 - hood, stripe).astype(np.float32)
        d = cloth("#3d383e", team=lambda c: team, worn=0.8)(c)
        line = np.maximum((np.abs(p[:, 2] - hem(p) - 0.03) < 0.0062) * (1 - hood), (np.abs(y - 0.049) < 0.0062) * (p[:, 2] > 1.0) * hood)
        d = lay(d, gold()(c), line.astype(np.float32))
        k = np.exp(-((p[:, 2] - seam) / 0.007) ** 2)
        d["h"] -= 0.006 * k
        d["col"] *= (1 - 0.6 * k)[:, None]
        return d

    def bones(v):
        v = low(v)
        side = smooth((np.abs(v[:, 1]) - 0.13) / 0.12) * 0.8 * (v[:, 2] < 0.86)
        h = smooth((v[:, 2] - 0.865) / 0.07)
        return {"head": h, "chest": (1 - side) * (1 - h), "pad.L": np.where(v[:, 1] > 0, side, 0) * (1 - h), "pad.R": np.where(v[:, 1] < 0, side, 0) * (1 - h)}
    cloth_ = s.drape(skin, 0.017, region, 1260, 0.0055, folds, bone=bones).set(name="cowl", dens=1.2)
    # a band of plate round the opening
    t = np.linspace(math.radians(-62), math.radians(242), 34)
    up = np.sin(t)
    z = 1.0 + up * np.where(up > 0, 0.147, 0.157)
    y = 0.108 * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** 1.25
    P, N = s.hit(np.column_stack([np.full(len(t), 0.42), y, z]), (-1, 0, 0))
    P = ndimage.gaussian_filter1d(P, 1.0, axis=0, mode="nearest")
    O = norm(N + (0.7, 0, 0))
    band = strap(P + N * 0.020, O, 0.026, 0.012, gold(), lo=17, hi=130).on("hood").set(name="brow band", dens=1.2)
    return [cloth_, band], s


def head():
    """In the hood's dark a mask of iron with a heavy brow, a broken nose and no mouth, only slits."""
    out = [limb([(0.02, 0, 0.84), (0.03, 0, 0.93), (0.035, 0, 1.03), (0.02, 0, 1.13)], [(0.07, 0.07), (0.10, 0.10), (0.11, 0.105), (0.05, 0.06)], (10, 4), (48, 40), ink("#08080c"), up=(1, 0, 0)).set(name="dark", dens=0.4)]
    s = Soft(0.022)
    s.egg((0.075, 0, 1.01), (0.082, 0.078, 0.105), "hood").egg((0.095, 0, 0.935), (0.06, 0.052, 0.058), "hood", blend=0.03)
    s.tube([(0.150, 0, 1.06), (0.168, 0.002, 1.02), (0.176, 0, 0.982)], [0.012, 0.0105, 0.0125], "hood", blend=0.022)

    def half(s, q):
        s.tube([(0.156, 0.004 * q, 1.040), (0.147, 0.038 * q, 1.056), (0.108, 0.072 * q, 1.082)], [0.017, 0.020, 0.013], "hood", blend=0.012)
        s.egg((0.118, 0.050 * q, 0.975), (0.036, 0.024, 0.024), "hood", blend=0.03, turn=(20 * q, 0, 0))
        s.egg((0.158, 0.037 * q, 1.017), (0.034, 0.027, 0.0135), "hood", blend=0.008, cut=True, turn=(17 * q, 0, 0))
    s.both(half)

    def sculpt(p, n):
        a = np.abs(p[:, 1])
        slits = (p[:, 2] < 0.966) & (p[:, 2] > 0.895) & (a < 0.043) & (a > 0.006) & (p[:, 0] > 0.10)
        d = -0.009 * smooth(1.6 - np.abs((a / 0.0125) % 1 - 0.5) * 6) * slits
        d = d + ridge(p, [(0.16, 0.0, 1.07), (0.13, 0, 1.11), (0.08, 0, 1.13)], 0.016, 0.010)
        for q in (1, -1):
            d = d + crease(p, [(0.15, 0.030 * q, 0.965), (0.13, 0.055 * q, 0.945), (0.10, 0.066 * q, 0.91)], 0.010, 0.006)
        return d + crease(p, [(0.15, -0.022, 1.085), (0.16, -0.035, 1.03), (0.15, -0.055, 0.965)], 0.007, 0.006)      # a blow he took

    def iron(c, d):
        p = c.P - (0, 0, 0.13 * 0.46)
        a = np.abs(p[:, 1])
        d = lay(d, gold()(c), ((np.abs(p[:, 1]) < 0.012) & (p[:, 2] > 1.05)).astype(np.float32))
        deep = (p[:, 2] < 0.966) & (p[:, 2] > 0.895) & (a < 0.043) & (a > 0.006) & (p[:, 0] > 0.10) & (np.abs((a / 0.0125) % 1 - 0.5) < 0.16)
        d["col"] = mix(d["col"], d["col"] * 0.15, deep.astype(np.float32))
        sock = np.linalg.norm((np.column_stack([p[:, 0], a, p[:, 2]]) - (0.142, 0.037, 1.017)) / (0.05, 0.034, 0.017), axis=1) < 1
        d["col"] = mix(d["col"], d["col"] * 0.12, sock.astype(np.float32))
        return d
    mask = s.part(steel("#57534f", more=iron, wear=0.9), tris=460, sculpt=sculpt, cell=0.0028)
    out.append(mask.set(name="mask", dens=1.6, soft=70.0))
    eye = block([(0.0, 0.013, -0.002), (0.0, 0.064, 0.022), (0.0, 0.060, 0.037), (0.0, 0.016, 0.016), (-0.02, 0.036, 0.014)], 0.0, light(heat=1.0, by=lambda c: smooth((0.055 - c.q[:, 1]) / 0.03)), cut=0).move(0.158, 0, 1.003)
    out += both(eye.warp(lambda v: v - np.column_stack([np.abs(v[:, 1]) * 0.30, 0 * v[:, 0], 0 * v[:, 0]])).set(name="eye", dens=2.0))
    return [p.move(0, 0, -1).rot("y", -9).move(0.026, 0, 1.006).on("hood") for p in out]


def body():
    out = []
    on = lambda p, k, *a, **kw: BODY.fit(p.scale(k), *a, **kw)
    chest = plate([(-0.175, 0.075), (-0.13, 0.125), (-0.06, 0.135), (0, 0.115), (0.06, 0.135), (0.13, 0.125), (0.175, 0.075), (0.17, -0.02), (0.115, -0.09), (0, -0.125), (-0.115, -0.09), (-0.17, -0.02)], 0.026, keel=0.10, corner=0.02, lo=0.07, bulge=0.012,
                  skin=steel(STEEL_PALE, trim=0.014, line=0.024, wear=0.6, rivets=[(-0.145, 0.06), (0.145, 0.06), (-0.14, -0.015), (0.14, -0.015)],
                             grooves=lambda q: np.abs(q[:, 1] - 0.028 + 0.42 * np.abs(q[:, 0])) + 9 * (np.abs(q[:, 0]) > 0.135) + 9 * (np.abs(q[:, 0]) < 0.04)))
    out.append(on(chest, 1.1, (1, 0, 0.1), (0, 0, 1), (0.135, 0, 0.70), rx=0.17, lift=0.026).on("chest").set(name="breastplate", dens=1.15, shade=1.2))
    for k, z in enumerate((0.59, 0.545)):
        out.append(on(plate([(-0.125, 0.034), (0, 0.022), (0.125, 0.034), (0.118, -0.016), (0, -0.036), (-0.118, -0.016)], 0.016, keel=0.06, corner=0.01, rim=0.005, lo=0.07,
                            skin=steel(STEEL, trim=0.008, rivets=[(-0.09, 0.008), (0.09, 0.008)])), 1.1, (1, 0, -0.05), (0, 0, 1), (0.115, 0, z), rx=0.13, lift=0.018 - 0.004 * k).on("chest" if k == 0 else "hips").set(name=f"belly {k}"))
    # belt and what hangs from it
    P, O = around(0.495, 0.142, 0.172, 18, 0.0, 0.0, tilt=lambda a: -0.012 * math.cos(a), power=2.3)
    belt = strap(P, O, 0.046, 0.014, leather("#5a3520", stitch=0.023), closed=True, lo=16, hi=140)
    for a in (28, -28, 62, -62, 115, -115):
        r = math.radians(a)
        belt.add(rivet((0.156 * math.cos(r), 0.186 * math.sin(r), 0.495 - 0.012 * math.cos(r)), (math.cos(r), math.sin(r), 0), 0.009, 0.007, gold()), lo=False)
    out.append(belt.on("hips").set(name="belt"))
    b = plate([(-0.042, 0.0), (-0.026, 0.036), (0.026, 0.036), (0.042, 0.0), (0.026, -0.036), (-0.026, -0.036)], 0.016, rx=0.14, corner=0.006, rim=0.005, hi=0.006, lo=0.07, back=False, skin=steel(STEEL_DARK, trim=0.01))
    b.add(lathe([(0, 0.015), (0.008, 0.013), (0.011, 0)], 6, 24, gold(), 0.0).rot("y", -90), lo=False)
    out.append(b.face((1, 0, 0), (0, 0, 1), (0.17, 0, 0.483)).on("hips").set(name="buckle", dens=1.3))
    pouch = box(0.05, 0.075, 0.075, 0.012, leather("#6d4529"), top=(1.0, 1.05))
    pouch.add(plate([(-0.042, 0.02), (0.042, 0.02), (0.042, -0.02), (0.0, -0.034), (-0.042, -0.02)], 0.01, corner=0.008, rim=0.004, hi=0.007, lo=0.09, back=False, skin=leather("#54331f", stitch=None)).face((1, 0, 0), (0, 0, 1), (0.031, 0, 0.018)))
    pouch.add(plate([(-0.043, 0.024), (0.043, 0.024), (0.043, -0.024), (-0.043, -0.024)], 0.008, corner=0.006, rim=0.004, hi=0.008, lo=0.09, back=False, skin=leather("#54331f")).face((0, 0, 1), (1, 0, 0), (0.006, 0, 0.041)))
    pouch.add(rivet((0.034, 0, 0.0), (1, 0, 0), 0.008, 0.006, gold()), lo=False)
    pouch.set(name="pouch", dens=1.0)
    for i, (a, bone) in enumerate(((47, "pouch.L"), (-47, "pouch.R"), (-112, "pouch.R"))):
        r = math.radians(a)
        if i == 0:
            first = pouch.copy()      # placed copies start from the unplaced one
        q = first.copy().set(twin=pouch) if i else pouch
        q.rot("z", a).move(0.172 * math.cos(r), 0.2 * math.sin(r), 0.455).on(bone)
        out.append(q)
    tab = lambda u, v: np.stack([0.172 - 0.012 * v + 0.05 * v * v + 0.01 * np.cos((u - 0.5) * 14) * v, (0.5 - u) * (0.17 + 0.04 * v), 0.475 - 0.24 * v - 0.035 * np.maximum(0, 1 - np.abs(u - 0.5) * 3.2) * smooth(v * 3 - 2)], -1)

    def border(c, d):
        w = 0.075 + 0.015 * c.q[:, 1] / 0.25
        e = np.minimum(w - np.abs(c.q[:, 0]), 0.262 - c.q[:, 1])
        d = lay(d, gold()(c), ((np.abs(e - 0.0135) < 0.0032) & (c.q[:, 2] > -0.5)).astype(np.float32))
        d["team"] *= c.q[:, 2] > -0.5
        return d
    out.append(sheet(tab, (6, 5), (60, 60), 0.012, cloth("#6b6872", team=1.0, more=border)).on(lambda v: {"tab": smooth((0.475 - v[:, 2]) / 0.06), "hips": 1 - smooth((0.475 - v[:, 2]) / 0.06)}).set(name="tabard", dens=1.0))
    side = []
    for k, (y, z, h, tone) in enumerate(((0.2, 0.435, 0.068, STEEL), (0.225, 0.362, 0.062, STEEL_DARK))):
        side.append(plate([(-0.082, h), (0.082, h), (0.088, -h * 0.4), (0.04, -h), (-0.05, -h), (-0.088, -h * 0.4)], 0.016, rx=0.13, corner=0.014, lo=0.08, bulge=0.004, skin=steel(tone, trim=0.01, rivets=[(-0.062, h * 0.55), (0.062, h * 0.55)]))
                    .face((0.12, 1, 0.24), (0, 0, 1), (-0.005, y, z)).on("tass.L").set(name=f"tasset {k}"))
    out += both(*side[::-1])
    return out


def back():
    out = []

    def cape(u, v):
        s = (u - 0.5) * 2
        w = 0.165 + 0.13 * v ** 0.8
        # five pipes that spring from the shoulders, each with its own depth, and swing apart further down
        way = s * 7.4 + 0.5 + 0.9 * np.sin(1.7 * s + 0.8) + 0.8 * v * np.sin(3.1 * s)
        deep = (0.007 + 0.036 * v ** 0.9) * (0.75 + 0.35 * np.sin(4.1 * s + 1.2))
        fold = deep * (1 - 1.9 * np.abs(np.sin(way)) ** 0.85) + 0.006 * v * np.sin(way * 2.6 + 3 * v)
        rag = 0.026 * np.sin(s * 11) * np.sin(s * 5 + 1) + 0.03 * np.exp(-((s - 0.42) / 0.05) ** 2) + 0.022 * np.exp(-((s + 0.63) / 0.04) ** 2)
        curl = 0.05 * smooth(np.abs(s) * 4 - 3) * v
        return np.stack([-0.165 - 0.05 * v - 0.12 * v * v + 0.07 * s * s * (1 - 0.3 * v) + fold + curl, s * w, 0.835 + 0.02 * (1 - s * s) * (1 - v) - 0.63 * v + rag * smooth(v * 6 - 5)], -1)

    def border(c, d):
        w = 0.185 + 0.12 * np.clip(c.q[:, 1] / 0.64, 0, 1) ** 0.8
        face = c.q[:, 2] > -0.5
        e = np.minimum(w - np.abs(c.q[:, 0]), 0.70 - c.q[:, 1])
        k = (e < 0.05) & face
        d["team"] = np.where(k, 1.0, 0.0).astype(np.float32)
        d["col"] = np.where(k[:, None], np.array((0.62, 0.6, 0.62), np.float32) * (0.8 + 0.4 * c.noise(0.1, 3, 8))[:, None], d["col"])
        return lay(d, gold()(c), ((np.abs(e - 0.053) < 0.004) & face).astype(np.float32))
    z0 = 0.79

    def bones(v):
        t = np.clip((z0 - v[:, 2]) / 0.6, 0, 1) * 3
        a, b, c = np.clip(1 - np.abs(t - 0.5), 0, 1), np.clip(1 - np.abs(t - 1.5), 0, 1), np.clip(t - 1.5, 0, 1)
        a = np.where(t < 0.5, 1.0, a)
        n = a + b + c
        return {"cape1": a / n, "cape2": b / n, "cape3": c / n}
    out.append(sheet(cape, (15, 8), (170, 110), 0.012, cloth("#39353c", more=border), bump=lambda u, v: 0.005 * np.sin(v * 17 + 9 * u + 3 * np.sin(u * 14)) * smooth(v * 3)).scale(1, -1, 1).on(bones).set(name="cape", dens=0.7))
    # quiver: slung over the right shoulder
    q = lathe([(-0.2, 0.0), (-0.2, 0.04), (-0.18, 0.052), (0.15, 0.07), (0.15, 0.078), (0.185, 0.08), (0.185, 0.062), (0.12, 0.055), (0.12, 0.0)], 9, 64, leather("#5a3520"), 0.006, "z")
    for z, r in ((-0.15, 0.057), (0.0, 0.065), (0.155, 0.081)):
        q.add(lathe([(-0.014, r - 0.004), (-0.014, r + 0.004), (0.014, r + 0.005), (0.014, r - 0.004)], 9, 64, steel(STEEL_PALE) if z < 0.1 else gold(), 0.003, "z").move(0, 0, z), lo=False)
    arrows = None
    for i, (a, b, h) in enumerate(((0.03, 0.022, 0.0), (-0.03, 0.02, 0.025), (0.0, -0.034, -0.01), (0.002, 0.004, 0.045))):
        s = lathe([(0.1, 0.007), (0.27, 0.007), (0.275, 0.0)], 5, 16, light("#8fe9ff", "#1fb0e4", 0.8), 0.0, "z", cut=0)
        for k in range(3):
            f = poly([(0.004, -0.002, 0.17), (0.034, -0.002, 0.185), (0.034, -0.002, 0.24), (0.004, -0.002, 0.265), (0.004, 0.002, 0.17), (0.034, 0.002, 0.185), (0.034, 0.002, 0.24), (0.004, 0.002, 0.265)],
                     [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], 0.0, light(by=lambda c: smooth((c.q[:, 0] - 0.002) / 0.03) * 0.55, core="#8fe9ff", rim="#0a8fd0", heat=0.8), cut=0)
            s.add(f.rot("z", 120 * k + 40 * i))
        s.set(name="arrow in quiver", dens=0.8)
        if i == 0:
            arrows = s
            keep = s.copy()
        else:
            s = keep.copy().set(twin=arrows)
        out.append(s.move(a, b, h))
    q = [q.set(name="quiver", dens=0.9)] + out[-4:]
    del out[-4:]
    out += [p.rot("x", 24).rot("y", -14).move(-0.245, -0.06, 0.74).on("quiver") for p in q]
    path = [(-0.17, -0.09, 0.835), (-0.05, -0.135, 0.862), (0.08, -0.115, 0.85), (0.185, -0.06, 0.77), (0.202, 0.035, 0.66), (0.165, 0.115, 0.575), (0.07, 0.165, 0.525)]
    outw = [(-0.6, -0.2, 1), (-0.1, -0.3, 1), (0.5, -0.3, 0.9), (1, -0.25, 0.3), (1, 0.2, 0), (0.9, 0.5, -0.1), (0.4, 1, -0.1)]
    s = strap(path, outw, 0.034, 0.011, leather("#4a2c1b", stitch=0.017), lo=9, hi=100)
    out.append(s.on("chest").set(name="sling"))
    return out


def bow():
    """In the hand's frame: the grip at (0.048, -0.02, 0), its limbs up and down, bent back toward the archer."""
    gx, gy = 0.05, -0.016
    out = []
    riser = limb([(gx + 0.01, gy, -0.15), (gx - 0.004, gy, -0.07), (gx - 0.002, gy, 0.0), (gx - 0.004, gy, 0.07), (gx + 0.01, gy, 0.15)], [(0.012, 0.02), (0.016, 0.03), (0.013, 0.017), (0.016, 0.03), (0.012, 0.02)], (6, 6), (48, 80),
                 steel(STEEL_DARK, more=lambda c, d: lay(d, leather("#5a3520")(c), (np.abs(c.q[:, 0] - 0.152) < 0.05).astype(np.float32))), up=(0, 1, 0), power=3)
    out.append(riser.set(name="riser", dens=1.1))
    for s in (1, -1):
        guard = block([(gx - 0.02, gy - 0.02, 0.075 * s), (gx - 0.02, gy + 0.02, 0.075 * s), (gx + 0.03, gy - 0.02, 0.08 * s), (gx + 0.03, gy + 0.02, 0.08 * s), (gx + 0.075, gy, 0.12 * s), (gx + 0.05, gy - 0.016, 0.2 * s), (gx + 0.05, gy + 0.016, 0.2 * s),
                       (gx - 0.01, gy - 0.018, 0.15 * s), (gx - 0.01, gy + 0.018, 0.15 * s)], 0.006, steel(STEEL_PALE))
        guard.add(lathe([(-0.008, 0.03), (0.008, 0.03)], 8, 32, gold(), 0.003, "z").scale(1.05, 0.95, 1).move(gx + 0.006, gy, 0.088 * s), lo=True)
        spine = limb([(gx + 0.036, gy, 0.15 * s), (gx + 0.06, gy, 0.27 * s), (gx + 0.03, gy, 0.42 * s), (gx - 0.06, gy, 0.54 * s), (gx - 0.13, gy, 0.6 * s)], [(0.017, 0.015), (0.015, 0.013), (0.013, 0.011), (0.01, 0.009), (0.003, 0.003)], (6, 7), (40, 80), steel(STEEL_DARK, wear=0.8), up=(0, 1, 0), power=2.6)
        for t, r in ((0.27, 0.02), (0.42, 0.017)):
            spine.add(lathe([(-0.01, r), (0.01, r)], 7, 32, gold(), 0.003, "z").rot("y", (18 if t < 0.3 else -28) * s * (1 if t < 0.3 else 1)).move(gx + (0.06 if t < 0.3 else 0.03), gy, t * s), lo=True)
        blade = limb([(gx + 0.064, gy, 0.14 * s), (gx + 0.108, gy, 0.26 * s), (gx + 0.09, gy, 0.41 * s), (gx + 0.0, gy, 0.55 * s), (gx - 0.14, gy, 0.67 * s)], [(0.012, 0.005), (0.052, 0.012), (0.056, 0.012), (0.042, 0.010), (0.0015, 0.002)], (4, 12), (48, 90),
                     light("#b4f4ff", "#0795dc", 1.0, by=lambda c: smooth((np.abs(np.sin(TAU * c.q[:, 2])) - 0.72) * 3.6)), up=(0, 1, 0))
        out += [guard.set(name="guard"), spine.set(name="spine"), blade.set(name="blade", dens=1.0)]
    # the string, a thread of light
    st = limb([(gx - 0.13, gy, 0.6), (gx - 0.13, gy, 0.0), (gx - 0.13, gy, -0.6)], [0.0035, 0.0035, 0.0035], (3, 3), (8, 8), light("#d8fbff", "#7fe6ff", 0.8))
    out.append(st.set(name="string", dens=0.4))
    out = [hand_frame(p) for p in out]
    for p, b in zip(out, ["bow", "bow", "limbT", "limbT", "bow", "limbB", "limbB", "string"]):
        p.bone = b
    top, mid, bot = in_hand(gx - 0.13, gy, 0.6), in_hand(gx - 0.13, gy, 0), in_hand(gx - 0.13, gy, -0.6)
    half = np.linalg.norm(top - mid)

    def strung(v):
        t = np.clip(((v - mid) @ norm(top - mid)) / half, -1, 1)
        return {"string": 1 - np.abs(t), "limbT": np.maximum(t, 0), "limbB": np.maximum(-t, 0)}
    out[-1].bone = strung
    return out


def shot_arrow():
    """The one he shoots, along x at the string hand; it is shrunk away unless wanted."""
    s = lathe([(0.0, 0.007), (0.5, 0.007), (0.5, 0.026), (0.62, 0.0)], 5, 20, light("#ffffff", "#2fc3ee", by=lambda c: smooth(1.2 - c.q[:, 2] / 0.02)), 0.0, cut=0)
    return s.set(name="arrow", dens=0.7)


# What StarCraft-like proportions ask for: the plates, hands and boots of a bigger man, a smaller hood.
GROW = {"buckle": 1.2, "pouch": 1.12, "tasset 0": 1.12, "tasset 1": 1.12}


def grow(p):
    k = GROW.get(p.name)
    if k:
        c = p.lo.v.mean(0)
        p.move(*-c).scale(k).move(*c)
    if p.name == "boot":
        c = p.lo.v.mean(0) * (1, 1, 0)
        p.move(*-c).scale(0.94, 1.1, 1.12).move(*c)
    if p.name == "fist":
        c = in_hand(0.05, -0.016, 0) * (1, np.sign(p.lo.v[:, 1].mean()), 1)
        p.move(*-c).scale(1.2).move(*c)
    return p.warp(tall)


def tall(v):
    """Longer legs: what is under the hips is drawn out, what is above moves up."""
    v = np.array(v, float)
    v[..., 2] += 0.13 * np.minimum(v[..., 2], 0.46)
    return v


def archer(textures=True, build=True):
    m = Model("archer", "humans")
    m.zoom = 1.13
    m.bone("hips", (0, 0, 0.47))
    m.bone("chest", (0, 0, 0.55), "hips")
    m.bone("head", (0, 0, 0.86), "chest")
    m.bone("cape1", (-0.14, 0, 0.82), "chest")
    m.bone("cape2", (-0.19, 0, 0.59), "cape1")
    m.bone("cape3", (-0.25, 0, 0.4), "cape2")
    m.bone("quiver", (-0.19, -0.05, 0.86), "chest")
    m.bone("tab", (0.165, 0, 0.47), "hips")
    m.bone("tass.L", (0, 0.18, 0.5), "hips")
    m.bone("pouch.L", (0.11, 0.15, 0.5), "hips")
    m.bone("thigh.L", HIP, "hips")
    m.bone("shin.L", KNEE, "thigh.L")
    m.bone("foot.L", ANKLE, "shin.L")
    m.bone("arm.L", SHOULDER, "chest")
    m.bone("fore.L", ELBOW, "arm.L")
    m.bone("hand.L", WRIST, "fore.L")
    m.bone("pad.L", SHOULDER, "chest")
    grip = in_hand(0.05, -0.016, 0)
    m.bone("bow", grip, "hand.L")
    m.bone("limbT", in_hand(0.05, -0.016, 0.12), "bow")
    m.bone("limbB", in_hand(0.05, -0.016, -0.12), "bow")
    m.bone("string", in_hand(-0.08, -0.016, 0), "bow")
    m.bone("arrow", in_hand(-0.08, -0.016, 0), "string")
    m.bone("tip", in_hand(0.25, -0.016, 0), "bow")      # where the arrow's head is when he lets go

    pads = pauldron()
    right = [p.mirror() for p in pads]
    for p, q in zip(pads, right):      # the bow arm's is the bigger one
        p.move(*-SHOULDER).scale(1.5).move(*(SHOULDER + (0, 0.0, 0.0)))
        q.move(*(-SHOULDER * (1, -1, 1))).scale(1.25).move(*(SHOULDER * (1, -1, 1)))
    hood, _ = cowl()
    m.add(suit(), both(*leg()), body(), both(*arm()), pads, right, hood, head(), back(), bow())
    m.add(shot_arrow().aim(FORE, GRIP, in_hand(-0.08, -0.016, 0)).on("arrow"))
    for p in m.parts:
        grow(p)
        if p.bone == "hood":
            p.bone = "head"
    m.bones = {k: (tuple(tall(V(*at))), up) for k, (at, up) in m.bones.items()}
    import archer_moves
    archer_moves.clips(m)
    if build:
        m.build(textures)
    return m
