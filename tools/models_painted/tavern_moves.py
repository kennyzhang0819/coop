"""How the Blighted Tavern lives: it leans after its lamp, timber by timber, and now and then it takes a step."""
from blight_moves import *


def clips(m):
    import tavern as T
    rest = {b: Vector(at) for b, (at, _) in m.bones.items()}
    LONG = (Vector(T.LIGHT) - Vector(T.TOP)).length
    N = len(T.ROOTS)

    def dangles(loop, wind=(0, 0, 0), floor=None):
        def do(poses, seconds):
            hang(poses, seconds, [("bud", rest["bud"] + Vector((0, 0, -LONG)))], loop, stiff=9, damp=2.2, weight=12, wind=wind, limit=80, floor=floor)
            hang(poses, seconds, [("sign", rest["sign"] + Vector((0, -0.06, -0.5)))], loop, stiff=14, damp=1.8, weight=12, wind=wind, limit=60)
        return do

    def legs(p):
        """The roots hold on to the ground while the house moves over them."""
        R, P = p.world("house")
        for i in range(N):
            q = P + R @ (rest[f"root{i}"] - rest["house"])
            a = math.radians(T.ROOTS[i][0])
            foot = Vector((T.ROOTS[i][1] * math.cos(a), T.ROOTS[i][1] * math.sin(a), 0.05))
            was, now = foot - rest[f"root{i}"], foot - q
            p.put(f"root{i}", q, was.rotation_difference(now).to_matrix())
            k = now.length / was.length
            p.size(f"root{i}", k)

    def idle(p, t):
        """It breathes; the guest drinks; then the lamp swings away a little and the whole house leans after it, and settles."""
        b = wave(t, 3)
        lean = ease(t, (0.50, 0), (0.60, 1, "out"), (0.72, 0.92), (0.80, 0, "in"))
        j = settle((t - 0.80) * 8, 0, 1, 2.0, 2.2) if t > 0.80 else 0
        sip = ease(t, (0.16, 0), (0.21, 1), (0.30, 1), (0.35, 0))
        p.move("house", 0, -0.07 * lean, 0.014 * b + 0.05 * lean - 0.02 * max(j, 0))
        p.turn("house", x=4 + 5.0 * lean + 1.2 * j, y=1.3 * wave(t, 1, 0.1) + 1.0 * j, z=2.0 * wave(t, 1, 0.3))
        p.turn("roof", x=1.2 * lean + 1.4 * j, y=-0.8 * wave(t, 1, 0.16))
        p.size("roof", (1, 1 + 0.008 * b, 1 + 0.014 * b))
        p.turn("chimney", x=1.5 * j, y=1.2 * wave(t, 1, 0.2))
        p.turn("door", z=-10 * wave(t, 2, 0.1) - 14 * lean + 26 * max(j, 0))
        p.turn("guest", y=-4 - 5 * sip + 1.5 * wave(t, 2), x=3 * wave(t, 1, 0.4))
        p.turn("ghead", y=14 * sip - 6 + 3 * wave(t, 2, 0.1), z=34 * ease(t, (0.54, 0), (0.60, 1), (0.78, 1), (0.84, 0)))
        p.turn("garm", y=52 * sip, z=-10 * sip)
        p.turn("mug", y=36 * sip)
        p.turn("stalk1", x=-2 * lean + 2 * wave(t, 1, 0.2), y=3 * wave(t, 1, 0.45))
        p.turn("stalk2", x=3 * wave(t, 2, 0.1) - 7 * lean, y=4 * wave(t, 1, 0.55))
        legs(p)

    def death(p, t):
        """The lamp bursts. What held it lets go: it drops on its footing, the walls open, the roof slides down over the door."""
        s = t * 2.6
        flare = ease(s, (0, 0), (0.30, 1, "out"), (0.42, 0, "in"))
        drop = ease(s, (0.45, 0), (0.80, 1, "in"))
        j = settle(s, 0.80, 1, 3.6, 6)
        slide = ease(s, (0.90, 0), (1.55, 1, "in"))
        k = settle(s, 1.55, 1, 3.4, 6)
        ch = ease(s, (0.85, 0), (1.45, 1, "in"))
        p.move("house", 0.03 * drop, 0, 0.06 * flare - 0.36 * drop + 0.03 * max(j, 0))
        p.turn("house", x=4 - 4 * flare + 5 * drop, y=7 * drop + 2 * j)
        p.size("house", (1, 1, 1 - 0.34 * slide))
        p.move("roof", 0.05 * slide, -0.36 * slide, -0.10 * slide)
        p.turn("roof", x=2 * j + 15 * slide + 2 * k, y=-4 * slide, z=-5 * slide)
        p.size("roof", (1, 1, 1 / (1 - 0.34 * slide) * (1 - 0.22 * slide)))
        p.turn("chimney", x=-58 * ch, y=14 * ch)
        p.move("chimney", 0, 0.10 * ch, -0.10 * ch)
        p.turn("door", z=-40 * drop)
        gone = ease(s, (0.95, 0), (1.40, 1, "in"))                                     # he drinks up first
        p.turn("garm", y=52 * ease(s, (0.1, 0), (0.45, 1), (0.9, 1), (1.1, 0)) + 30 * gone)
        p.turn("mug", y=60 * ease(s, (0.1, 0), (0.45, 1), (0.9, 1), (1.1, 0)))
        p.turn("guest", y=-52 * gone)
        p.move("guest", -0.02 * gone, 0, -0.03 * gone)
        p.turn("ghead", y=-34 * gone + 16 * ease(s, (0.1, 0), (0.45, 1), (0.9, 1), (1.1, 0)), x=16 * gone)
        p.turn("stalk1", x=-6 * flare + 24 * drop, y=-34 * drop)
        p.turn("stalk2", x=-8 * flare + 46 * ease(s, (0.4, 0), (1.2, 1)))
        p.size("bud", max(0.02, ease(s, (0, 1), (0.34, 1.6, "out"), (0.42, 0.02, "in"))))
        legs(p)
        for i in range(N):
            z = ease(s, (0.50 + 0.04 * i, 0), (1.20 + 0.04 * i, 1))
            p.size(f"root{i}", max(0.05, (1 - 0.42 * z)))

    m.clip("idle", 8.0, idle, True, dangles(True, (-0.5, 0.2, 0)))
    m.clip("death", 2.6, death, False, dangles(False, floor=0.15))
