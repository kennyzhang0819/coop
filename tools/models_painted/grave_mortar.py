"""The Grave Mortar: somebody had himself buried with his feet to the enemy. His coffin stands aslant out of the open grave, hung between two
headstones, its end knocked out, and throws whoever lies in it. Drawn back into the grave first, where one sees it go. Stones and coffin turn
(bone `head`); the owner's colour is the pall over the lid."""
from fort_bits import *

UP = 55.0                                     # how steep it stands
PIV = V(-0.10, 0, 0.92)                       # where it hangs
BACK, FRONT = -1.05, 1.38                     # its two ends along itself, from there
# half its width along itself: narrow at the feet, widest at the shoulder, which is near its mouth
OUT = [(BACK, 0.27), (0.78, 0.50), (FRONT, 0.35)]
DEEP = 0.27


def along(x, y, z):
    """A place of the lying coffin, as it stands."""
    a = math.radians(UP)
    return PIV + V(x * math.cos(a) - z * math.sin(a), y, x * math.sin(a) + z * math.cos(a))


def stands(p):
    return p.rot("y", -UP).move(*PIV)


def coffin_wood(c):
    n = noise(c.q * (0.25, 1, 1), 0.10, 2, 3)
    d = plain(c, mix(tile(c, "#38262a"), tile(c, "#6a4740"), step(0.28, 0.68, n)), 0.7, edge="#b18a72", edgy=0.8)
    return d


def coffin():
    out = []
    w = lambda x: np.interp(x, [o[0] for o in OUT], [o[1] for o in OUT])

    def board(x0, x1, s):
        """A side, from one end to the other, with its thickness inwards."""
        v = [(x, s * (w(x) - k), z) for x in (x0, x1) for k in (0, 0.055) for z in (-DEEP, DEEP)]
        return block(v, 0.012, coffin_wood)
    for s in (1, -1):
        out += [board(BACK, 0.78, s).on("slide"), board(0.78, FRONT, s).on("slide")]
    hexa = [(BACK, -0.27), (0.78, -0.50), (FRONT, -0.35), (FRONT, 0.35), (0.78, 0.50), (BACK, 0.27)]
    out.append(block([(x, y, z) for x, y in hexa for z in (-DEEP - 0.05, -DEEP + 0.01)], 0.012, coffin_wood).on("slide"))
    out.append(block([(BACK + k, y, z) for k in (0, 0.06) for y in (-0.27, 0.27) for z in (-DEEP, DEEP)], 0.012, coffin_wood).on("slide"))
    # the lid, a little too large, with a rim
    lid = [block([(x, y * 1.07, z) for x, y in hexa for z in (DEEP, DEEP + 0.065)], 0.014, coffin_wood),
           block([(x * 0.80 + 0.02, y * 0.66, z) for x, y in hexa for z in (DEEP + 0.05, DEEP + 0.115)], 0.016, coffin_wood)]
    lid.append(box(0.78, 0.085, 0.05, 0.010, brass()).move(0.44, 0, DEEP + 0.13))
    lid.append(box(0.085, 0.36, 0.05, 0.010, brass()).move(0.60, 0, DEEP + 0.13))
    out += [p.on("lid") for p in lid]

    def pall(u, v):                           # over its lower half, hanging down both sides
        a = (u - 0.5) * 2
        x = -0.78 + 0.62 * v + 0.03 * np.sin(a * 6)
        half = np.interp(x, [o[0] for o in OUT], [o[1] for o in OUT]) * 1.10
        flat = np.minimum(np.abs(a) / 0.58, 1)
        down = np.maximum(np.abs(a) - 0.58, 0) / 0.42
        return np.stack([x, np.sign(a) * (half * flat + 0.03 * down + 0.02), DEEP + 0.135 - 0.03 * flat - 0.40 * down - 0.05 * down * np.abs(np.sin(v * 9))], -1)
    fringe = lambda c: step(0.45, 0.47, np.abs(c.q[:, 0] / max(np.abs(c.q[:, 0]).max() * 2, 1e-6)))
    out.append(sheet(pall, (10, 4), (80, 40), 0.022, dyed(hem=fringe)).on("lid").set(name="pall", dens=0.9))
    for s in (1, -1):                         # handles
        for x in (-0.55, 0.28):
            y = float(w(x)) + 0.02
            out.append(limb([(x - 0.13, s * y, 0.0), (x - 0.11, s * (y + 0.085), -0.05), (x + 0.11, s * (y + 0.085), -0.05), (x + 0.13, s * y, 0.0)], [0.026] * 4, (5, 5), (14, 40), brass(), up=(0, 0, 1)).on("slide").set(name="handle", dens=0.6))
    # the dark in it, and the light at the bottom of the dark
    glow = lambda c: dict(ember("#fff0ff", "#8a35ee", 1.0, by=lambda c_: step(0.34, 0.04, np.hypot(c_.q[:, 1], c_.q[:, 2])))(c))
    out.append(block([(k, y, z) for k in (0.48, 0.52) for y in (-0.36, 0.36) for z in (-DEEP + 0.01, DEEP - 0.01)], 0.0, glow, cut=0).on("slide").set(name="light", ghost=True))
    return [stands(p).set(dens=p.dens if p.name in ("pall", "handle") else 0.85, name=p.name or "board") for p in out]


