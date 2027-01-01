"""How the Gravekite flies: the wind has the sheet, the sheet has the giant, and the small one below has only the string."""
from blight_bosses import put_out
from blight_moves import *


def clips(m):
    import gravekite as B
    put_out(m, "rock0")
    rest = Rig(m).rest
    SIDES = (("L", 1), ("R", -1))

    def wings(p, up, tip=0.0, sweep=0.0, hem=0.0):
        """Degrees the arm, the forearm and the hem rise; sweep: drawn back."""
        for s, q in SIDES:
            p.turn(f"wing.{s}", x=q * up, z=q * sweep)
            p.turn(f"tipw.{s}", x=q * tip, z=q * sweep * 0.8)
            p.turn(f"hand.{s}", x=q * tip * 0.8)
            p.turn(f"hem.{s}", x=q * hem)

    def after(loop, wind=(0, 0, 0), held=True, floor=None):
        def do(poses, seconds):
            for i in range(4):
                hang(poses, seconds, [(f"tail{i + 1}", Vector(B.TAIL[i + 1]))], loop, stiff=5, damp=(2.6 if loop else 7.0) if held else 6.5, weight=12, wind=wind, limit=60, floor=floor)
            hang(poses, seconds, [("bud", Vector(B.LAMP))], loop, stiff=16, damp=2.2, weight=13, wind=wind, limit=70, floor=floor)
            if not held:
                return
            w = Vector(wind) * 0.6
            hang(poses, seconds, [("string", rest["holder"])], loop, stiff=3, damp=1.6, weight=11, wind=w, limit=60)
            hang(poses, seconds, [("holder", rest["holder"] + Vector((-0.06, 0, -0.7)))], loop, stiff=8, damp=2, weight=11, wind=w, limit=55)
            hang(poses, seconds, [("loose", rest["loose"] + Vector((0.03, 0, -0.9)))], loop, stiff=4, damp=2, weight=9, wind=wind, limit=70)
            for s in "LR":
                hang(poses, seconds, [(f"hleg.{s}", rest[f"hshin.{s}"]), (f"hshin.{s}", rest[f"hshin.{s}"] + Vector((-0.08, 0, -0.26)))], loop, stiff=22, damp=3, weight=7, wind=w, limit=45)
            hang(poses, seconds, [("hcoat", rest["hcoat"] + Vector((-0.03, 0, -0.3)))], loop, stiff=12, damp=3, weight=7, wind=wind, limit=60)
        return do

    def flutter(t, n, seed=0.0):
        return wave(t, n, seed) * 0.7 + wave(t, n * 2 + 1, seed + 0.3) * 0.3

    def idle(p, t):
        """Stands on the wind and leans from hand to hand. It looks under itself at who is still there; then a gust takes them both up."""
        look = ease(t, (0.18, 0), (0.27, 1), (0.42, 1), (0.50, 0))
        gust = ease(t, (0.56, 0), (0.64, 1, "out"), (0.72, 0.6), (0.90, 0))
        roll = wave(t, 1, 0.05)
        lift = wave(t, 2, 0.1)
        p.move("sail", 0.05 * wave(t, 1, 0.3) - 0.10 * gust, 0.09 * roll, 0.05 * lift + 0.20 * gust)
        p.turn("sail", x=-8 * roll, y=-7 - 2.5 * lift - 15 * gust, z=5 * wave(t, 1, 0.3))
        p.turn("back", y=5 * wave(t, 2, 0.25) - 9 * gust, z=6 * wave(t, 1, 0.45))
        p.turn("head", x=10 * look + 3 * roll, y=8 + 52 * look - 14 * gust, z=12 * wave(t, 1, 0.7) * (1 - look) + 16 * look)
        p.turn("jaw", y=6 + 4 * wave(t, 2, 0.3) + 12 * look + 10 * gust)
        wings(p, 6 + 4 * lift + 13 * gust, 4 + 6 * wave(t, 2, 0.2) + 12 * gust, 0, 6 * flutter(t, 3) + 10 * gust)
        for s, q in SIDES:
            p.turn(f"hem.{s}", x=4 * wave(t, 5, 0.2 * q))
        p.turn("stalk1", y=-10 * gust + 10 * look, z=5 * wave(t, 1, 0.6))
        p.turn("stalk2", y=4 * wave(t, 3, 0.1) - 8 * gust)
        p.turn("hhead", y=-26 - 10 * look, z=10 * wave(t, 1, 0.4))

    stride = 2.6

    def walk(p, t):
        """Nose down, weaving as kites do; the sheet beats, the tail is drawn out behind and the small one with it."""
        a = (t * 2) % 1.0
        beat = math.cos(2 * math.pi * (a + 0.06 * math.sin(2 * math.pi * a)))
        late = math.cos(2 * math.pi * (a - 0.17))
        lift = math.sin(2 * math.pi * (a - 0.02))
        roll = wave(t, 1, 0.0)
        p.move("sail", 0.03 * lift, 0.07 * wave(t, 1, 0.2), 0.05 * lift)
        p.turn("sail", x=-11 * roll, y=11 + 3 * lift, z=5 * wave(t, 1, 0.22))
        p.turn("back", y=-4 - 6 * late, z=8 * wave(t, 1, 0.4))
        p.turn("head", x=6 * roll, y=-8 + 3 * late, z=-5 * wave(t, 1, 0.22))
        p.turn("jaw", y=12 + 5 * late)
        wings(p, 4 + 13 * beat, 2 + 15 * late, -7 + 4 * lift, 10 * lift)
        p.turn("stalk1", y=-12 + 4 * late)
        p.turn("stalk2", y=-8 + 6 * lift)
        p.turn("hhead", y=-30)

    def attack(p, t):
        """A short retch: back, and out with it."""
        s = t * 1.2
        H = 0.34
        back = ease(s, (0, 0), (0.22, 1, "out"), (H, 0, "in"))
        out = ease(s, (0.22, 0), (H, 1, "in"), (0.50, 0.9), (1.05, 0))
        jar = settle(s, H, 1, 4, 6)
        p.move("sail", -0.12 * back + 0.10 * out, 0, 0.07 * back - 0.05 * out)
        p.turn("sail", y=-7 - 11 * back + 13 * out + 2 * jar)
        p.turn("back", y=-6 * back + 8 * out)
        p.turn("head", y=8 - 34 * back + 16 * out + 5 * jar)
        p.turn("jaw", y=6 + 8 * back + 34 * out * ease(s, (0, 1), (0.55, 1), (0.9, 0.2)))
        wings(p, 6 + 14 * back - 16 * out, 4 + 12 * back - 18 * out, 8 * back, 10 * back - 10 * out)
        p.turn("stalk1", y=-14 * back + 22 * out)
        p.turn("stalk2", y=-10 * back + 18 * out)
        p.size("bud", 1 + 0.35 * max(0, jar) * (s > H))
        p.turn("hhead", y=-26)

    def retch(p, t):
        """The rot, 1.5 seconds: it stands up on the wind, arms spread, so that all of it is seen; the throat swells; and it folds over and throws."""
        s = t * 2.7
        T = 0.92
        up = ease(s, (0, 0), (0.42, 0.9, "out"), (0.80, 1.0), (T, 0.25, "in"), (1.02, 0))
        swell = ease(s, (0.25, 0), (0.75, 1), (0.84, 1), (T, 0))
        out = ease(s, (0.80, 0), (T + 0.04, 1, "in"), (1.50, 0.85), (2.45, 0))
        jar = settle(s, T, 1, 3.5, 5)
        quake = math.sin(s * 58) * swell
        p.move("sail", -0.32 * up + 0.22 * out, 0.01 * quake, 0.26 * up - 0.12 * out)
        p.turn("sail", y=-7 - 50 * up + 27 * out + 5 * jar, x=0.8 * quake)
        p.turn("back", y=16 * up - 12 * out + 4 * jar)
        p.turn("head", y=8 - 12 * up + 30 * swell * up - 6 * out + 8 * jar, x=2 * quake)
        p.turn("jaw", y=6 + 16 * swell + 44 * out * ease(s, (0, 1), (1.3, 1), (1.9, 0.15)))
        wings(p, 6 + 12 * up - 34 * out, 4 + 16 * up - 40 * out + 6 * jar, 10 * up - 12 * out, 10 * up - 10 * out)
        for sd, q in SIDES:
            p.turn(f"hand.{sd}", x=q * (26 * up - 20 * out))
        p.turn("stalk1", y=-22 * up + 30 * out)
        p.turn("stalk2", y=-14 * up + 22 * out)
        p.size("bud", 1 + 0.6 * swell + 0.3 * max(0, jar) * (s > T))
        p.size("rock0", max(0.001, ease(s, (0.25, 0.001), (0.75, 1.0), (T - 0.01, 1.15), (T, 0.001)) + 0.05 * quake))
        p.turn("hhead", y=-30)

    DOWN = 2.5

    def death(p, t):
        """The small one lets go. It falls, lies down and holds up its arms, and the kite, which nobody holds now, comes swaying down like a leaf and
        covers it. Under the cloth something heaves once more; then the light goes."""
        s = t * 4.6
        hit = ease(s, (0, 0), (0.14, 1, "out"), (0.60, 0.25), (1.0, 0))
        free = 0.78
        slack = ease(s, (free, 0), (free + 0.5, 1))
        fall = ease(s, (free + 0.15, 0), (1.2, 0.16), (1.75, 0.50), (DOWN, 1.0))
        sway = math.sin((s - free) * 4.6) * ease(s, (free, 0), (free + 0.35, 1), (2.0, 0.8), (DOWN, 0)) if s > free else 0
        late = math.sin((s - free) * 4.6 - 0.9) * ease(s, (free, 0), (free + 0.6, 1), (2.1, 0.8), (DOWN + 0.1, 0)) if s > free else 0
        flat = ease(s, (DOWN - 0.45, 0), (DOWN + 0.10, 1))
        j = settle(s, DOWN, 1, 5, 8) if s > DOWN else 0
        heave = ease(s, (3.05, 0), (3.30, 1), (3.42, 0.9), (3.85, 0))
        reel = math.sin(s * 10) * hit
        p.move("sail", -0.12 * hit - 0.10 * slack, 0.34 * sway, 0.10 * hit + 0.14 * slack * (1 - fall) - (B.Z - 0.27) * fall - 0.10 * abs(sway) * (1 - flat) + 0.035 * heave + 0.02 * max(j, 0))
        p.turn("sail", x=-26 * sway + 9 * reel, y=-7 - 20 * hit + 7 * slack + 9 * late * (1 - flat), z=16 * ease(s, (free, 0), (DOWN, 1)))
        p.turn("back", y=10 * hit + 9 * late + 5 * flat - 3 * heave, z=10 * late)
        air = slack * (1 - flat)
        wings(p, 6 + 12 * hit + 20 * air - 13 * flat + 3 * j + 5 * heave, 4 + 14 * hit + 20 * air - 9 * flat + 3 * j - 4 * heave, 6 * air, 10 * hit + 16 * air - 6 * flat)
        p.turn("head", x=10 * reel + 16 * flat, y=8 - 30 * hit + 20 * slack - 12 * flat + 6 * j, z=14 * late - 22 * flat)
        p.turn("jaw", y=6 + 26 * hit + 16 * slack - 14 * flat)
        p.turn("stalk1", y=-18 * hit + 10 * slack + 4 * j, x=-12 * late)
        p.turn("stalk2", y=-10 * hit + 24 * flat)
        p.turn("string", x=20 * late, y=30 * late + 80 * flat)
        p.turn("loose", y=30 * late + 6 * flat)
        p.size("string", 1)
        # who held it
        let = ease(s, (0.30, 0), (0.52, 1))
        g = s - free
        if g <= 0:
            p.turn("holder", y=10 * reel, x=14 * let)
            death.at = (p.world("holder")[1].copy(), p.world("holder")[0].copy())
        else:
            land = 0.36
            u = min(g, land)
            feet = 1.285
            z = death.at[0].z - (death.at[0].z - feet) * (u / land) ** 2
            lie = ease(g, (land + 0.10, 0), (land + 0.75, 1, "in"))
            knee = ease(g, (land, 0), (land + 0.14, 1, "out"), (land + 0.5, 0))
            z = z - 0.16 * knee
            at = Vector((death.at[0].x, death.at[0].y, z)).lerp(Vector((-0.82, 0, 0.17)), lie)
            at.z += 0.22 * math.sin(math.pi * lie) + 0.02 * heave
            R = death.at[1].to_quaternion().slerp(turn(y=-88).to_quaternion(), max(lie, 0.3 * min(g / land, 1) * (1 - lie) * 0)).to_matrix()
            p.put("holder", at, R)
            for sd, q in SIDES:
                p.turn(f"hleg.{sd}", y=-44 * knee - 30 * math.sin(math.pi * lie), x=q * 7 * lie)
                p.turn(f"hshin.{sd}", y=74 * knee + 44 * math.sin(math.pi * lie))
        up_ = ease(s, (free, 0), (free + 0.4, 1), (2.10, 1), (DOWN, 0))
        for sd, q in SIDES:
            one = let if sd == "R" else ease(s, (free - 0.05, 0), (free + 0.25, 1))
            flail = math.sin(s * 15 + q) * hit
            # from over the head to before the breast, then beside the body
            p.turn(f"harm.{sd}", y=one * (62 * up_ + 165 * (1 - up_) * ease(s, (2.0, 0), (DOWN, 1)) + 40 * (1 - up_) * (s < 2.0)) + 12 * flail * one, x=-q * 14 * one)
            p.turn(f"hfore.{sd}", y=one * 24, x=q * 26 * one)
        p.turn("hhead", y=-26 - 8 * slack + 24 * flat, x=20 * reel)
        flick = 0.3 * math.sin(s * 24) * (s > 3.2)
        p.size("bud", max(0.001, ease(s, (0, 1), (0.10, 1.4), (0.5, 0.8), (3.2, 0.8), (3.9, 0.45), (4.4, 0.001)) * (1 + flick)))

    m.info["stride"] = stride
    m.info["down"] = DOWN
    m.info["look"] = {"head": 0.5}
    m.clip("idle", 6.4, idle, True, after(True, (-3.0, 0.3, 0)))
    m.clip("walk", 2.2, walk, True, after(True, (-6.5, 0, 0)))
    m.clip("attack", 1.2, attack, False, after(False, (-3.0, 0, 0)), hit=0.34)
    m.clip("act0", 2.7, retch, False, after(False, (-3.0, 0, 0)), hit=1.50, throws=0.92, what="rot")
    m.clip("death", 4.6, death, False, after(False, (0, 0, 0), False, 0.07), fades=[3.6, 4.5])
