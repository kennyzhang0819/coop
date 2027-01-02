"""The icons of Last Stand: what each hero does by himself and his four skills, each hero in his own colours, and the gates and the keep. Run by icons.py."""
import math
from icons import *  # noqa: F401,F403
from icons_more import flame, skull, drop

# black, red and ember; ivory and teal; black green and acid
COAL, GORE, EMBER = '#3a2a34', '#c8202a', '#ff8a5c'
GORY = ('#4a0a16', '#c8202a', '#ff8a5c')
COALS = ('#140c14', '#3a2832', '#8a5a5c')
IVORY, TEAL = '#ece4cc', '#17b3a4'
TEALS = ('#0a4a4a', '#14a898', '#a8fff0')
MOULD, ACID = '#2c4a26', '#9be31a'
MOULDS = ('#14240f', '#33562a', '#8ac04a')
ACIDS = ('#3a6a10', '#96d81e', '#f2ffa0')


# --- the Long Hunger ---

def maw(c, x, y, r, teeth=14, open_=0.72):
    for i in range(teeth):
        a = i * 360 / teeth
        c.form(c.poly(turned([(x - r * .16, y - r * .84), (x + r * .16, y - r * .84), (x + r * .05, y - r * 1.34)], a, (x, y)), .6), COAL, 4, 1.1, tones=COALS, seed=i)
    c.form(c.disc(x, y, r), COAL, r * .3, 1.1, tones=COALS)
    c.form(c.disc(x, y, r * open_ + 3), GORE, 4, 1, tones=GORY, ink=1)
    c.lay(c.disc(x, y, r * open_ - 2), rgb('#2a040a'))
    for i in range(teeth):
        a = i * 360 / teeth + 9
        c.form(c.blob(turned([(x - r * .13, y - r * open_), (x + r * .15, y - r * open_), (x + r * .16, y - r * .34), (x + r * .02, y - r * .2)], a, (x, y))), GORE, 4, 1.1, tones=GORY, ink=.8, seed=i)
    c.glow(x, y, r * .5, '#ffb070', .95)


def h_maw(c):
    maw(c, 50, 50, 35)


def h_pounce(c): # it lands, and the ground bursts
    c.form(c.poly([(50, 60), (62, 72), (84, 58), (78, 76), (99, 80), (80, 88), (84, 98), (16, 98), (20, 88), (1, 80), (22, 76), (16, 58), (38, 72)], .8), EMBER, 7, 1, tones=GORY)
    c.lay(c.disc(50, 86, 24, 7), rgb('#ffe0a0'), .9)
    for x, h in ((14, 30), (28, 16), (72, 16), (86, 30)):
        c.stroke([(x, h - 14), (x, h + 12)], EMBER, 5, ends=1.5, a=.9)
    for q in (1, -1):
        for o, d in ((26, 84), (38, 72)):
            c.form(c.line([(50 + q * 14, 40), (50 + q * (o + 6), 34), (50 + q * o, d)], 8, True, 1.5), COAL, 4, 1.1, tones=COALS, seed=o + q)
    maw(c, 50, 42, 23, 11)


def h_spew(c): # a burst of it, wide at the end
    for x, y, r, k in ((92, 20, 12, 0), (94, 52, 14, 1), (88, 84, 12, 2), (72, 32, 12, 3), (74, 72, 12, 4), (66, 52, 14, 5), (48, 42, 9, 6), (48, 60, 9, 7)):
        c.form(c.wobble(c.disc(x, y, r), 1.5, 6, k), (GORE, EMBER)[k % 2], r * .7, 1.1, tones=GORY, seed=k)
        c.lay(c.disc(x - r * .3, y - r * .3, r * .22), rgb('#fff0d0'), .9)
    for x, y, r in ((62, 12, 5), (58, 90, 5), (40, 28, 3.5), (78, 52, 4)):
        c.form(c.disc(x, y, r), EMBER, 3, 1, tones=GORY, seed=x)
    maw(c, 24, 52, 19, 10)


def h_swallow(c): # one goes in
    maw(c, 50, 60, 31)
    c.form(c.line([(50, 30), (50, 52)], 15, True), BONE, 6, 1.1)
    c.form(c.disc(50, 20, 12), BONE, 7, 1.1)
    for a in ([(44, 34), (28, 22)], [(56, 34), (72, 22)]):
        c.form(c.line(a, 7, True), BONE, 3, 1.1)
    for x in (46, 54):
        c.lay(c.disc(x, 20, 2.6, 3.4), rgb('#2a0a14'))