def carriage():
    out = [mound(1.42, "ground", 0.16, hollow=0.62, tris=300)]
    out.append(lathe([(0.0, 0.0), (0.0, 0.98), (0.03, 0.98), (0.03, 0.0)], 12, 40, lambda c: plain(c, mix(tile(c, "#120c16"), tile(c, "#2c2029"), step(0.5, 0.95, np.hypot(c.P[:, 0], c.P[:, 1]))), 1.0, edgy=0.0), 0.0, "z").on("ground").set(name="pit", dens=0.3))
    for s in (1, -1):                         # two stones hold it, their faces outwards
        p = headstone(0.40, 1.22, "round", 0.17).rot("z", 0 if s < 0 else 180)
        out.append(p.move(PIV[0], s * 0.68, 0.06).on("head").set(dens=0.9))
    out.append(limb([PIV + (0, -0.84, 0), PIV + (0, 0.84, 0)], [0.075, 0.075], (7, 2), (26, 40), iron(rusty=0.5), up=(1, 0, 0)).on("head").set(name="axle", dens=0.6))
    # what was dug out, the spade it was dug with, and whose turn it is next
    for i, (a, r, z, k, yaw) in enumerate(((205, 1.06, 0.26, 0.20, -60), (226, 1.10, 0.25, 0.185, -110), (216, 0.98, 0.52, 0.18, -80))):
        q = math.radians(a)
        out.append(skull((r * math.cos(q), r * math.sin(q), z), k, yaw, 0, 8 * (i - 1)).on("ground"))
    o = V(0.98, 0.78, 0.10)
    out.append(limb([o, o + (0.04, 0.05, 0.50), o + (0.10, 0.11, 1.02)], [0.036, 0.032, 0.034], (5, 3), (18, 50), beam, up=(1, 0, 0)).on("spade").set(name="haft", dens=0.6))
    out.append(limb([o + (0.02, 0.0, 1.04), o + (0.19, 0.22, 1.05)], [0.036, 0.036], (5, 2), (16, 24), beam).on("spade").set(name="grip", dens=0.6))
    out.append(slab([(-0.13, 0.28), (0.13, 0.28), (0.13, 0.02), (0.0, -0.12), (-0.13, 0.02)], 0.03, 0.006, iron(col="#62656f", rusty=0.5)).rot("z", 50).move(*(o + (0, 0, 0.08))).on("spade").set(name="blade", dens=0.7))
    return out


def grave_mortar(textures=True):
    m = Model("grave_mortar", "blight", size=512)
    b = m.bone
    b("ground", (0, 0, 0))
    b("spade", (0.98, 0.78, 0.10), "ground")
    b("head", (0, 0, 0))
    b("barrel", tuple(PIV), "head")
    b("slide", tuple(PIV), "barrel")
    b("lid", tuple(along(BACK, 0, DEEP)), "slide")
    b("shell", tuple(along(1.12, 0, -0.02)), "slide")
    b("tip", tuple(along(FRONT, 0, 0)), "slide")
    b("rock0", tuple(along(FRONT, 0, 0)), "slide")
    m.add(carriage(), coffin())
    m.add(skull(along(1.16, 0, -0.03), 0.255, 0, -UP + 32).on("shell").set(ghost=True, alone=True))
    clips(m)
    m.build(textures)
    return m


