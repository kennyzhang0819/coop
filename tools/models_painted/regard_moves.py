"""How the Regard moves: it has no body to speak with, so all is said by lids, crown and light. It floats like something that weighs nothing and
minds nothing; only the eye is ever quick. Seconds are the game's (data/heroes.json): the blow of each skill falls at `hit`."""
import math

from mathutils import Matrix, Vector

from model import ease, hang, settle, wave

UP, LOW = 5, 3


def clips(m):
    m.info["stride"] = 3.0
    face = Vector(m.face)

    def lids(p, k, wink=0.0):
        """k: 0 shut, 1 as it looks about, 1.5 wide open. The lames slide over one another."""
        k = max(0.0, k)
        for i in range(UP):
            p.turn(f"u{i}", y=-(-6 + 31 * i * 1.0) * (1 - min(k, 1)) - (44 + 24 * i) * min(k, 1) - 17 * max(0, k - 1))
        for i in range(LOW):
            p.turn(f"l{i}", y=(6 + 27 * i) * (1 - min(k, 1)) + (35 + 20 * i) * min(k, 1) + 12 * max(0, k - 1))

    def crown(p, open_=1.0, lean=0.0, wave_=None):
        """open_: 1 the whole fan, 0 folded behind it; lean: degrees forward."""
        p.turn("crown", y=lean)
        for k, (b, a) in enumerate(m.fan):
            off = -a * 0.62 * (1 - open_) + (wave_(k) if wave_ else 0)
            p.r[b] = Matrix.Rotation(math.radians(-off), 3, face) @ p.r[b]

    def look(p, yaw=0.0, down=0.0, wide=1.0, slit=1.0):
        """The iris goes ahead, the whole eye follows a little."""
        p.turn("eye", y=-24 + down * 0.45)       # it is looked at from above, so it looks up
        p.turn("eye", z=yaw * 0.5)
        p.turn("iris", y=down * 0.5)
        p.turn("iris", z=yaw * 0.45)
        p.size("iris", (1, wide, wide))
        p.size("pupil", (1, slit, 1.0 / max(0.6, slit ** 0.3)))

    def trail(loop, wind=(0, 0, 0)):
        def after(poses, seconds):
            for s, js in enumerate(m.strands):
                hang(poses, seconds, [(f"t{s}{i}", js[i + 1]) for i in range(3)], loop, stiff=46, damp=5.5, weight=0, wind=wind, limit=75, floor=0.03)
        return after

    def float_(p, t, n=1, k=1.0):
        p.move("all", 0.015 * k * wave(t, n, 0.3), 0.02 * k * wave(t, n, 0.1), 0.055 * k * wave(t, n))

    def idle(p, t):
        """Looks at one thing, at another, blinks between; narrows at the third."""
        s = t * 7.0
        float_(p, t, 2)
        yaw = ease(s, (0.8, 0), (0.92, 34), (2.5, 34), (2.64, -30), (4.3, -30), (4.45, 0))
        down = 6 + ease(s, (0.8, 0), (0.92, 14), (2.5, 14), (2.64, 4), (4.3, 4), (4.45, 0))
        shut = ease(s, (2.47, 0), (2.56, 1), (2.60, 1), (2.76, 0)) + ease(s, (5.6, 0), (5.72, 1), (5.78, 1), (6.02, 0))
        narrow = ease(s, (3.1, 0), (3.3, 0.38), (4.1, 0.38), (4.3, 0))
        lids(p, (1.0 - narrow) * (1 - shut))
        look(p, yaw, down, 1 + 0.06 * wave(t, 3), 1 - 0.3 * narrow)
        p.turn("all", x=2.5 * wave(t, 1, 0.2), z=yaw * 0.10, y=2 * wave(t, 2, 0.15))
        crown(p, 0.90 + 0.05 * wave(t, 2, 0.3) - 0.10 * narrow - 0.06 * shut, 3 * wave(t, 2, 0.4), lambda k: 2.2 * wave(t, 2, k * 0.09))

    def walk(p, t):
        """Leans into it, the crown folds in the wind, all that hangs streams behind."""
        float_(p, t, 1, 0.8)
        p.turn("all", y=9 + 1.5 * wave(t, 1, 0.2), x=3 * wave(t, 1, 0.4))
        lids(p, 0.86)
        look(p, 5 * wave(t, 1, 0.1), -3)
        crown(p, 0.66 + 0.04 * wave(t, 1, 0.3), -9, lambda k: 2.5 * wave(t, 1, k * 0.13))

    def attack(p, t):
        """A glance: narrows, and then it has looked at you."""
        s = t * 0.6
        k = ease(s, (0, 0), (0.06, -1, "out"), (0.10, 1, "in"), (0.30, 0.5), (0.6, 0))
        lids(p, 1 + (0.55 * k if k < 0 else 0.42 * k))
        look(p, 0, 4, 1 + 0.16 * max(0, k), 1 - 0.25 * max(0, -k) + 0.9 * max(0, k))
        p.move("all", -0.07 * max(0, k), 0, 0)
        p.turn("all", y=-4 * max(0, k))
        crown(p, 0.90 + 0.10 * k, 5 * k)

    def beam(p, t):
        """Q: everything it has in one line. Shuts for a moment, and then the eye is open as wide as it goes."""
        s = t * 0.95
        load = ease(s, (0, 0), (0.09, 1, "out"), (0.15, 0, "in"))
        out = ease(s, (0.10, 0), (0.155, 1, "in"), (0.48, 0.9), (0.95, 0))
        jar = settle(s, 0.15, 1, 6, 5)
        lids(p, 1 - 0.9 * load + 0.75 * out)
        look(p, 0, 3, 1 - 0.3 * load + 0.34 * out, 1 - 0.4 * load + 1.6 * out)
        p.move("all", 0.06 * load - 0.24 * out, 0, 0.03 * jar)
        p.turn("all", y=6 * load - 9 * out + 2 * jar)
        crown(p, 0.90 - 0.55 * load + 0.16 * out, -10 * load + 16 * out, lambda k: 3 * out * math.sin(s * 70 + k * 2.1) * (s < 0.6))

    def blink(p, t):
        """W: shuts, and is not there; opens, and is. It is moved at `hit`, while shut."""
        s = t * 0.6
        shut = ease(s, (0, 0), (0.045, 1, "in"), (0.09, 1), (0.20, 0, "out"))
        small = ease(s, (0.0, 1), (0.05, 0.10, "in"), (0.07, 0.10), (0.17, 1.10, "out"), (0.30, 1))
        lids(p, (1 - shut) * (1 + 0.45 * ease(s, (0.10, 0), (0.20, 1), (0.55, 0))))
        look(p, 0, 3, 1, 1 + 0.6 * ease(s, (0.10, 0), (0.20, 1), (0.5, 0)))
        p.size("all", (small, small, 0.5 + 0.5 * small))
        crown(p, 0.90 - 0.9 * shut + 0.14 * ease(s, (0.10, 0), (0.20, 1), (0.55, 0)), -24 * shut)

    def stare(p, t):
        """E: will not look away. The fan stands up round it, every eye of it at the same one."""
        s = t * 1.3
        k = ease(s, (0, 0), (0.10, 1, "out"), (0.95, 1), (1.3, 0))
        beat = 0.5 + 0.5 * math.sin(s * 24)
        lids(p, 1 + 0.5 * k)
        look(p, 0, 5 * k + 4, 1 + 0.12 * k + 0.05 * k * beat, 1 - 0.45 * k)
        p.move("all", 0.10 * k, 0, 0.10 * k)
        p.turn("all", y=5 * k)
        crown(p, 0.90 + 0.12 * k, 30 * k, lambda i: 1.3 * k * math.sin(s * 40 + i * 1.7))

    def attention(p, t):
        """R, goes round while it lasts: high up, wide open, the crown upright and turning its leaves in the light."""
        float_(p, t, 1, 0.7)
        p.move("all", 0, 0, 0.32)
        lids(p, 1.5 + 0.06 * wave(t, 2))
        look(p, 0, 10, 1.24 + 0.05 * wave(t, 2), 2.2 + 0.3 * wave(t, 2, 0.2))
        p.turn("all", y=6)
        crown(p, 1.04, 26 + 3 * wave(t, 1), lambda k: 5 * wave(t, 1, k / 9.0))

    def hit(p, t):
        s = t * 0.5
        k = settle(s, 0.0, 1, 4, 6)
        wince = ease(s, (0, 0), (0.05, 1, "out"), (0.14, 1), (0.34, 0))
        lids(p, 1 - 0.85 * wince)
        look(p, 0, 4)
        p.move("all", -0.10 * wince, 0.04 * k, 0)
        p.turn("all", y=-10 * wince, x=7 * k)
        crown(p, 0.90 - 0.45 * wince, -12 * wince, lambda i: 4 * k * (-1) ** i)

    def death(p, t):
        """The light goes first. Then the lids, slowly, and then there is nothing that holds it up: it drops, rolls on its crown, lies."""
        s = t * 3.0
        out = ease(s, (0.0, 0), (0.25, 1))
        flick = ease(s, (0.25, 0), (0.32, 0.5), (0.42, 0.1), (0.50, 0.35), (0.8, 0))
        shut = ease(s, (0.35, 0), (1.05, 1, "in"))
        drop = ease(s, (0.85, 0), (1.30, 1, "in"))
        jar = settle(s, 1.30, 1, 3.2, 5) if s > 1.30 else 0
        p.size("pupil", max(0.02, 1 - out + flick))
        lids(p, (1.0 + 0.4 * ease(s, (0, 0), (0.1, 1), (0.35, 0))) * (1 - shut))
        p.turn("iris", y=26 * shut)
        p.move("all", -0.10 * drop, 0.10 * drop, 0.10 * ease(s, (0, 0), (0.3, 1), (0.85, 0.6), (1.0, 0)) - 0.66 * drop + 0.07 * abs(jar))
        p.turn("all", y=-12 * out * (1 - drop) + 20 * drop + 3 * jar, x=24 * drop + 5 * jar)
        crown(p, 0.90 - 0.35 * out - 0.35 * shut + 0.35 * drop, -14 * out + 10 * drop, lambda i: (9 * ((i * 37) % 5 - 2) * drop) + 3 * jar * (-1) ** i)

    def rise(p, t):
        """Back again: a closed bud comes down out of the light, and opens leaf by leaf."""
        s = t * 1.8
        k = ease(s, (0, 0), (0.5, 1, "out"))
        open_ = ease(s, (0.55, 0), (0.95, 1, "out"))
        p.move("all", 0, 0, 1.6 * (1 - k))
        p.size("all", 0.25 + 0.75 * k)
        p.turn("all", z=-200 * (1 - ease(s, (0, 0), (0.9, 1, "out"))))
        lids(p, 1.4 * ease(s, (0.80, 0), (0.95, 1, "out"), (1.8, 0.715)))
        look(p, 0, 4, 1, 1 + 0.8 * ease(s, (0.8, 0), (0.95, 1), (1.6, 0)))
        crown(p, 0.90 * open_ + 0.20 * ease(s, (0.55, 0), (1.0, 1), (1.6, 0)), -26 * (1 - open_), lambda i: -m.fan[i][1] * 0.25 * (1 - ease(s, (0.55 + 0.05 * abs(i - 4), 0), (0.85 + 0.05 * abs(i - 4), 1))))

    m.clip("idle", 7.0, idle, True, trail(True))
    m.clip("walk", 1.6, walk, True, trail(True, (-22, 0, 6)))
    m.clip("attack", 0.6, attack, False, trail(False), hit=0.10, upper="eye")
    m.clip("beam", 0.95, beam, False, trail(False), hit=0.15)
    m.clip("blink", 0.6, blink, False, trail(False), hit=0.05)
    m.clip("stare", 1.3, stare, False, trail(False), hit=0.10)
    m.clip("attention", 2.0, attention, True, trail(True))
    m.clip("stagger", 0.5, hit, False, trail(False))
    m.clip("death", 3.0, death, False, trail(False))
    m.clip("born", 1.8, rise, False, trail(False))