def h_famine(c): # all of them, drawn in
    for i in range(7):
        a = i * 360 / 7
        c.form(c.line(turned([(50, 2), (70, 8), (72, 26)], a), 8, True, 2), GORE, 4, 1.1, tones=GORY, seed=i)
        c.form(c.poly(turned([(62, 22), (82, 24), (68, 38)], a), .6), EMBER, 4, 1.1, tones=GORY, seed=i)
    maw(c, 50, 50, 21, 10)


# --- the Regard ---

def eye(c, x, y, r, lid=1.0, iris=.56, ball=IVORY):
    c.form(c.disc(x, y, r), ball, r * .45, 1.1)
    if iris:
        c.form(c.disc(x, y, r * iris), TEAL, r * .2, 1.1, tones=TEALS, ink=1.1)
        c.lay(c.disc(x, y, r * iris * .42, r * iris * .62), rgb('#04181c'))
        c.lay(c.disc(x - r * .2, y - r * .24, r * .11), rgb('#ffffff'))


def h_gaze(c):
    for d in (-60, -36, -12, 12, 36, 60):
        c.form(c.poly(turned([(45, 22), (55, 22), (50, 0)], d, (50, 54)), .6), IVORY, 4, 1.1)
    c.form(c.blob([(2, 54), (22, 30), (50, 20), (78, 30), (98, 54), (78, 78), (50, 88), (22, 78)]), IVORY, 12, 1.1)
    c.form(c.disc(50, 54, 25), TEAL, 9, 1.1, tones=TEALS, ink=1.3)
    c.lay(c.disc(50, 54, 9, 15), rgb('#04181c'))
    c.lay(c.disc(41, 44, 5), rgb('#ffffff'))


def h_beam(c):
    t = lambda p: turned(p, -38, (24, 72))
    c.form(c.poly(t([(24, 60), (118, 52), (118, 92), (24, 84)]), .5), TEAL, 9, 1, tones=TEALS)
    c.lay(c.poly(t([(24, 67), (118, 64), (118, 80), (24, 77)]), .5), rgb('#f2fffa'), .95)
    eye(c, 25, 72, 23, iris=.62)


def h_blink(c): # gone here, there again
    for x, y, r in ((40, 62, 5), (50, 50, 4), (58, 42, 3.4)):
        c.form(c.disc(x, y, r), TEAL, 3, 1, tones=TEALS)
    c.lay(c.disc(25, 74, 21), rgb('#0e5a58'), .55)
    for i in range(8):
        c.stroke(arc(25, 74, 21, i * 45, i * 45 + 26, 6), '#7ffff0', 3.4)
    for i in range(8):
        c.form(c.poly(turned([(65, 8), (73, 8), (69, -8)], i * 45, (69, 32)), .4), '#7ffff0', 3, 1, tones=TEALS, seed=i)
    eye(c, 69, 32, 24)


def h_stare(c): # held by a look
    c.form(c.blob([(4, 30), (28, 12), (50, 8), (72, 12), (96, 30), (74, 44), (50, 48), (26, 44)]), IVORY, 9, 1.1)
    c.form(c.disc(50, 28, 16), TEAL, 7, 1.1, tones=TEALS, ink=1.2)
    c.lay(c.disc(50, 28, 3.6, 12), rgb('#04181c'))
    c.form(c.disc(50, 64, 8), COAL, 5, 1.1, tones=COALS)
    c.form(c.line([(50, 74), (50, 88)], 14, True), COAL, 6, 1.1, tones=COALS)
    for y in (70, 84):
        c.form(c.disc(50, y, 30, 10) * (1 - c.disc(50, y - 1, 24, 6)), TEAL, 3, 1.1, tones=TEALS, ink=1.1, seed=y)


def h_light(c): # a great light from above
    c.form(c.poly([(38, 20), (62, 20), (92, 84), (8, 84)], 1), TEAL, 14, .9, tones=TEALS)
    c.lay(c.poly([(45, 22), (55, 22), (72, 84), (28, 84)], 1), rgb('#eafff8'), .85)
    c.form(c.disc(50, 85, 44, 12), '#b8fff0', 6, 1, tones=TEALS)
    c.lay(c.disc(50, 84, 27, 6), rgb('#ffffff'), .95)
    eye(c, 50, 20, 19)


