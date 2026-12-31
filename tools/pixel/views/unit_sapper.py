"""The Sapper: sealed plate, a shoulder of a gun. From behind: a rack with four drums of shells, their caps lit, between two great
pauldrons; from ahead: the slit of the helm, the seal on the chest, a mouth one can put a fist in."""
from walker import *
from fall import *
import humans

CELL, FOOT = 57, 37


class Sapper(Look):
    make, kind = humans.build, "sapper"
    geo, k = rig.HEAVY, 1.08
    ramps = ("mech", "mech_dark", "gold", "orange")
    head_z, head_f, body_z, hip_z, hip_s, sh_z, sh_s = 14.4, 0.8, 6, 6, 3.4, 13, 5.6
    leg, leg_w, sleeve, arm_w, glove = "mech", 4, "mech_dark", 3, "mech_dark"
    slope = 0.42
    spread = 2.0
    lead = 4.8
    leads = {"back": 6.4}
    two = True
    face_near, gun_near = 15, 13
    mouth = ([".34455.", "3ghhij4", "3gAAAi4", "2gAmAi4", "2gAAAh3", "1fgghh3", ".12233."], ("mech_dark", "mech", "gold", "orange"), (3, 3))
    weapon = ([
        "....3444.......",
        "...34no45..3445",
        "4334lnon4444imh",
        "42333lm33333hnh",
        "3.1222222222gmg",
        "..12.33.....112",
        "..11..2........",
    ], ("mech_dark", "mech", "gold", "orange"), (4, 4), (15, 3))
    HEAD = {
        "back": ((4, 8), [
            "...344...",
            "..23445..",
            ".2234455.",
            ".2233445.",
            "12233444.",
            "122334440",
            "112233340",
            ".1122233.",
            "..ghhii..",
        ]),
        "front": ((4, 8), [
            "...344...",
            "..33455..",
            ".2334455.",
            ".2344455.",
            "122344555",
            "12AAAAAAA",
            "12AkllmlA",
            ".122AA334",
            "..12A23..",
        ]),
    }
    BODY = {
        "back": ((6, 8), [
            "...AbccddA...",
            "..AbbccccdA..",
            "..AbbbcccdA..",
            "..AabbbccdA..",
            "..Aabbbbcc...",
            "...fgghhii...",
            "...1223344...",
            "...1122334...",
            "....12233....",
        ]),
        "front": ((6, 8), [
            "...23344455..",
            "..2233444555.",
            "..223ghhg445.",
            "..22gmonmh44.",
            "..122glmg344.",
            "...1223g334..",
            "...fgghhhii..",
            "...12233444..",
            "....122334...",
        ]),
    }

    def legs(self, sc, hip, foot, near, dark):
        knee = ((hip[0] + foot[0]) / 2 + 0.6, foot[1], (hip[2] + foot[2]) / 2 + 0.6)
        sc.limb([hip, knee, (foot[0], foot[1], foot[2] + 2)], "mech", 4, dark, near)
        if sc.way.n < 0:
            x, y = (round(v) for v in sc.way.at(*knee))
            sc.add(sc.way.far(*knee[:2]) - near - 1.5, lambda f: f.paint({(x + i, y + j): ("gold", (4 if j == 0 else 2) - dark) for i in range(-1, 2) for j in range(2)}))
        else:
            x, y = (round(v) for v in sc.way.at(*knee))
            sc.add(sc.way.far(*knee[:2]) - near - 1.5, lambda f: f.dot("gold", 3 - dark, (x - 2, y), (x - 1, y), (x, y), (x + 1, y)))

    def boots(self, sc, f, s, z, near, dark):
        x, y = sc.way.at(f, s, z)
        x, y = math.floor(x + 0.5) - 2, math.floor(y + 0.5)
        rows = [".2333.", "123334", "223344"] if sc.way.n < 0 else [".2334.", "122334", "012234"]
        sc.add(sc.way.far(f, s) - near, lambda g: g.paint({(x + i, y - 2 + j): (("mech", max(1, int(ch) - dark)) if ch != "0" else ("mech", 0)) for j, r in enumerate(rows) for i, ch in enumerate(r) if ch != "."}))

    def behind(self, sc, at, p, view):
        up = sc.way.n > 0
        t = p.t
        if up:  # the rack and its drums
            x, y = (round(v) for v in sc.way.at(*at(-4.2, 0, 13)))

            def rack(f):
                f.g(x - 5, y - 6, [
                    ".344.344...",
                    "34453445.  ",
                    "3mn43mn4   ",
                    "3no33no3   ",
                    "2lm32lm3   ",
                    "ghhhghhhi  ",
                    "3mn43mn4   ",
                    "3no33no3   ",
                    "2lm32lm3   ",
                    ".1222122.  ",
                    "..1....1   ",
                ], "mech_dark", "mech", "gold", "orange", rim=True)
                g = 5 if math.sin(2 * math.pi * t) > -0.2 else 4
                f.dot("orange", g, (x - 3, y - 3), (x + 1, y - 3), (x - 3, y + 1), (x + 1, y + 1))
            sc.add(-9.8, rack)
        else:
            x, y = (round(v) for v in sc.way.at(*at(-4, 3.4, 17)))
            sc.add(9, lambda f: f.g(x - 3, y - 2, [" 344 34", "3mn3445", "3no3mn4", "2lm3no3", " 122lm2"], "mech_dark", "mech", "gold", "orange"))

    def over(self, sc, at, p, view):
        for s in (6.4, -6.4):
            far = sc.way.far(-0.4, s) > 0
            x, y = sc.way.at(*at(-0.4, s, 14.6))
            if far and sc.way.n < 0:  # out from behind the helm
                x, y = x + 3, y + 3
            x, y = round(x), round(y)
            wide = ["..3444..", ".344555.", "33445555", "23344455", "22334445", "12233444", "ghhhiiii", ".122333."] if s > 0 or not far else ["..3444.", ".344455", "2334455", "2233445", "1223344", "ghhhiii", ".12233."]
            dim = lambda f, far=far, x=x, y=y, wide=wide: f.g(x - 4, y - 4, [r if not far else r.replace("2", "1").replace("3", "2").replace("4", "3").replace("5", "4") for r in wide], "mech", "mech_dark", "gold", rim=True)
            sc.add((-9.0 if far else -11.5) if sc.way.n < 0 else (0.5 if far else -21), dim)


