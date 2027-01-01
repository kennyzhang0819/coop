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


UNITS = (warren)
