"""What the foes with a name share (data/missions/bosses.json). They are built at the size of a man and made large at the end (`zoom`), so that
every measure of the kit holds. They are nobody's: their cloth is painted, nothing takes an owner's colour."""
from blight_brush import *
from model import *


def linen(base="#8d7d63", dark="#54463b", light="#b7a888", wide=0.10, along=0, stain=None):
    """Old cloth in broad folds: three tones, night in the folds. stain: (colour, f(c) 0 to 1)."""
    def f(c):
        x = c.P[:, 1] if along == 0 else c.P[:, 0] if along == 1 else c.P[:, 2]
        k = np.sin(x / wide + 2.2 * noise(c.P, 0.45, 1, 31) * 3 + 0.8 * c.P[:, 2])
        a = mix(tile(c, dark), tile(c, base), step(-0.75, -0.35, k))
        a = mix(a, tile(c, light), step(0.55, 0.85, k) * 0.75)
        a = a * (0.90 + 0.22 * c.noise(0.5, 2, 6))[:, None]
        if stain is not None:
            a = mix(a, tile(c, stain[0]), stain[1](c))
        return plain(c, a, 0.95, edge=light, edgy=0.35)
    return f


def hemp(col="#7c6648", dark="#43342a", turns=34.0, sally=None):
    """Rope, twisted. sally: (from, to, colour): the woollen grip of a bell rope, in cells along it."""
    def f(c):
        s = np.arctan2(c.q[:, 2], c.q[:, 1]) * 2 + c.q[:, 0] * turns
        a = mix(tile(c, dark), tile(c, col), step(-0.55, -0.10, np.sin(s)))
        if sally is not None:
            x = c.q[:, 0]
            k = step(sally[0], sally[0] + 0.01, x) * step(sally[1] + 0.01, sally[1], x)
            band = step(-0.05, 0.05, np.sin(c.q[:, 0] * 30 + np.arctan2(c.q[:, 2], c.q[:, 1])))
            a = mix(a, mix(tile(c, sally[2]), tile(c, "#cdbf9f"), band), k)
        return plain(c, a, 0.95, edge="#c8b084", edgy=0.4)
    return f


def leathery(base="#40363a", dark="#241d2a", pale="#665650", sick=()):
    """Skin the sun has dried: hard planes over sinew, violet where the growth goes in."""
    def f(c):
        n = c.noise(0.42, 2, 12)
        a = mix(tile(c, dark), tile(c, base), step(0.28, 0.50, n + 0.25 * c.N[:, 2]))
        a = mix(a, tile(c, pale), step(0.58, 0.80, n * 0.7 + 0.42 * c.N[:, 2]) * 0.8)
        cord = np.abs(np.sin(c.P[:, 2] * 15 + 7 * noise(c.P, 0.35, 1, 14) + 5 * c.P[:, 0]))
        a = mix(a, tile(c, dark), step(0.16, 0.04, cord) * 0.55)
        for at, r in sick:
            k = step(r, r * 0.45, np.linalg.norm(c.P - V(*at), axis=1) + 0.25 * r * (c.noise(0.15, 2, 21) - 0.5))
            a = mix(a, tile(c, "#4b2a7a"), k * 0.85)
        return plain(c, a, 0.8, edge=pale, edgy=0.5)
    return f


def fist(c, bone, at, beam, r=0.16, side=-1):
    """Closed round a pole at `at` that runs along `beam`."""
    s = norm(np.cross(beam, V(0, 0, 1))) * -side
    u = np.cross(s, beam) * -side
    for x in (-0.60, -0.20, 0.20, 0.60):
        ring = [at + beam * x * r * 1.5 + (s * math.cos(a) + u * math.sin(a)) * r * 1.02 for a in np.radians((70, 20, -30, -80, -130))]
        c.tube(ring, [r * 0.46, r * 0.49, r * 0.46, r * 0.42, r * 0.32], bone, 0.016, fine=10)
    ring = [at + beam * r * (0.2 + 0.45 * i) + (s * math.cos(a) + u * math.sin(a)) * r * 1.05 for i, a in enumerate(np.radians((110, 150, 200, 240)))]
    c.tube(ring, [r * 0.52, r * 0.48, r * 0.42, r * 0.32], bone, 0.02, fine=8)


def put_out(m, *names):
    """Keeps bones out of sight in every clip that does not show them itself."""
    clip = m.clip

    def made(name, seconds, fn, loop=False, after=None, **info):
        def f(p, t):
            for b in names:
                p.size(b, 0.001)
            fn(p, t)
        clip(name, seconds, f, loop, after, **info)
    m.clip = made


def bones_of(m, j, chest=(-0.05, 0, 1.5), hips=(-0.05, 0, 1.2)):
    """The skeleton of whoever goes on two legs, the names that Rig of blight_moves.py knows. j: HIP, KNEE, ANKLE, SH, EL, WR of the left."""
    b = m.bone
    b("hips", hips)
    b("chest", chest, "hips")
    for n, k, up in (("arm.L", "SH", "chest"), ("fore.L", "EL", "arm.L"), ("hand.L", "WR", "fore.L"), ("thigh.L", "HIP", "hips"), ("shin.L", "KNEE", "thigh.L"), ("foot.L", "ANKLE", "shin.L")):
        b(n, tuple(j[k]), up)
