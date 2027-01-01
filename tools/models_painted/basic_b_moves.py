"""How the Slinger moves: as the Shamblers do (basic_moves.py), but for standing, slinging and coming up."""
import basic as hd
import basic_moves
from blight_moves import *


def clips(m):
    import basic_b as B
    basic_moves.clips(m, 0, {**hd.LOOKS[0], "lean": 0.35, "limp": "L"})
    theirs = {c[0]: c for c in m.clips}
    m.clips = []
    rig = Rig(m)
    rest = rig.rest
    stand = {"L": (0.08, 0.125, 0, 0, 12), "R": (-0.07, -0.125, 0, 0, -22)}

    def trail(loop, stiff=130, damp=6):
        def after(poses, seconds):
            hang(poses, seconds, [("stalk1", rest["stalk2"]), ("stalk2", rest["cup"])], loop, stiff=stiff, damp=damp, weight=0, limit=20)
        return after

    def hold(p, s, at, pole=(-0.5, 1, -0.4)):
        q = 1 if s == "L" else -1
        rig.arm(p, s, at, (pole[0], pole[1] * q, pole[2]))

    def idle(p, t):
        """The light is behind him and he cannot find it: he looks over one shoulder, over the other, and the stalk leans away each
        time. Between, he tests the spring of it with one hand."""
        b = wave(t, 2)
        s = wave(t, 1, 0.2)
        look = ease(t, (0.05, 0), (0.13, 1), (0.27, 1), (0.34, -1, "in"), (0.50, -1), (0.60, 0))
        pluck = ease(t, (0.66, 0), (0.74, 1), (0.82, 1), (0.84, 0, "in"))
        j = settle((t - 0.84) * 4.2, 0, 1, 2.2, 2.6) if t > 0.84 else 0
        p.move("hips", -0.01, 0.014 * s, -0.025 - 0.004 * b)
        p.turn("hips", x=2 * s, y=1, z=6 * look)
        p.turn("chest", x=-3 * s, y=2 + 2 * b - 5 * pluck, z=20 * look)
        p.turn("head", x=-6 * look, y=2 - 3 * b - 6 * abs(look), z=46 * look)
        p.turn("jaw", y=8 + 4 * b + 8 * abs(look))
        p.turn("stalk1", x=14 * look, y=-9 * pluck + 8 * j)
        p.turn("stalk2", x=12 * look, y=-12 * pluck + 12 * j)
        rig.feet(p, stand)
        for sd, q in (("L", 1), ("R", -1)):
            at = p.point("chest", rest[f"arm.{sd}"] + Vector((0.12, q * 0.055, -0.26 + 0.01 * b)))
            if sd == "R":
                at = at.lerp(p.point("stalk1", Vector(B.STALK[2]) + Vector((0.05, -0.05, 0))), ease(t, (0.58, 0), (0.67, 1), (0.83, 1), (0.92, 0)))
            hold(p, sd, at)

    def sling(p, t):
        """It flies at once, as the way is short: the stalk whips over him, he bows after it. Then the next light swells in the cup,
        and he takes the stalk with both hands and bends it back for the next throw, which begins where this clip ends."""
        s = t * 1.05
        H = 0.13
        pull = ease(s, (0, 1), (H, 0, "in"), (0.58, 0), (0.88, 1, "out"))
        whip = ease(s, (0.02, 0), (H, 1, "in"), (0.20, 1.12), (0.56, 0))
        jar = settle(s, H, 1, 4, 6) * (s < 0.7)
        p.move("hips", -0.05 * pull + 0.06 * whip, 0, -0.03 - 0.05 * pull - 0.02 * whip)
        p.turn("hips", y=1 - 7 * pull + 9 * whip)
        p.turn("chest", y=2 - 22 * pull + 30 * whip + 3 * jar)
        p.turn("head", y=2 + 10 * pull - 20 * whip + 5 * jar)
        p.turn("jaw", y=8 + 12 * pull + 18 * whip)
        p.turn("stalk1", y=-26 * pull + 44 * whip + 9 * jar)
        p.turn("stalk2", y=-40 * pull + 52 * whip + 14 * jar)
        p.turn("cup", y=-16 * pull + 30 * whip)
        st = ease(s, (0.0, 0), (0.12, 1), (0.40, 1), (0.66, 0))
        rig.feet(p, {"L": (0.08 + 0.07 * st, 0.125, 0.04 * math.sin(math.pi * st), 0, 12), "R": (-0.07, -0.125, 0, 22 * st, -22)})
        for sd, q in (("L", 1), ("R", -1)):
            grip = p.point("stalk1", Vector(B.STALK[2]) + Vector((0.02, q * 0.05, 0.04)))
            out = p.point("chest", rest[f"arm.{sd}"] + Vector((0.28, q * 0.10, -0.04)))
            k = ease(s, (0, 1), (0.16, 0), (0.50, 0), (0.74, 1))
            side = Vector((0.03, q * 0.24, 0.16)) * math.sin(math.pi * k)                # round his ears
            hold(p, sd, out.lerp(grip, k) + side, (-0.2, 1, 0.2))
        p.size("bud", ease(s, (0, 1.1), (H, 1.1), (H + 0.034, 0.02), (0.34, 0.02), (0.62, 0.85), (0.72, 1.14, "out"), (0.84, 1)))

    def rise(p, t):
        """The stalk comes up like a shoot, bends over, takes hold of the ground with its four fingers, and hauls him out by it."""
        s = t * 1.9
        dz = ease(s, (0, -1.95), (0.36, -0.98, "out"), (0.66, -0.92), (1.10, -0.20), (1.28, 0.03), (1.45, -0.025))
        bow = ease(s, (0.34, 0), (0.60, 1, "in"), (0.84, 1), (1.22, 0))
        climb = ease(s, (0.5, 1), (0.95, 1), (1.4, 0))
        j = settle(s, 1.30, 1, 3.4, 5)
        p.move("hips", -0.10 * bow, 0.02 * math.sin(s * 14) * climb, dz - 0.02 * j)
        p.turn("hips", x=5 * math.sin(s * 14) * climb, y=1 + 16 * bow)
        p.turn("chest", y=2 + 16 * climb + 4 * j)
        p.turn("head", y=2 - 18 * climb + 5 * j, z=10 * math.sin(s * 14) * climb)
        p.turn("jaw", y=8 + 20 * climb)
        p.turn("stalk1", y=52 * bow + 6 * j)
        p.turn("stalk2", y=78 * bow + 10 * j)
        p.turn("cup", y=50 * bow)
        for sd, (x, y, _, _, yaw) in stand.items():
            d = 0.0 if sd == "L" else 0.16
            z = ease(s, (0, dz), (0.92 + d, dz), (1.14 + d, 0.10), (1.24 + d, 0, "in"))
            rig.feet(p, {sd: (x, y, z, 30 * (z > 0.001), yaw)})
        for sd, q in (("L", 1), ("R", -1)):
            k = ease(s, (0.50 + 0.1 * (q < 0), 0), (0.68 + 0.1 * (q < 0), 1), (1.05, 1), (1.35, 0))
            low = p.point("chest", rest[f"arm.{sd}"] + Vector((0.12, q * 0.055, -0.26)))
            up = p.point("chest", rest[f"arm.{sd}"] + Vector((0.12, q * 0.06, 0.25)))
            base = up.lerp(low, ease(s, (0.9, 0), (1.3, 1)))
            hold(p, sd, base.lerp(Vector((0.27, q * 0.22, 0.05)), k), (-0.5, 1, 0.6))

    m.clip("idle", 4.2, idle, True, trail(True))
    _, sec, fn, loop, _, info = theirs["walk"]
    m.clip("walk", sec, fn, loop, trail(True, 110, 5), **info)
    m.clip("attack", 1.05, sling, False, None, hit=0.13)
    m.clip("rise", 1.9, rise, False, trail(False, 260, 11))
    for n in ("death", "death2", "death3"):
        _, sec, fn, loop, _, info = theirs[n]
        m.clip(n, sec, fn, loop, trail(False) if n != "death2" else None, **info)