# --- Underneath ---

def shroom(c, x, y, s, lean=0, cap=ACID, face=False, seed=0):
    t = lambda p: turned([(x + (a - 50) * s, y + (b - 90) * s) for a, b in p], lean, (x, y))
    c.form(c.blob(t([(38, 50), (62, 50), (62, 70), (68, 90), (50, 95), (32, 90), (38, 70)])), '#d8d6a8', 9 * s, 1.1, seed=seed)
    c.form(c.blob(t([(4, 50), (12, 24), (34, 7), (50, 4), (66, 7), (88, 24), (96, 50), (74, 60), (50, 62), (26, 60)])), cap, 17 * s, 1.15, tones=ACIDS if cap == ACID else MOULDS, seed=seed)
    for a, b, r in ((32, 28, 7), (58, 18, 6), (72, 38, 8), (48, 42, 5)):
        q = t([(a, b)])[0]
        c.lay(c.disc(q[0], q[1], r * s, r * s * .85), rgb('#f8ffd0' if cap == ACID else ACID), .95)
    if face:
        for a in (43, 57):
            q = t([(a, 72)])[0]
            c.lay(c.disc(q[0], q[1], 3.4 * s, 5 * s), rgb('#14240f'))


def h_puff(c):
    shroom(c, 52, 96, .86, 0, face=True)
    for x, y, r in ((10, 26, 6), (22, 8, 4.5), (92, 18, 5.5), (6, 56, 4)):
        c.form(c.disc(x, y, r), ACID, 4, 1, tones=ACIDS, seed=x)


def h_cap(c): # thrown
    for a in ((2, 92, 24, 68), (16, 98, 36, 78), (0, 74, 16, 56)):
        c.stroke([(a[0], a[1]), (a[2], a[3])], ACID, 5, ends=1.5)
    t = lambda p: turned(p, 40, (58, 44))
    c.form(c.blob(t([(46, 58), (70, 58), (68, 80), (58, 84), (48, 80)])), '#d8d6a8', 7, 1.1)
    c.form(c.blob(t([(16, 54), (24, 26), (44, 10), (58, 7), (72, 10), (92, 26), (100, 54), (80, 64), (58, 66), (36, 64)])), ACID, 16, 1.15, tones=ACIDS)
    for a, b, r in ((40, 32, 7), (64, 20, 6), (80, 42, 8), (56, 46, 5)):
        q = t([(a, b)])[0]
        c.lay(c.disc(q[0], q[1], r), rgb('#f8ffd0'), .95)


def h_roots(c): # up out of the ground, round whoever stands there
    c.form(c.disc(50, 84, 46, 13), '#3a2c20', 6, .9)
    for i, p in enumerate(([(14, 88), (4, 56), (18, 30), (40, 24)], [(86, 88), (97, 56), (82, 28), (58, 20)], [(34, 92), (28, 66), (40, 48), (60, 46)], [(68, 92), (74, 70), (62, 60), (44, 64)])):
        c.form(c.line(p, 13, True, 3), MOULD, 6, 1.2, tones=MOULDS, seed=i)
        c.form(c.disc(*p[-1], 5.5), ACID, 3, 1, tones=ACIDS, seed=i)
    for x, y, d in ((6, 50, -60), (93, 48, 60), (82, 76, 70), (20, 70, -70)):
        c.form(c.poly(turned([(x - 4, y), (x + 4, y), (x, y - 13)], d, (x, y)), .4), ACID, 3, 1, tones=ACIDS, seed=x)


def h_ring(c): # a ring of them, and it heals who stands inside
    c.lay(c.disc(50, 60, 34, 21), rgb('#3f7a1c'), .8)
    c.glow(50, 58, 30, '#e4ff7a', .9)
    for i in (5, 6, 7, 4, 0, 3, 1, 2):
        a = math.radians(i * 45 + 22)
        shroom(c, 50 + math.cos(a) * 39, 68 + math.sin(a) * 25, .30, 0, ACID if i % 2 else MOULD, seed=i)
    c.form(c.poly([(44, 42), (56, 42), (56, 52), (66, 52), (66, 64), (56, 64), (56, 74), (44, 74), (44, 64), (34, 64), (34, 52), (44, 52)], 1), '#f8ffd0', 4, 1.1, tones=ACIDS)