def side():
    """A shell goes off in the rack: thrown forward on his face, the plate smoking."""
    a = was("sapper", 1, "hit@2")
    out = []
    for i, (deg, dx, dy, k, hot) in enumerate(((0, 0, 0, 0, 1.0), (12, 2, -2, 0, 1.5), (38, 5, -3, 1, 1.0), (72, 8, 0, 1, 0.5), (86, 9, 0, 2, 0.3), (86, 9, 0, 2, 0.12))):
        f = Fig()
        b = tilt(a, (0, -6), deg, (dx, dy))
        b = rest_on(squash(b, 0.8 if i == 3 else 0.58), 1) if i > 2 else b
        stamp(f, char(b, k) if k != 1 else {q: (c[0], max(min(1, c[1]), c[1] - 1)) if isinstance(c, tuple) and c[0] != "orange" else c for q, c in b.items()})
        top = min(y for (x, y) in b if abs(x - (-10 + dx + i)) < 3) if any(abs(x - (-10 + dx + i)) < 3 for x, _ in b) else -10
        blaze(f, (-10 + dx + (i if i < 3 else 2), max(top, -20) + 5), 5 * hot, 11 * hot, i)
        embers(f, (-9, -16), i, 7 if i < 4 else 2, 5.0)
        out.append(f)
    return {"clips": {"death": out}, "cell": 75, "foot": 50}


def views():
    me = Sapper()
    return {"side": side(), "back": me.aimed("back", (22, 45, 67, 88)), "front": me.aimed("front", (-22, -45, -67, -88))}
