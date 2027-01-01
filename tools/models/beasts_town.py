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


UNITS = (warren)
