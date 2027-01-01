"""The Beasts' buildings but the Great Den (beasts.py). Their front is -y, toward the camera; they do not turn."""
from beasts_kit import *


def twin(*parts):
    """The parts and their mirror images left and right (x to -x); a bone ending in .L becomes .R."""
    out = []
    for p in parts:
        q = p.copy().scale(-1, 1, 1)
        if p.flat_glow:
            q.flat_glow = lambda v, f=p.flat_glow: f((-v[0], v[1], v[2]))
        if isinstance(p.bone, str) and p.bone.endswith(".L"):
            q.bone = p.bone[:-2] + ".R"
        out += [p, q]
    return out


def polar(r, deg, z=0.0, mid=(0, 0)):
    a = math.radians(deg)
    return Vector((mid[0] + r * math.cos(a), mid[1] + r * math.sin(a), z))


def pad(m, r, seed, h=0.12, stones=9, bone="pad", skip=()):
    """Trodden earth with stones and gnawed bones on its rim."""
    rnd = random.Random(seed)
    m.add(lathe([(-0.02, 1.0), (h * 0.55, 0.95), (h, 0.8), (h, 0)], 18, "dirt", 25, "z").scale(r, r * 0.97, 1).rough(0.03, seed, lambda p: p[2] > 0.02 and p[2] < h * 0.9).set(noise=0.12), bone=bone)
    for k in range(stones):
        a = 360 / stones * (k + rnd.uniform(-0.25, 0.25))
        if any(abs((a - s + 180) % 360 - 180) < 24 for s in skip):
            continue
        s = rnd.uniform(0.1, 0.19)
        m.add(rock(polar(r * 0.88, a, s * 0.35), (s * 1.15, s, s * 0.8), seed + k, "b_wart", 0.02, 11), bone=bone)
    for k in range(3):
        a = 360 * rnd.random()
        p, d = polar(r * 0.8, a, h + 0.03), polar(0.13, a + 70)
        m.add(tube([p - d * 1.2, p - d * 0.9, p + d * 0.9, p + d * 1.2], [0.045, 0.025, 0.025, 0.045], 6, "bone").set(lift=-0.1), bone=bone)


def binding(at, d, r, ramp_="mane"):
    """Cord round a tusk."""
    d = Vector(d).normalized()
    return [ring_of(Vector(at) + d * r * k, d, r * 1.12, ramp_).scale(1).set(lift=-0.05 * i) for i, k in enumerate((-0.25, 0.25))]


def tusk(path, r, n=8):
    """A great tusk that swells a little above its root."""
    k = len(path) - 1
    return tube(path, [r * (0.86 + 0.6 * i / k) * (1 - (i / k) ** 2.2) ** 0.7 if i < k else 0 for i in range(k + 1)], n, "bone", smooth=45)


def fit(m, k):
    """Everything drawn in to the plot."""
    for p in m.parts:
        p.scale(k, k, 1)
    m.bones = {n: ((x * k, y * k, z), up) for n, ((x, y, z), up) in m.bones.items()}


def ruin(m, sink, *loose, squash=0.35, lean=5):
    """A death: the whole goes into the ground, what is loose falls outward. loose = (bone, turn, how far down)."""
    def death(t):
        k = curve(t, (0, 0), (1, 1)) ** 1.3
        d = {"root": dict(p=(0.03 * wave(t, 7) * (1 - t), 0, 0)), "mass": dict(p=(0, 0, -sink * k), r=(lean * k, -lean * k, 4 * k), s=(1 + 0.08 * k, 1 + 0.08 * k, 1 - squash * k))}
        for i, (bone, turn, drop) in enumerate(loose):
            j = curve(t, (0.08 * i, 0), (min(1, 0.5 + 0.1 * i), 1)) ** 1.6
            d[bone] = dict(r=tuple(x * j for x in turn), p=(0, 0, -drop * j))
        return d
    m.clip("death", 1.8, death)


