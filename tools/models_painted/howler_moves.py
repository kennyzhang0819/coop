"""How the Howler moves: as an old dog does that has walked behind somebody all its life. What is at the end of the leash comes along."""
from blight_moves import *
from blight_wrecks import toss


def clips(m):
    import howler as B
    rig = Rig(m)
    rest = rig.rest
    SIDES = (("L", 1), ("R", -1))
    W, E = Vector(B.WRI - B.PAW), Vector(B.HOC - B.TOE)
    FRONT = {"L": (0.33, 0.20, 0, 0), "R": (0.37, -0.20, 0, 0)}
    HIND = {"L": (-0.66, 0.20, 0, 0), "R": (-0.58, -0.20, 0, 0)}

    def legs(p, front=None, hind=None, elbow=(-1, 0.1, 0.0), knee=(1, 0.3, 0.1)):
        """side -> (x, y, z over the ground, pitch) of the paws."""
        for s, q in SIDES:
            if front and s in front:
                x, y, z, a = front[s]
                at = Vector((x, y, rest["fpaw.L"].z + z))
                R = turn(y=a)
                p.reach(f"farm.{s}", f"fshin.{s}", f"ffoot.{s}", at + R @ W, (elbow[0], elbow[1] * q, elbow[2]))
                p.to(f"ffoot.{s}", R)
                p.to(f"fpaw.{s}", turn(y=max(0, a) * 0.8))
            if hind and s in hind:
                x, y, z, a = hind[s]
                at = Vector((x, y, rest["paw.L"].z + z))
                R = turn(y=a)
                p.reach(f"thigh.{s}", f"shin.{s}", f"hock.{s}", at + R @ E, (knee[0], knee[1] * q, knee[2]))
                p.to(f"hock.{s}", R)
                p.to(f"paw.{s}", turn(y=max(0, a) * 0.8))

    def leash(p, hand, R=None, curl=0.0, sag=0.34):
        """Lays the leash from the collar to the hand, and the hand."""
        R = R or turn()
        p.put("mhand", hand, R)
        p.turn("mfingers", y=curl)
        pts = [Vector(x) for x in B.leash_at(np.array(p.point("neck", B.COLLAR)), np.array(Vector(hand) + R @ Vector((0.15, 0, 0))), sag=sag)]
        for i in range(4):
            was = Vector(B.LEASH[i + 1] - B.LEASH[i]).normalized()
            p.put(f"leash{i + 1}", pts[i], was.rotation_difference((pts[i + 1] - pts[i]).normalized()).to_matrix())

    def pipes(p, k, spread=0.0, shake=0.0):
        """k: how far they stand out of the back, as the wind goes through them."""
        for i in range(7):
            d = Vector(B.pipe_way(i))
            p.move(f"pipe{i}", *(d * 0.07 * k))
            p.size(f"pipe{i}", 1 + 0.07 * k)
            p.turn(f"pipe{i}", y=-spread * (0.5 + 0.12 * i) + shake * math.sin(i * 2.1), x=-spread * 0.6 * (B.PIPES[i][1] > 0) + spread * 0.6 * (B.PIPES[i][1] < 0))

    def after(loop, wind=(0, 0, 0), floor=None):
        def do(poses, seconds):
            hang(poses, seconds, [("bud", Vector(B.LAMP))], loop, stiff=16, damp=2.2, weight=13, wind=wind, limit=75, floor=floor)
            for s in "LR":
                hang(poses, seconds, [(f"pall.{s}", rest[f"pall.{s}"] + Vector((0, 0, -0.3)))], loop, stiff=45, damp=5, weight=7, wind=wind, limit=35)
        return do

    LIES = Vector((-0.12, 0.60, 0.06))

    def idle(p, t):
        """It breathes, and the pipes hum. It turns to the hand and nudges it: nothing. It lifts its head and listens."""
        b, s = wave(t, 4), wave(t, 1, 0.1)
        ask = ease(t, (0.12, 0), (0.24, 1), (0.44, 1), (0.54, 0))
        nose = max(0, math.sin((t - 0.28) * 2 * math.pi / 0.065)) * ease(t, (0.28, 0), (0.29, 1), (0.405, 1), (0.41, 0))
        hear = ease(t, (0.58, 0), (0.65, 1), (0.84, 1), (0.94, 0))
        p.move("waist", 0.01 * s - 0.03 * ask, 0.02 * s + 0.03 * ask, -0.045 - 0.006 * b - 0.03 * ask)
        p.turn("waist", x=1.5 * s, y=-1.5 * hear + 2 * ask)
        p.turn("chest", y=-1 - 0.8 * b - 2 * hear + 4 * ask, z=3 * s + 13 * ask)
        p.turn("hips", z=-2 * s - 5 * ask, y=2)
        p.size("bellows", (1, 1 + 0.045 * b, 1 + 0.03 * b))
        pipes(p, 0.25 + 0.25 * b, 1.5 * b)
        p.turn("neck", y=8 - 2 * b + 46 * ask - 16 * hear, z=38 * ask + 7 * wave(t, 1, 0.6) * (1 - ask), x=-14 * ask)
        p.turn("head", y=4 + 20 * ask - 4 * hear + 8 * nose, z=34 * ask + 14 * hear * math.sin((t - 0.58) * 2 * math.pi / 0.26), x=-10 * ask + 13 * hear)
        p.turn("jaw", y=4 + 3 * b + 4 * hear)
        for sd, q in SIDES:
            p.turn(f"ear.{sd}", y=8 * ask - 20 * hear, x=-q * (4 + 16 * hear) + 6 * q * wave(t, 7, 0.2) * ease(t, (0.88, 0), (0.92, 1), (0.99, 0)))
        legs(p, FRONT, HIND)
        wag = math.sin(t * 2 * math.pi * 9) * ease(t, (0.24, 0), (0.30, 1), (0.42, 0.6), (0.50, 0))
        p.turn("tail1", y=6 - 10 * ask, z=9 * s + 18 * wag)
        p.turn("tail2", z=8 * wave(t, 1, 0.3) + 18 * wag)
        p.turn("tail3", z=8 * wave(t, 1, 0.45) + 14 * wag)
        push = ease(t, (0.28, 0), (0.41, 1), (0.95, 1), (1, 0))
        leash(p, LIES + Vector((0.01 * push, 0.035 * push + 0.02 * nose, 0.012 * nose)), turn(z=-24 + 7 * nose, x=5 * nose), 3 * nose)
        p.turn("stalk1", y=-6 * hear, z=5 * wave(t, 1, 0.5))
        p.turn("stalk2", y=3 * wave(t, 3, 0.1))

    stride, ground = 1.55, 0.50

    def walk(p, t):
        """A long trot, head low on the trail; the hand comes hopping after."""
        c = lambda a, n=1: math.cos(2 * math.pi * n * (t - a))
        p.move("waist", 0, 0.015 * c(0.25), -0.09 - 0.030 * c(0.13, 2))
        p.turn("waist", x=2.5 * c(0.25), y=3 + 2.0 * c(0.05, 2), z=2 * c(0.0))
        p.turn("chest", y=2 - 2.5 * c(0.2, 2), z=5 * c(0.0))
        p.turn("hips", y=3 * c(0.15, 2), z=-6 * c(0.0))
        p.turn("neck", y=30 + 4 * c(0.24, 2), z=4 * c(0.3))
        p.turn("head", y=-22 - 4 * c(0.28, 2), z=-7 * c(0.3))
        p.turn("jaw", y=12 + 6 * c(0.1, 2))
        p.size("bellows", (1, 1 + 0.03 * c(0.1, 2), 1))
        pipes(p, 0.15 + 0.15 * c(0.2, 2), 2.5 * c(0.3, 2), 1.5 * c(0.25, 2))
        for s, off in (("L", 0.0), ("R", 0.5)):
            q = 1 if s == "L" else -1
            x, z, a = stride_foot(t + off, stride, ground, 0.72, 0.15, -14, 42)
            legs(p, {s: (x, q * 0.17, z, a)})
            x, z, a = stride_foot(t + off + 0.47, stride, ground, -0.20, 0.15, -12, 40)
            legs(p, None, {s: (x, q * 0.17, z, a)})
        for sd, q in SIDES:
            p.turn(f"ear.{sd}", y=10 + 9 * c(0.30, 2), x=q * 4 * c(0.3, 2))
        p.turn("tail1", y=-22 + 5 * c(0.2, 2), z=9 * c(0.1))
        p.turn("tail2", y=-20 + 6 * c(0.3, 2), z=9 * c(0.2))
        p.turn("tail3", y=-16 + 6 * c(0.4, 2), z=9 * c(0.3))
        hop = abs(math.sin(math.pi * (2 * t + 0.2)))
        leash(p, Vector((-0.58 + 0.03 * c(0.1, 2), 0.44 + 0.05 * c(0.2), 0.055 + 0.10 * hop)), turn(y=-12 + 24 * hop, z=-22 + 8 * c(0.2)), 10 * hop, 0.24)
        p.turn("stalk1", y=5 * c(0.34, 2))
        p.turn("stalk2", y=6 * c(0.42, 2))

    def attack(p, t):
        """One bark, with the whole organ behind it."""
        s = t * 1.5
        H = 0.40
        cock = ease(s, (0, 0), (0.26, 1, "out"), (H, 0, "in"))
        out = ease(s, (0.27, 0), (H, 1, "in"), (0.58, 0.8), (1.25, 0))
        jar = settle(s, H, 1, 4, 7)
        p.move("waist", -0.13 * cock + 0.14 * out, 0, -0.05 - 0.10 * cock - 0.02 * out)
        p.turn("waist", y=4 * cock - 5 * out)
        p.turn("chest", y=5 * cock - 3 * out + 2 * jar)
        p.turn("neck", y=8 + 24 * cock + 10 * out + 4 * jar)
        p.turn("head", y=4 - 14 * cock - 16 * out + 6 * jar)
        p.turn("jaw", y=5 + 6 * cock + 36 * out * ease(s, (0, 1), (0.60, 1), (1.0, 0.1)))
        p.size("bellows", (1, 1 + 0.16 * cock - 0.12 * out, 1 + 0.07 * cock - 0.06 * out))
        pipes(p, -0.5 * cock + 1.5 * max(0, jar) * (s >= H) + 0.6 * out, 6 * out - 4 * cock, 3 * jar)
        legs(p, {"L": (0.33 + 0.10 * out, 0.20, 0.05 * max(0, math.sin(math.pi * min(max((s - 0.28) / 0.12, 0), 1))), 0), "R": FRONT["R"]}, HIND)
        for sd, q in SIDES:
            p.turn(f"ear.{sd}", y=-14 * cock + 26 * out)
        p.turn("tail1", y=-20 * out + 8 * cock)
        p.turn("tail2", y=-12 * out)
        leash(p, LIES + Vector((0.05 * out, 0, 0.05 * max(0, jar) * (s > H))), turn(z=-24), 8 * max(0, jar))
        p.turn("stalk1", y=-10 * cock + 14 * out)
        p.turn("stalk2", y=-8 * cock + 14 * out)
        p.size("bud", 1 + 0.4 * max(0, jar) * (s > H))

    def howl(p, t):
        """0.8 seconds: it draws in the wind, down on its haunches, every rib out; then head to the sky, and all seven pipes."""
        s = t * 2.8
        H = 0.80
        draw = ease(s, (0, 0), (0.46, 1, "out"), (0.58, 1), (H, 0, "in"))
        sit = ease(s, (0.10, 0), (H, 1), (1.85, 1), (2.60, 0))
        up = ease(s, (0.52, 0), (H, 1, "in"), (1.75, 1), (2.45, 0))
        blow = ease(s, (H - 0.06, 0), (H + 0.04, 1, "in"), (1.55, 0.85), (1.95, 0))
        quake = math.sin(s * 52) * blow
        slow = math.sin((s - H) * 7) * blow
        p.move("waist", -0.06 * sit - 0.05 * draw, 0, -0.045 - 0.05 * draw - 0.09 * sit)
        p.turn("waist", y=-22 * sit + 6 * draw)
        p.turn("hips", y=-16 * sit)
        p.turn("chest", y=-6 * up + 8 * draw + 0.6 * quake)
        p.turn("neck", y=8 + 34 * draw - 26 * up + 2 * slow)
        p.turn("head", y=4 + 10 * draw - 30 * up + 2.5 * slow + 0.8 * quake, z=7 * slow)
        p.turn("jaw", y=5 + 30 * blow + 3 * slow)
        p.size("bellows", (1, 1 + 0.26 * draw + 0.10 * sit * (1 - blow) - 0.10 * blow + 0.02 * quake, 1 + 0.12 * draw - 0.05 * blow))
        pipes(p, -0.8 * draw + 1.7 * blow + 0.25 * quake, 9 * blow - 5 * draw, 1.5 * quake)
        legs(p, {"L": (0.33, 0.20, 0, 0), "R": (0.37, -0.20, 0, 0)}, {"L": (-0.60 + 0.10 * sit, 0.23, 0, -14 * sit), "R": (-0.56 + 0.10 * sit, -0.23, 0, -14 * sit)})
        for sd, q in SIDES:
            p.turn(f"ear.{sd}", y=12 * draw + 26 * up + 4 * slow)
        p.turn("tail1", y=14 * sit - 8 * blow, z=8 * slow)
        p.turn("tail2", y=-16 * sit, z=8 * slow)
        p.turn("tail3", y=-16 * sit)
        leash(p, LIES + Vector((0.03 * up, 0, 0)), turn(z=-24), 0)
        p.turn("stalk1", y=-8 * draw + 16 * up + 3 * slow)
        p.turn("stalk2", y=14 * up + 4 * slow)
        p.size("bud", 1 + 0.55 * blow + 0.08 * quake)

    ORDER = (5, 6, 3, 4, 1, 2, 0)
    kept = {}

    def death(p, t):
        """It calls once more, and it will not come; the pipes fall out of its back one after the other. It lies down. Then the hand gets up on its
        fingers, comes to it along the leash, and strokes its head: once, twice, three times. The tail knows before the dog does."""
        s = t * 6.2
        hit = ease(s, (0, 0), (0.14, 1, "out"), (0.5, 0.3), (0.8, 0))
        reel = math.sin(s * 9) * hit
        try_ = ease(s, (0.30, 0), (0.75, 1), (1.00, 1), (1.45, 0))
        crack = math.sin(s * 40) * try_
        front = ease(s, (1.10, 0), (1.65, 1, "in"))
        rear = ease(s, (1.40, 0), (1.95, 1, "in"))
        j = settle(s, 1.95, 1, 4, 6) if s > 1.95 else 0
        rest_ = ease(s, (1.75, 0), (2.35, 1))
        hear = ease(s, (2.60, 0), (2.80, 1), (3.50, 0.8), (3.80, 0))
        love = ease(s, (3.55, 0), (3.90, 1))
        sigh = ease(s, (4.95, 0), (5.25, 1), (5.75, -0.6))
        down = 0.5 * front + 0.5 * rear
        p.move("waist", -0.10 * hit, 0.04 * reel, -0.045 - 0.575 * down + 0.02 * max(j, 0))
        p.turn("waist", x=5 * reel, y=-10 * hit - 6 * try_ + 16 * front - 16 * rear)
        p.turn("chest", y=-4 * try_ + 1.5 * j, x=3 * reel)
        p.turn("neck", y=8 - 22 * try_ + 57 * rest_ - 9 * hear + 2 * j, x=3 * love)
        p.turn("head", y=4 - 20 * hit - 18 * try_ + 1.5 * crack - 65 * rest_ + 4 * hear + 3 * love, z=10 * reel + 15 * hear - 2 * love, x=5 * love)
        p.turn("jaw", y=5 + 26 * hit + 22 * try_ * (1 - rest_) + 3 * crack - 4 * rest_)
        breath = math.sin(s * 5.2) * (1 - love * 0.5)
        p.size("bellows", (1, 1 + 0.05 * breath * (s > 1.5) + 0.08 * try_ + 0.09 * sigh, 1 - 0.04 * down + 0.03 * sigh))
        for sd, q in SIDES:
            x0, h0 = FRONT[sd][0], HIND[sd][0]
            legs(p, {sd: (x0 + (0.80 - x0) * front, q * (0.20 + 0.015 * front), 0.06 * math.sin(math.pi * front), -80 * front)},
                 {sd: (h0 + (-0.30 - h0) * rear, q * (0.20 + 0.10 * rear), 0.03 * math.sin(math.pi * rear), -66 * rear)}, (-1, 0.5, 0.25 * front), (1, 0.5 + 0.4 * rear, 0.4 * rear))
        # the pipes
        pipes(p, -0.3 * hit + 0.6 * try_, 2 * hit, 3 * crack)
        for n, i in enumerate(ORDER):
            at = 0.62 + 0.19 * n
            if s < at:
                kept[i] = (p.world(f"pipe{i}")[1].copy(), p.world(f"pipe{i}")[0].copy())
                continue
            q = 1 if (B.PIPES[i][1] > 0 or i == 0) else -1
            way = turn(z=(20 * n - 50) * q) @ Vector((-0.25, q, 0))
            up_ = Vector(B.pipe_way(i))
            lies = up_.rotation_difference(Vector((way.x, way.y, 0.0)).normalized()).to_matrix()
            v = way.normalized() * (0.62 + 0.10 * (n % 3)) + Vector((-0.20, 0, 1.3))
            toss(p, f"pipe{i}", s, at, kept[i][0], tuple(v), (0, 0, 0), B.PIPES[i][3] + 0.01, kept[i][1], lies)
            p.size(f"pipe{i}", 1)
        for sd, q in SIDES:
            p.turn(f"ear.{sd}", y=16 * hit + 10 * try_ - 24 * hear + 22 * love, x=-q * 14 * hear + q * 8 * love)
        wag = math.sin((s - 3.3) * 15) * ease(s, (3.25, 0), (3.5, 0.6), (3.9, 1), (4.7, 1), (5.2, 0.3), (5.5, 0))
        p.turn("tail1", y=-4 * hit + 16 * rear - 14 * abs(wag) - 6 * hear, z=30 * wag)
        p.turn("tail2", y=-34 * rear, z=18 * wag)
        p.turn("tail3", y=-30 * rear, z=14 * wag)
        # the hand
        crown, nape = p.point("head", Vector(B.O) + Vector((-0.17, 0.05, 0.165))), p.point("neck", Vector((0.46, 0.06, 1.33)))
        near = Vector((0.74, 0.50, 0.06))
        wake = ease(s, (2.35, 0), (2.60, 1), (2.75, 1), (2.85, 0))
        go = ease(s, (2.80, 0), (3.50, 1, "line"))
        climb = ease(s, (3.50, 0), (3.90, 1))
        step_ = abs(math.sin(go * math.pi * 6)) * (0 < go < 1)
        u = ((s - 3.90) / 0.48) if s > 3.90 else 0
        n = min(int(u), 3)
        f = u - n if n < 3 else 1.0
        if n >= 3:
            k, lift = 0.55, 0.0                                                          # and there it stays
            k = 1.0 + (0.55 - 1.0) * ease(u, (3.0, 0), (3.5, 1))
            lift = 0.05 * math.sin(math.pi * ease(u, (3.0, 0), (3.5, 1)))
        else:
            k = ease(f, (0, 0), (0.62, 1), (1.0, 0 if n < 2 else 1))
            lift = 0.07 * math.sin(math.pi * max(0, (f - 0.62) / 0.38)) * (n < 2)
        pet = crown.lerp(nape, k * 0.9) + Vector((0, 0.05, 0.05 + lift))
        way = LIES.lerp(near, go) + Vector((0, 0.10 * math.sin(math.pi * go), 0.045 * (go > 0) * (go < 1) + 0.05 * step_ + 0.05 * wake))
        H_ = way.lerp(pet, climb) + Vector((0, 0.02, 0.16)) * math.sin(math.pi * climb)
        R0 = turn(z=-24 + 62 * go).to_quaternion()
        R1 = turn(x=4, y=12, z=-100 - 26 * k * (climb >= 1)).to_quaternion()
        if R0.dot(R1) < 0:
            R1.negate()
        R = R0.slerp(R1, climb).to_matrix() @ turn(y=14 * step_ - 16 * wake)
        leash(p, H_, R, 26 * wake + 22 * step_ + 9 * climb - 7 * lift / 0.07, 0.34 - 0.10 * climb)
        p.turn("stalk1", y=-12 * hit + 12 * try_ + 16 * rest_ * (1 - hear * 0.3))
        p.turn("stalk2", y=-8 * hit + 12 * try_ + 14 * rest_, x=8 * love)
        flick = 0.2 * math.sin(s * 21) * (s > 5.0)
        p.size("bud", max(0.001, ease(s, (0, 1), (0.10, 1.4), (0.5, 0.9), (4.8, 0.9), (5.5, 0.5), (6.0, 0.001)) * (1 + flick)))

    m.info["stride"] = stride
    m.info["look"] = {"head": 0.5}
    m.clip("idle", 7.0, idle, True, after(True, (-0.3, 0.3, 0)))
    m.clip("walk", 1.0, walk, True, after(True, (-2.0, 0, 0)))
    m.clip("attack", 1.5, attack, False, after(False), hit=0.40)
    m.clip("act0", 2.8, howl, False, after(False), hit=0.80)
    m.clip("death", 6.2, death, False, after(False, floor=0.06), fades=[5.2, 6.1])