def h_fruit(c): # everywhere at once
    for x, y, s, l, k in ((18, 56, .42, -14, MOULD), (82, 56, .42, 14, MOULD), (50, 50, .50, 0, MOULD), (30, 78, .50, -8, ACID), (72, 78, .50, 8, ACID), (50, 99, .60, 0, ACID), (12, 98, .36, -10, ACID), (89, 98, .36, 10, ACID)):
        shroom(c, x, y, s, l, k, seed=x)


# --- the fortress ---

STONE, DARKER = '#a49cae', '#6e6680'


def gate_(c, broken):
    for x in (4, 72):
        c.form(c.box(x, 18 if not broken or x == 4 else 40, 24, 78 if not broken or x == 4 else 56, 2), STONE, 9, 1.1, seed=x)
        if not broken or x == 4:
            for i in range(3):
                c.form(c.box(x - 1 + i * 9.5, 8, 7, 13, 1), STONE, 3, 1.1, ink=1.2, seed=i)
    if not broken:
        c.form(c.poly(arc(50, 50, 24, 180, 360) + [(74, 96), (26, 96)], 1), WOOD, 8, 1.1)
        for x in (38, 50, 62):
            c.stroke([(x, 34), (x, 94)], '#5a3422', 2.6)
        for y in (52, 76):
            c.form(c.line([(28, y), (72, y)], 6), STEEL, 3, 1.1, ink=1.1)
        return
    c.lay(c.poly([(28, 44), (72, 52), (72, 94), (28, 94)], 2), rgb('#2a1a1c'), .9)
    c.form(c.poly([(28, 40), (46, 52), (40, 66), (48, 80), (38, 96), (28, 96)], .6), WOOD, 5, 1.1)
    c.form(c.poly(turned([(46, 70), (84, 74), (80, 86), (56, 84), (46, 92)], 16, (64, 80)), .6), WOOD, 5, 1.1)
    for x, y, r in ((50, 93, 9), (66, 95, 7), (84, 34, 6), (92, 92, 8)):
        c.form(c.wobble(c.disc(x, y, r), 1.3, 5, x), DARKER, 4, 1.1, seed=x)


def gate(c):
    gate_(c, False)


def gate_broken(c):
    gate_(c, True)


def tower_(c, x, y, w, h, roof):
    c.form(c.box(x - w / 2, y, w, h, 1.5), STONE, w * .35, 1.1, seed=int(x))
    c.form(c.poly([(x - w * .68, y + 2), (x, y - roof), (x + w * .68, y + 2)], .8), RED, 7, 1.1, seed=int(x))
    c.lay(c.box(x - w * .12, y + h * .2, w * .24, h * .22, 1), rgb('#ffe08a'))


def keep(c):
    tower_(c, 50, 36, 34, 58, 32)
    tower_(c, 19, 56, 24, 38, 22)
    tower_(c, 81, 56, 24, 38, 22)
    c.form(c.poly(arc(50, 80, 10, 180, 360) + [(60, 96), (40, 96)], 1), WOOD, 5, 1.1)
    c.form(c.box(4, 90, 30, 8, 1), DARKER, 4, 1)
    c.form(c.box(66, 90, 30, 8, 1), DARKER, 4, 1)


def keep_broken(c):
    c.form(c.poly([(33, 94), (33, 50), (40, 56), (46, 44), (54, 58), (60, 50), (67, 62), (67, 94)], .6), STONE, 9, 1.1)
    c.form(c.poly([(6, 94), (6, 70), (14, 76), (22, 66), (31, 78), (31, 94)], .6), STONE, 7, 1.1, seed=3)
    c.form(c.poly([(69, 94), (70, 80), (80, 84), (92, 74), (94, 94)], .6), STONE, 7, 1.1, seed=4)
    flame(c, .50, (-2, -24))
    flame(c, .28, (-30, 2))
    for x, y, r in ((42, 94, 8), (60, 95, 7), (20, 95, 6), (84, 95, 7)):
        c.form(c.wobble(c.disc(x, y, r), 1.3, 5, x), DARKER, 4, 1.1, seed=x)


# --- the steps of the trees: one picture for one thing, in the hero's colours ---

OF = {'hunger': (GORE, GORY, EMBER), 'regard': (TEAL, TEALS, '#7ffff0'), 'underneath': (ACID, ACIDS, '#e4ff7a')}


