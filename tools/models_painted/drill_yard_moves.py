"""How the Sky Yard lives: it ruffles its feathers. When something is built the hatch opens and the wings beat until the new ship hangs in
the air over the yard; then it goes down again to have its paint."""
import math

from model import ease, hang, settle, wave


def clips(m, flag, n):
    def trailing(loop):
        def after(poses, s):
            hang(poses, s, flag, loop, stiff=8, damp=2.6, weight=2.0, wind=(7, 1.0, 1.0), limit=70)
        return after

    def wings(p, beat, fold=0.0, lag=0.0):
        """beat: degrees the wing goes down; fold: how far the feathers close up on each other, 0 to 1."""
        for w, s in enumerate((1, -1)):
            p.turn(f"wing{w}", y=s * beat, x=-0.35 * beat)
            for i in range(n):
                p.turn(f"quill{w}{i}", y=s * (fold * (-13) * (n - 1 - i) + lag * (n - 1 - i) / (n - 1)))

    def signs(p, smoke, steam, spark=0.0):
        for b, k in (("smoke", smoke), ("steam", steam), ("steam2", steam), ("spark", spark)):
            p.size(b, max(k, 0.001))

    def ship(p, up, t=0.0):
        p.move("lift", 0, 0, -0.44 + 1.25 * up + 0.03 * wave(t, 3) * up)
        p.size("lift", 0.001 if up < 0.01 else 1.0)
        p.turn("lift", x=4 * wave(t, 3, 0.2) * up, z=10 * wave(t, 1) * up)

    def hatch(p, k):
        for i, s in enumerate((-1, 1)):
            p.turn(f"leaf{i}", y=s * 112 * k)

    def idle(p, t):
        ruffle = ease(t, (0.55, 0), (0.60, 1), (0.74, 1), (0.82, 0))
        wings(p, 3 * wave(t, 1) + 2.0 * ruffle * wave(t, 20), 0.10 + 0.12 * wave(t, 1, 0.2) + 0.55 * ruffle)
        hatch(p, 0)
        ship(p, 0)
        signs(p, 0.6, 0.0)

    def work(p, t):
        open_ = ease(t, (0.02, 0), (0.12, 1.05, "out"), (0.15, 1), (0.84, 1), (0.94, 0, "in"))
        hatch(p, open_)
        up = ease(t, (0.14, 0), (0.46, 1), (0.60, 1), (0.84, 0))
        hard = ease(t, (0.08, 0), (0.18, 1), (0.50, 1), (0.66, 0.5), (0.80, 0.5), (0.95, 0))
        b = math.sin(2 * math.pi * 8 * t)
        wings(p, hard * (4 + 19 * b) + 3 * wave(t, 1) * (1 - hard), 0.10 + 0.12 * wave(t, 1, 0.2) * (1 - hard), hard * 9 * math.sin(2 * math.pi * 8 * t - 1.0))
        ship(p, up, t)
        signs(p, 1.0, 1.2 * ease(t, (0.02, 0), (0.06, 1), (0.30, 0.3), (0.84, 0.3), (0.95, 0)), ease(t, (0.02, 0), (0.05, 1), (0.13, 1), (0.16, 0)))

    def death(p, t):
        """It tries to fly: two great beats, then one wing breaks off over the yard and the other sinks."""
        s = t * 2.6
        beat = 24 * math.sin(2 * math.pi * 1.7 * s) * (1 - ease(s, (0.75, 0), (1.05, 1)))
        fall = ease(s, (0.85, 0), (1.45, 1, "in"))
        wings(p, beat, 0.1)
        j = settle(s, 1.45, 1, 4, 6)
        p.turn("wing0", y=34 * fall, x=58 * fall + 4 * j).move("wing0", 0.18 * fall, -0.55 * fall, -0.78 * fall)
        p.turn("wing1", y=-50 * ease(s, (1.0, 0), (1.9, 1)) + 3 * settle(s, 1.9, 1, 4, 6))
        for i in range(n):
            p.turn(f"quill0{i}", y=(i * 37 % 23 - 11) * fall).turn(f"quill1{i}", y=-(i * 29 % 19 - 9) * fall)
        hatch(p, 0.75 * fall)
        ship(p, 0)
        sink = ease(s, (1.1, 0), (1.6, 1, "in"))
        p.move("house", 0, 0, -0.12 * sink).turn("house", x=2.5 * sink, y=-2 * sink)
        p.turn("stack0", y=48 * ease(s, (0.9, 0), (1.5, 1, "in")), x=-10 * sink)
        signs(p, 1 - sink, 1.5 * fall)
    m.clip("idle", 6.0, idle, True, trailing(True))
    m.clip("work", 6.4, work, True, trailing(True))
    m.clip("death", 2.6, death, False, trailing(False))
