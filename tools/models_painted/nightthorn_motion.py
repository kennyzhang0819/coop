"""How the Nightthorn moves: he hangs in the air like a lantern and never quite touches the ground; the bell of petals opens and
closes as he breathes; a stroke begins far behind him, and the whole flower turns with it. He goes into the dark as a closed bud
and comes out of it opening."""
import math

from mathutils import Matrix, Vector

from model import ease, hang, settle, tear, wave
from plants_moves import reach

SIDES = ((1, "L"), (-1, "R"))


def turn(x=0, y=0, z=0):
    r = lambda a, d: Matrix.Rotation(math.radians(d), 3, a)
    return r("Z", z) @ r("Y", y) @ r("X", x)


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}
    N = sum(b.startswith("skirtb") for b in m.bones)
    out = []
    for k in range(N):
        d = rest[f"skirtb{k}"] - rest[f"skirt{k}"]
        out.append(Vector((d.x, d.y, 0)).normalized())
    HOLD, FREE = rest["blade"], rest["hand.L"]

    def trail(loop, wind=(0, 0, 0), bell=True, loose=1.0):
        def after(poses, seconds):
            if bell:
                hang(poses, seconds, [(f"skirt{k}", rest[f"skirtb{k}"]) for k in range(N)], loop, stiff=150 / loose, damp=8, weight=0, wind=wind, limit=50)
                hang(poses, seconds, [(f"skirtb{k}", rest[f"skirtb{k}"] + out[k] * 0.12 + Vector((0, 0, -0.28))) for k in range(N)], loop, stiff=80 / loose, damp=6, weight=1, wind=wind, limit=60)
            hang(poses, seconds, [(f"root{i}", rest[f"root{i}"] + Vector((-0.07, 0, -0.5))) for i in range(3)], loop, stiff=55, damp=5, weight=3, wind=wind, limit=70)
            hang(poses, seconds, [(f"scarf{k}", rest[f"scarfb{k}"]) for k in range(2)], loop, stiff=130, damp=7, weight=0, wind=wind, limit=60)
            hang(poses, seconds, [(f"scarfb{k}", rest[f"scarfb{k}"] + Vector((-0.28, q * 0.08, -0.26))) for k, q in ((0, 1), (1, -1))], loop, stiff=60, damp=5, weight=1, wind=wind, limit=70)
            hang(poses, seconds, [("hood", rest["hood"] + Vector((0.26, 0, -0.09)))], loop, stiff=330, damp=9, weight=0, limit=18)
        return after

    def hand(p, s, at, pole=None):
        q = 1 if s == "L" else -1
        R, P = p.world("chest")
        t = P + R @ (Vector(at) - rest["chest"])
        reach(p, f"arm.{s}", f"fore.{s}", f"hand.{s}", t, R @ Vector(pole or (-0.5, q * 1.0, 0.15)))

    def hold(p, at=HOLD, x=0, y=0, z=0):
        """The scythe and the arm it grew from, in the breast's frame."""
        at = Vector(at)
        p.move("blade", *(at - HOLD))
        p.turn("blade", x=x, y=y, z=z)
        hand(p, "R", at)

    def bell(p, deg, lag=lambda k: 0.0, back=0.0):
        """Opens (+) or closes (-) the petals; back: those behind more."""
        for k in range(N):
            d = out[k]
            a = deg + lag(k) + back * max(-d.x, 0)
            p.r[f"skirt{k}"] = Matrix.Rotation(math.radians(-a), 3, Vector((d.y, -d.x, 0)) * -1) @ p.r[f"skirt{k}"]

    def hover(p, t, n=1, far=1.0):
        b = wave(t, n)
        p.move("hips", 0.012 * far * wave(t, n, 0.25), 0.02 * far * wave(t, 1, 0.1), 0.05 + 0.035 * far * b)

    def idle(p, t):
        hover(p, t, 2)
        look = ease(t, (0.04, 0), (0.12, 30), (0.28, 30), (0.38, -30), (0.52, -30), (0.62, 0))
        # once he draws the edge along his claw
        whet = ease(t, (0.62, 0), (0.70, 1), (0.84, 1), (0.92, 0))
        slide = ease(t, (0.70, 0), (0.82, 1))
        p.turn("hips", x=2.5 * wave(t, 1, 0.1), y=2 * wave(t, 2, 0.25))
        p.turn("chest", z=look * 0.2 + 10 * whet, y=3 + 1.5 * wave(t, 2, 0.1) + 5 * whet)
        p.turn("head", z=look * 0.7 - 14 * whet, y=2 * wave(t, 2, 0.3) + 12 * whet, x=look * 0.12)
        bell(p, 3 + 7 * wave(t, 2, -0.12), lambda k: 3 * wave(t, 2, k / N))
        hold(p, HOLD + Vector((-0.02, 0.10 * whet, 0.015 * wave(t, 2, 0.1) + 0.08 * whet)), z=3 * wave(t, 1, 0.3) + 16 * whet, x=-18 * whet)
        hand(p, "L", FREE + Vector((0.01 + 0.20 * whet, 0.01 * wave(t, 2) - (0.20 + 0.16 * slide) * whet, 0.02 * wave(t, 2, 0.2) + 0.15 * whet)))

    def walk(p, t):
        """He leans into it and glides in long breaths, scythe behind, everything streaming."""
        b = wave(t, 1)
        p.move("hips", 0.03 * wave(t, 1, 0.2), 0.02 * wave(t, 1, 0.1), 0.05 + 0.035 * b)
        p.turn("hips", y=24 + 4 * wave(t, 1, -0.2), x=3 * wave(t, 1, 0.1))
        p.turn("chest", y=10 - 3 * wave(t, 1, -0.3), z=-16)
        p.turn("head", y=-26, z=15)
        bell(p, -4 + 9 * wave(t, 1, -0.15), back=14)
        hold(p, HOLD + Vector((-0.18, -0.03, 0.02 + 0.02 * b)), z=-64 + 5 * wave(t, 1, 0.1), x=10, y=-20)
        hand(p, "L", FREE + Vector((0.02, -0.06, -0.06 + 0.03 * wave(t, 1, 0.3))))

    HIT = 0.26

    def attack(p, t):
        s = t * 1.12
        wind = ease(s, (0, 0), (0.17, 1), (0.21, 1), (HIT, 0, "in"))
        cut = ease(s, (0.20, 0), (HIT + 0.07, 1, "line"), (HIT + 0.22, 1.18, "out"), (0.60, 1.05), (1.05, 0))
        rise = ease(s, (0, 0), (0.18, 1), (HIT + 0.04, -0.7, "in"), (0.60, -0.3), (1.0, 0))
        p.move("hips", -0.10 * wind + 0.20 * min(cut, 1) * ease(s, (0.55, 1), (0.95, 0)), 0, 0.05 + 0.08 * rise)
        p.turn("hips", z=-26 * wind + 34 * cut, y=-6 * wind + 9 * min(cut, 1))
        p.turn("chest", z=-46 * wind + 52 * cut, y=-9 * wind + 12 * min(cut, 1), x=10 * wind - 7 * cut)
        p.turn("head", z=52 * wind - 66 * cut, y=3 * wind)
        bell(p, 34 * ease(s, (0.18, 0), (0.34, 1, "out"), (0.60, 0.5), (1.0, 0)) - 8 * wind, lambda k: 5 * math.sin(s * 9 + k))
        # from high behind him, flat through the enemy, and out to the other side
        hold(p, HOLD + Vector((-0.24 * wind + 0.14 * cut, -0.06 * wind + 0.30 * cut, 0.28 * wind - 0.05 * cut)), z=-78 * wind + 58 * cut, x=-34 * wind + 8 * cut, y=-14 * wind)
        hand(p, "L", FREE + Vector((0.06 * wind - 0.24 * cut, 0.04 * cut, 0.14 * wind - 0.02 * cut)))

    def blink_dark(p, t):
        """Out of the dark: a bud, closed round its light, that bursts open where he stands now."""
        s = t * 0.75
        open_ = ease(s, (0.06, 0), (0.24, 1.25, "out"), (0.42, 0.9), (0.60, 1))
        p.move("hips", 0, 0, 0.05 - 0.26 * (1 - min(open_, 1)) + 0.09 * math.sin(math.pi * min(s / 0.5, 1)))
        p.turn("hips", z=-200 * (1 - ease(s, (0, 0), (0.42, 1, "out"))))
        p.turn("chest", y=34 * (1 - min(open_, 1)))
        p.turn("head", y=26 * (1 - min(open_, 1)))
        bell(p, -20 * (1 - min(open_, 1)) + 44 * max(open_ - 1, 0) * 4 * 0.8)
        k = 0.55 + 0.45 * ease(s, (0, 0), (0.16, 1, "out"))
        p.size("hips", (k, k, 1 + 0.5 * (1 - k)))
        hold(p, HOLD + Vector((-0.10 * (1 - open_), 0.28 * (1 - open_), 0.10 * (1 - open_))), z=60 * (1 - open_), x=-40 * (1 - open_))
        hand(p, "L", FREE + Vector((-0.12 * (1 - open_), -0.28 * (1 - open_), 0.14 * (1 - open_))))

    def grow(p, t):
        """A black bud on a root; it turns, lifts from the ground, and opens petal by petal; last the face."""
        rise = ease(t, (0.18, 0), (0.60, 0.9), (0.74, 1.08), (0.86, 1))
        open_ = ease(t, (0.45, 0), (0.76, 1.15), (0.88, 1))
        arm = ease(t, (0.56, 0), (0.80, 1.08), (0.90, 1))
        p.move("hips", 0, 0, 0.05 - 0.38 * (1 - rise))
        p.turn("hips", z=-240 * (1 - ease(t, (0.10, 0), (0.82, 1))))
        p.turn("chest", y=58 * (1 - open_))
        p.turn("head", y=46 * (1 - open_))
        bell(p, -16 * (1 - open_), lambda k: 26 * math.sin(math.pi * ease(t, (0.45 + 0.04 * k, 0), (0.70 + 0.04 * k, 1))))
        k = 0.55 + 0.45 * min(rise, 1)
        p.size("hips", (k, k, k))
        hold(p, HOLD + Vector((-0.06 * (1 - arm), 0.34 * (1 - arm), 0.16 * (1 - arm))), z=70 * (1 - arm), x=-70 * (1 - arm))
        p.size("blade", 0.3 + 0.7 * min(arm, 1.02))
        hand(p, "L", FREE + Vector((-0.10 * (1 - arm), -0.34 * (1 - arm), 0.14 * (1 - arm))))

    def wither(p, t):
        """The light in the flower goes out; he sinks into his own petals, which spread on the ground round him."""
        s = t * 2.2
        reel = ease(s, (0, 0), (0.25, 1, "out"), (0.8, 0))
        sink = ease(s, (0.30, 0), (1.10, 1, "in"))
        jolt = settle(s, 1.10, 1, 3.5, 6)
        b = ease(s, (1.0, 0), (1.9, 1))
        p.move("hips", -0.16 * reel - 0.08 * sink, 0, 0.05 - 0.50 * sink + 0.015 * jolt)
        p.turn("hips", y=-16 * reel + 8 * sink, z=50 * ease(s, (0.2, 0), (1.1, 1)), x=6 * sink)
        p.turn("chest", y=-18 * reel + 44 * sink + 14 * b, x=8 * b)
        p.turn("head", y=-20 * reel + 30 * sink + 22 * b + 5 * jolt, z=12 * b)
        bell(p, 20 * reel + 66 * sink, lambda k: 5 * math.sin(k * 2.2) * sink)
        for k in range(N):
            p.r[f"skirtb{k}"] = Matrix.Rotation(math.radians(-16 * sink), 3, Vector((out[k].y, -out[k].x, 0)) * -1)
        for i in range(3):
            p.size(f"root{i}", 1 - 0.8 * sink)
        hold(p, HOLD + Vector((0.04 * reel, -0.05 * reel, 0.14 * reel - 0.02 * sink)), x=-16 * reel - 6 * sink, y=18 * sink, z=-20 * reel)
        hand(p, "L", FREE + Vector((-0.06 * reel, -0.24 * reel - 0.10 * b, 0.28 * reel - 0.10 * sink)))

    torn = {}

    def shatter(p, t):
        s = t * 1.5
        g = min(s / 0.55, 1)
        far = ease(s, (0, 0), (0.55, 1, "line"), (0.85, 1.14, "out"))
        jolt = settle(s, 0.55, 1, 5, 8)
        up = math.sin(math.pi * g)
        p.move("hips", -0.55 * far, -0.08 * far, 0.05 + 0.48 * 4 * g * (1 - g) - 0.55 * g * g + 0.02 * max(jolt, 0))
        p.turn("hips", y=-94 * ease(s, (0, 0), (0.5, 1, "line")) + 4 * jolt, z=-34 * far)
        p.turn("chest", y=-20 * up + 6 * g, x=-14 * g)
        p.turn("head", y=-22 * up, z=24 * g)
        bell(p, 50 * up + 20 * g, lambda k: 16 * math.sin(k * 2.4 + 1))
        for q, side in SIDES:
            p.turn(f"arm.{side}", x=q * 64 * g, y=-40 * up)
        tear(p, s, torn, [("blade", (1.2, -1.4, 4.4), (80, 60, 800), 0.07, turn(x=3, y=-2, z=-70)), ("skirt1", (0.8, 2.0, 3.0), (-240, 60, 100), 0.05, turn(x=-60, z=20)), ("skirt3", (-2.2, 0.4, 2.4), (40, -220, 80), 0.05, turn(y=60, z=30)),
                          ("scarf0", (-1.0, 1.9, 2.8), (-160, -90, 120), 0.05, turn(x=-10, z=40)), ("skirt4", (-0.9, -2.1, 2.7), (220, 40, -60), 0.05, turn(x=58, z=-20))])

    def burn(p, t):
        """A moth in a candle: he shoots up, whirls, and drifts down as a cinder."""
        s = t * 2.1
        fire = ease(s, (0, 0), (0.12, 1), (0.9, 0.8), (1.25, 0))
        up = ease(s, (0, 0), (0.35, 1, "out"), (1.25, 0, "in"))
        fall = ease(s, (0.85, 0), (1.30, 1, "in"))
        jolt = settle(s, 1.30, 1, 4, 7)
        late = ease(s, (0.4, 0), (1.9, 1))
        a = ease(s, (0, 0), (0.25, 70, "in"), (1.30, 760, "out"))
        p.move("hips", 0, 0, 0.05 + 0.40 * up - 0.52 * fall + 0.02 * max(jolt, 0))
        p.turn("hips", x=12 * math.sin(s * 9) * fire + 62 * fall, y=8 * math.cos(s * 9) * fire, z=0)
        p.r["hips"] = Matrix.Rotation(math.radians(a), 3, "Z") @ p.r["hips"]
        p.turn("chest", y=-18 * fire + 36 * fall, x=12 * math.sin(s * 15) * fire)
        p.turn("head", y=-30 * fire + 26 * fall, z=20 * math.sin(s * 12) * fire)
        bell(p, 54 * fire * (1 - fall) + 8 * fall, lambda k: 14 * math.sin(s * 18 + k * 1.9) * fire)
        for k in range(N):
            p.size(f"skirtb{k}", 1 - 0.6 * late)
        for k in range(2):
            p.size(f"scarfb{k}", 1 - 0.7 * late)
        hold(p, HOLD + Vector((-0.04 * fire, -0.10 * fire, 0.20 * fire - 0.04 * fall)), x=-30 * fire, z=-40 * fire)
        hand(p, "L", FREE + Vector((-0.10 * fire, 0.02 * fire - 0.18 * fall, 0.36 * fire - 0.06 * fall)))

    m.info["stride"] = 2.6       # he glides: one breath
    m.info["look"] = {"head": 0.6}
    m.clip("idle", 6.0, idle, True, trail(True))
    m.clip("walk", 1.0, walk, True, trail(True, (-11, 0, 0)))
    m.clip("attack", 1.12, attack, False, trail(False), hit=HIT)
    m.clip("blink_dark", 0.75, blink_dark, False, trail(False, bell=False), hit=0.1)
    m.clip("grow", 3.6, grow, False, trail(False, bell=False))
    m.clip("death", 2.2, wither, False, trail(False, bell=False), fades=[0.3, 1.9])
    m.clip("death2", 1.5, shatter, False)
    m.clip("death3", 2.1, burn, False, trail(False))