def me(c, hero, x, y, r):
    if hero == 'hunger':
        maw(c, x, y, r * .8, 10)
    elif hero == 'regard':
        eye(c, x, y, r, iris=.6)
    else:
        shroom(c, x, y + r, r / 46, face=r > 20, seed=int(x))


def sand(c, col, tones):
    c.form(c.poly([(24, 10), (76, 10), (56, 50), (76, 90), (24, 90), (44, 50)], 2), '#dcd2c0', 9, 1)
    c.form(c.poly([(34, 26), (66, 26), (51, 48), (49, 48)], 1), col, 5, 1, tones=tones, ink=.9)
    c.form(c.poly([(50, 62), (70, 86), (30, 86)], 1), col, 5, 1, tones=tones, ink=.9)
    for y in (3, 87):
        c.form(c.box(16, y, 68, 11, 3), GOLD, 4, 1.1)


class Step:
    """`k` is what the step does; drawn once for every hero who has it."""
    def __init__(self, k, hero):
        self.__name__, self.k, self.hero = 's_%s_%s' % (k, hero), k, hero

    def __call__(self, c):
        getattr(self, self.k)(c, *OF[self.hero])

    def power(self, c, col, tones, light): # more damage
        c.form(c.poly(star(50, 50, 49, 9, .62), 1), col, 9, 1, tones=tones)
        c.lay(c.poly(star(50, 50, 29, 9, .62), 1), rgb('#fff6d0'), .95)

    def burst(self, c, col, tones, light): # hurts all round it
        for i in range(8):
            c.form(c.poly(turned([(43, 27), (57, 27), (50, 1)], i * 45), .6), col, 4, 1, tones=tones, seed=i)
        me(c, self.hero, 50, 50, 25)

    def quick(self, c, col, tones, light): # ready sooner
        c.form(c.disc(58, 52, 37), GOLD, 7, 1.1)
        c.form(c.disc(58, 52, 27), '#f0e6d0', 9, .8, ink=1)
        c.form(c.poly([(58, 52)] + arc(58, 52, 25, -90, 20, 12), .5), col, 4, 1, tones=tones, ink=.9)
        for y, a in ((34, 4), (52, 0), (70, 4)):
            c.stroke([(a, y), (a + 20, y)], light, 6, ends=1.5)

    def long(self, c, col, tones, light): # lasts longer
        sand(c, col, tones)

    def reach(self, c, col, tones, light):
        c.form(c.poly(turned([(38, 96), (38, 34), (20, 34), (50, 0), (80, 34), (62, 34), (62, 96)], 45), 1), col, 9, 1.1, tones=tones)
        c.stroke(turned([(50, 86), (50, 30)], 45), '#fff6d8', 4, a=.7)

    def wide(self, c, col, tones, light): # a larger place
        c.form(c.disc(50, 50, 23), col, 9, 1, tones=tones)
        for i in range(4):
            c.form(c.poly(turned([(42, 26), (42, 19), (31, 19), (50, 0), (69, 19), (58, 19), (58, 26)], i * 90), .8), light, 5, 1.1, tones=tones, seed=i)

    def twice(self, c, col, tones, light):
        me(c, self.hero, 30, 34, 27)
        me(c, self.hero, 69, 67, 27)

    def more(self, c, col, tones, light): # more of them
        for x, y, r in ((24, 34, 20), (60, 26, 18), (38, 70, 25)):
            me(c, self.hero, x, y, r)
        c.form(c.poly([(74, 50), (86, 50), (86, 62), (98, 62), (98, 74), (86, 74), (86, 86), (74, 86), (74, 74), (62, 74), (62, 62), (74, 62)], 1), '#fff2c0', 4, 1.1)

    def heal(self, c, col, tones, light):
        c.form(c.blob([(50, 94), (18, 64), (4, 38), (14, 14), (36, 10), (50, 26), (64, 10), (86, 14), (96, 38), (82, 64)]), col, 15, 1.1, tones=tones)
        c.form(c.poly([(43, 28), (57, 28), (57, 41), (70, 41), (70, 55), (57, 55), (57, 69), (43, 69), (43, 55), (30, 55), (30, 41), (43, 41)], 1), '#fff6e0', 4, 1, ink=1)

    def thick(self, c, col, tones, light): # more health
        c.form(c.blob([(50, 4), (70, 12), (92, 12), (88, 50), (74, 78), (50, 97), (26, 78), (12, 50), (8, 12), (30, 12)]), col, 9, 1.1, tones=tones)
        c.form(c.blob([(50, 16), (68, 23), (80, 23), (77, 50), (66, 70), (50, 83), (34, 70), (23, 50), (20, 23), (32, 23)]), '#3a3036', 7, .9, ink=1)
        me(c, self.hero, 50, 46, 20)

    def bite(self, c, col, tones, light): # its own blows
        for i, x in enumerate((18, 42, 66)):
            c.form(c.blob([(x + 18, 0), (x + 20, 30), (x + 8, 66), (x - 14, 98), (x - 4, 62), (x + 4, 30)]), (col, light)[i % 2], 6, 1.2, tones=tones, seed=i)

    def drip(self, c, col, tones, light): # hurts on and on
        drop(c, 42, 52, 46, col, tones)
        drop(c, 82, 30, 20, col, tones)
        drop(c, 82, 78, 17, col, tones)

    def loop(self, c, col, tones, light): # at once again
        for a in (0, 180):
            c.form(c.line(turned(arc(50, 50, 39, 200, 325, 14), a), 11), light, 5, 1.1, tones=tones, seed=a)
            c.form(c.poly(turned([(72, 32), (98, 34), (88, 8)], a), .8), light, 5, 1.1, tones=tones, seed=a)
        me(c, self.hero, 50, 50, 24)

    def pool(self, c, col, tones, light): # it stays on the ground
        c.form(c.blob([(4, 66), (16, 46), (44, 50), (66, 40), (92, 52), (97, 74), (76, 90), (44, 86), (18, 92)]), col, 9, .9, tones=tones)
        for x, y, r in ((30, 66, 9), (58, 72, 11), (76, 60, 7), (46, 32, 6), (64, 18, 4.5)):
            c.form(c.disc(x, y, r), light, 4, 1, tones=tones, seed=x)

    def around(self, c, col, tones, light): # to all sides
        for i in range(8):
            x, y = turned([(50, 11)], i * 45)[0]
            c.form(c.disc(x, y, 9.5 if i % 2 else 7), light if i % 2 else col, 5, 1.1, tones=tones, seed=i)
        me(c, self.hero, 50, 50, 29)

    def many(self, c, col, tones, light): # several at once
        for x, y in ((20, 24), (50, 13), (80, 24)):
            c.form(c.disc(x, y, 12), BONE, 6, 1.1, seed=x)
            for q in (-4, 4):
                c.lay(c.disc(x + q, y, 2.6, 3.6), rgb('#2a0a14'))
        me(c, self.hero, 50, 66, 33)

    def giant(self, c, col, tones, light): # good against the largest
        for q in (1, -1):
            c.form(c.line([(50 + q * 16, 34), (50 + q * 40, 28), (50 + q * 42, 4)], 14, True, 2), BONE, 6, 1.1)
        skull(c, BONE, 6, .9)
        for q in (1, -1):
            c.lay(c.disc(50 + q * 14, 50, 6), rgb(light), .95)

    def dead(self, c, col, tones, light): # when somebody dies
        skull(c, BONE, -12, .78)
        me(c, self.hero, 74, 74, 23)

    def again(self, c, col, tones, light): # up again
        me(c, self.hero, 50, 72, 26)
        c.form(c.poly([(40, 44), (40, 28), (24, 28), (50, 0), (76, 28), (60, 28), (60, 44)], 1), light, 6, 1.1, tones=tones)

    def rage(self, c, col, tones, light): # faster blows
        for i, x in enumerate((8, 32)):
            c.form(c.poly([(x, 8), (x + 30, 8), (x + 62, 50), (x + 30, 92), (x, 92), (x + 32, 50)], 1), (col, light)[i], 6, 1.1, tones=tones, seed=i)

    def rays(self, c, col, tones, light):
        for d in (-32, 0, 32):
            c.form(c.poly(turned([(43, 78), (57, 78), (61, -2), (39, -2)], d, (50, 80)), .5), col, 6, 1, tones=tones, seed=d + 40)
            c.lay(c.poly(turned([(47, 78), (53, 78), (54, 2), (46, 2)], d, (50, 80)), .5), rgb('#f2fffa'), .9)
        eye(c, 50, 79, 19, iris=.6)

    def ghost(self, c, col, tones, light): # one that is not there
        c.lay(c.disc(36, 44, 30), rgb('#1b7470'), .9)
        for i in range(8):
            c.stroke(arc(36, 44, 30, i * 45, i * 45 + 26, 6), light, 4)
        eye(c, 68, 62, 28, iris=.6)

    def slow(self, c, col, tones, light): # a weight on them
        c.form(c.disc(50, 20, 16) * (1 - c.disc(50, 20, 8)), STEEL, 4, 1.1)
        c.form(c.poly([(30, 32), (70, 32), (92, 94), (8, 94)], 2), '#4c4658', 11, 1.1)
        eye(c, 50, 66, 19, iris=.6)

    def hopper(self, c, col, tones, light):
        for x, y, r in ((6, 76, 3.4), (12, 60, 3.8), (22, 52, 4.2), (32, 60, 4.6), (38, 78, 5), (45, 52, 5.4), (54, 32, 5.8)): # a small hop, then a large one
            c.form(c.disc(x, y, r), light, 3, 1, tones=tones, seed=x)
        c.form(c.line([(4, 92), (96, 92)], 7), '#5a4636', 3, 1)
        shroom(c, 74, 66, .50, 24)

    def thorn(self, c, col, tones, light):
        c.form(c.line([(8, 94), (30, 66), (56, 54), (90, 8)], 13, True, 3), MOULD, 6, 1.2, tones=MOULDS)
        for x, y, d in ((22, 70, -60), (44, 58, -25), (64, 46, -60), (78, 26, -50), (38, 70, 130), (62, 58, 130), (78, 40, 125)):
            c.form(c.poly(turned([(x - 6, y), (x + 6, y), (x, y - 25)], d, (x, y)), .4), light, 4, 1.1, tones=tones, seed=x)

    def walks(self, c, col, tones, light): # it goes where he goes
        for i in (5, 6, 4, 7, 3, 0, 2, 1):
            a = math.radians(i * 45 + 22)
            shroom(c, 42 + math.cos(a) * 33, 52 + math.sin(a) * 20, .26, 0, ACID if i % 2 else MOULD, seed=i)
        c.form(c.poly([(30, 76), (66, 76), (66, 64), (97, 82), (66, 99), (66, 89), (30, 89)], 1), '#fff2c0', 5, 1.1)

    def house(self, c, col, tones, light): # round what is ours
        tower_(c, 50, 30, 34, 52, 28)
        for x, y, s in ((16, 78, .36), (84, 78, .36), (32, 97, .40), (68, 97, .40)):
            shroom(c, x, y, s, seed=x)

    def one(self, c, col, tones, light): # they bear it with him
        for x, y in ((14, 40), (86, 40), (14, 88), (86, 88)):
            c.stroke([(50, 60), (x, y - 12)], light, 5)
        for x, y in ((14, 46), (86, 46), (14, 96), (86, 96)):
            shroom(c, x, y, .30, seed=x + y)
        shroom(c, 50, 90, .66, face=True)