# A crystal of cold blue standing out of a rocky mound, ribs of bone round it, eggs at the mouth of the burrow. The team's: hides that run down the mound.
def warren():
    m = Model("warren", "beasts")
    m.bone("mass", (0, 0, 0))
    m.bone("pad", (0, 0, 0))
    m.bone("ice", (0, 0.1, 1.2), "mass")
    m.bone("eggs", (0, -1.0, 0.1), "pad")
    m.bone("eyes", (0, -0.9, 0.5), "mass")
    for i in range(3):
        m.bone(f"hide{i}", polar(0.5, (215, 325, 90)[i], 1.35, (0, 0.1))[:], "mass")
    rnd = random.Random(14)
    pad(m, 1.4, 8, stones=0)
    for k in range(11):
        a = 360 / 11 * k - 90
        if k == 0:
            continue
        s = rnd.uniform(0.42, 0.5)
        m.add(rock(polar(0.93, a, 0.36, (0, 0.05)), (s, s, s * rnd.uniform(0.95, 1.2)), k + 70, "b_wart" if k % 3 else "b_slate", 0.05).set(lift=rnd.uniform(-0.06, 0.06)), bone="mass")
    for k in range(7):
        a = 360 / 7 * k - 64
        s = rnd.uniform(0.4, 0.46)
        m.add(rock(polar(0.52, a, 0.92, (0, 0.1)), (s, s, s * 0.95), k + 50, "b_slate" if k % 3 else "b_wart", 0.05).set(lift=0.02), bone="mass")
    m.add(rock((0, 0.1, 1.1), (0.52, 0.5, 0.36), 31, "b_wart", 0.05), bone="mass")
    # The burrow.
    arch = [(-0.42, 0.0), (-0.46, 0.36), (-0.3, 0.68), (0, 0.8), (0.3, 0.68), (0.46, 0.36), (0.42, 0.0)]
    m.add(slab([(x * 1.32, z * 1.22) for x, z in arch], 0.5, "b_wart", 0.06).move(0, -0.72, 0.03).set(lift=-0.05), bone="mass")
    m.add(slab(arch, 0.56, "ink", 0).move(0, -0.725, 0.06), bone="mass")
    for s in (1, -1):
        m.add(eye((0.14 * s, -1.01, 0.42), (0.085, 0.055), (0, -1, 0.3)), bone="eyes")
        m.add(tusk([(0.56 * s, -0.95, 0.05), (0.62 * s, -1.05, 0.45), (0.42 * s, -1.12, 0.8), (0.1 * s, -1.12, 0.98)], 0.1, 7), bone="mass")
    # Ribs.
    m.add(twin(*[tusk([(x * 0.86, y, 0.3), (x * 1.0, y, 0.95), (x * 0.96, y * 0.9, 1.7), (x * 0.7, y * 0.8, h)], 0.15) for x, y, h in ((1.25, 0.05, 2.55), (1.0, 0.85, 2.85))]), bone="mass")
    m.add(twin(*[ring_of((1.2, 0.05, 0.86), (0.12, 0, 1), 0.185, "mane"), ring_of((0.97, 0.83, 0.86), (0.12, 0, 1), 0.185, "mane")]), bone="mass")
    # Crystals: long prisms, light at the heart.
    for x, y, h, r, lx, ly in ((0.0, 0.1, 2.15, 0.33, 0.0, 0.0), (-0.34, -0.02, 1.15, 0.21, -0.26, -0.12), (0.35, 0.02, 1.25, 0.22, 0.28, -0.1), (0.12, 0.42, 1.2, 0.21, 0.1, 0.24), (-0.22, 0.4, 0.9, 0.17, -0.24, 0.2), (0.06, -0.3, 0.72, 0.15, 0.05, -0.2)):
        b = Vector((x, y, 1.1))
        top = Vector((x + lx, y + ly, 1.1 + h))
        for ro, rr, inner, outer in ((0, r, "#36a8e8", "#123f9c"),):
            p = tube([b, b.lerp(top, 0.12), b.lerp(top, 0.68), top], [rr * 0.75, rr, rr * 0.82, 0], 6, smooth=10)
            # Each face its own tone, so that it is cut and not blown.
            faces = []
            for i, f in enumerate(p.f):
                q = Part(p.v[list(f)], [tuple(range(len(f)))])
                n = Vector(q.v[1] - q.v[0]).cross(Vector(q.v[2] - q.v[0])).normalized()
                t = 0.5 + 0.35 * n.z + 0.3 * (-0.5 * n.x - 0.5 * n.y)
                cols = ("#1d4fb8", "#2f8fe0", "#53c8f0", "#b4f2ff")
                c = cols[max(0, min(3, int(t * 4)))]
                faces.append(q.glow("#e6fdff" if t > 0.8 else "#8fe6fa", c, b, h * (0.35 if t < 0.8 else 0.5)))
            m.add(*faces, bone="ice")
    for i, a in enumerate((215, 325, 90)):   # hides
        d = polar(1, a)
        for q, l, w in ((0.0, 0.8, 0.5), (0.34, 0.66, 0.46)):
            m.add(tuft(polar(0.42 + q, a, 1.4 - q * 0.62, (0, 0.1)), d + Vector((0, 0, -0.3)), l, w + 0.1, "white", 48, (d.x * 0.4, d.y * 0.4, 1), 0.05, 0.42).team(), bone=f"hide{i}")
    for x, y, s in ((-0.86, -0.92, 0.23), (-0.62, -1.12, 0.17), (-1.06, -0.72, 0.16), (0.84, -0.95, 0.24), (1.08, -0.72, 0.17), (0.6, -1.14, 0.16), (0.98, -1.05, 0.13)):
        m.add(ell((x, y, s * 0.95), (s, s, s * 1.15), n=11, rings=8, smooth=70).glow("#fff0a0", "#e8820c", (x - 0.03, y - 0.06, s * 2.1), s * 1.6), bone="eggs")

    def idle(t):
        blink = curve(t, (0.55, 1), (0.58, 0.05), (0.61, 1))
        return {"ice": dict(s=1 + 0.012 * wave(t, 2)), "eggs": dict(s=(1, 1, 1 + 0.05 * wave(t, 3))), "eyes": dict(p=(0.05 * wave(t), 0, 0), s=(1, 1, blink)), **{f"hide{i}": (2.5 * wave(t, 2, 0.3 * i), 2.5 * wave(t, 2, 0.3 * i + 0.2), 0) for i in range(3)}}
    m.clip("idle", 5.0, idle, True)
    ruin(m, 1.15, ("ice", (18, 24, 0), 0.6), ("eyes", (0, 0, 0), 1.0), ("hide0", (20, 0, 0), 0.0), ("hide1", (20, 0, 0), 0.0), ("hide2", (-20, 0, 0), 0.0))
    m.build()


