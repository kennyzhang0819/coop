"""The other Plants: one main colour and one shape each, so that they are told apart in a crowd. docs/models.md."""
from plants import *


ramp("briar", "#24141a #45232a #6b3a38 #94584a #cf9470")
ramp("husk", "#4a3226 #7d5a3c #ab8350 #d0ad74 #f3e2bc")
ramp("fern", "#1f330e #3b5a14 #62891c #94ba2c #dcef7a")
ramp("plum", "#1e1428 #36213f #553157 #7c4a75 #b886a4")
ramp("night", "#14121e #262235 #3d3750 #5c5570 #9c94ac")
ramp("teal", "#0c2f36 #125059 #1d7d7c #3fb39f #a8f2d4")
ramp("sun", "#7a3608 #b8640e #e0951c #f7bf38 #ffec94")
ramp("ember", "#5a1a0c #94300e #cc5314 #ee7f26 #ffc06a")
ramp("wine", "#360e1e #5c1730 #8a2440 #b83e54 #ec8a86")
ramp("lilac", "#332f58 #5a5488 #8a84b8 #b8b2da #eae6fa")
ramp("azure", "#122a5c #1c4a94 #2f76cc #62a8ec #c4e4ff")
ramp("reed", "#2a3812 #4d611f #768c30 #a3b64c #dfe690")
ramp("honey", "#5c2f08 #8f4f0c #bf7a12 #e3a01e #ffdc70")
ramp("cream", "#6e5a44 #a48a66 #d0b98e #eadbb4 #fff8e0")


def whorl(at, axis, n, l, w, open, ramp="leaf", bend=20, start=0.0, r=0.05, thick=0.03, tip=0.7, gap=None):
    """A ring of petals round an axis, `open` degrees away from it; a positive bend curls them outward."""
    A = Vector(axis).normalized()
    s = Vector((0, 1, 0)) if abs(A.y) < 0.9 else Vector((1, 0, 0))
    s = (s - A * s.dot(A)).normalized()
    t = A.cross(s)
    k, q = math.cos(math.radians(open)), math.sin(math.radians(open))
    out = []
    for i in range(n):
        deg = start + 360 * i / n
        if gap and gap(deg % 360):
            continue
        a = math.radians(deg)
        o = s * math.cos(a) + t * math.sin(a)
        out.append(tuft(Vector(at) + o * r, A * k + o * q, l, w, ramp, bend, A * q - o * k, thick, tip))
    return out


def tuft(at, d, length, width, ramp, bend=25, up=(0, 0, 1), thick=0.03, tip=0.6, n=5):
    """The kit's, but smoother."""
    return leaf(length, width, ramp, thick, bend, 0.18, n, tip).aim(d, up).move(*at)


def tipped(cut, a, b, at, d, length, width, bend=25, up=(0, 0, 1), thick=0.03, tip=0.6, n=6, rib=None):
    """A leaf in two colours with a sharp line between them, cut of n pieces from its root; and a rib down the middle."""
    p = leaf(length, width, a, thick, bend, 0.18, n, tip)
    per = 4
    f = p.f
    low, high = f[:per * cut] + f[-2:], f[per * cut:-2]
    out = [Part(p.v.copy(), low, a, 20).set(noise=0.06), Part(p.v.copy(), high, b, 20).set(noise=0.06)]
    if rib:
        out.append(leaf(length * 0.8, width * 0.13, rib, 0.01, bend, 0.0, n, 0.5).move(0.02 * length, 0, 0.012))
    for q in out:
        used = sorted({i for x in q.f for i in x})
        q.v, q.f = q.v[used], [tuple(used.index(i) for i in x) for x in q.f]
        q.aim(d, up).move(*at)
    return out


def team(parts):
    return [p.team() for p in parts]


def leg(m, name, hip, knee, foot, ra, rk, rf, ramp="bark", low="bark_dark", bow=(0, 0, 0), claws=(0.16, (-35, 35), False), up="body"):
    """A leg on both sides with a joint: bones <name>.L and <name>k.L."""
    m.bone(name + ".L", hip, up)
    m.bone(name + "k.L", knee, name + ".L")
    k = Vector(knee)
    over = k + (k - Vector(foot)).normalized() * rk * 0.4
    m.add(both(limb(hip, over, ra, rk, ramp, 7, bow).on(name + ".L"), limb(knee, foot, rk, rf, low, 7).on(name + "k.L"),
               *(toes(foot, claws[0], name + "k.L", claws[1], claws[2], low) if claws else [])))


def pace(h, swing, stand=0.5):
    """How far a leg of height h carries in one round of `walk`."""
    return round(2 * h * math.sin(math.radians(swing)) / stand, 2)