# node -> what it does, for data/heroes.json
STEPS = {
    'hunger': dict(q1='power', q2='quick', q3a='loop', q3b='pool', w1='drip', w2='reach', w3a='around', w3b='twice', e1='quick', e2='burst', e3a='many', e3b='giant', r1='long', r2='power', r3a='dead', r3b='heal',
                   h1='thick', h2='bite', h3='heal', h4='rage', h5a='again', h5b='wide'),
    'regard': dict(q1='power', q2='reach', q3a='wide', q3b='rays', w1='burst', w2='reach', w3a='twice', w3b='ghost', e1='long', e2='drip', e3a='many', e3b='dead', r1='wide', r2='power', r3a='long', r3b='heal',
                   h1='bite', h2='thick', h3='more', h4='power', h5a='twice', h5b='slow'),
    'underneath': dict(q1='power', q2='more', q3a='hopper', q3b='wide', w1='long', w2='thorn', w3a='wide', w3b='dead', e1='heal', e2='drip', e3a='wide', e3b='walks', r1='more', r2='long', r3a='burst', r3b='house',
                       h1='thick', h2='more', h3='dead', h4='burst', h5a='thick', h5b='one')}

HEROES = [h_maw, h_pounce, h_spew, h_swallow, h_famine, h_gaze, h_beam, h_blink, h_stare, h_light, h_puff, h_cap, h_roots, h_ring, h_fruit, gate, gate_broken, keep, keep_broken]
HEROES += [Step(k, hero) for hero in STEPS for k in dict.fromkeys(STEPS[hero].values())]