# A tall chimney of scales, one ring lapped over the next, a crooked stone spout on top, three warm mouths of pipes at its foot. The team's: every other ring.
def flue():
    m = Model("flue", "beasts")
    m.bone("mass", (0, 0, 0))
    m.bone("pad", (0, 0, 0))
    m.bone("top", (0, 0, 2.2), "mass")
    m.bone("spout", (0, 0, 2.9), "top")
    m.bone("glow", (0, -0.7, 0.3), "mass")
    m.bone("smoke", (0.24, 0, 3.42), "spout")
    for i in range(4):
        m.bone(f"ring{i}", (0, 0, 0.6 + 0.5 * i), "mass" if i < 3 else "top")
    pad(m, 0.97, 21, 0.1, stones=0)
    prof = [(0.05, 0.86), (0.6, 0.8), (1.2, 0.66), (1.8, 0.5), (2.4, 0.35), (2.95, 0.22)]
    m.add(lathe([(z, r * 0.84) for z, r in prof], 12, "b_chitin", 40, "z").set(lift=-0.15), bone="mass")
    rnd = random.Random(23)
    for i in range(9):   # scales, lowest first; the upper rings lie over the lower
        z = 0.62 + 0.285 * i
        r = 0.8 - 0.071 * i
        n = max(5, 11 - i // 2 - (i > 5))
        for k in range(n):
            a = 360 / n * (k + 0.5 * (i % 2)) - 90
            d = polar(1, a)
            l = 0.56 * rnd.uniform(0.94, 1.08)
            w = 2 * math.pi * r / n * 1.42
            t = tuft(polar(r * 0.8, a, z + 0.08), d * 0.42 + Vector((0, 0, -1)), l, w, "b_rust", -14, (d.x, d.y, 0.35), 0.06, 0.55)
            m.add(t.team() if i % 3 == 1 else t.set(lift=rnd.uniform(-0.08, 0.08)), bone=f"ring{min(3, i * 4 // 9)}")
    # The spout.
    m.add(tube([(0, 0, 2.75), (0, 0, 3.0), (0.02, 0, 3.2), (0.16, 0, 3.4), (0.36, 0, 3.46)], [0.26, 0.24, 0.2, 0.17, 0.2], 9, "b_slate", smooth=35).set(lift=0.05), bone="spout")
    m.add(ring_of((0, 0, 2.96), (0, 0, 1), 0.27, "bone").set(lift=-0.1), bone="spout")
    m.add(ell((0.4, 0, 3.465), (0.03, 0.14, 0.14), n=9, rings=5).glow("#ffd070", "#e84a0c", (0.42, 0, 3.47), 0.16), bone="spout")
    for i, (x, z, s) in enumerate(((0.44, 3.5, 0.075), (0.5, 3.56, 0.055))):
        m.add(ell((x, 0, z), (s, s, s), "b_slate", 7, 5).set(lift=0.15), bone="smoke")
    # Pipes at the foot.
    for a in (-90, -142, -38, 60, 125):
        d = polar(1, a)
        p = polar(0.6, a, 0.3)
        m.add(tube([p, p + d * 0.2, p + d * 0.31], [0.21, 0.2, 0.225], 10, "b_slate", smooth=30).set(lift=0.05), bone="mass")
        m.add(tube([p + d * 0.29, p + d * 0.335], [0.235, 0.215], 10, "bone", smooth=20), bone="mass")
        q = p + d * 0.335
        m.add(lathe([(0, 0.17), (0.012, 0.1), (0.015, 0)], 10, smooth=60).aim(d).move(*q).glow("#fff0a0", "#f0640c", q, 0.18), bone="glow")
    for a in (-116, -64, 0, 90, 180):
        m.add(tusk([polar(0.86, a, 0.02), polar(0.95, a, 0.3), polar(0.86, a, 0.62)], 0.09, 6), bone="pad")

    def idle(t):
        d = {f"ring{i}": dict(s=(1 + 0.022 * wave(t, 2, -0.12 * i), 1 + 0.022 * wave(t, 2, -0.12 * i), 1)) for i in range(4)}
        u = (t * 2) % 1
        return {**d, "spout": (0, 2 * wave(t, 2), 0), "glow": dict(s=(1 + 0.02 * wave(t, 4), 1, 1 + 0.02 * wave(t, 4))), "smoke": dict(p=(0.2 * u, 0, 0.5 * u), s=max(0.03, math.sin(math.pi * u) * 1.6))}
    fit(m, 0.985)
    m.clip("idle", 4.0, idle, True)
    ruin(m, 1.0, ("top", (10, 58, 0), 0.7), ("spout", (0, 30, 0), 0.0), ("smoke", (0, 0, 0), 1.0), ("glow", (0, 0, 0), 0.6), squash=0.45)
    m.build()


# The mouth of a worm that opens at the sky: rings of teeth round a glowing throat, two tusks, its body coiled about the hole. The team's: the lip, ring on ring.
def tunnel_worm():
    m = Model("tunnel_worm", "beasts")
    m.bone("mass", (0, 0, 0))
    m.bone("pad", (0, 0, 0))
    m.bone("neck", (0, 0.1, 0.6), "mass")
    m.bone("mouth", (0, 0.0, 1.35), "neck")
    m.bone("teeth", (0, 0.0, 1.4), "mouth")
    m.bone("throat", (0, 0.1, 1.2), "mouth")
    m.bone("tail", (1.15, -0.6, 0.25), "pad")
    pad(m, 1.4, 30, stones=0)
    d = Vector((0, -0.62, 1)).normalized()   # where the mouth looks
    base = Vector((0, 0.28, 0.1))
    # Neck in folds.
    for i in range(4):
        k = i / 3
        c = base.lerp(Vector((0, 0.16, 0.86)), k)
        r = 0.98 - 0.1 * math.sin(k * 3.14) - 0.02 * i
        ax = Vector((0, -0.62 * k, 1)).normalized()
        m.add(lathe([(-0.16, r * 0.9), (-0.08, r * 1.03), (0.06, r * 1.05), (0.17, r * 0.93), (0.22, r * 0.86)], 16, "b_flesh" if i % 2 else "b_wart", 40).aim(ax, (0, 1, 0)).move(*c).set(lift=-0.05), bone="mass" if i < 2 else "neck")
    C = Vector((0, 0.02, 1.35))
    m.add(lathe([(-0.12, 0.92), (0.0, 1.1), (0.12, 1.16), (0.2, 1.08), (0.16, 0.96), (0.02, 0.84), (-0.14, 0.62), (-0.3, 0.5)], 20, "b_flesh", 40).aim(d, (0, 1, 0)).move(*C).set(lift=-0.02), bone="mouth")
    u = Vector((1, 0, 0))
    v = d.cross(u)
    ring = lambda r, a, h: C + (u * math.cos(math.radians(a)) + v * math.sin(math.radians(a))) * r + d * h
    for k in range(14):   # the lip, in the team's colour
        a = 360 / 14 * k
        out = (ring(1, a, 0) - C).normalized()
        m.add(tuft(ring(1.0, a, 0.17), out + d * 0.25, 0.4, 0.5, "white", 78, d, 0.06, 0.42).team(), bone="mouth")
    for r, n, l, h, w in ((0.93, 15, 0.42, 0.13, 0.085), (0.66, 11, 0.3, -0.06, 0.07)):   # teeth, pointing in
        for k in range(n):
            a = 360 / n * (k + (0.5 if n == 11 else 0))
            p, q = ring(r, a, h), ring(r - l, a, h - 0.02)
            mid = ring(r - l * 0.45, a, h + 0.13)
            m.add(tube([p, mid, q], [w, w * 0.86, 0], 6, "bone", smooth=50).set(lift=-0.04), bone="teeth")
    th = lathe([(-0.2, 0.52), (-0.16, 0.3), (-0.12, 0.0)], 14, smooth=60).aim(d, (0, 1, 0)).move(*C)
    m.add(th.glow("#fff2a0", "#e2500a", C - d * 0.12, 0.5), bone="throat")
    # Tusks at the sides.
    m.add(twin(tusk([(0.95, 0.05, 0.75), (1.28, -0.05, 0.98), (1.36, -0.28, 1.4), (1.18, -0.5, 1.8)], 0.17, 8), ring_of((1.14, 0.0, 0.88), (1, -0.2, 0.7), 0.215, "mane")), bone="neck")
    # The rest of it lies round the hole.
    n = 15
    pts = []
    for i in range(n + 1):
        a = 160 + 262 * i / n
        pts.append(polar(1.13, a, 0.22))
    for i in range(n):
        a, b = pts[i], pts[i + 1]
        t = 0.29 - 0.10 * max(0, (i - 9) / 6)
        dd = (b - a).normalized()
        m.add(tube([a - dd * 0.02, a + dd * 0.05, b - dd * 0.07, b], [(t * 0.86, t * 0.8), (t, t * 0.95), (t * 0.99, t * 0.93), (t * 0.84, t * 0.78)], 10, "b_slate" if i % 3 == 2 else "b_wart", smooth=35).set(lift=0.06), bone="pad" if i < n - 3 else "tail")
        if i % 3 == 1:
            o = polar(1, 160 + 262 * (i + 0.5) / n)
            m.add(horn([(a + b) / 2 + Vector((0, 0, t * 0.8)), (a + b) / 2 + Vector((0, 0, t * 1.4)) + o * 0.03, (a + b) / 2 + Vector((0, 0, t * 1.9)) + o * 0.1], 0.07, n=6), bone="pad" if i < n - 3 else "tail")
    e = pts[-1]
    dd = (pts[-1] - pts[-2]).normalized()
    m.add(horn([e - dd * 0.06, e + dd * 0.14, e + dd * 0.27 + Vector((0, 0, 0.12))], 0.15, "bone", 8), bone="tail")

    def idle(t):
        b = wave(t, 2)
        return {"neck": (3 * wave(t), 3 * wave(t, 1, 0.25), 0), "mouth": dict(s=(1 + 0.02 * b, 1 + 0.02 * b, 1 + 0.02 * b)), "teeth": dict(r=(0, 0, 0), s=1 - 0.05 * max(0, wave(t, 2, 0.2))), "throat": dict(s=1 + 0.07 * wave(t, 4)), "tail": (0, 0, 7 * wave(t, 2, 0.1))}
    m.clip("idle", 4.8, idle, True)
    ruin(m, 0.9, ("neck", (-28, 18, 0), 0.7), ("throat", (0, 0, 0), 0.3), ("tail", (0, 0, 30), 0.0))
    m.build()


# Half worm, half whip: a ringed body in a loop on the ground, its head raised at one side, its tail high over it with a sickle of bone. The team's: bands on the tail and the crest.
def whip_worm():
    m = Model("whip_worm", "beasts")
    m.bone("mass", (0, 0, 0))
    m.bone("pad", (0, 0, 0))
    m.bone("head", (0.45, -0.45, 0.5), "mass")
    m.bone("jaw", (0.55, -0.62, 0.45), "head")
    N = 7
    path = [(-0.46, 0.32, 0.42), (-0.56, 0.3, 0.85), (-0.55, 0.26, 1.28), (-0.42, 0.2, 1.68), (-0.18, 0.1, 2.0), (0.12, -0.02, 2.2), (0.42, -0.14, 2.22)]
    up = "mass"
    for i, p in enumerate(path):
        m.bone(f"whip{i}", p, up)
        up = f"whip{i}"
    m.bone("tip", (0.72, -0.5, 1.4), "whip6")
    pad(m, 0.97, 33, 0.1, stones=7, skip=(270, 300))
    # The loop on the ground.
    loop = [polar(0.56, a, z) for a, z in ((-52, 0.42), (-8, 0.3), (32, 0.28), (70, 0.28), (108, 0.3), (146, 0.38))]
    loop = [Vector((0.42, -0.5, 0.52))] + loop[1:] + [Vector(path[0])]
    for i in range(len(loop) - 1):
        a, b = loop[i], loop[i + 1]
        for h in range(2):
            p, q = a.lerp(b, h / 2), a.lerp(b, (h + 1) / 2)
            r = 0.27 - 0.012 * i
            t = (q - p).normalized()
            s = tube([p - t * 0.03, p + t * 0.03, q - t * 0.05, q + t * 0.02], [r * 0.86, r * 1.04, r * 1.02, r * 0.84], 10, "b_slate", smooth=35)
            s.paint = lambda v, n: ("b_flesh", 0.0) if n.z < -0.05 else ("b_slate", 0.08)
            m.add(s, bone="mass")
        o = (a + b) / 2
        m.add(horn([o + Vector((0, 0, 0.2)), o + Vector((o.x * 0.1, o.y * 0.1, 0.36)), o + Vector((o.x * 0.25, o.y * 0.25, 0.46))], 0.07, n=6), bone="mass")
    # The whip.
    for i in range(N):
        a = Vector(path[i])
        b = Vector(path[i + 1]) if i < N - 1 else a + Vector((0.2, -0.1, -0.06))
        r = 0.235 - 0.021 * i
        for h in range(2):
            p, q = a.lerp(b, h / 2), a.lerp(b, (h + 1) / 2)
            t = (q - p).normalized()
            s = tube([p - t * 0.03, p + t * 0.02, q - t * 0.04, q + t * 0.02], [r * 0.84, r * 1.04, r * 1.0, r * 0.82], 9, "b_slate", smooth=35)
            m.add(s.team() if h == 0 and i % 2 == 1 else s.set(lift=0.08 if h else 0.0), bone=f"whip{i}")
        back = (Vector((-0.7, 0.35, 0.0)) if i < 3 else Vector((-0.3, 0.15, 0.9))).normalized()
        o = a.lerp(b, 0.4) + back * r * 0.8
        m.add(horn([o, o + back * 0.12, o + back * 0.24 + Vector((0, 0, 0.06))], 0.07 - 0.004 * i, n=6), bone=f"whip{i}")
    m.add(ring_of(Vector((0.6, -0.23, 2.17)), (0.8, -0.45, -0.25), 0.14, "b_flesh"), bone="whip6")
    sick = tube([(0.56, -0.21, 2.2), (0.78, -0.33, 2.08), (0.9, -0.44, 1.82), (0.86, -0.5, 1.5), (0.7, -0.5, 1.22)], [(0.1, 0.13), (0.09, 0.17), (0.07, 0.16), (0.045, 0.11), 0], 8, "bone", smooth=40)
    m.add(sick, bone="whip6")
    # Head.
    H = Vector((0.5, -0.56, 0.56))
    f = Vector((0.45, -0.8, 0.1)).normalized()
    w = f.cross(Vector((0, 0, 1))).normalized()
    at = lambda x, y, z: H + f * x + w * y + Vector((0, 0, z))
    pair = lambda pts: [at(x, s * y, z) for x, y, z in pts for s in (1, -1)]
    m.add(hull(pair(((-0.12, 0.24, -0.08), (-0.12, 0.25, 0.14), (-0.05, 0.12, 0.28), (0.18, 0.2, 0.12), (0.2, 0.2, -0.06), (0.36, 0.09, 0.05), (0.36, 0.1, -0.06), (0.14, 0.1, 0.24))), "b_slate", 0.025).set(lift=0.1), bone="head")
    m.add(hull(pair(((-0.1, 0.2, -0.08), (-0.08, 0.17, -0.22), (0.32, 0.09, -0.08), (0.28, 0.07, -0.18))), "b_flesh", 0.02), bone="jaw")
    m.add(hull(pair(((0.12, 0.09, 0.26), (-0.12, 0.13, 0.29), (0.1, 0.0, 0.33), (-0.18, 0.0, 0.38), (0.16, 0.08, 0.2), (-0.14, 0.13, 0.2))), bevel=0.016).team(), bone="head")
    for s in (1, -1):
        m.add(eye(at(0.17, 0.185 * s, 0.1), (0.07, 0.05), f + w * s * 1.2 + Vector((0, 0, 0.5))), bone="head")
        m.add(horn([at(0.3, 0.075 * s, -0.04), at(0.36, 0.09 * s, -0.12), at(0.34, 0.085 * s, -0.22)], 0.036, n=5), bone="head")
        m.add(horn([at(-0.02, 0.2 * s, 0.18), at(-0.14, 0.31 * s, 0.27), at(-0.28, 0.35 * s, 0.32)], 0.055, n=6), bone="head")

    def sway(t, a, turns=1):
        return {f"whip{i}": (a * wave(t, turns, -0.09 * i), a * wave(t, turns, 0.25 - 0.09 * i), 0) for i in range(N)}

    def idle(t):
        d = sway(t, 2.6)
        d.update({"head": (0, 3 * wave(t, 1, 0.2), 9 * wave(t, 1, 0.4)), "jaw": (4 + 4 * wave(t, 2), 0, 0)})
        return d

    def attack(t):   # draws back, cracks right over, down to the ground before it
        d = {}
        for i in range(N):
            s = 0.018 * i
            k = curve(t, (0, 0), (0.16 + s, -1), (0.3 + s, 1.0), (0.42 + s, 0.8), (0.9, 0), (1, 0))
            d[f"whip{i}"] = (10 * k + 3 * max(0, k), (13 if i < 4 else 7) * k, 0)
        k = curve(t, (0, 0), (0.16, 1), (0.4, 1), (0.8, 0))
        d.update({"head": (6 * k, -6 * k, 0), "jaw": (24 * k, 0, 0)})
        return d
    def rise(t):   # it unrolls out of the ground
        k = 1 - curve(t, (0.1, 0), (0.85, 1))
        g = 1 - curve(t, (0, 0), (0.5, 1))
        return {**{f"whip{i}": ((14 - 3 * i) * k, (22 - 2 * i) * k, 0) for i in range(N)}, "mass": dict(p=(0, 0, -0.75 * g)), "head": (24 * k, 0, 0), "jaw": (26 * math.sin(math.pi * t), 0, 0)}
    # data/units.json gives it the prefix of a second form, though it has only one.
    m.clip("set", 1.2, rise)
    for pre in ("", "s_"):
        m.clip(pre + "idle", 3.6, idle, True)
        m.clip(pre + "attack", 0.9, attack, hit=0.27)

    def death(t):
        k = curve(t, (0, 0), (0.7, 1)) ** 1.4
        g = curve(t, (0.5, 0), (1, 1))
        return {**{f"whip{i}": ((14 - 3 * i) * k, (22 - 2 * i) * k, 0) for i in range(N)}, "mass": dict(p=(0, 0, -0.55 * g), s=(1, 1, 1 - 0.3 * g)), "head": (30 * k, 0, 10 * k), "jaw": (30 * k, 0, 0)}
    m.clip("death", 1.5, death)
    m.build()


# A hump of scales grown round a steel drum: the drum turns in front, on top the scales stand open and a sheaf of darts points at the sky. The team's: the open scales.
def drill_nest():
    m = Model("drill_nest", "beasts")
    m.bone("mass", (0, 0, 0))
    m.bone("pad", (0, 0, 0))
    m.bone("drum", (0, -0.62, 0.62), "mass")
    m.bone("lids", (0, 0.15, 1.35), "mass")
    m.bone("darts", (0, 0.12, 1.2), "mass")
    m.bone("heart", (0, -0.95, 0.62), "drum")
    m.bone("tip", (0, 0.05, 2.15), "darts")
    pad(m, 0.97, 41, 0.1, stones=0)
    m.add(lathe([(0.05, 0.84), (0.5, 0.8), (0.95, 0.66), (1.25, 0.48), (1.3, 0.36), (1.1, 0.3), (1.1, 0)], 14, "b_chitin", 40, "z").move(0, 0.1, 0), bone="mass")
    rnd = random.Random(43)
    for i, (z, r, n, l) in enumerate(((0.55, 0.78, 9, 0.62), (0.88, 0.7, 9, 0.6), (1.18, 0.55, 8, 0.52))):
        for k in range(n):
            a = 360 / n * (k + 0.5 * (i % 2)) + 90
            q = abs((a - 270 + 180) % 360 - 180)
            if q < (50, 38, 14)[i]:
                continue
            d = polar(1, a)
            t = tuft(polar(r * 0.84, a, z + 0.12, (0, 0.1)), d * 0.5 + Vector((0, 0, -1)), l * rnd.uniform(0.95, 1.06), 2 * math.pi * r / n * 1.45, "b_rust", -10, (d.x, d.y, 0.4), 0.065, 0.55)
            m.add(t.set(lift=rnd.uniform(-0.08, 0.08)), bone="mass")
    # The drum: rings of steel with a blade wheel, light at the hub.
    f = Vector((0, -1, 0.42)).normalized()
    c = Vector((0, -0.58, 0.62))
    m.add(lathe([(-0.2, 0.58), (0.16, 0.6), (0.24, 0.56), (0.24, 0.45), (0.14, 0.42), (0.14, 0)], 14, "mech_dark", 25).bevel(0.018).aim(f).move(*c), bone="mass")
    for k in range(8):
        a = math.radians(45 * k)

        pts = []
        for r, da, x in ((0.12, -0.3, 0.16), (0.12, 0.5, 0.16), (0.41, 0.12, 0.17), (0.4, 0.62, 0.17), (0.38, 0.5, 0.26), (0.14, 0.1, 0.24)):
            pts.append((x, r * math.cos(a + da), r * math.sin(a + da)))
        m.add(hull(pts, "mech_pale", 0.012).aim(f).move(*c), bone="drum")
    m.add(lathe([(0.14, 0.15), (0.25, 0.14), (0.28, 0.1)], 8, "gold", 25).aim(f).move(*c), bone="drum")
    m.add(lathe([(0.27, 0.1), (0.31, 0.06), (0.32, 0)], 8, smooth=60).aim(f).move(*c).glow("#fff8c0", "#ff9a1e", c + f * 0.32, 0.11), bone="heart")
    # Scales that stand open, and the darts.
    for k in range(7):
        a = 360 / 7 * k + 90
        d = polar(1, a)
        m.add(tuft(polar(0.36, a, 1.24, (0, 0.1)), d * 0.85 + Vector((0, 0, 0.75)), 0.6, 0.42, "white", 42, (-d.x, -d.y, 0.9), 0.06, 0.5).team(), bone="lids")
    for x, y, h in [(0.0, 0.1, 2.12)] + [(0.17 * math.cos(math.radians(a)), 0.1 + 0.17 * math.sin(math.radians(a)), 1.92) for a in range(30, 390, 60)]:
        o = Vector((x * 1.5, 0.1 + (y - 0.1) * 1.5, h))
        b = Vector((x, y, 1.0))
        m.add(tube([b, b.lerp(o, 0.62), b.lerp(o, 0.68), o], [0.055, 0.055, 0.085, 0], 6, "bone", smooth=40), bone="darts")
        m.add(tube([b.lerp(o, 0.5), b.lerp(o, 0.6)], [0.07, 0.07], 6, "mane", smooth=20), bone="darts")
    m.add(lathe([(1.12, 0.33), (1.16, 0.0)], 12, axis="z", smooth=60).move(0, 0.1, 0).glow("#ffd060", "#c03a08", (0, 0.1, 1.16), 0.34), bone="darts")
    # Struts of steel at the sides, bone claws at the foot.
    m.add(twin(hull([(0.62, -0.62, 0.02), (0.85, -0.55, 0.02), (0.66, -0.36, 0.02), (0.88, -0.3, 0.02), (0.62, -0.55, 0.72), (0.74, -0.42, 0.78), (0.6, -0.38, 0.72)], "mech_dark", 0.03).set(lift=0.05)), bone="mass")
    m.add(twin(tusk([(0.5, -0.86, 0.02), (0.56, -0.95, 0.24), (0.42, -0.97, 0.46)], 0.07, 6), tusk([(0.9, 0.1, 0.02), (0.98, 0.1, 0.28), (0.88, 0.1, 0.55)], 0.08, 6)), bone="pad")

    def turn(a):   # about the drum's own axis
        q = Matrix.Rotation(math.radians(a), 3, f).to_euler()
        return tuple(math.degrees(x) for x in q)

    def idle(t):
        return {"drum": turn(360 * t), "heart": dict(s=1 + 0.08 * wave(t, 4)), "lids": dict(s=(1 + 0.03 * wave(t, 2), 1 + 0.03 * wave(t, 2), 1)), "darts": dict(p=(0, 0, 0.02 * wave(t, 2, 0.2)))}

    def attack(t):
        k = curve(t, (0, 0), (0.1, 1), (0.3, 0.6), (0.45, -1), (1, 0))
        up, lo = max(0, k), max(0, -k)
        return {"drum": turn(360 * t), "darts": dict(p=(0, 0, 0.34 * up - 0.28 * lo), s=(1, 1, 1 - 0.3 * lo)), "lids": dict(s=(1 + 0.18 * up, 1 + 0.18 * up, 1 - 0.1 * up)), "mass": dict(s=(1 + 0.03 * up, 1 + 0.03 * up, 1 - 0.05 * up))}
    fit(m, 0.965)
    m.clip("idle", 4.0, idle, True)
    m.clip("attack", 0.6, attack, hit=0.05)
    ruin(m, 0.75, ("drum", (0, 0, 0), 0.2), ("lids", (12, 10, 0), 0.2), ("darts", (0, 24, 0), 0.4))
    m.build()


UNITS = (warren, flue, tunnel_worm, whip_worm, drill_nest)
