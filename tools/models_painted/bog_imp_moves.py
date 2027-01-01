"""How the Bog Imp moves: like something small that knows it. It hops, it stares, it hides."""
from blight_moves import *


def clips(m):
    import bog_imp as I
    rig = Rig(m)
    rest = rig.rest
    stand = {"L": (-0.03, 0.185, 0, 0, 10), "R": (-0.03, -0.185, 0, 0, -10)}
    REED = rest["pipe"]

    def reed_(p, at=None, lean=(0, 0, 0), grip=1.0):
        """The pipe: at the mouth unless told otherwise, both hands on it."""
        R0, P0 = p.world("head")
        if at is None:
            at = P0 + R0 @ (REED - rest["head"])
            R = R0 @ turn(*lean)
        else:
            R = turn(*lean)
        p.put("pipe", at, R)
        for s, q in (("L", 1), ("R", -1)):
            h = Vector(at) + R @ (rest[f"hand.{s}"] - REED)
            p.reach(f"arm.{s}", f"fore.{s}", f"hand.{s}", h, (0.1, q, -0.5))
            p.to(f"hand.{s}", R)

    def after(loop, floor=None):
        def do(poses, seconds):
            hang(poses, seconds, [("rag", rest["rag"] + Vector((0, 0, -0.13)))], loop, stiff=20, damp=3, weight=9, limit=70, floor=floor)
            hang(poses, seconds, [("tuft", rest["tuft"] + Vector((-0.03, 0, 0.24)))], loop, stiff=90, damp=4, weight=-1, limit=40)
        return do

    def blink(p, *ks):
        k = max(ks)
        p.turn("lid", y=46 * k)
        p.size("eye", (1, 1, max(0.12, 1 - 0.85 * k)))

    def hide(p, k):
        """Pulls head, arms and legs in under the shell: k from 0 to 1."""
        p.move("hips", -0.02 * k, 0, -0.085 * k)
        p.move("head", -0.10 * k, 0, -0.105 * k)
        p.size("head", 1 - 0.22 * k)
        p.move("shell", 0.07 * k, 0, 0.02 * k)
        p.turn("shell", y=16 * k)

    def idle(p, t):
        """The eye goes round; something rustles, and there is only a shell with a reed. Then the eye again."""
        b = wave(t, 3)
        gone = ease(t, (0.40, 0), (0.43, 1, "out"), (0.60, 1), (0.70, 0.25), (0.76, 0.25), (0.82, 0))
        look = ease(t, (0.06, 0), (0.09, 1, "out"), (0.17, 1), (0.20, -1, "out"), (0.31, -1), (0.35, 0))
        peep = ease(t, (0.62, 0), (0.68, 1), (0.78, 1), (0.84, 0))
        p.move("hips", 0, 0, -0.012 - 0.008 * b)
        hide(p, gone)
        p.size("chest", (1 + 0.02 * b, 1 + 0.03 * b, 1 + 0.02 * b))
        p.turn("chest", y=2, z=8 * look)
        p.turn("head", z=26 * look + 20 * math.sin(math.pi * 2 * ease(t, (0.68, 0), (0.78, 1))) * peep, y=-4 * abs(look) + 6 * gone, x=6 * look)
        blink(p, gone * (1 - peep), ease(t, (0.12, 0), (0.13, 1), (0.145, 0)), ease(t, (0.90, 0), (0.91, 1), (0.925, 0)), ease(t, (0.935, 0), (0.945, 1), (0.96, 0)))
        rig.feet(p, stand, (1, 0.9, 0.3))
        reed_(p, None, (0, 8 * gone, 0))

    stride = 0.80

    def walk(p, t):
        """One hop: gathered, off, and down on both feet."""
        air = ease(t, (0.18, 0), (0.74, 1, "line"))
        up = math.sin(math.pi * air)
        sq = ease(t, (0, 0.85), (0.10, 1), (0.22, 0, "in"), (0.72, 0), (0.88, 1, "out"), (1, 0.85))
        p.move("hips", 0.03 * up, 0, 0.125 * up - 0.060 * sq)
        p.turn("hips", y=-10 * math.cos(math.pi * air) * (0 < air < 1) + 4)
        p.size("chest", (1 + 0.06 * sq, 1 + 0.07 * sq, 1 - 0.10 * sq))
        p.turn("head", y=-6 + 6 * sq + 6 * math.cos(math.pi * air) * (0 < air < 1))
        p.turn("shell", y=-7 * up + 9 * sq)
        blink(p, 0.35 * sq)
        z = 0.0
        if t < 0.18:
            x, a = stride * (0.26 - t), 0
        elif t < 0.74:
            k = air
            x, z, a = stride * (0.08 + 0.44 * (k * k * (3 - 2 * k))), 0.10 * up, 58 * math.sin(math.pi * min(k * 1.5, 1)) - 14 * k
        else:
            x, a = stride * (0.52 - (t - 0.74)), 0
        x -= stride * 0.24
        for s, q in (("L", 1), ("R", -1)):
            rig.feet(p, {s: (x, q * 0.18, z, a, q * 10)}, (1, 0.9, 0.3))
        reed_(p, None, (0, -6 * up + 5 * sq, 0))

    def attack(p, t):
        """The breath is drawn already: it is all cheeks. Out with it; it jumps back from its own blow, and breathes in for the next."""
        s = t * 1.05
        H = 0.13
        full = ease(s, (0, 1), (0.05, 1.10), (H, 0, "in"), (0.55, 0), (0.95, 1))
        puff = ease(s, (0.05, 0), (H, 1, "in"), (0.30, 0.8), (0.55, 0))
        j = settle(s, H, 1, 5, 7)
        p.move("hips", -0.02 * full + 0.03 * puff - 0.03 * max(j, 0), 0, -0.012 - 0.02 * full)
        p.turn("chest", y=-9 * full + 9 * puff - 5 * j)
        p.size("chest", (1 + 0.10 * full, 1 + 0.13 * full, 1 + 0.07 * full))
        p.size("head", (1 + 0.05 * full - 0.06 * puff, 1 + 0.17 * full - 0.10 * puff, 1 + 0.05 * full))
        p.turn("head", y=-5 * full + 4 * puff - 7 * j)
        p.turn("shell", y=8 * full - 12 * puff)
        blink(p, 0.45 * full, 0.7 * puff)
        rig.feet(p, {"L": (0.01, 0.19, 0, 0, 12), "R": (-0.08, -0.19, 0, 12 * puff, -14)}, (1, 0.9, 0.3))
        reed_(p, None, (0, -4 * full + 3 * puff - 6 * j, 0))

    def topple(p, t):
        """It blows one last bubble, topples over backwards on its shell, and rocks there like a bowl."""
        s = t * 2.0
        up = ease(s, (0.05, 0), (0.30, 1, "out"))
        a = ease(s, (0.30, 0), (0.72, 1, "in"))
        rock = math.exp(-max(s - 0.72, 0) * 1.9) * math.sin(max(s - 0.72, 0) * 9.5) * (s > 0.72)
        p.move("hips", -0.06 * up - 0.13 * a, 0, 0.02 * up - 0.005 * a)
        p.turn("hips", y=-16 * up - 92 * a + 20 * rock, x=7 * rock)
        p.turn("head", y=-14 * up - 12 * a + 12 * rock)
        p.size("head", 1 - 0.10 * ease(s, (1.0, 0), (1.8, 1)))
        blink(p, ease(s, (0.15, 0), (0.2, 0.5), (0.9, 0.5), (1.5, 1)))
        for sd, q in (("L", 1), ("R", -1)):
            hip = p.world(f"thigh.{sd}")[1]
            kick = math.sin(s * 15 + 1.6 * q) * ease(s, (0.5, 0), (0.7, 1), (1.3, 0))
            want = Vector((stand[sd][0], stand[sd][1], rest[f"foot.{sd}"].z)).lerp(hip + Vector((0.03 + 0.04 * kick, q * 0.10, 0.17 - 0.07 * ease(s, (1.0, 0), (1.6, 1)))), ease(s, (0.25, 0), (0.62, 1)))
            p.reach(f"thigh.{sd}", f"shin.{sd}", f"foot.{sd}", want, (0.6, 0.9 * q, 0.6))
            p.to(f"foot.{sd}", turn(y=-70 * a))
        if s < 0.34:
            reed_(p, None, (0, -10 * up, 0))
            topple.at = p.world("pipe")[1].copy(), p.world("pipe")[0].copy()
        else:
            fly(p, "pipe", s, 0.34, topple.at[0], (0.6, 0.35, 1.3), (30, 190, 60), 0.025, 9.0, topple.at[1], turn(y=2, z=38))
            for sd, q in (("L", 1), ("R", -1)):
                sh = p.world(f"arm.{sd}")[1]
                p.reach(f"arm.{sd}", f"fore.{sd}", f"hand.{sd}", sh + Vector((0.02, q * 0.15, max(0.03 - sh.z, -0.10))), (0.2, q, 0.6))

    def burst(p, t):
        """Nothing but mud after all: the shell goes one way, the reed another."""
        s = t * 1.7
        if s <= 0.03:
            burst.at = {b: (p.world(b)[1].copy(), p.world(b)[0].copy()) for b in ("shell", "pipe", "eye")}
        k = ease(s, (0.03, 0), (0.30, 1))
        small = 1 - 0.48 * k                                                           # evenly, or what flies would be drawn out
        p.size("hips", small)
        p.move("hips", 0, 0, -0.11 * k)
        p.turn("hips", y=-60 * k)
        for b, v, spin, fl, end in (("shell", (-0.5, 0.7, 3.4), (240, 420, 60), 0.12, turn(x=70, z=40)), ("pipe", (1.0, -0.6, 2.9), (60, 330, 80), 0.025, turn(z=-50)), ("eye", (0.5, 0.4, 3.9), (200, 300, 0), 0.05, turn(y=-60))):
            at, R = burst.at[b]
            fly(p, b, s, 0.03, at, v, spin, fl, 9.0, R, end)
        for b in ("shell", "eye"):                                                     # what flies keeps its shape
            p.size(b, 1 / small)

    def burn(p, t):
        """Mud that is baked: it runs on the spot, stiffens in the middle of a step, and cracks."""
        s = t * 2.0
        mad = ease(s, (0, 0), (0.1, 1), (0.80, 1), (0.95, 0))
        a = ease(s, (1.15, 0), (1.55, 1, "in"))
        j = settle(s, 1.55, 1, 4, 8)
        p.move("hips", 0, 0.02 * math.sin(s * 16) * mad, 0.03 * abs(math.sin(s * 16)) * mad - 0.02 - 0.09 * a)
        p.turn("hips", z=40 * math.sin(s * 5) * mad, x=38 * a + 3 * j, y=8 * a)
        p.turn("head", z=26 * math.sin(s * 13) * mad, y=-10 * mad)
        blink(p, 0.4 * mad, ease(s, (1.0, 0), (1.1, 1)))
        for sd, q in (("L", 1), ("R", -1)):
            x, y, _, _, yaw = stand[sd]
            rig.feet(p, {sd: (x, y + 0.05 * a, 0.08 * max(0, math.sin(s * 16 + 1.57 * q)) * mad, 0, yaw)}, (1, 0.9, 0.3))
        reed_(p, None, (0, -20 * mad + 30 * a, 14 * math.sin(s * 11) * mad))

    def rise(p, t):
        """An old shell lies in the mud. A bubble; an eye."""
        s = t * 1.9
        dz = ease(s, (0, -0.55), (0.25, -0.235, "out"), (0.85, -0.235), (1.25, 0, "out"))
        gone = ease(s, (0, 1), (0.95, 1), (1.30, 0, "out"))
        j = settle(s, 1.25, 1, 4, 7)
        p.move("hips", 0, 0, dz - 0.012 - 0.02 * max(j, 0))
        hide(p, gone)
        p.turn("shell", x=9 * math.sin(s * 9) * ease(s, (0.3, 0), (0.45, 1), (0.85, 0)))
        p.turn("head", y=6 * j, z=24 * ease(s, (1.35, 0), (1.45, 1), (1.65, 1), (1.8, 0)))
        blink(p, ease(s, (1.15, 1), (1.30, 0)), ease(s, (1.55, 0), (1.58, 1), (1.62, 0)))
        for sd in "LR":
            hip = p.world(f"thigh.{sd}")[1]
            k = ease(s, (0.95, 0), (1.25, 1))
            x, y, _, _, yaw = stand[sd]
            at = Vector((hip.x + 0.02, y * 0.8, hip.z - 0.12)).lerp(Vector((x, y, rest[f"foot.{sd}"].z)), k)
            rig.feet(p, {sd: (at.x, at.y, at.z - rest[f"foot.{sd}"].z, 0, yaw * k)}, (1, 0.9, 0.3))
        reed_(p, None, (0, -74 * gone, 0))

    m.info["stride"] = stride
    m.info["look"] = {"head": 0.6}
    m.clip("idle", 5.6, idle, True, after(True))
    m.clip("walk", 0.42, walk, True, after(True))
    m.clip("attack", 1.05, attack, False, after(False), hit=0.13)
    m.clip("rise", 1.9, rise, False, after(False))
    m.clip("death", 2.0, topple, False, after(False, 0.01))
    m.clip("death2", 1.7, burst, False, after(False, 0.01))
    m.clip("death3", 2.0, burn, False, after(False, 0.01))