def fit(m, k, at=(0, 0, 0)):
    """Makes a finished model k times as big, with `at` moved to the middle."""
    at = np.array(at, float)
    seen = set()
    for p in m.parts:
        if id(p) in seen:
            continue
        seen.add(id(p))
        p.v = (p.v - at) * k
        if callable(p.bone):
            p.bone = lambda q, f=p.bone: f(np.array(q) / k + at)
        if p.paint:
            p.paint = lambda q, n, f=p.paint: f(np.array(q) / k + at, n)
        if p.flat_glow:
            p.flat_glow = lambda q, f=p.flat_glow: f(np.array(q) / k + at)
    m.bones = {n: (tuple((np.array(b) - (0 if n == "root" else at)) * k), up) for n, (b, up) in m.bones.items()}


def axis_turn(axis, deg):
    """The turn about any axis, as the three angles a pose wants."""
    e = Matrix.Rotation(math.radians(deg), 3, Vector(axis)).to_euler("XYZ")
    return tuple(math.degrees(x) for x in e)


def petal_ring(i, n, start, at, r, l, w, open, bend):
    """One pale petal with a pink edge, of a ring of n."""
    a = math.radians(start + 360 * i / n)
    k, q = math.cos(math.radians(open)), math.sin(math.radians(open))
    o = Vector((math.cos(a), math.sin(a), 0))
    p = Vector(at) + o * r
    d, up = o * q + Vector((0, 0, k)), Vector((0, 0, q)) - o * k
    return [x.set(lift=0.2) for x in tipped(5, "lilac", "petal", p, d, l, w, bend, up, 0.05, 0.55, 6)]


def jewel(at, h, r, tones, n=6, up=(0, 0, 1), low=0.7):
    """A cut stone that shines: a flat colour for each face, dark on one side and white in front."""
    out = []
    ring = [(r * math.cos(2 * math.pi * (i + 0.5) / n), r * math.sin(2 * math.pi * (i + 0.5) / n), 0) for i in range(n)]
    for i in range(n):
        a, b = ring[i], ring[(i + 1) % n]
        mid = Vector(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0)).normalized()
        k = mid.dot(Vector((0.5, -0.85, 0)))   # the camera looks from -y
        for tip, t in ((h, k * 0.5 + 0.62), (-h * low, k * 0.5 + 0.2)):
            f = [(0, 1, 2)] if tip > 0 else [(1, 0, 2)]
            c = tones[min(len(tones) - 1, max(0, int(t * len(tones))))]
            out.append(Part([a, b, (0, 0, tip)], f).glow(c).aim((1, 0, 0) if up == (0, 0, 1) else Vector(up).orthogonal(), up).move(*at))
    return out


def bee(at, s, yaw=0.0):
    """A drone of the Pollen Mother: a honey pod in stripes, two blue leaves for wings, a white sting in front."""
    b = lathe([(-0.24, 0), (-0.2, 0.08), (-0.1, 0.145), (0.02, 0.155), (0.12, 0.115), (0.17, 0.06), (0.19, 0)], 16, "sun", 45)
    hoops = [lathe([(x - 0.025, r * 0.97), (x - 0.015, r * 1.08), (x + 0.015, r * 1.08), (x + 0.025, r * 0.97)], 12, "bark_dark") for x, r in ((-0.13, 0.125), (-0.03, 0.155), (0.07, 0.14))]
    eye = lathe([(0.1, 0.1), (0.165, 0.075), (0.2, 0.0)], 9).glow(HOT, SAP, (0.2, -0.02, 0.03), 0.12)
    sting = tube([(0.16, 0, -0.03), (0.26, 0, -0.045), (0.36, 0, -0.03)], [0.04, 0.026, 0], 5, "bone")
    wings = both(tuft((-0.02, 0.05, 0.12), (-0.45, 1, 0.45), 0.36, 0.18, "azure", 24, (0, 0, 1), 0.02, 0.6), tuft((-0.08, 0.04, 0.12), (-1, 0.75, 0.4), 0.28, 0.14, "azure", 24, (0, 0, 1), 0.02, 0.6))
    back = [tuft((0.08, 0, 0.13), (-1, 0, 0.1), 0.26, 0.15, "white", 30, (0, 0, 1), 0.02, 0.6).team()]
    body = [b, *hoops, eye, sting, *back]
    for p in body + wings:
        p.scale(s).rot("z", yaw).move(*at)
    return body, wings


def sun_petal(at, axis, n, i, start, r, w, l, open, ramp):
    """A petal of a sunflower: broad, with a darker tip."""
    return whorl(at, axis, n, l, w, open, ramp, 14, start, r - 0.3, 0.045, 0.55)[i:i + 1]