def clips(m):
    AX = Vector((math.cos(math.radians(UP)), 0, math.sin(math.radians(UP))))

    def slid(p, k):
        """So far along itself."""
        p.move("slide", *(AX * k))

    def idle(p, t):
        """It breathes: the lid lifts a finger, and the next one looks out."""
        b = 0.5 - 0.5 * math.cos(4 * math.pi * t)
        knock = sum(ease(t, (a - 0.01, 0), (a, 1, "out"), (a + 0.025, 0)) for a in (0.70, 0.745, 0.79))
        p.turn("lid", y=-1.5 * b - 6 * knock)
        p.turn("barrel", y=0.8 * wave(t, 1))
        out = ease(t, (0.12, 0), (0.25, 1), (0.52, 1), (0.60, 0))
        p.move("shell", *(AX * 0.16 * out)).turn("shell", z=24 * ease(t, (0.28, 0), (0.34, 1), (0.42, -1), (0.50, 0)), x=6 * out)
        p.turn("spade", x=0.8 * wave(t, 1, 0.3))

    def throws(p, s):
        """Down into the grave, a moment of quiet, out with it at 0.6, back with a rattle."""
        k = ease(s, (0, 0), (0.34, -0.72, "out"), (0.52, -0.80), (0.60, 0.30, "in"), (0.72, 0.16), (1.30, 0, "out"))
        slid(p, k)
        j = settle(s, 0.60, 1, 4, 7) if s > 0.60 else 0
        p.turn("barrel", y=-7 * ease(s, (0.05, 0), (0.45, 1), (0.58, 1), (0.64, 0)) + 7 * ease(s, (0.58, 0), (0.64, 1, "out"), (1.1, 0)) - 2 * j)
        shake = ease(s, (0.34, 0), (0.50, 1), (0.58, 0))
        p.turn("head", x=1.6 * shake * math.sin(s * 75), y=-3 * ease(s, (0.57, 0), (0.64, 1, "out"), (1.0, 0)))
        p.turn("lid", y=-17 * ease(s, (0.56, 0), (0.64, 1, "out"), (0.92, 0, "in")) - 8 * ease(s, (0.92, 0), (0.98, 1, "out"), (1.06, 0, "in")))
        # the next one moves up once it is quiet
        gone = s > 0.60
        p.size("shell", 0.001 if gone and s < 1.25 else 1.0)
        p.move("shell", *(AX * (-0.55 + 0.55 * ease(s, (1.25, 0), (1.70, 1, "out")) if s >= 1.25 else -0.15 * ease(s, (0.1, 0), (0.4, 1), (0.60, 1)))))
        p.turn("spade", x=5 * (settle(s, 0.60, 1, 3, 5) if s > 0.60 else 0))

    def attack(p, t):
        throws(p, t * 1.8)

    def act0(p, t):
        """As the sim tells it (`siege`): the circle shows at 0, it throws at 0.6, the skull lands at 2.0."""
        throws(p, t * 2.4)

    def death(p, t):
        """Loaded once more, but the lid is shut: it goes off inside."""
        s = t * 2.2
        slid(p, ease(s, (0, 0), (0.40, -0.55, "out"), (0.55, -0.55), (0.70, -0.15, "in"), (1.35, -0.75, "in")))
        over = ease(s, (0.60, 0), (1.25, 1, "in"))
        p.turn("barrel", y=6 * ease(s, (0, 0), (0.4, 1)) + 34 * over + 3 * (settle(s, 1.25, 1, 4, 6) if s > 1.25 else 0), x=10 * over)
        p.turn("head", z=9 * over, x=7 * over, y=8 * over).move("head", 0, 0, -0.22 * over)
        rest = p.rest("lid")
        if s > 0.55:
            fly(p, "lid", s, 0.55, tuple(rest), (-0.35, -0.9, 3.0), (50, -130, 30), 0.20)
        p.size("shell", ease(s, (0.5, 1), (0.56, 0.001)))
        p.turn("spade", x=70 * ease(s, (0.7, 0), (1.3, 1, "in")), z=10 * over)

    def rise(p, t):
        breaks(p, t, "ground")
        climbs(p, t, "head", 1.9, 1, 0.30)
        k = ease(t, (0.55, 0), (0.95, 1, "out"))
        slid(p, -0.9 * (1 - k))
        p.turn("barrel", y=30 * (1 - k))
        p.size("shell", ease(t, (0.9, 0.001), (1, 1)))
    m.clip("idle", 7.0, idle, True)
    m.clip("attack", 1.8, attack, False, hit=0.6)
    m.clip("act0", 2.4, act0, False, hit=2.0, throws=0.6, what="skull")
    m.clip("rise", 2.4, rise, False)
    m.clip("death", 2.2, death, False)
